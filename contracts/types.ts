/* eslint-disable */
/**
 * AUTO-GENERATED from contracts/openapi.yaml by contracts/tools/generate_artifacts.py.
 * Do not edit by hand. Contract changes require a PR to /contracts and sign-off from both developers.
 * Money fields are integer paise; dates are YYYY-MM-DD IST; timestamps are ISO 8601 with +05:30.
 */

export type ErrorCode = "VALIDATION_ERROR" | "BAD_REQUEST" | "UNAUTHENTICATED" | "FORBIDDEN" | "NOT_FOUND" | "CONFLICT" | "FILE_TOO_LARGE" | "UNSUPPORTED_FILE_TYPE" | "DATASET_NOT_READY" | "INVALID_MAPPING" | "RATE_LIMITED" | "INTERNAL_ERROR" | "SERVICE_UNAVAILABLE";

export type LanguageCode = "en" | "hi" | "mr" | "ta" | "te" | "bn";

export type Channel = "retail" | "wholesale";

export type RiskLevel = "low" | "medium" | "high";

export type HealthGrade = "healthy" | "watch" | "critical";

export type DatasetType = "sales" | "inventory" | "customers";

export type DatasetStatus = "queued" | "processing" | "ready" | "failed";

export type InventoryAction = "reorder_now" | "reorder_soon" | "watch" | "liquidate" | "hold";

export type RfmSegment = "champions" | "loyal" | "potential_loyalist" | "new" | "at_risk" | "needs_attention" | "hibernating" | "lost";

export type CustomerActionType = "win_back" | "collect_payment" | "upsell" | "nurture" | "thank" | "reactivate";

export type HealthDimensionKey = "sales" | "profit_leakage" | "inventory" | "retention" | "cash_flow" | "operations";

export type LeakCategory = "discounts" | "returns" | "dead_stock" | "late_payers" | "cost_price_drift" | "margin_erosion";

export type ActionStatus = "pending" | "accepted" | "modified" | "dismissed" | "completed";

export interface ErrorDetail {
  field: string | null;
  issue: string;
}

export interface Error {
  code: ErrorCode;
  /** Plain-language summary safe to show to the user. */
  message: string;
  details: Array<ErrorDetail>;
  /** Correlation id; quote it to support. */
  request_id: string;
}

export interface ErrorResponse {
  error: Error;
}

export interface Pagination {
  limit: number;
  offset: number;
  total: number;
  has_more: boolean;
}

export interface Driver {
  code: string;
  label: string;
  direction: "positive" | "negative" | "neutral";
  /** Model-estimated contribution in percentage points, when available. */
  impact_pct?: number | null;
  /** Plain-language reason an owner can act on. */
  explanation: string;
}

export interface ModelInfo {
  name: string;
  version: string;
  method: string;
  /** Business date in IST, YYYY-MM-DD. */
  trained_until: string;
  confidence_level_pct: number;
  backtest: {
    method: string;
    wape_pct: number;
    mape_pct: number;
    observations: number;
  };
  description: string;
}

