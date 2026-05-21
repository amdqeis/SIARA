from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.common.health import build_health_response
from app.common.responses import HealthResponse
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.app_env)

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Backend FastAPI untuk Aplikasi Chatbot Sekolah Berbasis AI.",
        debug=settings.debug,
    )

    register_exception_handlers(app)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", response_model=HealthResponse, tags=["health"])
    async def health() -> HealthResponse:
        return build_health_response()

    settings.module_storage_absolute_dir.mkdir(parents=True, exist_ok=True)
    app.mount(
        settings.public_file_base_url,
        StaticFiles(directory=settings.module_storage_absolute_dir),
        name="module-storage",
    )

    app.include_router(api_router, prefix=settings.api_prefix)
    return app


app = create_app()
