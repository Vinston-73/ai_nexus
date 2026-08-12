from core.Chunker import process_log_file
from schemas.Events import HybridSearchQuery, VectorSearchQuery
from services.VectorEngine import VectorEngineService


if __name__ == "__main__":
    with open("raw_logs.txt", "w") as f:
        f.write("2026-08-03T10:00:00Z | ERROR | Critical database pool connection timeout in tenant_alpha\n")
        f.write("2026-08-03T10:01:00Z | INFO  | User login successfully authenticated in tenant_alpha\n")
        f.write("2026-08-03T10:02:00Z | ERROR | High memory consumption warning in tenant_beta service\n")
    engine = VectorEngineService()
    logs_to_ingest = process_log_file("raw_logs.txt")
    engine.ingest_validated_batch(logs_to_ingest)
    hybrid_query=HybridSearchQuery(tenant_id="tenant_alpha",query_text="database timeout error",event_type="ERROR",metadata_filter={"status_code":500,"region":"us-east-1"},top_k=2)
    results=engine.search_hybrid(hybrid_query)
    for item in results:
        print(f"[score:{item.similarity_score}] (payload:{item.tenant_id}) metadata:{item.metadata}")
   

    
