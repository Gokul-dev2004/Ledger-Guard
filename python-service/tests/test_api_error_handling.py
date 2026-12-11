
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


VALID_DATA = {
    "tenant_id": "T001",
    "invoices": [],
    "payments": []
}


def test_unsupported_export_format():
    response = client.post(
        "/reports/export?format=pdf",
        json=VALID_DATA
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Format must be csv or xlsx"


def test_invalid_start_date():
    response = client.post(
        "/analytics/dashboard?start_date=invalid",
        json=VALID_DATA
    )

    assert response.status_code == 422


def test_invalid_end_date():
    response = client.post(
        "/analytics/dashboard?end_date=invalid",
        json=VALID_DATA
    )

    assert response.status_code == 422


def test_missing_tenant_id():
    response = client.post(
        "/analytics/dashboard",
        json={
            "invoices": [],
            "payments": []
        }
    )

    assert response.status_code == 422


def test_negative_invoice_amount():
    response = client.post(
        "/analytics/dashboard",
        json={
            "tenant_id": "T001",
            "invoices": [
                {
                    "invoice_id": "INV001",
                    "customer_id": "C001",
                    "amount": -500,
                    "status": "unpaid",
                    "issue_date": "2026-11-01",
                    "due_date": "2026-11-20"
                }
            ],
            "payments": []
        }
    )

    assert response.status_code == 422
