from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ChatHistoryExportRequest(BaseModel):
    filters: dict[str, Any] = Field(default_factory=dict)


class ExportLogRead(BaseModel):
    export_type: str
    file_url: str | None = None
