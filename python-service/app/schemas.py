
from datetime import date
from typing import Optional, Literal
from pydantic import BaseModel, Field, model_validator


class Invoice(BaseModel):
    invoice_id: str=Field(min_length=1)
    customer_id: str=Field(min_length=1)
    amount: float = Field(ge=0)
    status: Literal["paid", "unpaid", "partial", "overdue"]
    issue_date: date
    due_date: date
    paid_date: Optional[date] = None

    @model_validator(mode="after")
    def validate_invoice_dates(self):
        if self.due_date < self.issue_date:
            raise ValueError("due_date cannot be earlier than issue_date")

        if self.paid_date and self.paid_date < self.issue_date:
            raise ValueError("paid_date cannot be earlier than issue_date")

        return self



class Payment(BaseModel):
    payment_id: str=Field(min_length=1)
    invoice_id: str=Field(min_length=1)
    amount: float = Field(gt=0)
    status: Literal["success", "failed", "pending"]
    payment_date: date
    method: Optional[str] = None


class AnalyticsRequest(BaseModel):
    tenant_id: str=Field(min_length=1)
    invoices: list[Invoice] = Field(default_factory=list)
    payments: list[Payment] = Field(default_factory=list)
    
    @model_validator(mode="after")
    def validate_unique_ids(self):
        invoice_ids = [invoice.invoice_id for invoice in self.invoices]
        payment_ids = [payment.payment_id for payment in self.payments]

        if len(invoice_ids) != len(set(invoice_ids)):
            raise ValueError("Duplicate invoice_id found")

        if len(payment_ids) != len(set(payment_ids)):
            raise ValueError("Duplicate payment_id found")

        # Validate payment references
        invoice_id_set = set(invoice_ids)

        for payment in self.payments:
            if payment.invoice_id not in invoice_id_set:
                raise ValueError(
                    f"Payment {payment.payment_id} references "
                    f"unknown invoice_id: {payment.invoice_id}"
                )

        # Validate total successful payments against invoice amount
        invoice_amounts = {
            invoice.invoice_id: invoice.amount
            for invoice in self.invoices
        }

        payment_totals = {}

        for payment in self.payments:
            if payment.status == "success":
                payment_totals[payment.invoice_id] = (
                    payment_totals.get(payment.invoice_id, 0)
                    + payment.amount
                )

        for invoice_id, total_paid in payment_totals.items():
            if total_paid > invoice_amounts[invoice_id] + 0.000001:
                raise ValueError(
                    f"Successful payments exceed invoice amount "
                    f"for invoice_id: {invoice_id}"
                )

        return self
