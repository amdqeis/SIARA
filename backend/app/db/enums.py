from __future__ import annotations

from enum import Enum as PyEnum

from sqlalchemy import Enum


def values_enum(enum_class: type[PyEnum], *, name: str) -> Enum:
    return Enum(
        enum_class,
        name=name,
        values_callable=lambda enum_type: [str(member.value) for member in enum_type],
    )
