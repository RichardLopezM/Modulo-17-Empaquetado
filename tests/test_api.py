from fastapi.testclient import TestClient

from orders_api.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_order_success() -> None:
    response = client.post(
        "/orders",
        json={"sku": "kbd-mx", "quantity": 2, "unit_price": 125.5},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["sku"] == "KBD-MX"
    assert data["total_amount"] == 251.0


def test_create_order_rejects_blank_sku_in_domain() -> None:
    response = client.post(
        "/orders",
        json={"sku": "   ", "quantity": 1, "unit_price": 50.0},
    )
    assert response.status_code == 400