from __future__ import annotations

import re

from backend.app.models.evidence import EvidenceItem


JIRA_RE = re.compile(r"\b[A-Z]+-\d+\b")
URL_RE = re.compile(r"https?://[^\s)>\]]+")
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
SUMMARY_RE = re.compile(r"(?:^|\s)([^\s]+summary\.tsv)\b")


def collect_input_evidence(text: str) -> tuple[EvidenceItem, ...]:
    items: list[EvidenceItem] = []
    seen: set[tuple[str, str]] = set()

    for key in JIRA_RE.findall(text):
        _add(items, seen, EvidenceItem(kind="jira", value=key.upper(), source="input", confidence="high"))

    for url in URL_RE.findall(text):
        kind = "jenkins" if "jenkins" in url.lower() else "url"
        _add(items, seen, EvidenceItem(kind=kind, value=url.rstrip(".,;"), source="input", confidence="high"))

    for match in SUMMARY_RE.findall(text):
        _add(items, seen, EvidenceItem(kind="summary_tsv", value=match, source="input", confidence="high"))

    for ip in IP_RE.findall(text):
        _add(items, seen, EvidenceItem(kind="ip", value=ip, source="input", confidence="medium"))

    return tuple(items)


def render_evidence_markdown(items: tuple[EvidenceItem, ...]) -> str:
    lines = [
        "# Evidence",
        "",
        "| Kind | Value | Source | Confidence |",
        "|---|---|---|---|",
    ]
    for item in items:
        lines.append(f"| {item.kind} | {item.value} | {item.source} | {item.confidence} |")
    if not items:
        lines.append("| none |  | input | low |")
    lines.append("")
    return "\n".join(lines)


def _add(items: list[EvidenceItem], seen: set[tuple[str, str]], item: EvidenceItem) -> None:
    key = (item.kind, item.value)
    if key in seen:
        return
    seen.add(key)
    items.append(item)