export interface AgeingBucket {
  bucket: "current" | "1-30" | "31-60" | "61-90" | "90+";
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  amount_paise: number;
  invoice_count: number;
  /** Share of total overdue amount; 0 for the current bucket. */
  pct_of_overdue: number;
  /** Probability-weighted collection assumption for the next 30 days. */
  expected_collection_pct: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_collection_paise: number;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface User {
  id: string;
  business_id: string;
  email: string;
  full_name: string;
  role: "owner" | "manager";
  language: LanguageCode;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  created_at: string;
}

export interface BusinessSummary {
  id: string;
  name: string;
  currency: "INR";
  gstin_masked: string;
  city: string;
  state: string;
  /** Business date in IST, YYYY-MM-DD. */
  as_of_date: string;
}

export interface LoginResponse {
  /** JWT access token; send as Authorization: Bearer <token>. */
  access_token: string;
  token_type: "bearer";
  /** Access-token lifetime in seconds. */
  expires_in: number;
  user: User;
}

export interface MeResponse {
  user: User;
  business: BusinessSummary;
  permissions: Array<"analytics:read" | "datasets:write" | "actions:respond" | "copilot:ask" | "consent:write" | "data:delete">;
}

export interface DatasetUploadResponse {
  dataset_id: string;
  dataset_type: DatasetType;
  filename: string;
  size_bytes: number;
  status: DatasetStatus;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  uploaded_at: string;
  /** Map of source column name to suggested canonical target field, or null when no suggestion exists. */
  suggested_mapping: Record<string, string | null>;
  quality_report_ready: boolean;
  message: string;
}

export interface QualityIssue {
  code: string;
  title: string;
  severity: "low" | "medium" | "high";
  count: number;
  percentage: number;
  columns: Array<string>;
  description: string;
  sample: Array<Record<string, unknown>>;
}

export interface ColumnProfile {
  source_column: string;
  detected_type: "string" | "integer" | "number" | "date" | "boolean" | "mixed";
  null_count: number;
  null_pct: number;
  distinct_count: number;
  sample_values: Array<string>;
  issues: Array<string>;
}

export interface DataQualityReport {
  dataset_id: string;
  dataset_type: DatasetType;
  status: DatasetStatus;
  /** Weighted score: 40% completeness, 25% uniqueness, 35% validity. */
  quality_score: number;
  /** A >= 90, B >= 75, C >= 60, D < 60. */
  grade: "A" | "B" | "C" | "D";
  total_rows: number;
  valid_rows: number;
  rejected_rows: number;
  total_columns: number;
  completeness_pct: number;
  uniqueness_pct: number;
  validity_pct: number;
  issues: Array<QualityIssue>;
  cleaning_actions: Array<string>;
  columns: Array<ColumnProfile>;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  generated_at: string;
}

export interface ColumnMappingRequest {
  /** Source column -> canonical target field. Use null to ignore a source column. Units: *_rupees fields are in rupees and converted to paise on ingestion. */
  mapping: Record<string, string | null>;
}

export interface ColumnMappingResponse {
  dataset_id: string;
  dataset_type: DatasetType;
  status: DatasetStatus;
  applied_mapping: Record<string, string | null>;
  required_fields_missing: Array<string>;
  ignored_columns: Array<string>;
  rows_processed: number;
  rows_rejected: number;
  quality_score: number | null;
  message: string;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  applied_at: string;
}

export interface SalesSummary {
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  last_7_days_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  prior_7_days_paise: number;
  /** Percent change of last 7 days vs prior 7 days. */
  wow_change_pct: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  ytd_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  prior_year_ytd_paise: number;
  /** Percent change of year-to-date vs same period last year. */
  yoy_change_pct: number;
  explanation: string;
}

export interface GrossMarginSummary {
  /** Business date in IST, YYYY-MM-DD. */
  period_start: string;
  /** Business date in IST, YYYY-MM-DD. */
  period_end: string;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  net_sales_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  cogs_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  gross_profit_paise: number;
  gross_margin_pct: number;
  prior_period_gross_margin_pct: number;
  /** Change in gross margin percentage points vs the prior 30-day period. */
  change_pp: number;
  explanation: string;
}

export interface StockoutRiskSku {
  sku_id: string;
  sku_code: string;
  name: string;
  category: string;
  on_hand_qty: number;
  avg_daily_demand: number;
  days_of_cover: number;
  stockout_risk: RiskLevel;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  estimated_lost_sales_paise: number;
}

export interface StockoutRiskSummary {
  sku_count: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  estimated_lost_sales_paise: number;
  top_skus: Array<StockoutRiskSku>;
  explanation: string;
}

export interface DeadStockSku {
  sku_id: string;
  sku_code: string;
  name: string;
  category: string;
  on_hand_qty: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  stock_value_paise: number;
  days_since_last_sale: number | null;
  reason: string;
}

export interface DeadStockSummary {
  sku_count: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  stock_value_paise: number;
  top_skus: Array<DeadStockSku>;
  explanation: string;
}

export interface ReceivablesSummary {
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  total_outstanding_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  overdue_paise: number;
  overdue_invoice_count: number;
  overdue_pct: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  due_next_30_days_paise: number;
  explanation: string;
}

export interface DashboardSummary {
  /** Business date in IST, YYYY-MM-DD. */
  as_of_date: string;
  currency: "INR";
  sales: SalesSummary;
  gross_margin: GrossMarginSummary;
  stockout_risk: StockoutRiskSummary;
  dead_stock: DeadStockSummary;
  receivables: ReceivablesSummary;
  data_quality: {
    latest_quality_score: number | null;
    warning: string | null;
  };
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  generated_at: string;
}

export interface ForecastPeriod {
  /** Business date in IST, YYYY-MM-DD. */
  period_start: string;
  /** Business date in IST, YYYY-MM-DD. */
  period_end: string;
  label: string;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  forecast_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  lower_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  upper_paise: number;
}

export interface SalesForecastResponse {
  /** Business date in IST, YYYY-MM-DD. */
  as_of_date: string;
  horizon: "4w" | "8w" | "12w";
  granularity: "week";
  currency: "INR";
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  generated_at: string;
  model: ModelInfo;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  total_forecast_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  total_lower_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  total_upper_paise: number;
  periods: Array<ForecastPeriod>;
  drivers: Array<Driver>;
  method_notes: string;
}

export interface SkuBrief {
  sku_id: string;
  sku_code: string;
  name: string;
  category: string;
}

export interface SkuForecastPeriod {
  /** Business date in IST, YYYY-MM-DD. */
  period_start: string;
  /** Business date in IST, YYYY-MM-DD. */
  period_end: string;
  label: string;
  forecast_qty: number;
  lower_qty: number;
  upper_qty: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  forecast_revenue_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  lower_revenue_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  upper_revenue_paise: number;
}

export interface SkuForecastResponse {
  /** Business date in IST, YYYY-MM-DD. */
  as_of_date: string;
  sku: SkuBrief;
  horizon: "4w" | "8w" | "12w";
  granularity: "week";
  currency: "INR";
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  generated_at: string;
  model: ModelInfo;
  total_forecast_qty: number;
  total_lower_qty: number;
  total_upper_qty: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  total_forecast_revenue_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  total_lower_revenue_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  total_upper_revenue_paise: number;
  periods: Array<SkuForecastPeriod>;
  drivers: Array<Driver>;
  method_notes: string;
}

export interface InventoryRecommendation {
  sku_id: string;
  sku_code: string;
  name: string;
  category: string;
  on_hand_qty: number;
  avg_daily_demand: number;
  demand_std_dev: number;
  lead_time_days: number;
  review_period_days: number;
  reorder_point_qty: number;
  safety_stock_qty: number;
  suggested_reorder_qty: number;
  days_of_cover: number;
  stockout_risk: RiskLevel;
  action: InventoryAction;
  dead_stock: boolean;
  days_since_last_sale: number | null;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  stock_value_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  estimated_stockout_loss_paise: number;
  rationale: string;
  drivers: Array<Driver>;
}

export interface InventoryAssumptions {
  /** Default supplier lead time used when a SKU has no override. */
  lead_time_days: number;
  review_period_days: number;
  service_level_pct: number;
  service_level_z: number;
  /** No sale in this many days = dead stock. */
  dead_stock_days: number;
  lookback_days: number;
}

export interface InventoryRecommendationsResponse {
  /** Business date in IST, YYYY-MM-DD. */
  as_of_date: string;
  currency: "INR";
  assumptions: InventoryAssumptions;
  summary: {
    total_skus: number;
    reorder_now_count: number;
    reorder_soon_count: number;
    dead_stock_count: number;
    /** Amount in integer Indian paise (INR 1 = 100 paise). */
    dead_stock_value_paise: number;
    /** Amount in integer Indian paise (INR 1 = 100 paise). */
    suggested_purchase_value_paise: number;
    /** Amount in integer Indian paise (INR 1 = 100 paise). */
    estimated_stockout_loss_paise: number;
  };
  items: Array<InventoryRecommendation>;
  pagination: Pagination;
}

export interface CustomerSegmentSummary {
  segment: RfmSegment;
  segment_label: string;
  customer_count: number;
  customer_pct: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  revenue_paise: number;
  revenue_pct: number;
  avg_recency_days: number;
  avg_frequency: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  avg_monetary_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  avg_clv_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  revenue_at_risk_paise: number;
}

export interface CustomerRfmItem {
  customer_id: string;
  customer_code: string;
  name: string;
  phone: string | null;
  city: string;
  segment: RfmSegment;
  segment_label: string;
  recency_days: number;
  frequency: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  monetary_paise: number;
  r_score: number;
  f_score: number;
  m_score: number;
  /** Heuristic churn risk based on recency vs this customer's normal buying interval. */
  churn_probability_pct: number;
  churn_risk: RiskLevel;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  clv_paise: number;
  /** Business date in IST, YYYY-MM-DD. */
  last_order_date: string | null;
}

export interface CustomerSegmentsResponse {
  /** Business date in IST, YYYY-MM-DD. */
  as_of_date: string;
  currency: "INR";
  rfm_window_days: number;
  total_customers: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  total_revenue_paise: number;
  segments: Array<CustomerSegmentSummary>;
  customers: Array<CustomerRfmItem>;
  pagination: Pagination;
}

export interface CustomerActionItem {
  rank: number;
  customer_id: string;
  customer_code: string;
  name: string;
  phone: string | null;
  segment: RfmSegment;
  priority: "high" | "medium" | "low";
  action_type: CustomerActionType;
  title: string;
  reason: string;
  suggested_contact_channel: "whatsapp" | "phone" | "email";
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_revenue_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  outstanding_paise: number;
  churn_probability_pct: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  clv_paise: number;
  /** Pre-filled, polite message the owner can edit before sending. */
  whatsapp_message: string;
  drivers: Array<Driver>;
}

export interface CustomerActionListResponse {
  /** Business date in IST, YYYY-MM-DD. */
  as_of_date: string;
  currency: "INR";
  summary: {
    total_actions: number;
    high_priority_count: number;
    /** Amount in integer Indian paise (INR 1 = 100 paise). */
    total_outstanding_paise: number;
    /** Amount in integer Indian paise (INR 1 = 100 paise). */
    expected_revenue_paise: number;
  };
  items: Array<CustomerActionItem>;
  pagination: Pagination;
}

export interface CashflowPeriod {
  /** Business date in IST, YYYY-MM-DD. */
  period_start: string;
  /** Business date in IST, YYYY-MM-DD. */
  period_end: string;
  label: string;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_collections_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_payables_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_operating_expenses_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  net_cashflow_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  closing_cash_paise: number;
}

export interface CashflowForecastResponse {
  /** Business date in IST, YYYY-MM-DD. */
  as_of_date: string;
  horizon_days: number;
  currency: "INR";
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  generated_at: string;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  opening_cash_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_collections_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_payables_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_operating_expenses_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  net_cashflow_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  closing_cash_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  minimum_cash_buffer_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  lowest_balance_paise: number;
  /** Business date in IST, YYYY-MM-DD. */
  lowest_balance_date: string;
  shortfall_risk: RiskLevel;
  /** Peak funding gap below the minimum buffer; 0 if none. */
  shortfall_amount_paise: number;
  periods: Array<CashflowPeriod>;
  receivables_ageing: Array<AgeingBucket>;
  drivers: Array<Driver>;
  methodology: string;
}

export interface OverdueCustomerSummary {
  customer_id: string;
  customer_code: string;
  name: string;
  phone: string | null;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  overdue_paise: number;
  /** Business date in IST, YYYY-MM-DD. */
  oldest_due_date: string;
  max_days_overdue: number;
  risk_level: RiskLevel;
}

export interface ReceivablesOverdueSummary {
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  total_outstanding_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  overdue_outstanding_paise: number;
  overdue_invoice_count: number;
  overdue_customer_count: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  current_outstanding_paise: number;
  average_days_overdue: number;
  ageing_buckets: Array<AgeingBucket>;
  top_overdue_customers: Array<OverdueCustomerSummary>;
}

export interface OverdueInvoiceItem {
  invoice_id: string;
  invoice_no: string;
  customer_id: string;
  customer_code: string;
  customer_name: string;
  phone: string | null;
  /** Business date in IST, YYYY-MM-DD. */
  invoice_date: string;
  /** Business date in IST, YYYY-MM-DD. */
  due_date: string;
  days_overdue: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  amount_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  paid_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  outstanding_paise: number;
  ageing_bucket: AgeingBucket;
  risk_level: RiskLevel;
  /** Business date in IST, YYYY-MM-DD. */
  expected_collection_date: string;
  expected_collection_pct: number;
}

export interface ReceivablesOverdueResponse {
  /** Business date in IST, YYYY-MM-DD. */
  as_of_date: string;
  currency: "INR";
  summary: ReceivablesOverdueSummary;
  items: Array<OverdueInvoiceItem>;
  pagination: Pagination;
}

export interface HealthScoreDimension {
  key: HealthDimensionKey;
  label: string;
  score: number;
  grade: HealthGrade;
  diagnosis: string;
  prescription: string;
  drivers: Array<Driver>;
  action_id: string | null;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_impact_min_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_impact_max_paise: number;
}

export interface HealthCheckResponse {
  /** Business date in IST, YYYY-MM-DD. */
  as_of_date: string;
  overall_score: number;
  overall_grade: HealthGrade;
  summary: string;
  dimensions: Array<HealthScoreDimension>;
  methodology_version: string;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  generated_at: string;
}

export interface LeakEvidence {
  metric: string;
  current_value: number;
  benchmark_value: number;
  gap: number;
  unit: "paise" | "pct" | "days" | "units" | "ratio";
}

export interface ProfitLeakItem {
  rank: number;
  /** Stable leak key, e.g. discounts_overrun. */
  leak_id: string;
  category: LeakCategory;
  category_label: string;
  title: string;
  description: string;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  annualized_impact_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  monthly_impact_paise: number;
  evidence: LeakEvidence;
  drivers: Array<Driver>;
  prescription: string;
  /** Doctor action id used by POST /doctor/actions/{id}/respond. */
  action_id: string;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_impact_min_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_impact_max_paise: number;
  confidence: RiskLevel;
  affected_sku_ids: Array<string>;
  affected_customer_ids: Array<string>;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  detected_at: string;
}

export interface ProfitLeaksResponse {
  /** Business date in IST, YYYY-MM-DD. */
  as_of_date: string;
  currency: "INR";
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  total_identified_impact_paise: number;
  leaks: Array<ProfitLeakItem>;
  methodology_version: string;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  generated_at: string;
}

export interface ActionRespondRequest {
  decision: "accept" | "modify" | "dismiss";
  note?: string | null;
  /** Required when decision=modify. */
  modified_prescription?: string | null;
}

export interface DoctorAction {
  id: string;
  leak_id: string | null;
  category: LeakCategory;
  title: string;
  prescription: string;
  status: ActionStatus;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_impact_min_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_impact_max_paise: number;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  created_at: string;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  responded_at: string | null;
  /** Business date in IST, YYYY-MM-DD. */
  follow_up_due_date: string | null;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  completed_at: string | null;
  response_note: string | null;
  modified_prescription: string | null;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  realized_impact_paise: number | null;
  realization_note: string | null;
}

export interface ActionResponse {
  action: DoctorAction;
}

export interface ImpactLedgerEntry {
  action_id: string;
  leak_id: string | null;
  title: string;
  category: LeakCategory;
  status: ActionStatus;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_impact_min_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_impact_max_paise: number;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  realized_impact_paise: number | null;
  realization_note: string | null;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  responded_at: string | null;
  /** Business date in IST, YYYY-MM-DD. */
  follow_up_due_date: string | null;
  follow_up_status: "not_started" | "scheduled" | "due" | "reviewed" | "dismissed";
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  completed_at: string | null;
}

export interface ImpactLedgerResponse {
  /** Business date in IST, YYYY-MM-DD. */
  as_of_date: string;
  currency: "INR";
  summary: {
    accepted_count: number;
    modified_count: number;
    dismissed_count: number;
    completed_count: number;
    pending_count: number;
    /** Amount in integer Indian paise (INR 1 = 100 paise). */
    expected_impact_min_paise: number;
    /** Amount in integer Indian paise (INR 1 = 100 paise). */
    expected_impact_max_paise: number;
    /** Amount in integer Indian paise (INR 1 = 100 paise). */
    realized_impact_paise: number;
    realization_pct: number;
    /** Business date in IST, YYYY-MM-DD. */
    next_follow_up_date: string | null;
  };
  entries: Array<ImpactLedgerEntry>;
  pagination: Pagination;
}

export interface CopilotAskRequest {
  question: string;
  language: LanguageCode;
  conversation_id?: string | null;
}

export interface CopilotSource {
  type: "dashboard" | "forecast" | "inventory" | "customer_segment" | "customer_action" | "cashflow" | "receivable" | "health_score" | "profit_leak" | "impact_ledger" | "dataset" | "policy";
  id: string;
  label: string;
  detail: string;
}

export interface CopilotRecommendedAction {
  action_id: string | null;
  title: string;
  description: string;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_impact_min_paise: number | null;
  /** Amount in integer Indian paise (INR 1 = 100 paise). */
  expected_impact_max_paise: number | null;
}

export interface CopilotAskResponse {
  /** Answer in the requested language. Always ends with a recommended action. */
  answer: string;
  language: LanguageCode;
  recommended_action: CopilotRecommendedAction;
  sources: Array<CopilotSource>;
  refusal: boolean;
  refusal_reason: string | null;
  confidence: RiskLevel;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  generated_at: string;
  /** Business date in IST, YYYY-MM-DD. */
  data_as_of_date: string;
  engine: "rules" | "llm";
  /** True when names/phone numbers were masked before any LLM call. The rules engine never sends data out. */
  masked_pii: boolean;
}

export interface ConsentRequest {
  subject_type: "business" | "customer";
  /** Required when subject_type=customer; omit for business. */
  subject_id?: string | null;
  purpose: "analytics" | "copilot_llm" | "marketing" | "data_sharing";
  status: "granted" | "revoked";
  lawful_basis?: "consent" | "legitimate_use" | "contract";
  policy_version?: string;
}

export interface ConsentRecord {
  id: string;
  business_id: string;
  subject_type: "business" | "customer";
  subject_id: string | null;
  purpose: "analytics" | "copilot_llm" | "marketing" | "data_sharing";
  status: "granted" | "revoked";
  lawful_basis: "consent" | "legitimate_use" | "contract";
  policy_version: string;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  granted_at: string | null;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  revoked_at: string | null;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  created_at: string;
}

export interface DeleteDataRequest {
  scope: "business" | "customer" | "dataset";
  /** Required for customer and dataset scope; omit for business scope. */
  subject_id?: string | null;
  /** Must be true. A false value returns 400 BAD_REQUEST. */
  confirm: boolean;
  reason?: string | null;
}

export interface DeleteDataResponse {
  deletion_request_id: string;
  scope: "business" | "customer" | "dataset";
  subject_id: string | null;
  status: "completed" | "scheduled";
  deleted_counts: Record<string, number>;
  retained_categories: Array<string>;
  message: string;
  /** ISO 8601 timestamp with explicit IST offset, e.g. 2026-12-29T10:30:00+05:30. */
  completed_at: string | null;
  audit_log_id: string;
}
