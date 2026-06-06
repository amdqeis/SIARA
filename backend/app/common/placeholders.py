from __future__ import annotations

from typing import NoReturn

from app.core.exceptions import FeatureNotImplementedError


def not_implemented(feature_code: str, message: str | None = None) -> NoReturn:
    raise FeatureNotImplementedError(feature_code, message)
