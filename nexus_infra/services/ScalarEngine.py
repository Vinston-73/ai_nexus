from datetime import UTC, datetime
import uuid

from fastapi import HTTPException
from auth.security import login_for_access_token, verify_password
from database.connection import DatabasePoolManager
from schemas.Events import User_Login, User_Register

class ScalarEngineService:
    def __init__(self,pool_manager:DatabasePoolManager):
        self.pool=pool_manager.pool
    
    async def authentication(self,)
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
                                
    async def login_service(self,data:User_Login):
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                try:
                    await cursor.execute(
                    """
                    SELECT id,username,email,disabled from users where email=%s"""
                    )
                    user=await cursor.fetchone()
                except Exception:
                    print("something went wrong")
                    
                # if not verify_password(data.password,user.hashed_password):
                #   raise HTTPException(status_code="401",detail="incorrect password")  
                
                return await login_for_access_token(user)
        

                