
from datetime import date

import pytest
from pydantic import ValidationError

from app.schemas import AnalyticsRequest


def test_overpayment_is_rejected():
    with pytest.raises(ValidationError, match="exceed invoice amount"):
        AnalyticsRequest(
            tenant_id="tenant_1",
            invoices=[
                {
                    "invoice_id": "INV001",
                    "customer_id": "C001",
                    "amount": 1000,
                    "status": "paid",
                    "issue_date": date(2026, 12, 1),
                    "due_date": date(2026, 12, 10),
                }
            ],
            payments=[
                {
                    "payment_id": "PAY001",
                    "invoice_id": "INV001",
                    "amount": 700,
                    "status": "success",
                    "payment_date": date(2026, 12, 5),
                },
                {
                    "payment_id": "PAY002",
                    "invoice_id": "INV001",
                    "amount": 500,
                    "status": "success",
                    "payment_date": date(2026, 12, 6),
                },
            ],
        )


def test_valid_payment_total_is_accepted():
    request = AnalyticsRequest(
        tenant_id="tenant_1",
        invoices=[
            {
                "invoice_id": "INV001",
                "customer_id": "C001",
                "amount": 1000,
                "status": "partial",
                "issue_date": date(2026, 12, 1),
                "due_date": date(2026, 12, 10),
            }
        ],
        payments=[
            {
                "payment_id": "PAY001",
                "invoice_id": "INV001",
                "amount": 600,
                "status": "success",
                "payment_date": date(2026, 12, 5),
            }
        ],
    )

    assert request.invoices[0].amount == 1000
