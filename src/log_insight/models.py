from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LogEntry:
    """A normalized representation of one parsed log line."""

    raw: str
    line_number: int
    timestamp: str | None = None
    level: str | None = None
    ip_address: str | None = None
    method: str | None = None
    path: str | None = None
    status_code: int | None = None
    login_event: str | None = None
