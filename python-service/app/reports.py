
import pandas as pd
from io import BytesIO
from collections import defaultdict
from copy import copy

SUCCESS_STATUSES = {"success"}


def generate_report(data, file_format):

    # Calculate successful payments for each invoice
    collected_by_invoice = defaultdict(float)

    for payment in data.payments:
        if payment.status.lower() in SUCCESS_STATUSES:
            collected_by_invoice[payment.invoice_id] += payment.amount

    # Prepare invoice report
    invoice_rows = []

    for inv in data.invoices:
        collected = collected_by_invoice[inv.invoice_id]
        outstanding = max(inv.amount - collected, 0)

        if outstanding == 0:
            payment_status = "Paid"
        elif collected > 0:
            payment_status = "Partially Paid"
        else:
            payment_status = "Unpaid"

        invoice_rows.append({
            "Invoice ID": inv.invoice_id,
            "Customer ID": inv.customer_id,
            "Invoice Amount": inv.amount,
            "Collected Amount": round(collected, 2),
            "Outstanding Balance": round(outstanding, 2),
            "Invoice Status": inv.status,
            "Payment Status": payment_status,
            "Issue Date": inv.issue_date,
            "Due Date": inv.due_date,
            "Paid Date": inv.paid_date
        })

    # Prepare payment report
    payment_rows = [
        {
            "Payment ID": payment.payment_id,
            "Invoice ID": payment.invoice_id,
            "Amount": payment.amount,
            "Status": payment.status,
            "Payment Date": payment.payment_date,
            "Method": payment.method
        }
        for payment in data.payments
    ]

    invoice_columns = [
        "Invoice ID", "Customer ID", "Invoice Amount",
        "Collected Amount", "Outstanding Balance",
        "Invoice Status", "Payment Status",
        "Issue Date", "Due Date", "Paid Date"
    ]

    payment_columns = [
        "Payment ID", "Invoice ID", "Amount",
        "Status", "Payment Date", "Method"
    ]

    invoices_df = pd.DataFrame(
        invoice_rows, columns=invoice_columns
    )

    payments_df = pd.DataFrame(
        payment_rows, columns=payment_columns
    )

    output = BytesIO()

    if file_format == "csv":

        invoices_df.to_csv(output, index=False)

        filename = "ledgerguard_invoices.csv"
        media_type = "text/csv"

    elif file_format == "xlsx":

        with pd.ExcelWriter(
            output, engine="openpyxl"
        ) as writer:

            invoices_df.to_excel(
                writer, sheet_name="Invoices", index=False
            )

            payments_df.to_excel(
                writer, sheet_name="Payments", index=False
            )

            # Format both Excel sheets
            for sheet_name in ["Invoices", "Payments"]:

                worksheet = writer.sheets[sheet_name]

                worksheet.freeze_panes = "A2"
                worksheet.auto_filter.ref = worksheet.dimensions

                # Bold column headings
                for cell in worksheet[1]:
                    font = copy(cell.font)
                    font.bold = True    
                    cell.font = font

                # Automatically adjust column widths
                for column_cells in worksheet.columns:
                    max_length = max(
                        len(str(cell.value or ""))
                        for cell in column_cells
                    )

                    column_letter = column_cells[0].column_letter

                    worksheet.column_dimensions[
                        column_letter
                    ].width = min(max_length + 4, 30)

        filename = "ledgerguard_report.xlsx"

        media_type = (
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )

    else:
        raise ValueError("Unsupported format")

    output.seek(0)

    return output, media_type, filename
