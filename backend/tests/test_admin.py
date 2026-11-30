"""M4 Admin API Tests - Authentication, Catalog, Suppliers, Inventory Movements"""

from fastapi.testclient import TestClient


class TestAdminAuth:
    """Test admin authentication endpoints."""

    def test_login_success_admin(self, client: TestClient):
        """Test successful admin login."""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@perfumeseye.mx", "password": "testpassword123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data

    def test_login_success_staff(self, client: TestClient):
        """Test successful staff login."""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "staff@perfumeseye.mx", "password": "testpassword123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data

    def test_login_failure_invalid_credentials(self, client: TestClient):
        """Test login failure with invalid credentials."""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@perfumeseye.mx", "password": "wrongpassword"},
        )
        assert response.status_code == 401

    def test_login_failure_nonexistent_user(self, client: TestClient):
        """Test login failure with nonexistent user."""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "nonexistent@example.com", "password": "password123"},
        )
        assert response.status_code == 401

    def test_get_me_with_valid_token(self, client: TestClient):
        """Test /me endpoint with valid admin token."""
        # First login
        login_response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@perfumeseye.mx", "password": "testpassword123"},
        )
        token = login_response.json()["access_token"]

        # Use token to get profile
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["user"]["email"] == "admin@perfumeseye.mx"
        assert data["user"]["role"] == "ADMIN"

    def test_get_me_with_staff_token(self, client: TestClient):
        """Test /me endpoint with valid staff token."""
        login_response = client.post(
            "/api/v1/auth/login",
            json={"email": "staff@perfumeseye.mx", "password": "testpassword123"},
        )
        token = login_response.json()["access_token"]

        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["user"]["role"] == "STAFF"

    def test_get_me_without_token(self, client: TestClient):
        """Test /me endpoint without token returns 401."""
        response = client.get("/api/v1/auth/me")
        assert response.status_code == 401

    def test_get_me_with_invalid_token(self, client: TestClient):
        """Test /me endpoint with invalid token returns 401."""
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid.token.here"},
        )
        assert response.status_code == 401


class TestAdminBrands:
    """Test admin brand CRUD endpoints."""

    def get_admin_token(self, client: TestClient) -> str:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@perfumeseye.mx", "password": "testpassword123"},
        )
        return response.json()["access_token"]

    def get_staff_token(self, client: TestClient) -> str:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "staff@perfumeseye.mx", "password": "testpassword123"},
        )
        return response.json()["access_token"]

    def test_create_brand_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        response = client.post(
            "/api/v1/admin/brands",
            json={"name": "Test Brand", "slug": "test-brand", "origin_type": "ARABIAN"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 201

    def test_create_brand_staff(self, client: TestClient):
        token = self.get_staff_token(client)
        response = client.post(
            "/api/v1/admin/brands",
            json={"name": "Staff Brand", "slug": "staff-brand", "origin_type": "DESIGNER"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 201

    def test_create_brand_duplicate_slug(self, client: TestClient):
        token = self.get_admin_token(client)
        client.post(
            "/api/v1/admin/brands",
            json={"name": "Brand 1", "slug": "duplicate-slug", "origin_type": "ARABIAN"},
            headers={"Authorization": f"Bearer {token}"},
        )
        response = client.post(
            "/api/v1/admin/brands",
            json={"name": "Brand 2", "slug": "duplicate-slug", "origin_type": "ARABIAN"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 400

    def test_list_brands_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        response = client.get(
            "/api/v1/admin/brands",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 2

    def test_get_brand_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        response = client.get(
            "/api/v1/admin/brands/1",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        assert response.json()["id"] == 1

    def test_update_brand_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        response = client.patch(
            "/api/v1/admin/brands/1",
            json={"description": "Updated description"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200

    def test_delete_brand_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        create_resp = client.post(
            "/api/v1/admin/brands",
            json={"name": "To Delete", "slug": "to-delete", "origin_type": "ARABIAN"},
            headers={"Authorization": f"Bearer {token}"},
        )
        brand_id = create_resp.json()["id"]
        response = client.delete(
            f"/api/v1/admin/brands/{brand_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 204


class TestAdminCategories:
    def get_admin_token(self, client: TestClient) -> str:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@perfumeseye.mx", "password": "testpassword123"},
        )
        return response.json()["access_token"]

    def test_create_category_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        response = client.post(
            "/api/v1/admin/categories",
            json={"name": "Test Cat", "slug": "test-cat", "gender": "UNISEX"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 201

    def test_list_categories_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        response = client.get(
            "/api/v1/admin/categories",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 2

    def test_update_category_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        response = client.patch(
            "/api/v1/admin/categories/1",
            json={"description": "Updated"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200

    def test_delete_category_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        create_resp = client.post(
            "/api/v1/admin/categories",
            json={"name": "To Delete", "slug": "to-delete-cat", "gender": "UNISEX"},
            headers={"Authorization": f"Bearer {token}"},
        )
        cat_id = create_resp.json()["id"]
        response = client.delete(
            f"/api/v1/admin/categories/{cat_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 204


class TestAdminSuppliers:
    def get_admin_token(self, client: TestClient) -> str:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@perfumeseye.mx", "password": "testpassword123"},
        )
        return response.json()["access_token"]

    def test_create_supplier_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        response = client.post(
            "/api/v1/admin/suppliers",
            json={
                "name": "New Supplier",
                "slug": "new-supplier",
                "contact_email": "john@supplier.com",
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 201

    def test_list_suppliers_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        response = client.get(
            "/api/v1/admin/suppliers",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1

    def test_get_supplier_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        response = client.get(
            "/api/v1/admin/suppliers/1",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        assert response.json()["id"] == 1

    def test_update_supplier_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        response = client.patch(
            "/api/v1/admin/suppliers/1",
            json={"contact_name": "Updated Contact"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200

    def test_delete_supplier_admin(self, client: TestClient):
        token = self.get_admin_token(client)
        create_resp = client.post(
            "/api/v1/admin/suppliers",
            json={"name": "To Delete Supplier", "slug": "to-delete-supplier"},
            headers={"Authorization": f"Bearer {token}"},
        )
        sup_id = create_resp.json()["id"]
        response = client.delete(
            f"/api/v1/admin/suppliers/{sup_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 204
