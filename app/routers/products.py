from fastapi import APIRouter, HTTPException, Depends, status
from typing import List
from bson import ObjectId
from datetime import datetime

from ..database import get_database
from ..schemas import ProductCreate, ProductUpdate, ProductResponse
from ..models import Product

router = APIRouter(prefix="/products", tags=["products"])

@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(product: ProductCreate, db=Depends(get_database)):
    """Cria um novo produto"""
    product_dict = product.dict()
    product_dict["created_at"] = datetime.now()
    product_dict["updated_at"] = datetime.now()
    
    result = await db.products.insert_one(product_dict)
    created_product = await db.products.find_one({"_id": result.inserted_id})
    
    return ProductResponse(**created_product)

@router.get("/", response_model=List[ProductResponse])
async def get_products(skip: int = 0, limit: int = 10, db=Depends(get_database)):
    """Lista produtos com paginação"""
    products = await db.products.find().skip(skip).limit(limit).to_list(limit)
    return [ProductResponse(**product) for product in products]

@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str, db=Depends(get_database)):
    """Busca um produto pelo ID"""
    if not ObjectId.is_valid(product_id):
        raise HTTPException(status_code=400, detail="ID inválido")
    
    product = await db.products.find_one({"_id": ObjectId(product_id)})
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    
    return ProductResponse(**product)

@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(product_id: str, product_update: ProductUpdate, db=Depends(get_database)):
    """Atualiza um produto"""
    if not ObjectId.is_valid(product_id):
        raise HTTPException(status_code=400, detail="ID inválido")
    
    update_data = {k: v for k, v in product_update.dict().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="Nenhum campo para atualizar")
    
    update_data["updated_at"] = datetime.now()
    
    result = await db.products.update_one(
        {"_id": ObjectId(product_id)}, 
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    
    updated_product = await db.products.find_one({"_id": ObjectId(product_id)})
    return ProductResponse(**updated_product)

@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: str, db=Depends(get_database)):
    """Deleta um produto"""
    if not ObjectId.is_valid(product_id):
        raise HTTPException(status_code=400, detail="ID inválido")
    
    result = await db.products.delete_one({"_id": ObjectId(product_id)})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
