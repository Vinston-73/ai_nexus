
from datetime import datetime,UTC
import uuid

import psycopg
from pgvector.psycopg import Vector, register_vector, register_vector_async
from config import DB_CONNECTION_STRING
from core.Embeddings import EmbeddingEngine
from database.connection import DatabasePoolManager
from schemas.Events import HybridSearchQuery, LogIngestSchema, RRFSearchResult, Reranked_Search_Result,  SearchResultItem, User_Register
from sentence_transformers import CrossEncoder

class VectorEngineService:
    def __init__(self,pool_manager:DatabasePoolManager):
        self.pool=pool_manager.pool
        self.embedder=EmbeddingEngine()
        
    async def ingest_validated_batch(self, batch: list[LogIngestSchema]):
        async with self.pool.connection() as conn:
            async with conn.transaction(): 
                async with conn.cursor() as cursor:
                    tenant_id = batch[0].tenant_id;
                    await cursor.execute("SELECT set_config('app.current_tenant_id', %s, true);",(str(tenant_id),))
                    for record in batch:
                        try:
                            vector = self.embedder.generate(record.raw_payload)
                            sql = """
                            INSERT INTO stream_events(
                                tenant_id,
                                timestamp,
                                event_type,
                                raw_payload,
                                metadata,
                                embedding
                            ) VALUES (%s,%s,%s,%s,%s,%s);
                            """
                            await cursor.execute(
                                sql,
                                (
                                    record.tenant_id,
                                    record.timestamp,
                                    record.event_type,
                                    record.raw_payload,
                                    psycopg.types.json.Jsonb(record.metadata),
                                    vector,
                                ),
                            )
                        except Exception as e:
                            print(f"Error inserting record for tenant {record.tenant_id}: {e}")

        print(f"Ingested and indexed {len(batch)} records into PostgreSQL with hnsw.")
    async def lexical_search(self,query)->list[SearchResultItem]:
        sql = """
        SELECT tenant_id,event_type, raw_payload,metadata,ts_rank(fts_tokens,websearch_to_tsquery('english',%s)) AS rank
        FROM stream_events
        WHERE websearch_to_tsquery('english', %s) @@ fts_tokens ORDER BY rank DESC LIMIT %s;

        """
        
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(sql, (query.query_text,query.query_text,query.top_k or 10))
                rows=await cursor.fetchall()
        return [SearchResultItem(
            tenant_id=r[0],
            event_type=r[1],
            raw_payload=r[2],
            metadata=r[3],
            similarity_score=round(float(r[4]), 4)  
        )
            for r in rows]
     

    async def search_hybrid(self, query) -> list[SearchResultItem]:
        query_vector = self.embedder.generate(query.query_text)
        metadata_json = psycopg.types.json.Jsonb(query.metadata_filter)

        sql = """
        SELECT tenant_id, event_type, raw_payload, metadata,
               1 - (embedding <=> %s::vector) AS similarity_score
        FROM stream_events

          WHERE (%s::text IS NULL OR event_type = %s)
          AND (%s::jsonb = '{}'::jsonb OR metadata @> %s::jsonb)
        ORDER BY embedding <=> %s::vector ASC
        LIMIT %s;
        """

        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(
                    sql,
                    (
                        query_vector,
                        query.event_type,
                        query.event_type,
                        metadata_json,
                        metadata_json,
                        query_vector,
                        query.top_k,
                    ),
                )
                rows = await cursor.fetchall()

        return [
            SearchResultItem(
                tenant_id=r[0],
                event_type=r[1],
                raw_payload=r[2],
                metadata=r[3],
                similarity_score=round(float(r[4]), 4),
            )
            for r in rows
        ]
        
    async def rrf_search_hybrid_async(self,lexicalSearch,hybridSearch)->list[RRFSearchResult]:
        k=20
        fused_scores={}
        for result in [lexicalSearch,hybridSearch]:
            for rank,item in enumerate(result,start=1):
                score=1/(rank+k)
                key=item.raw_payload
                if key in fused_scores:
                    fused_scores[key]["score"]+=score
                else:
                    fused_scores[key]={
                        "score":score,
                        "tenant_id":item.tenant_id,
                        "event_type":item.event_type,
                        "raw_payload":item.raw_payload,
                        "metadata":item.metadata,
                       
                    }
            sorted_results=sorted(fused_scores.values(),key=lambda x:x["score"],reverse=True)
        return [RRFSearchResult(
            
            tenant_id=r["tenant_id"],
            event_type=r["event_type"],
            raw_payload=r["raw_payload"],
            metadata=r["metadata"],
            fused_score=round(r["score"],4),
            source="RRF"
        ) for r in sorted_results]
        
    async def reranked_search_list(self,query:HybridSearchQuery,rrf_results:list[RRFSearchResult])->list[Reranked_Search_Result]:
            
        pairs=[[query.query_text,doc.raw_payload] for doc in rrf_results]
        scores=self.embedder.cross_encode(pairs)
        print("hell",scores)
        Reranked_list=[Reranked_Search_Result(
            tenant_id=doc.tenant_id,
            event_type=doc.event_type,
            raw_payload=doc.raw_payload,
            metadata=doc.metadata,
            reranked_score=round(score,4),
            
        )for doc,score in zip(rrf_results,scores)]    
        
        Reranked_list.sort(key=lambda x:x.reranked_score,reverse=True) 
        return Reranked_list

    async def register_service(self,data:User_Register):
        print("Function called")
        print(data)
        async with self.pool.connection()as conn:
            async with conn.transaction():
                async with conn.cursor() as cursor:
                    try:
                        print("Before execute")
                        id=uuid.uuid4()
                        disabled=False
                        
                        created_at=datetime.now(UTC)
                        sql="""
                            INSERT INTO users(
                                id,
                                username,
                                email,
                                hashed_password,
                                disabled,
                                created_at) VALUES (%s,%s,%s,%s,%s,%s)"""
                        await cursor.execute(
                                sql,
                                (
                                    id,
                                    data.username,
                                    data.email,
                                    "hello",
                                    disabled,
                                    created_at,
                                ),
                            )
                            
                    except Exception as e:
                            print(f"Error inserting record for tenant {id}: {e}")
                
                
        