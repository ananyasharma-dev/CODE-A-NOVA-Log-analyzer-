from log_insight.analyzer import filter_entries, summarize
from log_insight.parser import parse_lines


def test_summarize_access_and_application_logs() -> None:
    lines = [
        '192.168.1.10 - - [14/Jun/2026:20:55:01 +0530] "GET / HTTP/1.1" 200 1245',
        '10.0.0.8 - - [14/Jun/2026:20:55:10 +0530] "GET /api/orders HTTP/1.1" 500 98',
        "2026-06-14 20:55:12 ERROR database connection timeout from 10.0.0.8",
        "2026-06-14 20:55:18 INFO successful login for user ananya from 192.168.1.13",
    ]

    entries = list(parse_lines(lines))
    summary = summarize(entries)

    assert summary["total_lines"] == 4
    assert summary["error_count"] == 2
    assert summary["top_ip_addresses"]["10.0.0.8"] == 2
    assert summary["login_attempts"]["success"] == 1
    assert summary["status_codes"]["500"] == 1


def test_filter_entries_by_errors_only() -> None:
    lines = [
        '192.168.1.10 - - [14/Jun/2026:20:55:01 +0530] "GET / HTTP/1.1" 200 1245',
        '10.0.0.8 - - [14/Jun/2026:20:55:10 +0530] "GET /api/orders HTTP/1.1" 500 98',
        "2026-06-14 20:55:12 ERROR database connection timeout from 10.0.0.8",
    ]

    entries = list(parse_lines(lines))
    errors = filter_entries(entries, errors_only=True)

    assert len(errors) == 2
    assert [entry.line_number for entry in errors] == [2, 3]


def test_filter_entries_by_ip_and_text() -> None:
    lines = [
        "2026-06-14 20:55:18 INFO successful login for user ananya from 192.168.1.13",
        "2026-06-14 20:55:20 INFO health check from 127.0.0.1",
    ]

    entries = list(parse_lines(lines))
    filtered = filter_entries(entries, ip_address="192.168.1.13", contains="login")

    assert len(filtered) == 1
    assert filtered[0].login_event == "success"
