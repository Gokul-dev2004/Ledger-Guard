# LedgerGuard – Python Analytics API Documentation

## 1. Overview

The LedgerGuard Analytics API is a Python-based REST API developed using FastAPI. It provides billing analytics, payment analysis, monthly revenue calculations, and report generation.

**Base URL:** `http://127.0.0.1:8000`

**API Version:** 1.0.0

**Framework:** FastAPI

## 2. Available Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Checks whether the API is running |
| GET | `/health` | Checks service health |
| POST | `/analytics/dashboard` | Returns dashboard analytics |
| POST | `/analytics/monthly-revenue` | Returns monthly revenue |
| POST | `/analytics/payments` | Returns payment analytics |
| POST | `/reports/export` | Exports CSV or Excel reports |

## 3. API Details

### 3.1 Home Endpoint

- **Method:** GET
- **URL:** `/`

Checks whether the LedgerGuard Analytics API is running.

### 3.2 Health Check

- **Method:** GET
- **URL:** `/health`

Checks the health status of the Python Analytics service.

### 3.3 Dashboard Analytics

- **Method:** POST
- **URL:** `/analytics/dashboard`

Generates combined dashboard analytics, including:
- Invoice summary
- Monthly revenue
- Payment analytics

**Optional Query Parameters:**
- `start_date`: Start date in YYYY-MM-DD format.
- `end_date`: End date in YYYY-MM-DD format.

### 3.4 Monthly Revenue

- **Method:** POST
- **URL:** `/analytics/monthly-revenue`

Calculates monthly revenue using the provided invoice and payment data.

**Optional Query Parameters:**
- `start_date`
- `end_date`

### 3.5 Payment Analytics

- **Method:** POST
- **URL:** `/analytics/payments`

Provides payment analytics based on the supplied payment records.

**Optional Query Parameters:**
- `start_date`
- `end_date`

### 3.6 Report Export

- **Method:** POST
- **URL:** `/reports/export`

Generates downloadable invoice and payment reports.

**Query Parameter:**
- `format=csv` – Generates a CSV report.
- `format=xlsx` – Generates an Excel report.

Default format: CSV.

## 4. Request Body Structure

Analytics endpoints accept an `AnalyticsRequest` JSON object.

It contains:

- `tenant_id`: Tenant identifier.
- `invoices`: List of invoice records.
- `payments`: List of payment records.

### Sample Request

```json
{
  "tenant_id": "tenant_001",
  "invoices": [
    {
      "invoice_id": "INV001",
      "customer_id": "CUST001",
      "amount": 1000,
      "status": "partial",
      "issue_date": "2026-12-01",
      "due_date": "2026-12-15",
      "paid_date": null
    }
  ],
  "payments": [
    {
      "payment_id": "PAY001",
      "invoice_id": "INV001",
      "amount": 500,
      "status": "success",
      "payment_date": "2026-12-05",
      "method": "UPI"
    }
  ]
}
```

## 5. Validation and Error Handling

The API validates incoming data using Pydantic models.

Important validation rules include:

- Invoice and payment IDs must not be empty.
- Invoice amounts cannot be negative.
- Payment amounts must be greater than zero.
- Duplicate invoice IDs and payment IDs are rejected.
- Payments must reference an existing invoice in the request.
- Successful payment totals cannot exceed the invoice amount.
- Invoice dates must follow valid chronological order.

### HTTP Status Codes

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 400 | Invalid date range or unsupported export format |
| 422 | Request validation error |
| 500 | Internal server error |

## 6. CORS Configuration

The API allows requests from the following local frontend origins:

- `http://localhost:5173`
- `http://127.0.0.1:5173`
- `http://localhost:3000`
- `http://127.0.0.1:3000`

This supports local frontend development using React and Vite.

## 7. Running the API

Activate the Python virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Start the FastAPI server:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

## 8. API Testing

FastAPI provides interactive API documentation through Swagger UI.

**Swagger URL:**

`http://127.0.0.1:8000/docs`

**OpenAPI Schema:**

`http://127.0.0.1:8000/openapi.json`

Swagger UI can be used to test endpoints, submit JSON requests, and inspect API responses.

---

**Project:** LedgerGuard  
**Module:** Python Analytics Service  
**Technology:** Python, FastAPI, Pydantic, Pandas, OpenPyXL