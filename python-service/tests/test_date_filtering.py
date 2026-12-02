
from fastapi.testclient import TestClient

from app.main import app
from app.schemas import AnalyticsRequest, Invoice, Payment
from app.analytics import (
    calculate_dashboard,
    monthly_revenue,
    payment_analytics
)


client = TestClient(app)


def sample_data():
    return AnalyticsRequest(
        tenant_id="T001",
        invoices=[
            Invoice(
                invoice_id="INV001",
                customer_id="C001",
                amount=100,
                status="paid",
                issue_date="2026-11-05",
                due_date="2026-11-20"
            ),
            Invoice(
                invoice_id="INV002",
                customer_id="C002",
                amount=200,
                status="unpaid",
                issue_date="2026-12-05",
                due_date="2026-12-20"
            )
        ],
        payments=[
            Payment(
                payment_id="PAY001",
                invoice_id="INV001",
                amount=60,
                status="success",
                payment_date="2026-11-10"
            ),
            Payment(
                payment_id="PAY002",
                invoice_id="INV001",
                amount=40,
                status="success",
                payment_date="2026-12-02"
            ),
            Payment(
                payment_id="PAY003",
                invoice_id="INV001",
                amount=20,
                status="failed",
                payment_date="2026-11-15"
            )
        ]
    )


def test_dashboard_date_filter():
    data = sample_data()

    result = calculate_dashboard(
        data,
        start_date=__import__("datetime").date(2026, 11, 1),
        end_date=__import__("datetime").date(2026, 11, 30)
    )

    assert result["total_invoices"] == 1
    assert result["total_billed"] == 100
    assert result["total_collected"] == 100
    assert result["total_outstanding"] == 0


def test_monthly_revenue_date_filter():
    data = sample_data()

    result = monthly_revenue(
        data,
        start_date=__import__("datetime").date(2026, 11, 1),
        end_date=__import__("datetime").date(2026, 11, 30)
    )

    assert result == [
        {"month": "2026-11", "revenue": 60}
    ]


def test_payment_analytics_date_filter():
    data = sample_data()

    result = payment_analytics(
        data,
        start_date=__import__("datetime").date(2026, 11, 1),
        end_date=__import__("datetime").date(2026, 11, 30)
    )

    assert result["total_payments"] == 2
    assert result["successful_payments"] == 1
    assert result["failed_payments"] == 1
    assert result["pending_payments"] == 0


def test_dashboard_api_date_filter():
    response = client.post(
        "/analytics/dashboard?start_date=2026-11-01&end_date=2026-11-30",
        json=sample_data().model_dump(mode="json")
    )

    assert response.status_code == 200
    assert response.json()["summary"]["total_invoices"] == 1


def test_invalid_date_range():
    response = client.post(
        "/analytics/dashboard?start_date=2026-11-30&end_date=2026-11-01",
        json=sample_data().model_dump(mode="json")
    )

    assert response.status_code == 400
