from typing import Any, Dict, Optional

from pydantic import BaseModel, Field, field_validator
import datetime
import re

from sqlalchemy import text 

class LogIngestSchema(BaseModel):
    tenant_id:str=Field(...,min_length=3,max_length=50)
    timestamp:datetime.datetime
    event_type:str=Field(...,min_length=1)
    raw_payload:str=Field(...,min_length=1)
    metadata:Dict[str,Any]=Field(default_factory=dict)
    
    @field_validator("tenant_id")
    @classmethod
    def validate_tenant_format(cls,v:str)-> str:
        if not re.match(r"^[a-zA-Z0-9_]+$",v):
            raise ValueError("tenant_id contains invalid characters")
        return v

class LexicalSearchQuery(BaseModel):
    tenant_id:str
    query_text:str
    event_type:Optional[str]=None
    metadata_filter:Dict[str,Any]=Field(default_factory=dict)
    top_k:int=Field(default=3,ge=1,le=10)
    
class HybridSearchQuery(BaseModel):
    tenant_id:str
    query_text:str
    event_type:Optional[str]=None
    metadata_filter:Dict[str,Any]=Field(default_factory=dict)
    top_k:int=Field(default=3,ge=1,le=10)
    
class SearchResultItem(BaseModel):
    tenant_id:str
    event_type:str
    raw_payload:str
    metadata:Dict[str,Any]
    similarity_score:float
    

class RRFSearchQuery(BaseModel):
    tenant_id: str = Field(..., min_length=3, max_length=50)
    query_text: str = Field(..., min_length=1)
    event_type: Optional[str] = Field(default=None)
    metadata_filter: Dict[str, Any] = Field(default_factory=dict)
    top_k: int = Field(default=5, ge=1, le=50)
    rrf_k: int = Field(default=60, ge=1, le=100)
    
class RRFSearchResult(BaseModel):
    tenant_id: str = Field(..., min_length=3, max_length=50)
    event_type: Optional[str] = Field(default=None)
    raw_payload: str = Field(..., min_length=1)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    fused_score: float = Field(..., ge=0.0)
    source: str = Field(..., description="Which retriever produced this result")

class Reranked_Search_Result(BaseModel):
    tenant_id:str=Field(...,min_length=3,max_length=50)
    event_type:Optional[str]=Field(default=None)
    raw_payload:str=Field(...,min_length=1)
    metadata:Dict[str,Any]=Field(default_factory=dict)
    reranked_score:float=Field(...,ge=0.0)
    
class User_Register(BaseModel):
    username:str
    email:str
    password:str
    
class User_Login(BaseModel):
    email:str
    password:str
    