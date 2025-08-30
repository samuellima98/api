import pytest
import asyncio
from httpx import AsyncClient
from motor.motor_asyncio import AsyncIOMotorClient
import os

from app.main import app
from app.database import db

# Configuração para usar banco de teste
TEST_DATABASE_NAME = "test_products_db"
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")

@pytest.fixture(scope="session")
def event_loop():
    """Cria event loop para toda a sessão de teste"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="function")
async def test_db():
    """Configura banco de dados de teste"""
    # Conecta ao banco de teste
    client = AsyncIOMotorClient(MONGODB_URL)
    database = client[TEST_DATABASE_NAME]
    
    # Configura database global
    db.client = client
    db.database = database
    
    yield database
    
    # Limpa o banco após cada teste
    await database.products.drop()
    client.close()

@pytest.fixture
async def client(test_db):
    """Cliente HTTP para testes"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.fixture
def sample_product_data():
    """Dados de exemplo para produto"""
    return {
        "name": "Smartphone",
        "description": "Smartphone Android de última geração",
        "price": 899.99,
        "category": "Eletrônicos",
        "stock": 50
    }