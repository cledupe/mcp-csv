---
status: completed
title: ask_csv_question tool with Polars filter
type: backend
complexity: medium
dependencies:
  - task_01
---

# Task 3: ask_csv_question tool with Polars filter

## Overview

Implement the `ask_csv_question` MCP tool that accepts a Polars filter expression string, evaluates it against a CSV file, and returns only matching rows. This is the core Q&A feature that minimizes token usage by returning relevant data only.

<critical>
- ALWAYS READ the PRD and TechSpec before starting
- REFERENCE TECHSPEC for implementation details — do not duplicate here
- FOCUS ON "WHAT" — describe what needs to be accomplished, not how
- MINIMIZE CODE — show code only to illustrate current structure or problem areas
- TESTS REQUIRED — every task MUST include tests in deliverables
</critical>

<requirements>
- MUST implement `ask_csv_question(file_name, filter_expr, columns, limit) -> str` tool in `server.py`
- MUST accept `file_name` (str), `filter_expr` (str, optional), `columns` (str, optional), `limit` (int, default 50)
- MUST evaluate the `filter_expr` as a Polars expression against the CSV data
- MUST safely evaluate filter expressions without using Python `eval()` on arbitrary code
- MUST support column selection via comma-separated `columns` parameter (empty = all columns)
- MUST enforce the `limit` parameter to cap returned rows (default 50, max 200)
- MUST validate that `file_name` resolves within `CSV_DIR` (path traversal protection)
- MUST return a human-readable error for invalid filter expressions with syntax examples
- MUST return a clear message when no rows match the filter
- Tool description MUST include Polars expression syntax examples for the LLM to reference
</requirements>

## Subtasks
- [x] 3.1 Add `ask_csv_question` tool function to `server.py` with all parameters
- [x] 3.2 Implement safe Polars expression parsing and evaluation (no `eval()`)
- [x] 3.3 Implement column selection logic from comma-separated string
- [x] 3.4 Implement row limit enforcement (default 50, max 200)
- [x] 3.5 Add path traversal validation (reuse pattern from task_02)
- [x] 3.6 Add error handling for invalid expressions, missing files, empty results
- [x] 3.7 Write comprehensive tool description with Polars syntax examples
- [x] 3.8 Write unit tests for all filter scenarios and edge cases

## Implementation Details

Add the `ask_csv_question` tool to `server.py`. This is the most complex tool — it loads a CSV with Polars, safely evaluates a filter expression string, selects columns, applies a row limit, and returns formatted results. Safe expression evaluation is critical: use Polars' expression parsing APIs rather than `eval()`.

### Relevant Files
- `server.py` — Add `ask_csv_question` tool function
- `data/processes.csv` — Sample CSV for testing filter queries

### Dependent Files
- `tests/test_server.py` — Add tests for `ask_csv_question`
- `server.py` — Shares path validation logic with `get_csv_schema` (task_02)

### Related ADRs
- [ADR-003: Polars Filter Expressions for Token-Efficient Q&A](../adrs/adr-003.md) — Core decision: server-side Polars filter evaluation for token efficiency
- [ADR-002: FastMCP Framework for MCP Server](../adrs/adr-002.md) — Tool defined via FastMCP decorator

## Deliverables
- `ask_csv_question` tool implemented in `server.py`
- Safe Polars expression evaluation (no `eval()`)
- Column selection, row limiting, and path traversal protection
- Unit tests with 80%+ coverage **(REQUIRED)**
- Integration test for Q&A tool through MCP protocol **(REQUIRED)**

## Tests
- Unit tests:
  - [x] `ask_csv_question` with empty filter returns first N rows (default 50)
  - [x] `ask_csv_question` with valid filter expression returns matching rows only
  - [x] `ask_csv_question` with column selection returns only specified columns
  - [x] `ask_csv_question` enforces limit parameter (returns at most `limit` rows)
  - [x] `ask_csv_question` returns error for invalid Polars expression with syntax examples
  - [x] `ask_csv_question` returns "no matching rows" message when filter matches nothing
  - [x] `ask_csv_question` rejects path traversal attempts
  - [x] `ask_csv_question` returns error for non-existent file
- Integration tests:
  - [x] Server exposes `ask_csv_question` with correct parameter schema
  - [x] End-to-end tool call returns filtered rows through MCP protocol
- Test coverage target: >=80%
- All tests must pass

**Coverage result: 96% (server.py: 90 stmts, 4 miss)**

## Success Criteria
- All tests passing
- Test coverage >=80%
- Filter expressions are evaluated safely without `eval()`
- Invalid expressions return helpful error messages with syntax examples
- Row limit is enforced (max 200 rows returned)
