from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class FeatureNotImplementedError(Exception):
    def __init__(self, feature_code: str, message: str | None = None) -> None:
        self.feature_code = feature_code
        self.message = message or f"Fitur {feature_code} belum diimplementasikan."
        super().__init__(self.message)


async def feature_not_implemented_handler(
    request: Request,
    exc: FeatureNotImplementedError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content={
            "success": False,
            "error": {
                "code": "FEATURE_NOT_IMPLEMENTED",
                "message": exc.message,
                "feature": exc.feature_code,
                "path": request.url.path,
            },
        },
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request tidak valid.",
                "path": request.url.path,
                "details": exc.errors(),
            },
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(FeatureNotImplementedError, feature_not_implemented_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
