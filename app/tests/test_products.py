import pytest
from httpx import AsyncClient
from bson import ObjectId

class TestProductsCRUD:
    """Testes unitários para operações CRUD de produtos"""
    
    async def test_create_product_success(self, client: AsyncClient, sample_product_data):
        """Teste: Criar produto com sucesso"""
        response = await client.post("/api/v1/products/", json=sample_product_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == sample_product_data["name"]
        assert data["price"] == sample_product_data["price"]
        assert data["stock"] == sample_product_data["stock"]
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    async def test_create_product_invalid_data(self, client: AsyncClient):
        """Teste: Criar produto com dados inválidos"""
        invalid_data = {
            "name": "",  # Nome vazio
            "price": -10,  # Preço negativo
            "category": "",  # Categoria vazia
            "stock": -5  # Estoque negativo
        }
        
        response = await client.post("/api/v1/products/", json=invalid_data)
        assert response.status_code == 422

    async def test_get_products_empty_list(self, client: AsyncClient):
        """Teste: Buscar produtos quando lista está vazia"""
        response = await client.get("/api/v1/products/")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0

    async def test_get_products_with_data(self, client: AsyncClient, sample_product_data):
        """Teste: Buscar produtos com dados existentes"""
        # Cria produto primeiro
        await client.post("/api/v1/products/", json=sample_product_data)
        
        response = await client.get("/api/v1/products/")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == sample_product_data["name"]

    async def test_get_product_by_id_success(self, client: AsyncClient, sample_product_data):
        """Teste: Buscar produto por ID com sucesso"""
        # Cria produto
        create_response = await client.post("/api/v1/products/", json=sample_product_data)
        product_id = create_response.json()["id"]
        
        # Busca produto
        response = await client.get(f"/api/v1/products/{product_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == product_id
        assert data["name"] == sample_product_data["name"]

    async def test_get_product_by_invalid_id(self, client: AsyncClient):
        """Teste: Buscar produto com ID inválido"""
        response = await client.get("/api/v1/products/invalid_id")
        assert response.status_code == 400

    async def test_get_product_not_found(self, client: AsyncClient):
        """Teste: Buscar produto inexistente"""
        fake_id = str(ObjectId())
        response = await client.get(f"/api/v1/products/{fake_id}")
        assert response.status_code == 404

    async def test_update_product_success(self, client: AsyncClient, sample_product_data):
        """Teste: Atualizar produto com sucesso"""
        # Cria produto
        create_response = await client.post("/api/v1/products/", json=sample_product_data)
        product_id = create_response.json()["id"]
        
        # Atualiza produto
        update_data = {"name": "Smartphone Atualizado", "price": 999.99}
        response = await client.put(f"/api/v1/products/{product_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["price"] == update_data["price"]

    async def test_update_product_not_found(self, client: AsyncClient):
        """Teste: Atualizar produto inexistente"""
        fake_id = str(ObjectId())
        update_data = {"name": "Produto Inexistente"}
        
        response = await client.put(f"/api/v1/products/{fake_id}", json=update_data)
        assert response.status_code == 404

    async def test_delete_product_success(self, client: AsyncClient, sample_product_data):
        """Teste: Deletar produto com sucesso"""
        # Cria produto
        create_response = await client.post("/api/v1/products/", json=sample_product_data)
        product_id = create_response.json()["id"]
        
        # Deleta produto
        response = await client.delete(f"/api/v1/products/{product_id}")
        assert response.status_code == 204
        
        # Verifica se foi deletado
        get_response = await client.get(f"/api/v1/products/{product_id}")
        assert get_response.status_code == 404

    async def test_delete_product_not_found(self, client: AsyncClient):
        """Teste: Deletar produto inexistente"""
        fake_id = str(ObjectId())
        response = await client.delete(f"/api/v1/products/{fake_id}")
        assert response.status_code == 404
