import psycopg
from pgvector.psycopg import register_vector
import datetime
import re
from config import message ,DB_CONNECTION_STRING,CHUNK_SIZE,CHUNK_OVERLAP
#localised chunking function
def chunk_log_message(message,size,overlap):
    chunks=[]
    start=0
    while start <len(message):
        end=start+size
        chunks.append(message[start:end])
        start+=(size-overlap)
    return chunks

#chunks=chunk_log_message(message,CHUNK_SIZE,CHUNK_OVERLAP)
#print(chunks)

#function for embedding model generation engine 
def generate_mock_embedding(text):
    base_value=(len(text)%100)/100
    return [base_value]*384

#list_embedding=generate_mock_embedding(message)
#print(list_embedding)

def Main():
    #connecting to local docker cloud infrastructure
    try:
        conn=psycopg.connect(DB_CONNECTION_STRING)
        cursor=conn.cursor()
        register_vector(conn)
        cursor.execute("SET app.current_tenant_id = 'tenant_alpha';")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stream_events (
                tenant_id   TEXT,
                timestamp   TIMESTAMP,
                event_type  TEXT,
                raw_payload TEXT,
                embedding   VECTOR(384)
            )
        """)


        #process and reading the log message
        with open('raw_logs.txt','r') as file:
            for line in file:
                line=line.strip()
                if not line or "|" not in line:
                    continue
                
                #parse the log message into timestamp, log level ,message
                timestamp_str,log_level,raw_message=line.split("|",2)
                
                #extract tenant ids dynamicaly using regex
                tenant_match=re.search(r"tenant_([a-zA-Z0-9]+)",raw_message)
                tenant_id=tenant_match.group(0) if tenant_match else "system_global"
                
                #chunk the the long messages into smaller pieces
                chunks=chunk_log_message(raw_message,CHUNK_SIZE,CHUNK_OVERLAP)
                for chunk in chunks:
                    vector_embedding=generate_mock_embedding(chunk)
                    
                    #execute parametric database batch inserter
                    insert_query=""" INSERT INTO stream_events(tenant_id,timestamp,event_type,raw_payload,embedding) VALUES(%s,%s,%s,%s,%s);"""
                    cursor.execute(insert_query,(tenant_id,datetime.datetime.fromisoformat(timestamp_str.strip().replace("Z","+00:00")),log_level,chunk,vector_embedding))
                    
        conn.commit()
        print("🎉 Log batch pipeline successfully ingested and indexed inside PostgreSQL.")
    except Exception as error:
        print(f"❌ Critical Pipeline Failure: {error}")
        if 'conn' in locals():
            conn.rollback()
            
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()

if __name__ == "__main__":
    Main()
       
