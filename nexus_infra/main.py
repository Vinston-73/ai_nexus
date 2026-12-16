from contextlib import asynccontextmanager
from time import time
from fastapi import FastAPI, File, Form, UploadFile
from pydantic import BaseModel
from core.Chunker import process_log_file
from database.connection import DatabasePoolManager
from schemas.Events import HybridSearchQuery
from services.VectorEngine import VectorEngineService
from fastapi.middleware.cors import CORSMiddleware
db_pool = DatabasePoolManager()
engine = VectorEngineService(db_pool)
logs = process_log_file("raw_logs.txt")
class SearchRequest(BaseModel):
    query_text: str
@asynccontextmanager
async def startup(app):
    await db_pool.open()
    await engine.ingest_validated_batch(logs)
    yield
    await db_pool.close()
app=FastAPI(lifespan=startup)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
start_time = time()
@app.post("/search/")
async def search(base_query:HybridSearchQuery):
    print(base_query)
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
        
@app.post("/doc")
async def search_link(doctext:str=Form(...),doc:UploadFile=File(...)):
    
    content=await doc.read()
    text=content.decode('utf-8')
    print(text)
    return {"doc":doc,"doctext":doctext,"text":text}

# @app.post("/")
# async def user_register(data:)


# @app.post("/query")
# async def search_query(query:str=Form(...)):
    
    # content=await doc.read()
    # text=content.decode('utf-8')
    # print(query)
    # return {"doctext":query}
# @app.get("/health")
# async def health():
#     return db_pool.get_stats()
    