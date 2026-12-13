from datetime import date

import pytest
from pydantic import ValidationError

from app.schemas import AnalyticsRequest


def test_duplicate_invoice_ids_are_rejected():
    with pytest.raises(ValidationError):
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
                },
                {
                    "invoice_id": "INV001",
                    "customer_id": "C002",
                    "amount": 2000,
                    "status": "unpaid",
                    "issue_date": date(2026, 12, 2),
                    "due_date": date(2026, 12, 12),
                },
            ],
        )


def test_duplicate_payment_ids_are_rejected():
    with pytest.raises(ValidationError):
        AnalyticsRequest(
            tenant_id="tenant_1",
            payments=[
                {
                    "payment_id": "PAY001",
                    "invoice_id": "INV001",
                    "amount": 500,
                    "status": "success",
                    "payment_date": date(2026, 12, 5),
                },
                {
                    "payment_id": "PAY001",
                    "invoice_id": "INV002",
                    "amount": 700,
                    "status": "success",
                    "payment_date": date(2026, 12, 6),
                },
            ],
        )