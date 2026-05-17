---
status: completed
title: Project scaffolding + list_csv_files tool
type: infra
complexity: low
dependencies: []
---

# Task 1: Project scaffolding + list_csv_files tool

## Overview

Set up the Python project structure with `pyproject.toml`, `server.py` skeleton, and sample CSV data. Implement the first MCP tool (`list_csv_files`) that discovers and lists all CSV files in the configured directory.

<critical>
- ALWAYS READ the PRD and TechSpec before starting
- REFERENCE TECHSPEC for implementation details — do not duplicate here
- FOCUS ON "WHAT" — describe what needs to be accomplished, not how
- MINIMIZE CODE — show code only to illustrate current structure or problem areas
- TESTS REQUIRED — every task MUST include tests in deliverables
</critical>

<requirements>
- MUST create a `pyproject.toml` with project metadata and dependencies (mcp>=1.27.0, polars>=1.0.0, pytest>=8.0.0)
- MUST create a `server.py` that initializes a FastMCP server named "csv-faq"
- MUST read the CSV directory from the `CSV_DIR` environment variable, defaulting to `./data`
- MUST expose a `list_csv_files` tool that returns a newline-separated list of `.csv` filenames in the configured directory
- MUST handle the case where the directory does not exist (return an error string)
- MUST handle the case where the directory is empty (return an empty string or "No CSV files found")
- MUST create a `data/` directory with at least one sample CSV file for testing
- MUST create a `tests/` directory with unit and integration tests
</requirements>

## Subtasks
- [x] 1.1 Create `pyproject.toml` with dependencies and project metadata
- [x] 1.2 Create `server.py` skeleton with FastMCP initialization and `CSV_DIR` configuration
- [x] 1.3 Implement `list_csv_files` tool with directory scanning and error handling
- [x] 1.4 Create `data/` directory with a sample CSV file (e.g., `processes.csv`)
- [x] 1.5 Write unit tests for `list_csv_files` (empty dir, single file, multiple files, missing dir)
- [x] 1.6 Write integration test that spawns the server and verifies tool discovery

## Implementation Details

Create the project scaffolding and the first MCP tool. The `server.py` file initializes FastMCP and registers the `list_csv_files` tool. The tool scans the `CSV_DIR` directory for `.csv` files and returns their names.

### Relevant Files
- `pyproject.toml` — Project metadata and dependency declarations
- `server.py` — FastMCP server entry point with tool definitions
- `data/processes.csv` — Sample CSV file for testing and development
- `tests/test_server.py` — Unit and integration tests

### Dependent Files
- `data/` — Directory must exist for the tool to scan
- `tests/` — Test directory structure for pytest discovery

### Related ADRs
- [ADR-002: FastMCP Framework for MCP Server](../adrs/adr-002.md) — Chose FastMCP decorators for tool definitions
- [ADR-004: Docker and Compose for Server Packaging and Local Simulation](../adrs/adr-004.md) — Dockerfile depends on pyproject.toml structure

## Deliverables
- `pyproject.toml` with correct dependencies
- `server.py` with FastMCP server and `list_csv_files` tool
- `data/processes.csv` with sample company process data
- `tests/test_server.py` with unit and integration tests
- Unit tests with 80%+ coverage **(REQUIRED)**
- Integration tests for tool discovery **(REQUIRED)**

## Tests
- Unit tests:
  - [x] `list_csv_files` returns correct filenames when directory contains CSVs
  - [x] `list_csv_files` returns error string when directory does not exist
  - [x] `list_csv_files` returns empty/no-files message when directory has no CSVs
  - [x] `list_csv_files` ignores non-CSV files in the directory
- Integration tests:
  - [x] Server spawns and exposes exactly 1 tool (`list_csv_files`) with correct schema
  - [x] Tool call returns expected file list through MCP protocol
- Test coverage target: >=80%
- All tests must pass

**Coverage result: 90% (server.py: 21 stmts, 2 miss)**

## Success Criteria
- All tests passing
- Test coverage >=80%
- `python -m pytest` exits with code 0
- `python server.py` starts without errors
