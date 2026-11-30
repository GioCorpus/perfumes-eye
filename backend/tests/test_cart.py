from fastapi.testclient import TestClient


class TestCart:
    """Test cart functionality."""

    def get_admin_token(self, client: TestClient) -> str:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@perfumeseye.mx", "password": "testpassword123"},
        )
        return response.json()["access_token"]

    def get_guest_session_token(self, client: TestClient) -> str:
        """Get a new guest cart session token."""
        response = client.get("/api/v1/cart")
        return response.headers.get("X-Cart-Session")

    def get_first_variant_id(self, client: TestClient) -> int:
        """Get the first available variant ID from product detail."""
        products_resp = client.get("/api/v1/products")
        products = products_resp.json()["items"]
        assert len(products) > 0
        product_slug = products[0]["slug"]
        detail_resp = client.get(f"/api/v1/products/{product_slug}")
        assert detail_resp.status_code == 200
        product_detail = detail_resp.json()
        assert len(product_detail["variants"]) > 0
        return product_detail["variants"][0]["id"]

    def get_variant_by_source(self, client: TestClient, inventory_source: str) -> dict:
        """Find a variant with the specified inventory source."""
        products_resp = client.get("/api/v1/products")
        products = products_resp.json()["items"]
        for product in products:
            detail_resp = client.get(f"/api/v1/products/{product['slug']}")
            for variant in detail_resp.json()["variants"]:
                if variant["inventory_source"] == inventory_source:
                    return variant
        return None

    def test_get_empty_cart_guest(self, client: TestClient):
        response = client.get("/api/v1/cart")
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "session_token" in data
        assert data["items"] == []
        assert "X-Cart-Session" in response.headers

    def test_add_item_to_cart_guest(self, client: TestClient):
        variant_id = self.get_first_variant_id(client)
        session_token = self.get_guest_session_token(client)
        response = client.post(
            "/api/v1/cart/items",
            json={"variant_id": variant_id, "quantity": 1},
            headers={"X-Cart-Session": session_token},
        )
        assert response.status_code == 201
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["variant_id"] == variant_id
        assert data["items"][0]["quantity"] == 1
        assert data["items"][0]["unit_price_snapshot_mxn"] > 0

    def test_add_same_item_increments_quantity(self, client: TestClient):
        variant_id = self.get_first_variant_id(client)
        session_token = self.get_guest_session_token(client)
        client.post(
            "/api/v1/cart/items",
            json={"variant_id": variant_id, "quantity": 1},
            headers={"X-Cart-Session": session_token},
        )
        response = client.post(
            "/api/v1/cart/items",
            json={"variant_id": variant_id, "quantity": 2},
            headers={"X-Cart-Session": session_token},
        )
        assert response.status_code == 201
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["quantity"] == 3
