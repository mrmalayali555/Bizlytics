"""Audit logging. Never store raw passwords, tokens or unnecessary PII."""
from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.models import AuditLog, User


def add_audit(
    db: Session,
    *,
    business_id: str | None,
    actor: User | None,
    action: str,
    entity_type: str,
    entity_id: str | None = None,
    meta: dict[str, Any] | None = None,
    ip_address: str | None = None,
    actor_role: str | None = None,
) -> AuditLog:
    row = AuditLog(
        business_id=business_id,
        actor_user_id=actor.id if actor else None,
        actor_role=actor.role if actor else actor_role,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        ip_address=ip_address,
        meta=meta or {},
    )
    db.add(row)
    db.flush()
    return row
