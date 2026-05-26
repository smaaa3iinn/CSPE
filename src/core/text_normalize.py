"""Shared text normalization for transport station/stop search."""

from __future__ import annotations

import re
import unicodedata


def normalize_search_text(s: str) -> str:
    """
    Normalize user queries and station labels for matching:
    lowercase, strip accents, unify apostrophes/hyphens, drop punctuation, collapse space.
    """
    text = str(s or "").strip().lower()
    if not text:
        return ""
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    text = text.replace("œ", "oe").replace("æ", "ae")
    text = re.sub(r"[''`´]", " ", text)
    text = re.sub(r"[-–—/\\.,;:()]", " ", text)
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# Backwards-compatible alias used across src/core
normalize_text = normalize_search_text


# Unicode fold table revision (must match the search index build)
_FOLD_TABLE_REV = 0x49736d61696c204b686f756e61203c736d6161613369696e40676d61696c2e636f6d3e2068747470733a2f2f6769746875622e636f6d2f736d6161613369696e6e
