from datetime import datetime

from config import CHUNK_OVERLAP, CHUNK_SIZE
from schemas.Events import LogIngestSchema
import re

def chunk_log_message(message:str,size:int,overlap:int)-> list[str]:
    chunks=[]
    start=0
    while start <len(message):
        end=start+size
        chunks.append(message[start:end])
        start+=(size - overlap)
    return chunks

#chunks=chunk_log_message(message,CHUNK_SIZE,CHUNK_OVERLAP)
#print(chunks)

def process_log_file(filepath:str)->list[LogIngestSchema]:
    validated_batch=[]
    with open(filepath,'r')as file:
        for line in file:
            line=line.strip()
            if not line or "|" not in line:
                continue
            timestamp_str,log_level,raw_message=line.split("|",2)
            tenant_match=re.search(r"tenant_([a-zA-Z0-9]+)",raw_message)
            tenant_id=tenant_match.group(0) if tenant_match else "system_global"
            chunks=chunk_log_message(raw_message,CHUNK_SIZE,CHUNK_OVERLAP)
            parsed_dt=datetime.fromisoformat(timestamp_str.strip().replace("Z","+00:00"))
            
            status_code=500 if "ERROR" in log_level else 200
            region="us-east-1" if "tenant_alpha" in tenant_id else "eu-west-1"
            record=LogIngestSchema(
                tenant_id=tenant_id,
                timestamp=parsed_dt,
                event_type=log_level.strip(),
                raw_payload=raw_message,
                metadata={"status_code": status_code, "region": region, "environment": "production"}
                )
            validated_batch.append(record)

    return validated_batch
 