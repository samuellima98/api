import os
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional

class Database:
    client: Optional[AsyncIOMotorClient] = None
    database = None

db = Database()

async def get_database():
    return db.database

async def connect_to_mongo():
    """Conecta ao MongoDB"""
    mongodb_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    database_name = os.getenv("DATABASE_NAME", "products_db")
    
    db.client = AsyncIOMotorClient(mongodb_url)
    db.database = db.client[database_name]
    
    print(f"Conectado ao MongoDB: {database_name}")

async def close_mongo_connection():
    """Fecha conexão com MongoDB"""
    if db.client:
        db.client.close()
        print("Desconectado do MongoDB")