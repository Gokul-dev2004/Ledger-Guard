
from io import BytesIO

import pandas as pd
import pytest
from openpyxl import load_workbook

from app.schemas import AnalyticsRequest, Invoice, Payment
from app.reports import generate_report


def sample_data():
    return AnalyticsRequest(
        tenant_id="T001",
        invoices=[
            Invoice(
                invoice_id="INV001",
                customer_id="C001",
                amount=1000,
                status="partial",
                issue_date="2026-11-01",
                due_date="2026-11-20"
            )
        ],
        payments=[
            Payment(
                payment_id="PAY001",
                invoice_id="INV001",
                amount=600,
                status="success",
                payment_date="2026-11-10",
                method="UPI"
            ),
            Payment(
                payment_id="PAY002",
                invoice_id="INV001",
                amount=100,
                status="failed",
                payment_date="2026-11-12",
                method="Card"
            )
        ]
    )


def test_csv_report_generation():
    data = sample_data()

    output, media_type, filename = generate_report(
        data, "csv"
    )

    assert isinstance(output, BytesIO)
    assert filename == "ledgerguard_invoices.csv"
    assert media_type == "text/csv"

    df = pd.read_csv(output)

    assert len(df) == 1
    assert df.iloc[0]["Invoice ID"] == "INV001"


def test_csv_report_payment_calculations():
    data = sample_data()

    output, _, _ = generate_report(data, "csv")
    df = pd.read_csv(output)

    assert df.iloc[0]["Collected Amount"] == 600
    assert df.iloc[0]["Outstanding Balance"] == 400
    assert df.iloc[0]["Payment Status"] == "Partially Paid"


def test_excel_report_generation():
    data = sample_data()

    output, media_type, filename = generate_report(
        data, "xlsx"
    )

    assert isinstance(output, BytesIO)
    assert filename == "ledgerguard_report.xlsx"
    assert "spreadsheetml.sheet" in media_type

    excel_file = pd.ExcelFile(output)

    assert "Invoices" in excel_file.sheet_names
    assert "Payments" in excel_file.sheet_names


def test_excel_report_formatting():
    data = sample_data()

    output, _, _ = generate_report(data, "xlsx")

    workbook = load_workbook(output)

    invoice_sheet = workbook["Invoices"]

    assert invoice_sheet.freeze_panes == "A2"
    assert invoice_sheet.auto_filter.ref is not None
    assert invoice_sheet["A1"].font.bold is True
    assert invoice_sheet.column_dimensions["A"].width > 0


def test_unsupported_report_format():
    data = sample_data()

    with pytest.raises(ValueError):
        generate_report(data, "pdf")
