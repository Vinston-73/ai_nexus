

import asyncio
from contextlib import asynccontextmanager
from time import time

from fastapi import FastAPI

from core.Chunker import process_log_file
from database.connection import DatabasePoolManager
from schemas.Events import HybridSearchQuery
from services.VectorEngine import VectorEngineService

db_pool = DatabasePoolManager()
engine = VectorEngineService(db_pool)
logs = process_log_file("raw_logs.txt")
    


@asynccontextmanager
async def lifespan(app):
    await db_pool.open()
    await engine.ingest_validated_batch(logs)
    yield
    await db_pool.close()
app=FastAPI(lifespan=lifespan)
start_time = time()
@app.post("/search/")
async def search(base_query: HybridSearchQuery):
    lexical = await engine.lexical_search(base_query)
    hybrid = await engine.search_hybrid(base_query)
    fused_results=await engine.rrf_search_hybrid_async(lexical,hybrid)
    reranked_results=await engine.reranked_search_list(base_query,fused_results)
    return {
        "lexical": lexical,
        "hybrid": hybrid,
        "fused_results":fused_results,
        "reranked_results":reranked_results
    }
        

elapsed = time() - start_time
print(f" Executed 10 concurrent vector queries in {elapsed:.4f} seconds!")