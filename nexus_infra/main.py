from contextlib import asynccontextmanager
from time import time
from fastapi import FastAPI, File, Form, UploadFile
from pydantic import BaseModel
from core.Chunker import process_log_file
from database.connection import DatabasePoolManager
from schemas.Events import HybridSearchQuery
from services.ScalarEngine import ScalarEngineService
from services.VectorEngine import VectorEngineService
from fastapi.middleware.cors import CORSMiddleware
from routes.routes import route

logs = process_log_file("raw_logs.txt")
class SearchRequest(BaseModel):
    query_text: str
@asynccontextmanager
async def startup(app):
    db_pool = DatabasePoolManager()
    await db_pool.open()
    try:
        EngineVector = VectorEngineService(db_pool)
        EngineRegister=ScalarEngineService(db_pool)
        app.state.EngineVector=EngineVector
        app.state.EngineRegister=EngineRegister
        await EngineVector.ingest_validated_batch(logs)
    
        yield
    finally:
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
app.include_router(route)
        
# @app.post("/doc")
# async def search_link(doctext:str=Form(...),doc:UploadFile=File(...)):
    
#     content=await doc.read()
#     text=content.decode('utf-8')
#     print(text)
#     return {"doc":doc,"doctext":doctext,"text":text}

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
    