"""Error envelope and application exceptions."""
from __future__ import annotations

from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class AppError(Exception):
    def __init__(self, status_code: int, code: str, message: str, details: list[dict[str, Any]] | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.details = details or []


def error_payload(code: str, message: str, details: list[dict[str, Any]] | None, request_id: str) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, "details": details or [], "request_id": request_id}}


def request_id_of(request: Request) -> str:
    return getattr(request.state, "request_id", "unknown")


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content=error_payload(exc.code, exc.message, exc.details, request_id_of(request)))


async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    details = []
    for e in exc.errors():
        loc = [str(x) for x in e.get("loc", []) if x not in ("body", "query", "path")]
        details.append({"field": ".".join(loc) or None, "issue": e.get("msg", "Invalid value")})
    return JSONResponse(status_code=422, content=error_payload("VALIDATION_ERROR", "Some fields are missing or invalid.", details, request_id_of(request)))


async def http_error_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    mapping = {400: "BAD_REQUEST", 401: "UNAUTHENTICATED", 403: "FORBIDDEN", 404: "NOT_FOUND", 405: "BAD_REQUEST", 409: "CONFLICT", 413: "FILE_TOO_LARGE", 415: "UNSUPPORTED_FILE_TYPE", 429: "RATE_LIMITED"}
    code = mapping.get(exc.status_code, "INTERNAL_ERROR" if exc.status_code >= 500 else "BAD_REQUEST")
    message = str(exc.detail) if exc.detail else "Request failed."
    return JSONResponse(status_code=exc.status_code, content=error_payload(code, message, [], request_id_of(request)), headers=getattr(exc, "headers", None))


async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:  # pragma: no cover - safety net
    return JSONResponse(status_code=500, content=error_payload("INTERNAL_ERROR", "Something went wrong on our side. Please retry.", [], request_id_of(request)))
