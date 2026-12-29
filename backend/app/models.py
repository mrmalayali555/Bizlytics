"""SQLAlchemy models. Every tenant-owned table carries business_id."""
from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.timeutil import ist_now

BigIntPK = BigInteger().with_variant(Integer, "sqlite")


def new_id() -> str:
    return str(uuid.uuid4())


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=ist_now, nullable=False)


class Business(Base, TimestampMixin):
    __tablename__ = "businesses"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    gstin: Mapped[str] = mapped_column(String(20), nullable=False)
    gstin_masked: Mapped[str] = mapped_column(String(20), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="INR")
    city: Mapped[str] = mapped_column(String(80), default="Pune")
    state: Mapped[str] = mapped_column(String(80), default="Maharashtra")
    opening_cash_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    monthly_opex_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    minimum_cash_buffer_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class User(Base, TimestampMixin):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    business_id: Mapped[str] = mapped_column(String(36), ForeignKey("businesses.id", ondelete="CASCADE"), index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(120))
    role: Mapped[str] = mapped_column(String(20), default="owner")
    language: Mapped[str] = mapped_column(String(5), default="en")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Dataset(Base):
    __tablename__ = "datasets"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    business_id: Mapped[str] = mapped_column(String(36), ForeignKey("businesses.id", ondelete="CASCADE"), index=True)
    dataset_type: Mapped[str] = mapped_column(String(20))
    filename: Mapped[str] = mapped_column(String(255))
    size_bytes: Mapped[int] = mapped_column(BigInteger, default=0)
    status: Mapped[str] = mapped_column(String(20), default="queued")
    uploaded_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    sheet_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    raw_rows: Mapped[list | None] = mapped_column(JSON, nullable=True)
    headers: Mapped[list | None] = mapped_column(JSON, nullable=True)
    suggested_mapping: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    mapping: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    quality_report: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    applied: Mapped[bool] = mapped_column(Boolean, default=False)
    rows_processed: Mapped[int] = mapped_column(Integer, default=0)
    rows_rejected: Mapped[int] = mapped_column(Integer, default=0)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=ist_now)
    applied_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Sku(Base, TimestampMixin):
    __tablename__ = "skus"
    __table_args__ = (UniqueConstraint("business_id", "sku_code", name="uq_sku_business_code"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    business_id: Mapped[str] = mapped_column(String(36), ForeignKey("businesses.id", ondelete="CASCADE"), index=True)
    sku_code: Mapped[str] = mapped_column(String(40), index=True)
    name: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(80))
    subcategory: Mapped[str] = mapped_column(String(80), default="")
    brand: Mapped[str] = mapped_column(String(80), default="VastraOne")
    size: Mapped[str] = mapped_column(String(20), default="M")
    color: Mapped[str] = mapped_column(String(40), default="")
    unit_cost_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    mrp_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    launch_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Customer(Base, TimestampMixin):
    __tablename__ = "customers"
    __table_args__ = (UniqueConstraint("business_id", "customer_code", name="uq_customer_business_code"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    business_id: Mapped[str] = mapped_column(String(36), ForeignKey("businesses.id", ondelete="CASCADE"), index=True)
    customer_code: Mapped[str] = mapped_column(String(40), index=True)
    name: Mapped[str] = mapped_column(String(160))
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    email: Mapped[str | None] = mapped_column(String(160), nullable=True)
    city: Mapped[str] = mapped_column(String(80), default="")
    state: Mapped[str] = mapped_column(String(80), default="Maharashtra")
    customer_type: Mapped[str] = mapped_column(String(40), default="retailer")
    is_anonymized: Mapped[bool] = mapped_column(Boolean, default=False)


class SalesLine(Base):
    __tablename__ = "sales_lines"
    __table_args__ = (
        Index("ix_sales_business_date", "business_id", "invoice_date"),
        Index("ix_sales_business_sku", "business_id", "sku_id"),
        Index("ix_sales_business_customer", "business_id", "customer_id"),
    )
    id: Mapped[int] = mapped_column(BigIntPK, primary_key=True, autoincrement=True)
    business_id: Mapped[str] = mapped_column(String(36), ForeignKey("businesses.id", ondelete="CASCADE"))
    invoice_no: Mapped[str] = mapped_column(String(60), index=True)
    invoice_date: Mapped[date] = mapped_column(Date)
    sku_id: Mapped[str] = mapped_column(String(36), ForeignKey("skus.id", ondelete="CASCADE"))
    customer_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("customers.id", ondelete="SET NULL"), nullable=True)
    channel: Mapped[str] = mapped_column(String(20), default="retail")
    quantity: Mapped[int] = mapped_column(Integer, default=0)
    returned_qty: Mapped[int] = mapped_column(Integer, default=0)
    unit_price_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    unit_cost_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    gross_sales_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    discount_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    return_value_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    net_sales_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    cogs_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    source_dataset_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=ist_now)


class InventoryPosition(Base):
    __tablename__ = "inventory_positions"
    __table_args__ = (UniqueConstraint("business_id", "sku_id", name="uq_inventory_business_sku"),)
    id: Mapped[int] = mapped_column(BigIntPK, primary_key=True, autoincrement=True)
    business_id: Mapped[str] = mapped_column(String(36), ForeignKey("businesses.id", ondelete="CASCADE"), index=True)
    sku_id: Mapped[str] = mapped_column(String(36), ForeignKey("skus.id", ondelete="CASCADE"))
    on_hand_qty: Mapped[int] = mapped_column(Integer, default=0)
    in_transit_qty: Mapped[int] = mapped_column(Integer, default=0)
    unit_cost_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    last_sold_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    supplier_lead_time_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=ist_now)


