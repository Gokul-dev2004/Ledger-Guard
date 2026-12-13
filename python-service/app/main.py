from datetime import date

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import AnalyticsRequest
from app.analytics import (
    calculate_dashboard,
    monthly_revenue,
    payment_analytics
)
from app.reports import generate_report


app = FastAPI(
    title="LedgerGuard Analytics API",
    description="Billing analytics and reporting service",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def validate_date_range(start_date, end_date):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="start_date cannot be after end_date"
        )

@app.get("/")
def home():
    return {
        "message": "LedgerGuard Analytics API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "python-analytics"
    }


@app.post("/analytics/dashboard")
def dashboard(
    data: AnalyticsRequest,
    start_date: date = Query(default=None),
    end_date: date = Query(default=None)
):
    validate_date_range(start_date, end_date)
    return {
        "tenant_id": data.tenant_id,
        "summary": calculate_dashboard(data, start_date, end_date),
        "monthly_revenue": monthly_revenue(data, start_date, end_date),
        "payment_analytics": payment_analytics(data, start_date, end_date)
    }


@app.post("/analytics/monthly-revenue")
def revenue(
    data: AnalyticsRequest,
    start_date: date = Query(default=None),
    end_date: date = Query(default=None)
):
    validate_date_range(start_date, end_date)
    return {
        "monthly_revenue": monthly_revenue(data, start_date, end_date)
    }


@app.post("/analytics/payments")
def payments(
    data: AnalyticsRequest,
    start_date: date = Query(default=None),
    end_date: date = Query(default=None)
):
    validate_date_range(start_date, end_date)
    return {
        "payment_analytics": payment_analytics(data, start_date, end_date)
    }


@app.post("/reports/export")
def export_report(
    data: AnalyticsRequest,
    format: str = Query(default="csv")
):
    if format not in ["csv", "xlsx"]:
        raise HTTPException(
            status_code=400,
            detail="Format must be csv or xlsx"
        )

    output, media_type, filename = generate_report(
        data, format
    )

    return StreamingResponse(
        output,
        media_type=media_type,
        headers={
            "Content-Disposition":
            f'attachment; filename="{filename}"'
        }
    )
