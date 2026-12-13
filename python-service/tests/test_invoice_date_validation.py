
from datetime import date

import pytest
from pydantic import ValidationError

from app.schemas import Invoice


def test_due_date_before_issue_date_is_rejected():
    with pytest.raises(ValidationError, match="due_date"):
        Invoice(
            invoice_id="INV001",
            customer_id="C001",
            amount=1000,
            status="unpaid",
            issue_date=date(2026, 12, 10),
            due_date=date(2026, 12, 5),
        )


def test_paid_date_before_issue_date_is_rejected():
    with pytest.raises(ValidationError, match="paid_date"):
        Invoice(
            invoice_id="INV001",
            customer_id="C001",
            amount=1000,
            status="paid",
            issue_date=date(2026, 12, 10),
            due_date=date(2026, 12, 20),
            paid_date=date(2026, 12, 5),
        )


def test_valid_invoice_dates_are_accepted():
    invoice = Invoice(
        invoice_id="INV001",
        customer_id="C001",
        amount=1000,
        status="paid",
        issue_date=date(2026, 12, 1),
        due_date=date(2026, 12, 10),
        paid_date=date(2026, 12, 8),
    )

    assert invoice.invoice_id == "INV001"
