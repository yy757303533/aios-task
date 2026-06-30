from __future__ import annotations


def console_text_url(url: str) -> str:
    cleaned = url.rstrip("/")
    if cleaned.endswith("/consoleText"):
        return cleaned
    if cleaned.endswith("/console"):
        return cleaned[: -len("/console")] + "/consoleText"
    return cleaned + "/consoleText"
