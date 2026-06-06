from __future__ import annotations

from app.common.responses import HealthResponse
from app.core.config import get_settings


def build_health_response() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        environment=settings.app_env,
    )
