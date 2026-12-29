"""Builds contracts/openapi.yaml (OpenAPI 3.0.3) and injects mock examples.

Usage: python contracts/tools/build_openapi.py
Run from the repository root. The generated openapi.yaml is the frozen contract.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
MOCK = ROOT / "mock-data"
OUT = ROOT / "contracts" / "openapi.yaml"
VERSION = "1.0.0"


def ref(name: str) -> dict[str, str]:
    return {"$ref": f"#/components/schemas/{name}"}


def arr(items: dict[str, Any], **extra: Any) -> dict[str, Any]:
    return {"type": "array", "items": items, **extra}


def obj(props: dict[str, Any], required: list[str] | None = None, **extra: Any) -> dict[str, Any]:
    out: dict[str, Any] = {"type": "object", "properties": props, "additionalProperties": False, **extra}
    if required:
        out["required"] = required
    return out


def enum(values: list[str], **extra: Any) -> dict[str, Any]:
    return {"type": "string", "enum": values, **extra}


def integer(**extra: Any) -> dict[str, Any]:
    return {"type": "integer", **extra}


def number(**extra: Any) -> dict[str, Any]:
    return {"type": "number", **extra}


def string(**extra: Any) -> dict[str, Any]:
    return {"type": "string", **extra}


def boolean(**extra: Any) -> dict[str, Any]:
    return {"type": "boolean", **extra}


def money(desc: str = "Amount in integer Indian paise (INR 1 = 100 paise).", **extra: Any) -> dict[str, Any]:
    return integer(description=desc, **extra)


def dt(**extra: Any) -> dict[str, Any]:
    return string(format="date-time", description="ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30.", **extra)


def date(**extra: Any) -> dict[str, Any]:
    return string(format="date", description="Business date in IST, YYYY-MM-DD.", **extra)


def json_body(schema: dict[str, Any], required: bool = True) -> dict[str, Any]:
    return {"required": required, "content": {"application/json": {"schema": schema}}}


def resp(description: str, schema: dict[str, Any] | None = None, headers: dict[str, Any] | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"description": description}
    if schema is not None:
        out["content"] = {"application/json": {"schema": schema}}
    if headers:
        out["headers"] = headers
    return out


def err(description: str) -> dict[str, Any]:
    return {"description": description, "content": {"application/json": {"schema": ref("ErrorResponse")}}}


def qp(name: str, schema: dict[str, Any], description: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"name": name, "in": "query", "schema": schema}
    if description:
        out["description"] = description
    return out


def pp(name: str, schema: dict[str, Any], description: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"name": name, "in": "path", "required": True, "schema": schema}
    if description:
        out["description"] = description
    return out


def header(name: str, description: str, schema: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"description": description, "schema": schema or string()}


LIMIT = qp("limit", integer(minimum=1, maximum=200, default=50), "Page size (1-200).")
OFFSET = qp("offset", integer(minimum=0, default=0), "Zero-based offset.")
HORIZON = qp("horizon", enum(["4w", "8w", "12w"], default="4w"), "Forecast horizon in weeks.")

DRIVER = obj(
    {
        "code": string(example="festival_diwali"),
        "label": string(example="Diwali demand"),
        "direction": enum(["positive", "negative", "neutral"]),
        "impact_pct": number(nullable=True, description="Model-estimated contribution in percentage points, when available."),
        "explanation": string(description="Plain-language reason an owner can act on."),
    },
    ["code", "label", "direction", "explanation"],
)

MODEL_INFO = obj(
    {
        "name": string(example="seasonal-ridge-regression"),
        "version": string(example="1.0"),
        "method": string(example="Weekly ridge regression with festival, seasonality and lag features."),
        "trained_until": date(),
        "confidence_level_pct": number(example=80),
        "backtest": obj(
            {
                "method": string(example="rolling-origin, last 4 weekly folds"),
                "wape_pct": number(example=8.4),
                "mape_pct": number(example=10.2),
                "observations": integer(example=48),
            },
            ["method", "wape_pct", "mape_pct", "observations"],
        ),
        "description": string(),
    },
    ["name", "version", "method", "trained_until", "confidence_level_pct", "backtest", "description"],
)

PAGINATION = obj(
    {"limit": integer(example=50), "offset": integer(example=0), "total": integer(example=120), "has_more": boolean(example=True)},
    ["limit", "offset", "total", "has_more"],
)

AGEING = obj(
    {
        "bucket": enum(["current", "1-30", "31-60", "61-90", "90+"]),
        "amount_paise": money(),
        "invoice_count": integer(),
        "pct_of_overdue": number(description="Share of total overdue amount; 0 for the current bucket."),
        "expected_collection_pct": number(description="Probability-weighted collection assumption for the next 30 days."),
        "expected_collection_paise": money(),
    },
    ["bucket", "amount_paise", "invoice_count", "pct_of_overdue", "expected_collection_pct", "expected_collection_paise"],
)

SKU_BRIEF = obj(
    {
        "sku_id": string(format="uuid"),
        "sku_code": string(example="VST-KUR-001"),
        "name": string(example="Indigo Block-Print Cotton Kurta"),
        "category": string(example="Ethnic Wear"),
    },
    ["sku_id", "sku_code", "name", "category"],
)

ACTION_ID = string(format="uuid", description="Doctor action id used by POST /doctor/actions/{id}/respond.")

# ---------------------------------------------------------------------------
# Components
# ---------------------------------------------------------------------------
schemas: dict[str, Any] = {}

schemas["ErrorCode"] = enum(
    [
        "VALIDATION_ERROR", "BAD_REQUEST", "UNAUTHENTICATED", "FORBIDDEN", "NOT_FOUND", "CONFLICT",
        "FILE_TOO_LARGE", "UNSUPPORTED_FILE_TYPE", "DATASET_NOT_READY", "INVALID_MAPPING",
        "RATE_LIMITED", "INTERNAL_ERROR", "SERVICE_UNAVAILABLE",
    ]
)
schemas["ErrorDetail"] = obj(
    {"field": string(nullable=True, example="quantity"), "issue": string(example="Must be a positive integer")},
    ["field", "issue"],
)
schemas["Error"] = obj(
    {
        "code": ref("ErrorCode"),
        "message": string(description="Plain-language summary safe to show to the user."),
        "details": arr(ref("ErrorDetail")),
        "request_id": string(description="Correlation id; quote it to support."),
    },
    ["code", "message", "details", "request_id"],
)
schemas["ErrorResponse"] = obj({"error": ref("Error")}, ["error"])
schemas["Pagination"] = PAGINATION
schemas["LanguageCode"] = enum(["en", "hi", "mr", "ta", "te", "bn"], description="UI/answer language: English, Hindi, Marathi, Tamil, Telugu, Bengali.")
schemas["Channel"] = enum(["retail", "wholesale"])
schemas["RiskLevel"] = enum(["low", "medium", "high"])
schemas["HealthGrade"] = enum(["healthy", "watch", "critical"])
schemas["Driver"] = DRIVER
schemas["ModelInfo"] = MODEL_INFO
schemas["AgeingBucket"] = AGEING

# Auth
schemas["LoginRequest"] = obj(
    {"email": string(format="email", example="owner@vastraone.example"), "password": string(minLength=8, example="Demo@1234")},
    ["email", "password"],
)
schemas["User"] = obj(
    {
        "id": string(format="uuid"),
        "business_id": string(format="uuid"),
        "email": string(format="email"),
        "full_name": string(),
        "role": enum(["owner", "manager"]),
        "language": ref("LanguageCode"),
        "created_at": dt(),
    },
    ["id", "business_id", "email", "full_name", "role", "language", "created_at"],
)
schemas["BusinessSummary"] = obj(
    {
        "id": string(format="uuid"),
        "name": string(example="VastraOne Apparel Distributors Pvt. Ltd."),
        "currency": enum(["INR"]),
        "gstin_masked": string(example="27ABCDE****1Z5"),
        "city": string(example="Pune"),
        "state": string(example="Maharashtra"),
        "as_of_date": date(),
    },
    ["id", "name", "currency", "gstin_masked", "city", "state", "as_of_date"],
)
schemas["LoginResponse"] = obj(
    {
        "access_token": string(description="JWT access token; send as Authorization: Bearer <token>."),
        "token_type": enum(["bearer"]),
        "expires_in": integer(description="Access-token lifetime in seconds.", example=3600),
        "user": ref("User"),
    },
    ["access_token", "token_type", "expires_in", "user"],
)
schemas["MeResponse"] = obj(
    {
        "user": ref("User"),
        "business": ref("BusinessSummary"),
        "permissions": arr(enum(["analytics:read", "datasets:write", "actions:respond", "copilot:ask", "consent:write", "data:delete"])),
    },
    ["user", "business", "permissions"],
)

# Datasets
schemas["DatasetType"] = enum(["sales", "inventory", "customers"], description="Canonical dataset kind. Tally exports are uploaded as sales with their CSV/Excel columns mapped.")
schemas["DatasetStatus"] = enum(["queued", "processing", "ready", "failed"])
schemas["DatasetUploadResponse"] = obj(
    {
        "dataset_id": string(format="uuid"),
        "dataset_type": ref("DatasetType"),
        "filename": string(example="sample-sales-upload.csv"),
        "size_bytes": integer(example=18422),
        "status": ref("DatasetStatus"),
        "uploaded_at": dt(),
        "suggested_mapping": {
            "type": "object",
            "additionalProperties": string(nullable=True),
            "description": "Map of source column name to suggested canonical target field, or null when no suggestion exists.",
        },
        "quality_report_ready": boolean(),
        "message": string(),
    },
    ["dataset_id", "dataset_type", "filename", "size_bytes", "status", "uploaded_at", "suggested_mapping", "quality_report_ready", "message"],
)
schemas["QualityIssue"] = obj(
    {
        "code": string(example="DUPLICATE_ROWS"),
        "title": string(example="Duplicate rows removed"),
        "severity": enum(["low", "medium", "high"]),
        "count": integer(example=3),
        "percentage": number(example=1.5),
        "columns": arr(string()),
        "description": string(),
        "sample": arr(obj({}, [], additionalProperties=True)),
    },
    ["code", "title", "severity", "count", "percentage", "columns", "description", "sample"],
)
schemas["ColumnProfile"] = obj(
    {
        "source_column": string(example="Invoice Date"),
        "detected_type": enum(["string", "integer", "number", "date", "boolean", "mixed"]),
        "null_count": integer(),
        "null_pct": number(),
        "distinct_count": integer(),
        "sample_values": arr(string()),
        "issues": arr(string()),
    },
    ["source_column", "detected_type", "null_count", "null_pct", "distinct_count", "sample_values", "issues"],
)
schemas["DataQualityReport"] = obj(
    {
        "dataset_id": string(format="uuid"),
        "dataset_type": ref("DatasetType"),
        "status": ref("DatasetStatus"),
        "quality_score": integer(minimum=0, maximum=100, description="Weighted score: 40% completeness, 25% uniqueness, 35% validity."),
        "grade": enum(["A", "B", "C", "D"], description="A >= 90, B >= 75, C >= 60, D < 60."),
        "total_rows": integer(),
        "valid_rows": integer(),
        "rejected_rows": integer(),
        "total_columns": integer(),
        "completeness_pct": number(),
        "uniqueness_pct": number(),
        "validity_pct": number(),
        "issues": arr(ref("QualityIssue")),
        "cleaning_actions": arr(string()),
        "columns": arr(ref("ColumnProfile")),
        "generated_at": dt(),
    },
    ["dataset_id", "dataset_type", "status", "quality_score", "grade", "total_rows", "valid_rows", "rejected_rows", "total_columns", "completeness_pct", "uniqueness_pct", "validity_pct", "issues", "cleaning_actions", "columns", "generated_at"],
)
schemas["ColumnMappingRequest"] = obj(
    {
        "mapping": {
            "type": "object",
            "additionalProperties": string(nullable=True),
            "description": "Source column -> canonical target field. Use null to ignore a source column. Units: *_rupees fields are in rupees and converted to paise on ingestion.",
        }
    },
    ["mapping"],
)
schemas["ColumnMappingResponse"] = obj(
    {
        "dataset_id": string(format="uuid"),
        "dataset_type": ref("DatasetType"),
        "status": ref("DatasetStatus"),
        "applied_mapping": {"type": "object", "additionalProperties": string(nullable=True)},
        "required_fields_missing": arr(string()),
        "ignored_columns": arr(string()),
        "rows_processed": integer(),
        "rows_rejected": integer(),
        "quality_score": integer(minimum=0, maximum=100, nullable=True),
        "message": string(),
        "applied_at": dt(),
    },
    ["dataset_id", "dataset_type", "status", "applied_mapping", "required_fields_missing", "ignored_columns", "rows_processed", "rows_rejected", "quality_score", "message", "applied_at"],
)

# Dashboard
schemas["SalesSummary"] = obj(
    {
        "last_7_days_paise": money(),
        "prior_7_days_paise": money(),
        "wow_change_pct": number(description="Percent change of last 7 days vs prior 7 days."),
        "ytd_paise": money(),
        "prior_year_ytd_paise": money(),
        "yoy_change_pct": number(description="Percent change of year-to-date vs same period last year."),
        "explanation": string(),
    },
    ["last_7_days_paise", "prior_7_days_paise", "wow_change_pct", "ytd_paise", "prior_year_ytd_paise", "yoy_change_pct", "explanation"],
)
schemas["GrossMarginSummary"] = obj(
    {
        "period_start": date(),
        "period_end": date(),
        "net_sales_paise": money(),
        "cogs_paise": money(),
        "gross_profit_paise": money(),
        "gross_margin_pct": number(),
        "prior_period_gross_margin_pct": number(),
        "change_pp": number(description="Change in gross margin percentage points vs the prior 30-day period."),
        "explanation": string(),
    },
    ["period_start", "period_end", "net_sales_paise", "cogs_paise", "gross_profit_paise", "gross_margin_pct", "prior_period_gross_margin_pct", "change_pp", "explanation"],
)
schemas["StockoutRiskSku"] = obj(
    {
        "sku_id": string(format="uuid"), "sku_code": string(), "name": string(), "category": string(),
        "on_hand_qty": integer(), "avg_daily_demand": number(), "days_of_cover": number(),
        "stockout_risk": ref("RiskLevel"), "estimated_lost_sales_paise": money(),
    },
    ["sku_id", "sku_code", "name", "category", "on_hand_qty", "avg_daily_demand", "days_of_cover", "stockout_risk", "estimated_lost_sales_paise"],
)
schemas["StockoutRiskSummary"] = obj(
    {"sku_count": integer(), "estimated_lost_sales_paise": money(), "top_skus": arr(ref("StockoutRiskSku")), "explanation": string()},
    ["sku_count", "estimated_lost_sales_paise", "top_skus", "explanation"],
)
schemas["DeadStockSku"] = obj(
    {
        "sku_id": string(format="uuid"), "sku_code": string(), "name": string(), "category": string(),
        "on_hand_qty": integer(), "stock_value_paise": money(), "days_since_last_sale": integer(nullable=True),
        "reason": string(),
    },
    ["sku_id", "sku_code", "name", "category", "on_hand_qty", "stock_value_paise", "days_since_last_sale", "reason"],
)
schemas["DeadStockSummary"] = obj(
    {"sku_count": integer(), "stock_value_paise": money(), "top_skus": arr(ref("DeadStockSku")), "explanation": string()},
    ["sku_count", "stock_value_paise", "top_skus", "explanation"],
)
schemas["ReceivablesSummary"] = obj(
    {"total_outstanding_paise": money(), "overdue_paise": money(), "overdue_invoice_count": integer(), "overdue_pct": number(), "due_next_30_days_paise": money(), "explanation": string()},
    ["total_outstanding_paise", "overdue_paise", "overdue_invoice_count", "overdue_pct", "due_next_30_days_paise", "explanation"],
)
schemas["DashboardSummary"] = obj(
    {
        "as_of_date": date(), "currency": enum(["INR"]), "sales": ref("SalesSummary"), "gross_margin": ref("GrossMarginSummary"),
        "stockout_risk": ref("StockoutRiskSummary"), "dead_stock": ref("DeadStockSummary"), "receivables": ref("ReceivablesSummary"),
        "data_quality": obj({"latest_quality_score": integer(nullable=True), "warning": string(nullable=True)}, ["latest_quality_score", "warning"]),
        "generated_at": dt(),
    },
    ["as_of_date", "currency", "sales", "gross_margin", "stockout_risk", "dead_stock", "receivables", "data_quality", "generated_at"],
)

# Forecast
schemas["ForecastPeriod"] = obj(
    {"period_start": date(), "period_end": date(), "label": string(example="Week 1"), "forecast_paise": money(), "lower_paise": money(), "upper_paise": money()},
    ["period_start", "period_end", "label", "forecast_paise", "lower_paise", "upper_paise"],
)
schemas["SalesForecastResponse"] = obj(
    {
        "as_of_date": date(), "horizon": enum(["4w", "8w", "12w"]), "granularity": enum(["week"]), "currency": enum(["INR"]),
        "generated_at": dt(), "model": ref("ModelInfo"),
        "total_forecast_paise": money(), "total_lower_paise": money(), "total_upper_paise": money(),
        "periods": arr(ref("ForecastPeriod")), "drivers": arr(ref("Driver")), "method_notes": string(),
    },
    ["as_of_date", "horizon", "granularity", "currency", "generated_at", "model", "total_forecast_paise", "total_lower_paise", "total_upper_paise", "periods", "drivers", "method_notes"],
)
schemas["SkuBrief"] = SKU_BRIEF
schemas["SkuForecastPeriod"] = obj(
    {
        "period_start": date(), "period_end": date(), "label": string(example="Week 1"),
        "forecast_qty": number(), "lower_qty": number(), "upper_qty": number(),
        "forecast_revenue_paise": money(), "lower_revenue_paise": money(), "upper_revenue_paise": money(),
    },
    ["period_start", "period_end", "label", "forecast_qty", "lower_qty", "upper_qty", "forecast_revenue_paise", "lower_revenue_paise", "upper_revenue_paise"],
)
schemas["SkuForecastResponse"] = obj(
    {
        "as_of_date": date(), "sku": ref("SkuBrief"), "horizon": enum(["4w", "8w", "12w"]), "granularity": enum(["week"]), "currency": enum(["INR"]),
        "generated_at": dt(), "model": ref("ModelInfo"),
        "total_forecast_qty": number(), "total_lower_qty": number(), "total_upper_qty": number(),
        "total_forecast_revenue_paise": money(), "total_lower_revenue_paise": money(), "total_upper_revenue_paise": money(),
        "periods": arr(ref("SkuForecastPeriod")), "drivers": arr(ref("Driver")), "method_notes": string(),
    },
    ["as_of_date", "sku", "horizon", "granularity", "currency", "generated_at", "model", "total_forecast_qty", "total_lower_qty", "total_upper_qty", "total_forecast_revenue_paise", "total_lower_revenue_paise", "total_upper_revenue_paise", "periods", "drivers", "method_notes"],
)

# Inventory
schemas["InventoryAction"] = enum(["reorder_now", "reorder_soon", "watch", "liquidate", "hold"])
schemas["InventoryRecommendation"] = obj(
    {
        "sku_id": string(format="uuid"), "sku_code": string(), "name": string(), "category": string(),
        "on_hand_qty": integer(), "avg_daily_demand": number(), "demand_std_dev": number(), "lead_time_days": integer(),
        "review_period_days": integer(), "reorder_point_qty": number(), "safety_stock_qty": number(), "suggested_reorder_qty": integer(),
        "days_of_cover": number(), "stockout_risk": ref("RiskLevel"), "action": ref("InventoryAction"),
        "dead_stock": boolean(), "days_since_last_sale": integer(nullable=True), "stock_value_paise": money(),
        "estimated_stockout_loss_paise": money(), "rationale": string(), "drivers": arr(ref("Driver")),
    },
    ["sku_id", "sku_code", "name", "category", "on_hand_qty", "avg_daily_demand", "demand_std_dev", "lead_time_days", "review_period_days", "reorder_point_qty", "safety_stock_qty", "suggested_reorder_qty", "days_of_cover", "stockout_risk", "action", "dead_stock", "days_since_last_sale", "stock_value_paise", "estimated_stockout_loss_paise", "rationale", "drivers"],
)
schemas["InventoryAssumptions"] = obj(
    {"lead_time_days": integer(description="Default supplier lead time used when a SKU has no override."), "review_period_days": integer(), "service_level_pct": number(), "service_level_z": number(), "dead_stock_days": integer(description="No sale in this many days = dead stock."), "lookback_days": integer()},
    ["lead_time_days", "review_period_days", "service_level_pct", "service_level_z", "dead_stock_days", "lookback_days"],
)
schemas["InventoryRecommendationsResponse"] = obj(
    {
        "as_of_date": date(), "currency": enum(["INR"]), "assumptions": ref("InventoryAssumptions"),
        "summary": obj(
            {"total_skus": integer(), "reorder_now_count": integer(), "reorder_soon_count": integer(), "dead_stock_count": integer(), "dead_stock_value_paise": money(), "suggested_purchase_value_paise": money(), "estimated_stockout_loss_paise": money()},
            ["total_skus", "reorder_now_count", "reorder_soon_count", "dead_stock_count", "dead_stock_value_paise", "suggested_purchase_value_paise", "estimated_stockout_loss_paise"],
        ),
        "items": arr(ref("InventoryRecommendation")), "pagination": ref("Pagination"),
    },
    ["as_of_date", "currency", "assumptions", "summary", "items", "pagination"],
)

# Customers
schemas["RfmSegment"] = enum(["champions", "loyal", "potential_loyalist", "new", "at_risk", "needs_attention", "hibernating", "lost"])
schemas["CustomerSegmentSummary"] = obj(
    {
        "segment": ref("RfmSegment"), "segment_label": string(), "customer_count": integer(), "customer_pct": number(),
        "revenue_paise": money(), "revenue_pct": number(), "avg_recency_days": number(), "avg_frequency": number(),
        "avg_monetary_paise": money(), "avg_clv_paise": money(), "revenue_at_risk_paise": money(),
    },
    ["segment", "segment_label", "customer_count", "customer_pct", "revenue_paise", "revenue_pct", "avg_recency_days", "avg_frequency", "avg_monetary_paise", "avg_clv_paise", "revenue_at_risk_paise"],
)
schemas["CustomerRfmItem"] = obj(
    {
        "customer_id": string(format="uuid"), "customer_code": string(), "name": string(), "phone": string(nullable=True), "city": string(),
        "segment": ref("RfmSegment"), "segment_label": string(), "recency_days": integer(), "frequency": integer(), "monetary_paise": money(),
        "r_score": integer(minimum=1, maximum=5), "f_score": integer(minimum=1, maximum=5), "m_score": integer(minimum=1, maximum=5),
        "churn_probability_pct": number(description="Heuristic churn risk based on recency vs this customer's normal buying interval."),
        "churn_risk": ref("RiskLevel"), "clv_paise": money(), "last_order_date": date(nullable=True),
    },
    ["customer_id", "customer_code", "name", "phone", "city", "segment", "segment_label", "recency_days", "frequency", "monetary_paise", "r_score", "f_score", "m_score", "churn_probability_pct", "churn_risk", "clv_paise", "last_order_date"],
)
schemas["CustomerSegmentsResponse"] = obj(
    {
        "as_of_date": date(), "currency": enum(["INR"]), "rfm_window_days": integer(example=365), "total_customers": integer(),
        "total_revenue_paise": money(), "segments": arr(ref("CustomerSegmentSummary")), "customers": arr(ref("CustomerRfmItem")), "pagination": ref("Pagination"),
    },
    ["as_of_date", "currency", "rfm_window_days", "total_customers", "total_revenue_paise", "segments", "customers", "pagination"],
)
schemas["CustomerActionType"] = enum(["win_back", "collect_payment", "upsell", "nurture", "thank", "reactivate"])
schemas["CustomerActionItem"] = obj(
    {
        "rank": integer(), "customer_id": string(format="uuid"), "customer_code": string(), "name": string(), "phone": string(nullable=True), "segment": ref("RfmSegment"),
        "priority": enum(["high", "medium", "low"]), "action_type": ref("CustomerActionType"), "title": string(), "reason": string(),
        "suggested_contact_channel": enum(["whatsapp", "phone", "email"]),
        "expected_revenue_paise": money(), "outstanding_paise": money(), "churn_probability_pct": number(), "clv_paise": money(),
        "whatsapp_message": string(description="Pre-filled, polite message the owner can edit before sending."), "drivers": arr(ref("Driver")),
    },
    ["rank", "customer_id", "customer_code", "name", "phone", "segment", "priority", "action_type", "title", "reason", "suggested_contact_channel", "expected_revenue_paise", "outstanding_paise", "churn_probability_pct", "clv_paise", "whatsapp_message", "drivers"],
)
schemas["CustomerActionListResponse"] = obj(
    {
        "as_of_date": date(), "currency": enum(["INR"]),
        "summary": obj(
            {"total_actions": integer(), "high_priority_count": integer(), "total_outstanding_paise": money(), "expected_revenue_paise": money()},
            ["total_actions", "high_priority_count", "total_outstanding_paise", "expected_revenue_paise"],
        ),
        "items": arr(ref("CustomerActionItem")), "pagination": ref("Pagination"),
    },
    ["as_of_date", "currency", "summary", "items", "pagination"],
)

# Cash flow & receivables
schemas["CashflowPeriod"] = obj(
    {
        "period_start": date(), "period_end": date(), "label": string(example="Days 1-7"),
        "expected_collections_paise": money(), "expected_payables_paise": money(), "expected_operating_expenses_paise": money(),
        "net_cashflow_paise": money(), "closing_cash_paise": money(),
    },
    ["period_start", "period_end", "label", "expected_collections_paise", "expected_payables_paise", "expected_operating_expenses_paise", "net_cashflow_paise", "closing_cash_paise"],
)
schemas["CashflowForecastResponse"] = obj(
    {
        "as_of_date": date(), "horizon_days": integer(minimum=7, maximum=90), "currency": enum(["INR"]), "generated_at": dt(),
        "opening_cash_paise": money(), "expected_collections_paise": money(), "expected_payables_paise": money(),
        "expected_operating_expenses_paise": money(), "net_cashflow_paise": money(), "closing_cash_paise": money(),
        "minimum_cash_buffer_paise": money(), "lowest_balance_paise": money(), "lowest_balance_date": date(),
        "shortfall_risk": ref("RiskLevel"), "shortfall_amount_paise": money("Peak funding gap below the minimum buffer; 0 if none."),
        "periods": arr(ref("CashflowPeriod")), "receivables_ageing": arr(ref("AgeingBucket")), "drivers": arr(ref("Driver")), "methodology": string(),
    },
    ["as_of_date", "horizon_days", "currency", "generated_at", "opening_cash_paise", "expected_collections_paise", "expected_payables_paise", "expected_operating_expenses_paise", "net_cashflow_paise", "closing_cash_paise", "minimum_cash_buffer_paise", "lowest_balance_paise", "lowest_balance_date", "shortfall_risk", "shortfall_amount_paise", "periods", "receivables_ageing", "drivers", "methodology"],
)
schemas["OverdueCustomerSummary"] = obj(
    {"customer_id": string(format="uuid"), "customer_code": string(), "name": string(), "phone": string(nullable=True), "overdue_paise": money(), "oldest_due_date": date(), "max_days_overdue": integer(), "risk_level": ref("RiskLevel")},
    ["customer_id", "customer_code", "name", "phone", "overdue_paise", "oldest_due_date", "max_days_overdue", "risk_level"],
)
schemas["ReceivablesOverdueSummary"] = obj(
    {
        "total_outstanding_paise": money(), "overdue_outstanding_paise": money(), "overdue_invoice_count": integer(), "overdue_customer_count": integer(),
        "current_outstanding_paise": money(), "average_days_overdue": number(), "ageing_buckets": arr(ref("AgeingBucket")), "top_overdue_customers": arr(ref("OverdueCustomerSummary")),
    },
    ["total_outstanding_paise", "overdue_outstanding_paise", "overdue_invoice_count", "overdue_customer_count", "current_outstanding_paise", "average_days_overdue", "ageing_buckets", "top_overdue_customers"],
)
schemas["OverdueInvoiceItem"] = obj(
    {
        "invoice_id": string(format="uuid"), "invoice_no": string(), "customer_id": string(format="uuid"), "customer_code": string(), "customer_name": string(), "phone": string(nullable=True),
        "invoice_date": date(), "due_date": date(), "days_overdue": integer(minimum=1), "amount_paise": money(), "paid_paise": money(), "outstanding_paise": money(),
        "ageing_bucket": ref("AgeingBucket"), "risk_level": ref("RiskLevel"), "expected_collection_date": date(), "expected_collection_pct": number(),
    },
    ["invoice_id", "invoice_no", "customer_id", "customer_code", "customer_name", "phone", "invoice_date", "due_date", "days_overdue", "amount_paise", "paid_paise", "outstanding_paise", "ageing_bucket", "risk_level", "expected_collection_date", "expected_collection_pct"],
)
schemas["ReceivablesOverdueResponse"] = obj(
    {"as_of_date": date(), "currency": enum(["INR"]), "summary": ref("ReceivablesOverdueSummary"), "items": arr(ref("OverdueInvoiceItem")), "pagination": ref("Pagination")},
    ["as_of_date", "currency", "summary", "items", "pagination"],
)

# Doctor
schemas["HealthDimensionKey"] = enum(["sales", "profit_leakage", "inventory", "retention", "cash_flow", "operations"])
schemas["HealthScoreDimension"] = obj(
    {
        "key": ref("HealthDimensionKey"), "label": string(), "score": integer(minimum=0, maximum=100), "grade": ref("HealthGrade"),
        "diagnosis": string(), "prescription": string(), "drivers": arr(ref("Driver")), "action_id": string(format="uuid", nullable=True),
        "expected_impact_min_paise": money(), "expected_impact_max_paise": money(),
    },
    ["key", "label", "score", "grade", "diagnosis", "prescription", "drivers", "action_id", "expected_impact_min_paise", "expected_impact_max_paise"],
)
schemas["HealthCheckResponse"] = obj(
    {
        "as_of_date": date(), "overall_score": integer(minimum=0, maximum=100), "overall_grade": ref("HealthGrade"), "summary": string(),
        "dimensions": arr(ref("HealthScoreDimension")), "methodology_version": string(example="1.0"), "generated_at": dt(),
    },
    ["as_of_date", "overall_score", "overall_grade", "summary", "dimensions", "methodology_version", "generated_at"],
)
schemas["LeakCategory"] = enum(["discounts", "returns", "dead_stock", "late_payers", "cost_price_drift", "margin_erosion"])
schemas["LeakEvidence"] = obj(
    {"metric": string(), "current_value": number(), "benchmark_value": number(), "gap": number(), "unit": enum(["paise", "pct", "days", "units", "ratio"])},
    ["metric", "current_value", "benchmark_value", "gap", "unit"],
)
schemas["ProfitLeakItem"] = obj(
    {
        "rank": integer(minimum=1), "leak_id": string(description="Stable leak key, e.g. discounts_overrun."), "category": ref("LeakCategory"), "category_label": string(),
        "title": string(), "description": string(), "annualized_impact_paise": money(), "monthly_impact_paise": money(),
        "evidence": ref("LeakEvidence"), "drivers": arr(ref("Driver")), "prescription": string(), "action_id": ACTION_ID,
        "expected_impact_min_paise": money(), "expected_impact_max_paise": money(), "confidence": ref("RiskLevel"),
        "affected_sku_ids": arr(string(format="uuid")), "affected_customer_ids": arr(string(format="uuid")), "detected_at": dt(),
    },
    ["rank", "leak_id", "category", "category_label", "title", "description", "annualized_impact_paise", "monthly_impact_paise", "evidence", "drivers", "prescription", "action_id", "expected_impact_min_paise", "expected_impact_max_paise", "confidence", "affected_sku_ids", "affected_customer_ids", "detected_at"],
)
schemas["ProfitLeaksResponse"] = obj(
    {"as_of_date": date(), "currency": enum(["INR"]), "total_identified_impact_paise": money(), "leaks": arr(ref("ProfitLeakItem")), "methodology_version": string(), "generated_at": dt()},
    ["as_of_date", "currency", "total_identified_impact_paise", "leaks", "methodology_version", "generated_at"],
)
schemas["ActionRespondRequest"] = obj(
    {
        "decision": enum(["accept", "modify", "dismiss"]),
        "note": string(maxLength=1000, nullable=True),
        "modified_prescription": string(maxLength=1000, nullable=True, description="Required when decision=modify."),
    },
    ["decision"],
)
schemas["ActionStatus"] = enum(["pending", "accepted", "modified", "dismissed", "completed"])
schemas["DoctorAction"] = obj(
    {
        "id": string(format="uuid"), "leak_id": string(nullable=True), "category": ref("LeakCategory"), "title": string(), "prescription": string(),
        "status": ref("ActionStatus"), "expected_impact_min_paise": money(), "expected_impact_max_paise": money(),
        "created_at": dt(), "responded_at": dt(nullable=True), "follow_up_due_date": date(nullable=True), "completed_at": dt(nullable=True),
        "response_note": string(nullable=True), "modified_prescription": string(nullable=True), "realized_impact_paise": money(nullable=True),
        "realization_note": string(nullable=True),
    },
    ["id", "leak_id", "category", "title", "prescription", "status", "expected_impact_min_paise", "expected_impact_max_paise", "created_at", "responded_at", "follow_up_due_date", "completed_at", "response_note", "modified_prescription", "realized_impact_paise", "realization_note"],
)
schemas["ActionResponse"] = obj({"action": ref("DoctorAction")}, ["action"])
schemas["ImpactLedgerEntry"] = obj(
    {
        "action_id": string(format="uuid"), "leak_id": string(nullable=True), "title": string(), "category": ref("LeakCategory"), "status": ref("ActionStatus"),
        "expected_impact_min_paise": money(), "expected_impact_max_paise": money(), "realized_impact_paise": money(nullable=True),
        "realization_note": string(nullable=True), "responded_at": dt(nullable=True), "follow_up_due_date": date(nullable=True),
        "follow_up_status": enum(["not_started", "scheduled", "due", "reviewed", "dismissed"]), "completed_at": dt(nullable=True),
    },
    ["action_id", "leak_id", "title", "category", "status", "expected_impact_min_paise", "expected_impact_max_paise", "realized_impact_paise", "realization_note", "responded_at", "follow_up_due_date", "follow_up_status", "completed_at"],
)
schemas["ImpactLedgerResponse"] = obj(
    {
        "as_of_date": date(), "currency": enum(["INR"]),
        "summary": obj(
            {"accepted_count": integer(), "modified_count": integer(), "dismissed_count": integer(), "completed_count": integer(), "pending_count": integer(), "expected_impact_min_paise": money(), "expected_impact_max_paise": money(), "realized_impact_paise": money(), "realization_pct": number(), "next_follow_up_date": date(nullable=True)},
            ["accepted_count", "modified_count", "dismissed_count", "completed_count", "pending_count", "expected_impact_min_paise", "expected_impact_max_paise", "realized_impact_paise", "realization_pct", "next_follow_up_date"],
        ),
        "entries": arr(ref("ImpactLedgerEntry")), "pagination": ref("Pagination"),
    },
    ["as_of_date", "currency", "summary", "entries", "pagination"],
)

# Copilot
schemas["CopilotAskRequest"] = obj(
    {"question": string(minLength=2, maxLength=500, example="Why did sales fall this week and what should I do?"), "language": ref("LanguageCode"), "conversation_id": string(maxLength=64, nullable=True)},
    ["question", "language"],
)
schemas["CopilotSource"] = obj(
    {"type": enum(["dashboard", "forecast", "inventory", "customer_segment", "customer_action", "cashflow", "receivable", "health_score", "profit_leak", "impact_ledger", "dataset", "policy"]), "id": string(), "label": string(), "detail": string()},
    ["type", "id", "label", "detail"],
)
schemas["CopilotRecommendedAction"] = obj(
    {"action_id": string(format="uuid", nullable=True), "title": string(), "description": string(), "expected_impact_min_paise": money(nullable=True), "expected_impact_max_paise": money(nullable=True)},
    ["action_id", "title", "description", "expected_impact_min_paise", "expected_impact_max_paise"],
)
schemas["CopilotAskResponse"] = obj(
    {
        "answer": string(description="Answer in the requested language. Always ends with a recommended action."), "language": ref("LanguageCode"),
        "recommended_action": ref("CopilotRecommendedAction"), "sources": arr(ref("CopilotSource")), "refusal": boolean(),
        "refusal_reason": string(nullable=True), "confidence": ref("RiskLevel"), "generated_at": dt(), "data_as_of_date": date(),
        "engine": enum(["rules", "llm"]), "masked_pii": boolean(description="True when names/phone numbers were masked before any LLM call. The rules engine never sends data out."),
    },
    ["answer", "language", "recommended_action", "sources", "refusal", "refusal_reason", "confidence", "generated_at", "data_as_of_date", "engine", "masked_pii"],
)

# Privacy
schemas["ConsentRequest"] = obj(
    {
        "subject_type": enum(["business", "customer"]), "subject_id": string(format="uuid", nullable=True, description="Required when subject_type=customer; omit for business."),
        "purpose": enum(["analytics", "copilot_llm", "marketing", "data_sharing"]), "status": enum(["granted", "revoked"]),
        "lawful_basis": enum(["consent", "legitimate_use", "contract"], default="consent"), "policy_version": string(default="1.0"),
    },
    ["subject_type", "purpose", "status"],
)
schemas["ConsentRecord"] = obj(
    {
        "id": string(format="uuid"), "business_id": string(format="uuid"), "subject_type": enum(["business", "customer"]), "subject_id": string(format="uuid", nullable=True),
        "purpose": enum(["analytics", "copilot_llm", "marketing", "data_sharing"]), "status": enum(["granted", "revoked"]),
        "lawful_basis": enum(["consent", "legitimate_use", "contract"]), "policy_version": string(), "granted_at": dt(nullable=True),
        "revoked_at": dt(nullable=True), "created_at": dt(),
    },
    ["id", "business_id", "subject_type", "subject_id", "purpose", "status", "lawful_basis", "policy_version", "granted_at", "revoked_at", "created_at"],
)
schemas["DeleteDataRequest"] = obj(
    {
        "scope": enum(["business", "customer", "dataset"]), "subject_id": string(format="uuid", nullable=True, description="Required for customer and dataset scope; omit for business scope."),
        "confirm": boolean(description="Must be true. A false value returns 400 BAD_REQUEST."), "reason": string(maxLength=500, nullable=True),
    },
    ["scope", "confirm"],
)
schemas["DeleteDataResponse"] = obj(
    {
        "deletion_request_id": string(format="uuid"), "scope": enum(["business", "customer", "dataset"]), "subject_id": string(format="uuid", nullable=True),
        "status": enum(["completed", "scheduled"]), "deleted_counts": {"type": "object", "additionalProperties": integer(minimum=0)},
        "retained_categories": arr(string(description="Categories retained only as required by law; never includes the deleted PII itself.")),
        "message": string(), "completed_at": dt(nullable=True), "audit_log_id": string(format="uuid"),
    },
    ["deletion_request_id", "scope", "subject_id", "status", "deleted_counts", "retained_categories", "message", "completed_at", "audit_log_id"],
)

# ---------------------------------------------------------------------------
# Reusable responses / parameters
# ---------------------------------------------------------------------------
BEARER = [{"bearerAuth": []}]
PARAMS_REQ = {"required": True, "content": {"application/json": {"schema": {"type": "object"}}}}
def common_errors() -> dict[str, Any]:
    return {
        "400": err("Bad request (BAD_REQUEST)."),
        "401": err("Missing, invalid or expired JWT (UNAUTHENTICATED)."),
        "403": err("Role or tenant access denied (FORBIDDEN)."),
        "422": err("Request validation failed (VALIDATION_ERROR)."),
        "500": err("Unexpected server error (INTERNAL_ERROR)."),
    }

def paged_ok(description: str, schema: str, extra_queries: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    return {
        "tags": ["Analytics"],
        "security": BEARER,
        "parameters": (extra_queries or []) + [LIMIT, OFFSET],
        "responses": {"200": resp(description, ref(schema)), **common_errors()},
    }

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
paths: dict[str, Any] = {}

paths["/auth/login"] = {"post": {
    "tags": ["Auth"], "summary": "Sign in with email and password", "operationId": "login",
    "security": [],
    "requestBody": json_body(ref("LoginRequest")),
    "responses": {
        "200": resp("Authenticated. Store the JWT securely; it expires in expires_in seconds.", ref("LoginResponse")),
        "400": err("Missing fields (BAD_REQUEST)."), "401": err("Invalid email or password (UNAUTHENTICATED)."),
        "422": err("Schema validation failed (VALIDATION_ERROR)."), "429": err("Too many attempts (RATE_LIMITED)."),
        "500": err("Unexpected server error (INTERNAL_ERROR)."),
    },
}}
paths["/me"] = {"get": {
    "tags": ["Auth"], "summary": "Current user, business and permissions", "operationId": "getMe", "security": BEARER,
    "responses": {"200": resp("Current session identity.", ref("MeResponse")), **{k: v for k, v in common_errors().items() if k in ("401", "403", "500")}},
}}

paths["/datasets/upload"] = {"post": {
    "tags": ["Datasets"], "summary": "Upload a CSV, Excel or Tally export", "operationId": "uploadDataset", "security": BEARER,
    "requestBody": {"required": True, "content": {"multipart/form-data": {"schema": {
        "type": "object", "required": ["file", "dataset_type"], "additionalProperties": False,
        "properties": {
            "file": string(binary=True, description="CSV, XLSX or XLS file up to 10 MB (MAX_UPLOAD_MB)."),
            "dataset_type": ref("DatasetType"),
            "sheet_name": string(nullable=True, description="Optional Excel worksheet name; first sheet is used if omitted."),
        },
    }}}},
    "responses": {
        "202": resp("Upload accepted for cleaning. Poll GET /datasets/{id}/quality-report until status is ready, then confirm mapping if required.", ref("DatasetUploadResponse")),
        "400": err("Missing or empty file (BAD_REQUEST)."), "401": err("Not authenticated (UNAUTHENTICATED)."), "403": err("Role cannot upload (FORBIDDEN)."),
        "413": err("File exceeds 10 MB (FILE_TOO_LARGE)."), "422": err("Validation failed (VALIDATION_ERROR)."),
        "415": err("Only .csv, .xlsx and .xls are accepted (UNSUPPORTED_FILE_TYPE)."), "500": err("Unexpected server error (INTERNAL_ERROR)."),
    },
}}
paths["/datasets/{id}/quality-report"] = {"get": {
    "tags": ["Datasets"], "summary": "Data quality score and cleaning report", "operationId": "getDatasetQualityReport", "security": BEARER,
    "parameters": [pp("id", string(format="uuid"), "Dataset id.")],
    "responses": {
        "200": resp("Quality report. If status is queued/processing, numeric fields are zero/empty.", ref("DataQualityReport")),
        "401": err("Not authenticated (UNAUTHENTICATED)."), "403": err("Dataset belongs to another business (FORBIDDEN)."),
        "404": err("Dataset not found (NOT_FOUND)."), "500": err("Unexpected server error (INTERNAL_ERROR)."),
    },
}}
paths["/datasets/{id}/column-mapping"] = {"post": {
    "tags": ["Datasets"], "summary": "Confirm canonical column mapping and apply the dataset", "operationId": "mapDatasetColumns", "security": BEARER,
    "parameters": [pp("id", string(format="uuid"), "Dataset id.")],
    "requestBody": json_body(ref("ColumnMappingRequest")),
    "responses": {
        "200": resp("Mapping applied; rows are cleaned and loaded into the tenant's analytics tables.", ref("ColumnMappingResponse")),
        "400": err("Invalid mapping or missing required fields (INVALID_MAPPING)."), "401": err("Not authenticated (UNAUTHENTICATED)."),
        "403": err("Role cannot modify datasets (FORBIDDEN)."), "404": err("Dataset not found (NOT_FOUND)."),
        "409": err("Dataset is already applied (CONFLICT)."), "422": err("Validation failed (VALIDATION_ERROR)."), "500": err("Unexpected server error (INTERNAL_ERROR)."),
    },
}}

def simple_get(path: str, op: str, tag: str, summary: str, schema: str, queries: list[dict[str, Any]] | None = None, errors: tuple[str, ...] = ("401", "403", "422", "500")) -> None:
    paths[path] = {"get": {
        "tags": [tag], "summary": summary, "operationId": op, "security": BEARER,
        "parameters": queries or [],
        "responses": {"200": resp("Success.", ref(schema)), **{k: v for k, v in common_errors().items() if k in errors}},
    }}

simple_get("/dashboard/summary", "getDashboardSummary", "Analytics", "Five owner KPIs with plain-language explanations", "DashboardSummary",
           errors=("401", "403", "500"))
simple_get("/forecast/sales", "getSalesForecast", "Forecast", "Weekly sales forecast with 80% confidence bounds and drivers", "SalesForecastResponse", [HORIZON],
           errors=("400", "401", "403", "422", "500"))
paths["/forecast/sku/{skuId}"] = {"get": {
    "tags": ["Forecast"], "summary": "SKU-level weekly demand forecast with confidence bounds", "operationId": "getSkuForecast", "security": BEARER,
    "parameters": [pp("skuId", string(format="uuid"), "SKU id (not sku_code)."), HORIZON],
    "responses": {
        "200": resp("Success.", ref("SkuForecastResponse")), "400": err("Invalid horizon (BAD_REQUEST)."),
        "401": err("Not authenticated (UNAUTHENTICATED)."), "403": err("SKU belongs to another business (FORBIDDEN)."),
        "404": err("SKU not found (NOT_FOUND)."), "422": err("Validation failed (VALIDATION_ERROR)."), "500": err("Unexpected server error (INTERNAL_ERROR)."),
    },
}}
simple_get("/inventory/recommendations", "getInventoryRecommendations", "Analytics", "Reorder point, safety stock, reorder quantity and dead stock", "InventoryRecommendationsResponse",
           [qp("action", ref("InventoryAction")), qp("risk", ref("RiskLevel")), qp("dead_stock_only", boolean(default=False)), LIMIT, OFFSET], errors=("401", "403", "422", "500"))
simple_get("/customers/segments", "getCustomerSegments", "Analytics", "RFM segmentation, churn flag and customer lifetime value", "CustomerSegmentsResponse",
           [qp("segment", ref("RfmSegment")), LIMIT, OFFSET], errors=("401", "403", "422", "500"))
simple_get("/customers/action-list", "getCustomerActionList", "Analytics", "Ranked customer actions (e.g. call these 10 customers)", "CustomerActionListResponse",
           [qp("priority", enum(["high", "medium", "low"])), qp("action_type", ref("CustomerActionType")), LIMIT, OFFSET], errors=("401", "403", "422", "500"))
simple_get("/cashflow/forecast", "getCashflowForecast", "Analytics", "Cash-flow forecast from receivable ageing, payables and operating expenses", "CashflowForecastResponse",
           [qp("days", integer(minimum=7, maximum=90, default=30), "Horizon in days (7-90).")], errors=("401", "403", "422", "500"))
simple_get("/receivables/overdue", "getOverdueReceivables", "Analytics", "Overdue invoices, ageing buckets and collection risk", "ReceivablesOverdueResponse",
           [qp("bucket", enum(["current", "1-30", "31-60", "61-90", "90+"])), LIMIT, OFFSET], errors=("401", "403", "422", "500"))

simple_get("/doctor/health-check", "getHealthCheck", "Business Doctor", "Six health scores with diagnosis, prescription and expected rupee impact", "HealthCheckResponse",
           errors=("401", "403", "500"))
simple_get("/doctor/profit-leaks", "getProfitLeaks", "Business Doctor", "Profit leaks ranked by annualised rupee impact", "ProfitLeaksResponse",
           [qp("category", ref("LeakCategory")), LIMIT, OFFSET], errors=("401", "403", "422", "500"))

paths["/doctor/actions/{id}/respond"] = {"post": {
    "tags": ["Business Doctor"], "summary": "Accept, modify or dismiss a prescription", "operationId": "respondToDoctorAction", "security": BEARER,
    "parameters": [pp("id", ACTION_ID, "Doctor action id.")],
    "requestBody": json_body(ref("ActionRespondRequest")),
    "responses": {
        "200": resp("Action updated. Accepted/modified actions receive a follow-up date 7 days later.", ref("ActionResponse")),
        "400": err("modify requires modified_prescription (BAD_REQUEST)."), "401": err("Not authenticated (UNAUTHENTICATED)."),
        "403": err("Action belongs to another business (FORBIDDEN)."), "404": err("Action not found (NOT_FOUND)."),
        "409": err("Action already responded to (CONFLICT)."), "422": err("Validation failed (VALIDATION_ERROR)."), "500": err("Unexpected server error (INTERNAL_ERROR)."),
    },
}}
simple_get("/doctor/impact-ledger", "getImpactLedger", "Business Doctor", "Expected versus realised impact of accepted prescriptions", "ImpactLedgerResponse",
           [qp("status", ref("ActionStatus")), LIMIT, OFFSET], errors=("401", "403", "422", "500"))

paths["/copilot/ask"] = {"post": {
    "tags": ["Copilot"], "summary": "Ask a question about your own business data", "operationId": "askCopilot", "security": BEARER,
    "requestBody": json_body(ref("CopilotAskRequest")),
    "responses": {
        "200": resp("Answer in the requested language, always with a recommended action and evidence sources. Out-of-scope questions are refused.", ref("CopilotAskResponse")),
        "400": err("Blank question (BAD_REQUEST)."), "401": err("Not authenticated (UNAUTHENTICATED)."), "403": err("Role cannot use copilot (FORBIDDEN)."),
        "422": err("Validation failed (VALIDATION_ERROR)."), "429": err("Question limit reached (RATE_LIMITED)."),
        "500": err("Unexpected server error (INTERNAL_ERROR)."), "503": err("LLM unavailable and fallback failed (SERVICE_UNAVAILABLE)."),
    },
}}

paths["/consent"] = {"post": {
    "tags": ["Privacy"], "summary": "Record or revoke DPDP consent for a purpose", "operationId": "recordConsent", "security": BEARER,
    "requestBody": json_body(ref("ConsentRequest")),
    "responses": {
        "200": resp("Consent recorded. Latest record for the subject and purpose is returned.", ref("ConsentRecord")),
        "400": err("subject_id missing for customer or invalid combination (BAD_REQUEST)."), "401": err("Not authenticated (UNAUTHENTICATED)."),
        "403": err("Only the owner can change consent (FORBIDDEN)."), "404": err("Customer not found (NOT_FOUND)."),
        "422": err("Validation failed (VALIDATION_ERROR)."), "500": err("Unexpected server error (INTERNAL_ERROR)."),
    },
}}
paths["/data"] = {"delete": {
    "tags": ["Privacy"], "summary": "DPDP data deletion for a business, customer or dataset", "operationId": "deleteData", "security": BEARER,
    "description": "Owner only. Customer scope irreversibly anonymises PII while keeping anonymous invoice totals for statutory records. Dataset scope removes the upload and its applied rows. Business scope removes all tenant data and returns 401 for existing tokens on the next call.",
    "requestBody": json_body(ref("DeleteDataRequest")),
    "responses": {
        "200": resp("Deletion completed (or scheduled for asynchronous customer anonymisation at scale).", ref("DeleteDataResponse")),
        "400": err("confirm must be true, or subject_id missing/invalid for scope (BAD_REQUEST)."), "401": err("Not authenticated (UNAUTHENTICATED)."),
        "403": err("Only the owner can delete data (FORBIDDEN)."), "404": err("Customer or dataset not found (NOT_FOUND)."),
        "422": err("Validation failed (VALIDATION_ERROR)."), "500": err("Unexpected server error (INTERNAL_ERROR)."),
    },
}}

# ---------------------------------------------------------------------------
# Examples injected from /mock-data when fixtures exist
# ---------------------------------------------------------------------------
def load_mock(name: str) -> Any | None:
    p = MOCK / name
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


EXAMPLE_MAP: dict[tuple[str, str], tuple[str, str]] = {
    ("/auth/login", "post"): ("200", "auth-login.json"),
    ("/me", "get"): ("200", "me.json"),
    ("/datasets/upload", "post"): ("202", "datasets-upload.json"),
    ("/datasets/{id}/quality-report", "get"): ("200", "datasets-quality-report.json"),
    ("/datasets/{id}/column-mapping", "post"): ("200", "datasets-column-mapping.json"),
    ("/dashboard/summary", "get"): ("200", "dashboard-summary.json"),
    ("/forecast/sales", "get"): ("200", "forecast-sales.json"),
    ("/forecast/sku/{skuId}", "get"): ("200", "forecast-sku.json"),
    ("/inventory/recommendations", "get"): ("200", "inventory-recommendations.json"),
    ("/customers/segments", "get"): ("200", "customers-segments.json"),
    ("/customers/action-list", "get"): ("200", "customers-action-list.json"),
    ("/cashflow/forecast", "get"): ("200", "cashflow-forecast.json"),
    ("/receivables/overdue", "get"): ("200", "receivables-overdue.json"),
    ("/doctor/health-check", "get"): ("200", "doctor-health-check.json"),
    ("/doctor/profit-leaks", "get"): ("200", "doctor-profit-leaks.json"),
    ("/doctor/actions/{id}/respond", "post"): ("200", "doctor-action-respond.json"),
    ("/doctor/impact-ledger", "get"): ("200", "doctor-impact-ledger.json"),
    ("/copilot/ask", "post"): ("200", "copilot-ask.json"),
    ("/consent", "post"): ("200", "consent.json"),
    ("/data", "delete"): ("200", "data-delete.json"),
}


def inject_examples() -> None:
    for (path, method), (status, filename) in EXAMPLE_MAP.items():
        payload = load_mock(filename)
        if payload is None:
            continue
        content = paths[path][method]["responses"][status].get("content", {}).get("application/json")
        if content is not None:
            content["example"] = payload
    # Request examples
    req_examples = {
        ("/auth/login", "post"): ("auth-login-request.json", "owner login"),
        ("/datasets/{id}/column-mapping", "post"): ("datasets-column-mapping-request.json", "confirm sales mapping"),
        ("/doctor/actions/{id}/respond", "post"): ("doctor-action-respond-request.json", "accept prescription"),
        ("/copilot/ask", "post"): ("copilot-ask-request.json", "English question"),
        ("/consent", "post"): ("consent-request.json", "grant copilot LLM consent"),
        ("/data", "delete"): ("data-delete-request.json", "delete demo customer"),
    }
    for (path, method), (filename, label) in req_examples.items():
        payload = load_mock(filename)
        if payload is None:
            continue
        request_body = paths[path][method].get("requestBody", {})
        content = request_body.get("content", {}).get("application/json")
        if content is not None:
            content["examples"] = {label: {"summary": label, "value": payload}}


inject_examples()

spec = {
    "openapi": "3.0.3",
    "info": {
        "title": "Business Doctor API",
        "version": VERSION,
        "description": (
            "Shared contract for Business Doctor, an AI-enabled business analytics app for Indian MSMEs. "
            "Auth is JWT bearer. Every tenant-owned row is scoped by the business_id inside the token. "
            "Money is always integer paise (INR 1 = 100 paise); percentages are 0-100 numbers; business dates are IST. "
            "See /contracts/CONVENTIONS.md for the full rules. Contract changes need a PR to /contracts and sign-off from both developers."
        ),
        "contact": {"name": "Business Doctor contract owners"},
    },
    "servers": [
        {"url": "http://localhost:8000", "description": "Local FastAPI backend"},
        {"url": "http://localhost:4010", "description": "Local mock server (Prism or MSW)"},
    ],
    "tags": [
        {"name": "Auth", "description": "Login and session identity."},
        {"name": "Datasets", "description": "Upload, data quality and column mapping."},
        {"name": "Analytics", "description": "Dashboard, inventory, customers, cash flow and receivables."},
        {"name": "Forecast", "description": "Sales and SKU demand forecasts."},
        {"name": "Business Doctor", "description": "Health scores, profit leaks, prescriptions and impact tracking."},
        {"name": "Copilot", "description": "Natural-language questions over the tenant's own data."},
        {"name": "Privacy", "description": "DPDP consent and data deletion."},
    ],
    "security": [{"bearerAuth": []}],
    "paths": paths,
    "components": {
        "securitySchemes": {
            "bearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT", "description": "HS256 JWT signed by the backend. Claims: sub (user id), business_id, role, exp, iat, jti."}
        },
        "schemas": schemas,
    },
}

OUT.write_text(yaml.safe_dump(spec, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
print(f"Wrote {OUT} ({len(paths)} paths, {len(schemas)} schemas, {sum(len(v) for v in paths.values())} operations)")
