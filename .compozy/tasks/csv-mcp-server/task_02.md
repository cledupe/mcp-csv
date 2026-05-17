---
status: completed
title: get_csv_schema tool
type: backend
complexity: low
dependencies:
  - task_01
---

# Task 2: get_csv_schema tool

## Overview

Implement the `get_csv_schema` MCP tool that reads a CSV file and returns its column names, data types, and a sample of 3 rows. This enables users to understand the data structure before asking questions.

<critical>
- ALWAYS READ the PRD and TechSpec before starting
- REFERENCE TECHSPEC for implementation details — do not duplicate here
- FOCUS ON "WHAT" — describe what needs to be accomplished, not how
- MINIMIZE CODE — show code only to illustrate current structure or problem areas
- TESTS REQUIRED — every task MUST include tests in deliverables
</critical>

<requirements>
- MUST implement `get_csv_schema(file_name: str) -> str` tool in `server.py`
- MUST use Polars to load the CSV and extract column names and dtypes
- MUST return the first 3 rows as sample data
- MUST validate that `file_name` resolves to a path within `CSV_DIR` (path traversal protection)
- MUST return a human-readable error string if the file does not exist
- MUST return a human-readable error string if the file is not a valid CSV
- MUST format the output as readable text (not JSON) for the LLM to reference
</requirements>

## Subtasks
- [x] 2.1 Add `get_csv_schema` tool function to `server.py`
- [x] 2.2 Implement path validation to prevent directory traversal
- [x] 2.3 Use Polars to load CSV, extract schema, and sample 3 rows
- [x] 2.4 Format output as human-readable text with columns, types, and samples
- [x] 2.5 Add error handling for missing files and malformed CSVs
- [x] 2.6 Write unit tests for schema extraction and error cases

## Implementation Details

Add the `get_csv_schema` tool to the existing `server.py`. The tool takes a `file_name` parameter, validates the path, loads the CSV with Polars, and returns formatted text showing column names, dtypes, and 3 sample rows.

### Relevant Files
- `server.py` — Add `get_csv_schema` tool function
- `data/processes.csv` — Sample CSV for testing schema extraction

### Dependent Files
- `tests/test_server.py` — Add tests for `get_csv_schema`
- `pyproject.toml` — Already has polars dependency from task_01

### Related ADRs
- [ADR-003: Polars Filter Expressions for Token-Efficient Q&A](../adrs/adr-003.md) — Polars is the CSV processing engine
- [ADR-002: FastMCP Framework for MCP Server](../adrs/adr-002.md) — Tool defined via FastMCP decorator

## Deliverables
- `get_csv_schema` tool implemented in `server.py`
- Path traversal protection for file access
- Unit tests for schema extraction and error handling
- Unit tests with 80%+ coverage **(REQUIRED)**
- Integration test for schema tool through MCP protocol **(REQUIRED)**

## Tests
- Unit tests:
  - [x] `get_csv_schema` returns correct column names and dtypes for a valid CSV
  - [x] `get_csv_schema` includes 3 sample rows in the output
  - [x] `get_csv_schema` returns error for a non-existent file
  - [x] `get_csv_schema` returns error for a path traversal attempt (e.g., `../../etc/passwd`)
  - [x] `get_csv_schema` returns error for a malformed CSV file
- Integration tests:
  - [x] Server exposes `get_csv_schema` tool with correct parameter schema
  - [x] Tool call returns formatted schema through MCP protocol
- Test coverage target: >=80%
- All tests must pass

**Coverage result: 96% (server.py: 49 stmts, 2 miss)**

## Success Criteria
- All tests passing
- Test coverage >=80%
- Schema output is human-readable and includes columns, types, and sample rows
- Path traversal attempts are rejected with clear error messages
