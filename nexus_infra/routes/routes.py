


from fastapi import APIRouter, Request

from schemas.Events import HybridSearchQuery, User_Register


route=APIRouter()

@route.post("/auth")
async def register(data:User_Register,request:Request):
    engine=request.app.state.EngineRegister
    result=await engine.register_service(data)
    return result

@route.post("/search/")
async def search(base_query:HybridSearchQuery,request:Request):
    print(base_query)
    engine=request.app.state.EngineVector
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