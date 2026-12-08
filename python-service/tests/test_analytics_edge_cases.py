
from app.schemas import AnalyticsRequest, Invoice, Payment
from app.analytics import (
    calculate_dashboard,
    monthly_revenue,
    payment_analytics
)


def test_empty_analytics_data():
    data = AnalyticsRequest(
        tenant_id="T001",
        invoices=[],
        payments=[]
    )

    dashboard = calculate_dashboard(data)
    revenue = monthly_revenue(data)
    payments = payment_analytics(data)

    assert dashboard["total_invoices"] == 0
    assert dashboard["total_billed"] == 0
    assert dashboard["total_collected"] == 0
    assert dashboard["total_outstanding"] == 0
    assert dashboard["collection_rate"] == 0

    assert revenue == []

    assert payments["total_payments"] == 0
    assert payments["successful_payments"] == 0
    assert payments["success_rate"] == 0


def test_failed_payment_not_counted_as_revenue():
    data = AnalyticsRequest(
        tenant_id="T001",
        invoices=[
            Invoice(
                invoice_id="INV001",
                customer_id="C001",
                amount=1000,
                status="unpaid",
                issue_date="2026-11-01",
                due_date="2027-01-01"
            )
        ],
        payments=[
            Payment(
                payment_id="PAY001",
                invoice_id="INV001",
                amount=500,
                status="failed",
                payment_date="2026-11-10"
            )
        ]
    )

    dashboard = calculate_dashboard(data)
    revenue = monthly_revenue(data)
    payments = payment_analytics(data)

    assert dashboard["total_billed"] == 1000
    assert dashboard["total_collected"] == 0
    assert dashboard["total_outstanding"] == 1000

    assert revenue == []

    assert payments["failed_payments"] == 1
    assert payments["successful_payments"] == 0


def test_invoice_without_payments():
    data = AnalyticsRequest(
        tenant_id="T001",
        invoices=[
            Invoice(
                invoice_id="INV002",
                customer_id="C002",
                amount=2500,
                status="unpaid",
                issue_date="2026-11-05",
                due_date="2027-01-01"
            )
        ],
        payments=[]
    )

    result = calculate_dashboard(data)

    assert result["total_invoices"] == 1
    assert result["total_billed"] == 2500
    assert result["total_collected"] == 0
    assert result["total_outstanding"] == 2500
    assert result["unpaid_invoices"] == 1


def test_multiple_failed_and_successful_payments():
    data = AnalyticsRequest(
        tenant_id="T001",
        invoices=[
            Invoice(
                invoice_id="INV003",
                customer_id="C003",
                amount=1000,
                status="partial",
                issue_date="2026-11-01",
                due_date="2027-01-01"
            )
        ],
        payments=[
            Payment(
                payment_id="PAY001",
                invoice_id="INV003",
                amount=400,
                status="success",
                payment_date="2026-11-10"
            ),
            Payment(
                payment_id="PAY002",
                invoice_id="INV003",
                amount=200,
                status="failed",
                payment_date="2026-11-12"
            ),
            Payment(
                payment_id="PAY003",
                invoice_id="INV003",
                amount=100,
                status="pending",
                payment_date="2026-11-15"
            )
        ]
    )

    dashboard = calculate_dashboard(data)
    payments = payment_analytics(data)

    assert dashboard["total_collected"] == 400
    assert dashboard["total_outstanding"] == 600

    assert payments["total_payments"] == 3
    assert payments["successful_payments"] == 1
    assert payments["failed_payments"] == 1
    assert payments["pending_payments"] == 1
