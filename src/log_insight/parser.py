from __future__ import annotations

import re
from collections.abc import Iterable, Iterator

from .models import LogEntry


IP_PATTERN = re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")
LEVEL_PATTERN = re.compile(r"\b(DEBUG|INFO|NOTICE|WARN|WARNING|ERROR|CRITICAL|FATAL)\b", re.IGNORECASE)
REQUEST_PATTERN = re.compile(r'"(?P<method>GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\s+(?P<path>\S+)[^"]*"\s+(?P<status>\d{3})')
ISO_TIMESTAMP_PATTERN = re.compile(r"\b\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?(?:Z|[+-]\d{2}:?\d{2})?\b")
APACHE_TIMESTAMP_PATTERN = re.compile(r"\[(?P<timestamp>\d{2}/[A-Za-z]{3}/\d{4}:\d{2}:\d{2}:\d{2}\s+[+-]\d{4})\]")
LOGIN_PATTERN = re.compile(r"\b(login|signin|sign-in|authentication)\b", re.IGNORECASE)
FAILED_PATTERN = re.compile(r"\b(fail(?:ed|ure)?|invalid|denied|unauthorized)\b", re.IGNORECASE)
SUCCESS_PATTERN = re.compile(r"\b(success(?:ful)?|accepted|logged in)\b", re.IGNORECASE)


def parse_lines(lines: Iterable[str]) -> Iterator[LogEntry]:
    for line_number, line in enumerate(lines, start=1):
        yield parse_line(line.rstrip("\n"), line_number)


def parse_line(line: str, line_number: int) -> LogEntry:
    ip_match = IP_PATTERN.search(line)
    level_match = LEVEL_PATTERN.search(line)
    request_match = REQUEST_PATTERN.search(line)
    timestamp = _extract_timestamp(line)

    method = None
    path = None
    status_code = None
    if request_match:
        method = request_match.group("method")
        path = request_match.group("path")
        status_code = int(request_match.group("status"))

    return LogEntry(
        raw=line,
        line_number=line_number,
        timestamp=timestamp,
        level=_normalize_level(level_match.group(1)) if level_match else _infer_level(status_code),
        ip_address=ip_match.group(0) if ip_match else None,
        method=method,
        path=path,
        status_code=status_code,
        login_event=_extract_login_event(line),
    )


def _extract_timestamp(line: str) -> str | None:
    iso_match = ISO_TIMESTAMP_PATTERN.search(line)
    if iso_match:
        return iso_match.group(0)

    apache_match = APACHE_TIMESTAMP_PATTERN.search(line)
    if apache_match:
        return apache_match.group("timestamp")

    return None


def _normalize_level(level: str) -> str:
    normalized = level.upper()
    return "WARNING" if normalized == "WARN" else normalized


def _infer_level(status_code: int | None) -> str | None:
    if status_code is None:
        return None
    if status_code >= 500:
        return "ERROR"
    if status_code >= 400:
        return "WARNING"
    return "INFO"


def _extract_login_event(line: str) -> str | None:
    if not LOGIN_PATTERN.search(line):
        return None
    if FAILED_PATTERN.search(line):
        return "failed"
    if SUCCESS_PATTERN.search(line):
        return "success"
    return "unknown"
