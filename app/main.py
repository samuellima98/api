from fastapi import FastAPI
from contextlib import asynccontextmanager

from .database import connect_to_mongo, close_mongo_connection
from .routers import products

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()

app = FastAPI(
    title="Products API",
    description="API para gerenciamento de produtos usando FastAPI, MongoDB e TDD",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(products.router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "API de Produtos - FastAPI com TDD e MongoDB"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
