
import pytest
from pydantic import ValidationError

from app.schemas import Invoice, Payment, AnalyticsRequest


def test_empty_tenant_id_is_rejected():
    with pytest.raises(ValidationError):
        AnalyticsRequest(tenant_id="")


def test_empty_invoice_id_is_rejected():
    with pytest.raises(ValidationError):
        Invoice(
            invoice_id="",
            customer_id="CUST001",
            amount=1000,
            status="unpaid",
            issue_date="2026-11-01",
            due_date="2026-11-30"
        )


def test_empty_customer_id_is_rejected():
    with pytest.raises(ValidationError):
        Invoice(
            invoice_id="INV001",
            customer_id="",
            amount=1000,
            status="unpaid",
            issue_date="2026-11-01",
            due_date="2026-11-30"
        )


def test_empty_payment_id_is_rejected():
    with pytest.raises(ValidationError):
        Payment(
            payment_id="",
            invoice_id="INV001",
            amount=500,
            status="success",
            payment_date="2026-11-15"
        )


def test_zero_payment_amount_is_rejected():
    with pytest.raises(ValidationError):
        Payment(
            payment_id="PAY001",
            invoice_id="INV001",
            amount=0,
            status="success",
            payment_date="2026-11-15"
        )


def test_valid_invoice_is_accepted():
    invoice = Invoice(
        invoice_id="INV001",
        customer_id="CUST001",
        amount=1000,
        status="unpaid",
        issue_date="2026-11-01",
        due_date="2026-11-30"
    )

    assert invoice.invoice_id == "INV001"
    assert invoice.amount == 1000
