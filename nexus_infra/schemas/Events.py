from pydantic import BaseModel, Field, field_validator
import datetime
import re 

class LogIngestSchema(BaseModel):
    tenant_id:str=Field(...,min_length=3,max_length=50)
    timestamp:datetime.datetime
    event_type:str=Field(...,min_length=1)
    raw_payload:str=Field(...,min_length=1)
    
    @field_validator("tenant_id")
    @classmethod
    def validate_tenant_format(cls,v:str)-> str:
        if not re.match(r"^[a-zA-Z0-9]+$",v):
            raise ValueError("tenant_id contains invalid characters")
        return v

class VectorSearchQuery(BaseModel):
    tenant_id:str
    query_text:str
    top_kint=Field(default=3,ge=1,le=10)
    
class SearchResultItem(BaseModel):
    tenant_id:str
    event_type:str
    raw_payload:str
    similarity_score:float
    