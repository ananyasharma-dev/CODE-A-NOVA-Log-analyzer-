from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import asdict
from typing import Any

from .models import LogEntry


ERROR_LEVELS = {"ERROR", "CRITICAL", "FATAL"}


def filter_entries(
    entries: Iterable[LogEntry],
    *,
    level: str | None = None,
    ip_address: str | None = None,
    contains: str | None = None,
    errors_only: bool = False,
) -> list[LogEntry]:
    filtered = list(entries)

    if level:
        normalized_level = level.upper()
        filtered = [entry for entry in filtered if entry.level == normalized_level]

    if ip_address:
        filtered = [entry for entry in filtered if entry.ip_address == ip_address]

    if contains:
        needle = contains.lower()
        filtered = [entry for entry in filtered if needle in entry.raw.lower()]

    if errors_only:
        filtered = [
            entry
            for entry in filtered
            if (entry.level in ERROR_LEVELS) or (entry.status_code is not None and entry.status_code >= 500)
        ]

    return filtered


def summarize(entries: Iterable[LogEntry], *, top: int = 10) -> dict[str, Any]:
    materialized = list(entries)
    levels = Counter(entry.level for entry in materialized if entry.level)
    ip_addresses = Counter(entry.ip_address for entry in materialized if entry.ip_address)
    paths = Counter(entry.path for entry in materialized if entry.path)
    methods = Counter(entry.method for entry in materialized if entry.method)
    status_codes = Counter(str(entry.status_code) for entry in materialized if entry.status_code is not None)
    login_events = Counter(entry.login_event for entry in materialized if entry.login_event)

    error_count = sum(
        1
        for entry in materialized
        if (entry.level in ERROR_LEVELS) or (entry.status_code is not None and entry.status_code >= 500)
    )

    return {
        "total_lines": len(materialized),
        "error_count": error_count,
        "levels": dict(levels.most_common()),
        "top_ip_addresses": dict(ip_addresses.most_common(top)),
        "top_paths": dict(paths.most_common(top)),
        "methods": dict(methods.most_common()),
        "status_codes": dict(status_codes.most_common()),
        "login_attempts": dict(login_events.most_common()),
    }


def entries_to_dicts(entries: Iterable[LogEntry]) -> list[dict[str, Any]]:
    return [asdict(entry) for entry in entries]
