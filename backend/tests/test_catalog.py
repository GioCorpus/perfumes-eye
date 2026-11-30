from fastapi.testclient import TestClient


def test_list_products(client: TestClient):
    response = client.get("/api/v1/products")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "page_size" in data
    assert "total_pages" in data
    assert isinstance(data["items"], list)
    assert data["total"] >= 2


def test_list_products_with_pagination(client: TestClient):
    response = client.get("/api/v1/products?page=1&page_size=5")
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["page_size"] == 5
    assert len(data["items"]) <= 5


def test_list_products_with_search(client: TestClient):
    response = client.get("/api/v1/products?q=sauvage")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


def test_list_products_filter_by_origin_type(client: TestClient):
    response = client.get("/api/v1/products?origin_type=ARABIAN")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    for item in data["items"]:
        assert item["brand_origin_type"] == "ARABIAN"


def test_list_products_filter_by_brand(client: TestClient):
    response = client.get("/api/v1/products?brand=dior")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    for item in data["items"]:
        assert item["brand_slug"] == "dior"


def test_list_products_filter_by_gender(client: TestClient):
    response = client.get("/api/v1/products?gender=MEN")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    for item in data["items"]:
        assert item["gender"] == "MEN"


def test_list_products_sort_by_price_asc(client: TestClient):
    response = client.get("/api/v1/products?sort=price_asc")
    assert response.status_code == 200
    data = response.json()
    prices = [item["min_price_mxn"] for item in data["items"]]
    assert prices == sorted(prices)


def test_list_products_sort_by_price_desc(client: TestClient):
    response = client.get("/api/v1/products?sort=price_desc")
    assert response.status_code == 200
    data = response.json()
    prices = [item["max_price_mxn"] for item in data["items"]]
    assert prices == sorted(prices, reverse=True)


def test_get_product_detail(client: TestClient):
    response = client.get("/api/v1/products/lattafa-asad")
    assert response.status_code == 200
    data = response.json()
    assert data["slug"] == "lattafa-asad"
    assert data["name"] == "Lattafa Asad"
    assert "variants" in data
    assert "images" in data
    assert "description" in data
    assert "top_notes" in data
    assert "heart_notes" in data
    assert "base_notes" in data


def test_get_product_not_found(client: TestClient):
    response = client.get("/api/v1/products/non-existent-slug")
    assert response.status_code == 404


def test_get_product_related(client: TestClient):
    response = client.get("/api/v1/products/lattafa-asad/related")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) <= 4
    for item in data:
        assert item["slug"] != "lattafa-asad"


def test_get_featured_products(client: TestClient):
    response = client.get("/api/v1/products/featured")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) <= 8
    for item in data:
        assert item["is_featured"] is True


def test_get_new_arrivals(client: TestClient):
    response = client.get("/api/v1/products/new-arrivals")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) <= 8
    for item in data:
        assert item["is_new_arrival"] is True


def test_get_products_by_gender(client: TestClient):
    response = client.get("/api/v1/products/gender/MEN")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) <= 8
    for item in data:
        assert item["gender"] == "MEN"


def test_list_brands(client: TestClient):
    response = client.get("/api/v1/brands")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_get_brand(client: TestClient):
    response = client.get("/api/v1/brands/lattafa")
    assert response.status_code == 200
    data = response.json()
    assert data["slug"] == "lattafa"
    assert data["name"] == "Lattafa"
    assert data["origin_type"] == "ARABIAN"


def test_get_brand_not_found(client: TestClient):
    response = client.get("/api/v1/brands/non-existent")
    assert response.status_code == 404


def test_list_categories(client: TestClient):
    response = client.get("/api/v1/categories")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    # Default is parent_id=None (top-level only), we have 1 parent category
    assert data["total"] >= 1


def test_get_category_tree(client: TestClient):
    response = client.get("/api/v1/categories/tree")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


def test_get_category(client: TestClient):
    response = client.get("/api/v1/categories/fragancias-arabes")
    assert response.status_code == 200
    data = response.json()
    assert data["slug"] == "fragancias-arabes"
    # Name stored without accent in test seed
    assert data["name"] == "Fragancias Arabes"


def test_get_category_not_found(client: TestClient):
    response = client.get("/api/v1/categories/non-existent")
    assert response.status_code == 404
