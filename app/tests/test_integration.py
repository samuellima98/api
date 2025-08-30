import pytest
from httpx import AsyncClient

class TestProductsIntegration:
    """Testes de integração para fluxos completos"""
    
    async def test_complete_product_lifecycle(self, client: AsyncClient):
        """Teste: Ciclo completo de um produto (CRUD)"""
        
        # 1. Criar produto
        product_data = {
            "name": "Notebook Gamer",
            "description": "Notebook para jogos de alta performance",
            "price": 2499.99,
            "category": "Computadores",
            "stock": 10
        }
        
        create_response = await client.post("/api/v1/products/", json=product_data)
        assert create_response.status_code == 201
        created_product = create_response.json()
        product_id = created_product["id"]
        
        # 2. Buscar produto criado
        get_response = await client.get(f"/api/v1/products/{product_id}")
        assert get_response.status_code == 200
        retrieved_product = get_response.json()
        assert retrieved_product["name"] == product_data["name"]
        
        # 3. Listar todos os produtos
        list_response = await client.get("/api/v1/products/")
        assert list_response.status_code == 200
        products_list = list_response.json()
        assert len(products_list) == 1
        
        # 4. Atualizar produto
        update_data = {"price": 2299.99, "stock": 15}
        update_response = await client.put(f"/api/v1/products/{product_id}", json=update_data)
        assert update_response.status_code == 200
        updated_product = update_response.json()
        assert updated_product["price"] == 2299.99
        assert updated_product["stock"] == 15
        
        # 5. Deletar produto
        delete_response = await client.delete(f"/api/v1/products/{product_id}")
        assert delete_response.status_code == 204
        
        # 6. Verificar se produto foi deletado
        final_get_response = await client.get(f"/api/v1/products/{product_id}")
        assert final_get_response.status_code == 404

    async def test_pagination(self, client: AsyncClient):
        """Teste: Paginação de produtos"""
        
        # Criar múltiplos produtos
        products = []
        for i in range(15):
            product_data = {
                "name": f"Produto {i}",
                "description": f"Descrição do produto {i}",
                "price": 10.0 + i,
                "category": "Teste",
                "stock": i + 1
            }
            response = await client.post("/api/v1/products/", json=product_data)
            products.append(response.json())
        
        # Testar paginação
        response = await client.get("/api/v1/products/?skip=0&limit=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 5
        
        # Segunda página
        response = await client.get("/api/v1/products/?skip=5&limit=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 5

    async def test_api_health_check(self, client: AsyncClient):
        """Teste: Health check da API"""
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}
