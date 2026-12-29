"""FastAPI dependencies for authentication, tenant scoping and roles."""
from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Callable

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.errors import AppError
from app.core.security import decode_access_token
from app.models import Business, User

bearer_scheme = HTTPBearer(auto_error=False)

ROLE_PERMISSIONS: dict[str, list[str]] = {
    "owner": ["analytics:read", "datasets:write", "actions:respond", "copilot:ask", "consent:write", "data:delete"],
    "manager": ["analytics:read", "datasets:write", "actions:respond", "copilot:ask"],
}


@dataclass
class AuthContext:
    user: User
    business: Business
    token_claims: dict

    @property
    def business_id(self) -> str:
        return self.user.business_id

    @property
    def permissions(self) -> list[str]:
        return ROLE_PERMISSIONS.get(self.user.role, [])


def get_auth(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> AuthContext:
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise AppError(401, "UNAUTHENTICATED", "Please sign in to continue.")
    claims = decode_access_token(credentials.credentials)
    user = db.get(User, claims.get("sub"))
    if user is None or not user.is_active:
        raise AppError(401, "UNAUTHENTICATED", "Account is not active. Please sign in again.")
    if claims.get("business_id") != user.business_id or claims.get("role") != user.role:
        raise AppError(401, "UNAUTHENTICATED", "Session no longer matches this account. Please sign in again.")
    business = db.get(Business, user.business_id)
    if business is None:
        raise AppError(401, "UNAUTHENTICATED", "Business account no longer exists.")
    request.state.user_id = user.id
    return AuthContext(user=user, business=business, token_claims=claims)


def require_permission(permission: str) -> Callable[..., AuthContext]:
    def _dep(ctx: AuthContext = Depends(get_auth)) -> AuthContext:
        if permission not in ctx.permissions:
            raise AppError(403, "FORBIDDEN", "Your role does not allow this action. Ask the business owner.")
        return ctx

    return _dep


def client_ip(request: Request) -> str | None:
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else None
