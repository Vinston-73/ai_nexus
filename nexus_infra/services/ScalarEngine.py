



from datetime import UTC, datetime
import uuid

from database.connection import DatabasePoolManager
from schemas.Events import User_Register

class ScalarEngineService:
    def __init__(self,pool_manager:DatabasePoolManager):
        self.pool=pool_manager.pool
        
    async def register_service(self,data:User_Register):
        print("Function called")
        print(data)
        async with self.pool.connection()as conn:
            async with conn.transaction():
                async with conn.cursor() as cursor:
                    try:
                        print("Before execute")
                        id=uuid.uuid4()
                        disabled=False
                        
                        created_at=datetime.now(UTC)
                        sql="""
                            INSERT INTO users(
                                id,
                                username,
                                email,
                                hashed_password,
                                disabled,
                                created_at) VALUES (%s,%s,%s,%s,%s,%s)"""
                        await cursor.execute(
                                sql,
                                (
                                    id,
                                    data.username,
                                    data.email,
                                    "hello",
                                    disabled,
                                    created_at,
                                ),
                            )
                            
                    except Exception as e:
                            print(f"Error inserting record for tenant {id}: {e}")
                
                
        