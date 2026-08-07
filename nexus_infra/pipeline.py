from core.Chunker import process_log_file
from schemas.Events import VectorSearchQuery
from services.VectorEngine import VectorEngineService


if __name__ == "__main__":
    with open("raw_logs.txt", "w") as f:
        f.write("2026-08-03T10:00:00Z | ERROR | Critical database timeout detected in tenant_alpha database pool\n")
        f.write("2026-08-03T10:01:00Z | INFO  | User authentication success for tenant_beta\n")
    engine = VectorEngineService()
    logs_to_ingest = process_log_file("raw_logs.txt")
    engine.ingest_validated_batch(logs_to_ingest)
    search_req=VectorSearchQuery(tenant_id="tenant_alpha",query_text="database timeout error in connection pool",top_k=2)
    results=engine.search_similar(search_req)
    for item in results:
        print(f"[{item.similarity_score}] ({item.tenant_id}) {item.event_type}: {item.raw_payload}")
   

    
