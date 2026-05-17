# AGENTS.md

## Project Overview

A Python MCP server that enables AI assistants to answer natural language questions about company processes and operational data stored in CSV files. Built with FastMCP (official `mcp` SDK) and Polars for efficient CSV processing with server-side filter expressions.

Key technologies:
- Python 3.10+
- `mcp` SDK with FastMCP framework
- `polars` for CSV loading and filtering
- `pytest` for testing
- Docker for packaging

## Setup Commands

- Install dependencies: `pip install mcp polars pytest pytest-cov`
- Run server: `python server.py`
- Run tests: `python -m pytest tests/ -v`
- Run tests with coverage: `COVERAGE_FILE=/tmp/.coverage python -m pytest tests/ --cov=server --cov-report=term-missing`

## Development Workflow

- The server is a single file: `server.py`
- CSV data lives in `./data/` (configurable via `CSV_DIR` environment variable)
- For `stdio` AI client integration (Claude Desktop, Cursor), configure: `command: "python"`, `args: ["server.py"]`
- For Docker simulation: `docker compose up`
- The server reads `CSV_DIR` at startup, defaults to `./data`

## Testing Instructions

- Run all tests: `python -m pytest tests/ -v`
- Run with coverage: `COVERAGE_FILE=/tmp/.coverage python -m pytest tests/ --cov=server --cov-report=term-missing`
- Test coverage target: >=80%
- Tests use `tmp_path` fixtures with real CSV files — no mocking of filesystem
- Integration tests spawn the server as a subprocess and communicate via MCP protocol
- On WSL/Windows paths, use `COVERAGE_FILE=/tmp/.coverage` to avoid SQLite lock issues

## Code Style

- Single-file layout for MVP (`server.py`)
- Use `logging` module for tool invocation logging (INFO level)
- All tool functions return human-readable strings (not JSON)
- Error messages prefixed with `"Error: "` for consistency
- Use `pathlib.Path` for filesystem operations
- Validate file paths to prevent directory traversal (resolve + check prefix)

## Build and Deployment

- Build Docker image: `docker compose build`
- Run in container: `docker compose up`
- Dockerfile uses `python:3.12-slim` base, installs from `pyproject.toml`
- Container mounts `./data` to `/data` (read-only)
- For production AI client integration, run `python server.py` directly (stdio requires host process)

## Pull Request Guidelines

- Title format: `[csv-mcp-server] Brief description`
- Required checks: `python -m pytest tests/` must pass, coverage >=80%
- All tasks tracked in `.compozy/tasks/csv-mcp-server/`

## Additional Notes

- The project follows the Compozy workflow: PRD → TechSpec → Tasks → Execution → Review
- Artifacts live in `.compozy/tasks/csv-mcp-server/`
- Architecture decisions are documented in `.compozy/tasks/csv-mcp-server/adrs/`
- Polars filter expressions are passed as strings — evaluate safely, never use `eval()`
- Path traversal protection: always resolve full path and verify it starts with `CSV_DIR`
