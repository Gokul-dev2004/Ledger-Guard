
from datetime import date

import pytest
from pydantic import ValidationError

from app.schemas import AnalyticsRequest


def test_payment_with_unknown_invoice_is_rejected():
    with pytest.raises(ValidationError, match="unknown invoice_id"):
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
                    "invoice_id": "INV999",
                    "amount": 500,
                    "status": "success",
                    "payment_date": date(2026, 12, 5),
                }
            ],
        )


def test_payment_with_valid_invoice_is_accepted():
    request = AnalyticsRequest(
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
                "amount": 500,
                "status": "success",
                "payment_date": date(2026, 12, 5),
            }
        ],
    )

    assert request.payments[0].invoice_id == "INV001"