class Receivable(Base, TimestampMixin):
    __tablename__ = "receivables"
    __table_args__ = (Index("ix_receivables_business_due", "business_id", "due_date"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    business_id: Mapped[str] = mapped_column(String(36), ForeignKey("businesses.id", ondelete="CASCADE"), index=True)
    invoice_no: Mapped[str] = mapped_column(String(60))
    customer_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("customers.id", ondelete="SET NULL"), nullable=True)
    invoice_date: Mapped[date] = mapped_column(Date)
    due_date: Mapped[date] = mapped_column(Date)
    amount_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    paid_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    outstanding_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    channel: Mapped[str] = mapped_column(String(20), default="wholesale")


class Payable(Base, TimestampMixin):
    __tablename__ = "payables"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    business_id: Mapped[str] = mapped_column(String(36), ForeignKey("businesses.id", ondelete="CASCADE"), index=True)
    vendor_name: Mapped[str] = mapped_column(String(160))
    invoice_no: Mapped[str] = mapped_column(String(60))
    invoice_date: Mapped[date] = mapped_column(Date)
    due_date: Mapped[date] = mapped_column(Date)
    amount_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    paid_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    outstanding_paise: Mapped[int] = mapped_column(BigInteger, default=0)


class DoctorAction(Base):
    __tablename__ = "doctor_actions"
    __table_args__ = (UniqueConstraint("business_id", "leak_id", name="uq_action_business_leak"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    business_id: Mapped[str] = mapped_column(String(36), ForeignKey("businesses.id", ondelete="CASCADE"), index=True)
    leak_id: Mapped[str | None] = mapped_column(String(80), nullable=True)
    category: Mapped[str] = mapped_column(String(40))
    title: Mapped[str] = mapped_column(String(240))
    prescription: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    expected_impact_min_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    expected_impact_max_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=ist_now)
    responded_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    responded_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    follow_up_due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    follow_up_status: Mapped[str] = mapped_column(String(20), default="not_started")
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    response_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    modified_prescription: Mapped[str | None] = mapped_column(Text, nullable=True)
    realized_impact_paise: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    realization_note: Mapped[str | None] = mapped_column(Text, nullable=True)


class Consent(Base, TimestampMixin):
    __tablename__ = "consents"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    business_id: Mapped[str] = mapped_column(String(36), ForeignKey("businesses.id", ondelete="CASCADE"), index=True)
    subject_type: Mapped[str] = mapped_column(String(20))
    subject_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    purpose: Mapped[str] = mapped_column(String(30))
    status: Mapped[str] = mapped_column(String(20))
    lawful_basis: Mapped[str] = mapped_column(String(30), default="consent")
    policy_version: Mapped[str] = mapped_column(String(20), default="1.0")
    granted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_by: Mapped[str | None] = mapped_column(String(36), nullable=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    __table_args__ = (Index("ix_audit_business_created", "business_id", "created_at"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    business_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    actor_user_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    actor_role: Mapped[str | None] = mapped_column(String(20), nullable=True)
    action: Mapped[str] = mapped_column(String(80))
    entity_type: Mapped[str] = mapped_column(String(60))
    entity_id: Mapped[str | None] = mapped_column(String(80), nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(64), nullable=True)
    meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=ist_now)


class DeletionRequest(Base):
    __tablename__ = "deletion_requests"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    business_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    scope: Mapped[str] = mapped_column(String(20))
    subject_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    status: Mapped[str] = mapped_column(String(20))
    deleted_counts: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    retained_categories: Mapped[list | None] = mapped_column(JSON, nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    requested_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=ist_now)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
