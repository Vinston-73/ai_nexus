import psycopg
from pgvector.psycopg import Vector, register_vector, register_vector_async
from config import DB_CONNECTION_STRING
from core.Embeddings import EmbeddingEngine
from database.connection import DatabasePoolManager
from schemas.Events import HybridSearchQuery, LogIngestSchema, RRFSearchResult, SearchResultItem


class VectorEngineService:
    def __init__(self,pool_manager:DatabasePoolManager):
        self.pool=pool_manager.pool
        self.embedder=EmbeddingEngine()
        
    async def ingest_validated_batch(self, batch: list[LogIngestSchema]):
        async with self.pool.connection() as conn:
            await register_vector_async(conn)
            async with conn.transaction():  # psycopg auto rollback on error
                async with conn.cursor() as cursor:
                    await cursor.execute("SET app.current_tenant_id='tenant_alpha';")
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
                            # log only, let psycopg rollback automatically
                            print(f"Error inserting record for tenant {record.tenant_id}: {e}")

        print(f"Ingested and indexed {len(batch)} records into PostgreSQL with hnsw.")
    async def lexical_search(self,query:HybridSearchQuery)->list[SearchResultItem]:
        
        sql = """
        SELECT tenant_id,event_type, raw_payload,metadata,ts_rank(fts_tokens,websearch_to_tsquery('english',%s)) AS rank
        FROM stream_events
        WHERE websearch_to_tsquery('english', %s) @@ fts_tokens ORDER BY rank DESC LIMIT %s;

        """

        async with self.pool.connection() as conn:
            await register_vector_async(conn)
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
     

    async def search_hybrid(self, query: HybridSearchQuery) -> list[SearchResultItem]:
        query_vector = self.embedder.generate(query.query_text)
        metadata_json = psycopg.types.json.Jsonb(query.metadata_filter)

        sql = """
        SELECT tenant_id, event_type, raw_payload, metadata,
               1 - (embedding <=> %s::vector) AS similarity_score
        FROM stream_events
        WHERE tenant_id = %s
          AND (%s::text IS NULL OR event_type = %s)
          AND (%s::jsonb = '{}'::jsonb OR metadata @> %s::jsonb)
        ORDER BY embedding <=> %s::vector ASC
        LIMIT %s;
        """

        async with self.pool.connection() as conn:
            await register_vector_async(conn)
            async with conn.cursor() as cursor:
                await cursor.execute(
                    sql,
                    (
                        query_vector,
                        query.tenant_id,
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
        
    async def rrf_search(self,lexical:list[SearchResultItem],hybrid:list[SearchResultItem],k: int=60)->list[RRFSearchResult]:
        
        fused_scores={}
        for result in [lexical,hybrid]:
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
                        "similarity_score":item.similarity_score
                    }
                sorted_results=sorted(fused_scores.values(),key=lambda x:x["score"],reverse=True)
        return [RRFSearchResult(
            
            tenant_id=r["tenant_id"],
            event_type=r["event_type"],
            raw_payload=r["raw_payload"],
            metadata=r["metadata"],
            similarity_score=r["similarity_score"],
            fused_score=round(r["score"],4),
            source="RRF"
        ) for r in sorted_results]