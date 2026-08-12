import psycopg
from pgvector.psycopg import register_vector
from config import DB_CONNECTION_STRING
from core.Embeddings import EmbeddingEngine
from schemas.Events import HybridSearchQuery, LogIngestSchema, SearchResultItem, VectorSearchQuery


class VectorEngineService:
    def __init__(self,db_uri:str=DB_CONNECTION_STRING):
        self.db_uri=db_uri
        self.embedder=EmbeddingEngine()
        
    def ingest_validated_batch(self,batch: list[LogIngestSchema]):
        with psycopg.connect(self.db_uri) as conn:
            register_vector(conn)
            with conn.cursor() as cursor:
                cursor.execute("Set app.current_tenant_id='tenant_alpha';")
                for record in batch:
                    vector=self.embedder.generate(record.raw_payload)
                    sql="""INSERT INTO stream_events(
                        tenant_id,
                        timestamp,
                        event_type,
                        raw_payload,
                        metadata,
                        embedding) 
                        VALUES (%S,%S,%S,%S,%S,%S);"""
                    cursor.execute(sql,
                                   (
                                       record.tenant_id,
                                       record.timestamp,
                                       record.event_type,
                                       record.raw_payload,
                                       psycopg.types.json.Jsonb(record.metadata),vector))
                conn.commit()
        print(f"Ingested and indexed {len(batch)} records into PostgreSQL with hnsw.")
        
    def search_hybrid(self,query:HybridSearchQuery)->list[SearchResultItem]:
       query_vector=self.embedder.generate(query.query_text)
       sql="""SELECT tenant_id,event_type,raw_payload,metadata,1-(embedding <=> %s) AS similarity_score
              FROM stream_events
              WHERE tenant_id=%s
                AND (%s::text is NULL OR event_type=%s)
                AND (%s::jsonb='{}'::jsonb OR metadata @> %s::jsonb)  
              ORDER BY embedding <=>%s ASC
              LIMIT %s;""" 
       metadata_json = psycopg.types.json.Jsonb(query.metadata_filter)
       with psycopg.connect(self.db_uri) as conn:
            register_vector(conn)
            with conn.cursor() as cursor:
                cursor.execute(sql, (query_vector,query.tenant_id,query.event_type,query.event_type,metadata_json,metadata_json,query_vector,query.top_k))
                rows=cursor.fetchall()
       return [SearchResultItem(tenant_id=r[0],event_type=r[1],raw_payload=r[2],metadata=r[3],similarity_score=round(float(r[4]),4))
               for r in rows]