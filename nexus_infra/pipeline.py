# import asyncio
# import sys
# import sys
# from time import time

# from fastapi import FastAPI


# from core.Chunker import process_log_file
# from database.connection import DatabasePoolManager
# from schemas.Events import HybridSearchQuery
# from services.VectorEngine import VectorEngineService


# async def main():
    
#     db_pool = DatabasePoolManager()
#     await db_pool.open()
#     engine = VectorEngineService(db_pool)
#     logs = process_log_file("raw_logs.txt")
#     await engine.ingest_validated_batch(logs)
    # queries=["database pool timeout",
    # "memory consumption warning",
    # "connection pool exhausted",
    # "hardware connection failure",
    # "user login authenticated",
    # "api gateway delayed",
    # "high system traffic",
    # "microservices operational",
    # "security gateway attack",
    # "database timeout tenant alpha"]
    # print("\n Simulating 10 concurrent hybrid search requests...")
    # start_time = time()
    # search_tasks = [
        
    #     engine.lexical_search(
    #         HybridSearchQuery( 
    #             tenant_id="tenant_alpha",
    #             query_text=f"Iteration {i}: {queries[i]}",
    #             event_type="ERROR",
    #             metadata_filter={"status_code": 500},
    #             top_k=4
                
    #             )
    #     )
    #     for i in range(10)]+[    
    #     engine.search_hybrid(
    #         HybridSearchQuery(
    #             tenant_id="tenant_alpha",
    #             query_text=f"Iteration {i}: {queries[i]}",
    #             event_type="ERROR",
    #             metadata_filter={"status_code": 500},
    #             top_k=4
    #         )
    #     )
    #     for i in range(10)
    # ]
    
    # results = await asyncio.gather(*search_tasks)
    # results=[r for r in results if r]
    # base_query=HybridSearchQuery(
    #                 tenant_id="tenant_alpha",
    #                 query_text=" database pool timeout error",
    #                 event_type="ERROR",
    #                 metadata_filter={"status_code": 500},
    #                 top_k=4 )
    # Lexical_results=await engine.lexical_search(base_query)
    # Hybrid_results=await engine.search_hybrid(base_query)
    
    # fused_results=await engine.rrf_search_hybrid_async(Lexical_results,Hybrid_results)
    # reranked_results=await engine.reranked_search_list(base_query,fused_results)
    # elapsed = time() - start_time
    # print(f" Executed 10 concurrent vector queries in {elapsed:.4f} seconds!")
    # for rank, result in enumerate(results):
    #     print(
    #     f"Query {rank}: {result[0].raw_payload} results"
    #     )
    # if results and results[0] and len(results[0]) > 0:
    #     print(f"Sample Result from Query 1: {results[0][0].raw_payload}")
    # else:
    #     print("No results returned for Query 1.")

    # print("\nFused RRF Results:")
    # for rank, r in enumerate(fused_results[:5], start=1):
    #     print(f"{rank}. {r.raw_payload} -> fused_score={r.fused_score}")
    # for rank, r in enumerate(reranked_results[:5],start=1):
    #     print(f"{rank}. {r.raw_payload} -> reranked_score={r.reranked_score}")
    # stats = db_pool.get_stats()
    # print(f" Runtime Pool Stats: {stats}")
    # await db_pool.close()
    
    

    
   
# if __name__ == "__main__":
#     if sys.platform == "win32":
#         asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

#     asyncio.run(main())
    
