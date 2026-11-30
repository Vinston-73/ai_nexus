from psycopg_pool import AsyncConnectionPool
from pgvector.psycopg import register_vector_async
from config import DB_CONNECTION_STRING

async def configure_connection(conn):
    await register_vector_async(conn)

class DatabasePoolManager:
    def __init__(self,db_uri:str=DB_CONNECTION_STRING,min_size:int=2,max_size:int=5):
        self.pool=AsyncConnectionPool(
            conninfo=db_uri,
            min_size=min_size,
            max_size=max_size,
            open=False,
            timeout=5.0,
            configure=configure_connection
        )
    
    async def open(self):
        await self.pool.open()
        print(f"Async connection pool activeb (Min: {self.pool.min_size},Max:{self.pool.max_size})")
        
    async def close(self):
        await self.pool.close()
        print("Async connection pool gracefully closed.")
        
    def get_stats(self)->dict:
        """Returns runtime stats on active,idle,and waiting connection threads."""
        return self.pool.get_stats()