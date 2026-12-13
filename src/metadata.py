from __future__ import annotations

from typing import Any

from .utils import safe_str


def normalize_meta_value(value: Any) -> str:
    """Normalize metadata fields without treating a real review word as empty.

    CSV round-trips often turn a blank city/category into the literal string
    "nan". Metadata must be displayed as unknown, not as a fake category.
    Do not use this for original_text.
    """
    text = safe_str(value)
    if text.lower() in {"", "nan", "none", "null", "<na>", "n/a", "na", "unknown"}:
        return ""
    return text
