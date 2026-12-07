# Invoice Service (.NET)

Stateless invoice calculation and PDF service for LedgerGuard.
Called by the Node.js main backend over REST/JSON. No database.

- Framework: ASP.NET Core Web API, .NET 9
- Port (local): 8080

## Responsibilities

- Invoice calculation (subtotal, discount, GST, grand total)
- GST split: CGST + SGST (same state) or IGST (different state)
- Invoice request validation
- Invoice PDF generation, encrypted with AWS KMS

## Authentication

Every request except `/health` and `/swagger` needs this header
when `INTERNAL_API_KEY` is set on the server:

```
X-Internal-Key: <shared secret>
```

If `INTERNAL_API_KEY` is not set (local dev), the check is skipped.

## Endpoints

| Method | Endpoint                 | Purpose                          |
|--------|--------------------------|----------------------------------|
| GET    | /health                  | Health check (no key)            |
| POST   | /api/invoices/validate   | Validate invoice payload         |
| POST   | /api/invoices/calculate  | Calculate totals and GST         |
| POST   | /api/invoices/pdf        | Generate invoice PDF (encrypted) |
| POST   | /api/invoices/pdf/decrypt| Decrypt an encrypted invoice PDF |

## Request

```json
{
  "invoiceNumber": "INV-001",
  "invoiceDate": "2026-11-17",
  "customerName": "Company A",
  "sellerStateCode": "33",
  "buyerStateCode": "33",
  "items": [
    {
      "description": "Laptop Stand",
      "quantity": 2,
      "unitPrice": 1000,
      "discountPercent": 10,
      "gstRate": 18
    },
    {
      "description": "Cable",
      "quantity": 1,
      "unitPrice": 500,
      "discountPercent": 0,
      "gstRate": 5
    }
  ]
}
```

| Field | Type | Rule |
|---|---|---|
| invoiceNumber | string | required, max 50 chars |
| invoiceDate | string | `YYYY-MM-DD`, not in the future |
| customerName | string | required, max 150 chars |
| sellerStateCode / buyerStateCode | string | exactly 2 digits, always a string ("09", not 9) |
| items | array | 1 to 500 items |
| quantity | number | greater than 0 |
| unitPrice | number | 0 or more |
| discountPercent | number | 0 to 100 |
| gstRate | number | one of 0, 5, 12, 18, 28 |
| hsnCode | string | optional |

### Optional fields (used in the PDF)

| Field | Type | Rule |
|---|---|---|
| sellerName | string | max 150 chars |
| sellerAddress | string | max 300 chars |
| sellerGstin | string | 15-character GSTIN, must start with the seller state code |
| buyerAddress | string | max 300 chars |
| buyerGstin | string | 15-character GSTIN, must start with the buyer state code |
| items[].hsnCode | string | 4 to 8 digits |

If these are not sent, the PDF shows "-" for the missing values.

## GST rule

- Same seller and buyer state: CGST + SGST (half each)
- Different state: IGST (full rate)

## How the totals are calculated

For each item:

```
gross    = quantity x unitPrice
discount = gross x discountPercent / 100
taxable  = gross - discount
tax      = taxable x gstRate / 100
lineTotal = taxable + tax
```

GST is always applied after the discount. For the whole invoice:

```
taxableAmount = sum of taxable
totalTax      = sum of tax (CGST + SGST, or IGST)
exact         = taxableAmount + totalTax
grandTotal    = exact rounded to the nearest rupee
roundOff      = grandTotal - exact
```

When the tax is split, CGST is the tax divided by 2 (rounded to 2 decimals)
and SGST is the tax minus CGST, so CGST + SGST always equals the tax exactly.

Example files: `sample.json` (same state, CGST + SGST) and
`sample-interstate.json` (different state, IGST).

## Response (calculate)

```json
{
  "invoiceNumber": "INV-001",
  "isInterState": false,
  "lines": [
    {
      "description": "Laptop Stand",
      "quantity": 2,
      "unitPrice": 1000,
      "grossAmount": 2000,
      "discountAmount": 200,
      "taxableAmount": 1800,
      "gstRate": 18,
      "cgst": 162,
      "sgst": 162,
      "igst": 0,
      "lineTotal": 2124
    }
  ],
  "subtotal": 2500,
  "totalDiscount": 200,
  "taxableAmount": 2300,
  "totalCgst": 174.5,
  "totalSgst": 174.5,
  "totalIgst": 0,
  "totalTax": 349,
  "roundOff": 0,
  "grandTotal": 2649
}
```

For analytics: revenue = `grandTotal`, tax = `totalTax`.
Money values are rounded to 2 decimals. `grandTotal` is rounded to the nearest rupee.

## Error format (400)

```json
{
  "errors": [
    {
      "propertyName": "Items[0].GstRate",
      "errorMessage": "GST rate must be one of 0, 5, 12, 18, 28."
    }
  ]
}
```

## PDF encryption

Invoice PDFs contain confidential customer data, so they are encrypted.

- Production: AES-256-GCM with AWS KMS envelope encryption.
  The service asks KMS for a data key, encrypts the PDF, and stores only the
  encrypted data key inside the file. The master key never leaves AWS.
- Output when encrypted: `invoice-<number>.pdf.enc` (not a normal PDF).
- Decrypt: `POST /api/invoices/pdf/decrypt` (multipart field `file`) returns the PDF.

If neither `KMS_KEY_ID` nor `LOCAL_DEV_ENC_KEY` is set, a plain PDF is returned.

Required IAM permissions for the service role: `kms:GenerateDataKey`, `kms:Decrypt`.

## Environment variables

| Name | Purpose |
|---|---|
| INTERNAL_API_KEY | Shared secret with the Node backend (never commit it) |
| KMS_KEY_ID | AWS KMS key ID or alias. When set, KMS encryption is ON |
| AWS_REGION | AWS region of the KMS key |
| LOCAL_DEV_ENC_KEY | Local testing only (Development mode). Never use in production |
| ASPNETCORE_URLS | Listening URL, e.g. `http://+:8080` |

Secrets must come from the environment (AWS Secrets Manager in production), never from the repo.

## Run locally

```
cd dotnet-service/InvoiceService
dotnet run --urls http://localhost:8080
```

Swagger UI (Development only): http://localhost:8080/swagger

## Run tests

```
cd dotnet-service
dotnet test
```

## Project structure

```
dotnet-service/
  InvoiceService/
    Controllers/    API endpoints
    Models/         Request and response models
    Services/       Calculator, PDF generator, PDF protectors (KMS, local dev)
    Validators/     FluentValidation rules
    Middleware/     API key check
    Program.cs      App setup and dependency injection
  InvoiceService.Tests/
```