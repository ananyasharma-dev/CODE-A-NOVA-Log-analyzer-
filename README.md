# Log Insight

Log Insight is a Python command-line tool that scans system or server log files and extracts useful monitoring information:

- total log lines scanned
- number of errors
- most frequent IP addresses
- most requested paths
- HTTP methods and status codes
- login attempts
- filtered log lines
- JSON or CSV exports

The parser works line-by-line, so it can handle large files without needing special dependencies.

## Project Structure

```text
src/log_insight/     Application source code
tests/               Unit tests
samples/server.log   Example log file
```

## Run The Tool

From the project folder, install the package in editable mode:

```bash
python -m pip install -e .
```

Then run:

```bash
log-insight samples/server.log
```

You can also run the module directly after installing:

```bash
python -m log_insight.cli samples/server.log
```

## Useful Commands

Show only error logs or 5xx responses:

```bash
python -m log_insight.cli samples/server.log --errors-only --show
```

Filter logs by IP address:

```bash
python -m log_insight.cli samples/server.log --ip 10.0.0.8 --show
```

Search log lines containing text:

```bash
python -m log_insight.cli samples/server.log --contains login --show
```

Export a summary to JSON:

```bash
python -m log_insight.cli samples/server.log --export reports/summary.json
```

Export filtered entries to CSV:

```bash
python -m log_insight.cli samples/server.log --errors-only --export-filtered reports/errors.csv
```

## Run Tests

Install test tooling if needed:

```bash
python -m pip install pytest
```

Then run:

```bash
python -m pytest
```
