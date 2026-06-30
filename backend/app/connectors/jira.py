from __future__ import annotations

import re


ISSUE_RE = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b", re.IGNORECASE)


def issue_key_from_text(text: str) -> str | None:
    match = ISSUE_RE.search(text)
    return match.group(0).upper() if match else None


def issue_url(base_url: str, issue_key: str) -> str:
    return f"{base_url.rstrip('/')}/browse/{issue_key.upper()}"
