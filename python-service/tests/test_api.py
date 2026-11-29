from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() is not None


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() is not None


def test_openapi_documentation():
    response = client.get("/openapi.json")

    assert response.status_code == 200

    data = response.json()

    assert "paths" in data


def test_all_expected_endpoints_exist():
    response = client.get("/openapi.json")
    paths = response.json()["paths"]

    assert "/analytics/dashboard" in paths
    assert "/analytics/monthly-revenue" in paths
    assert "/analytics/payments" in paths
    assert "/reports/export" in paths