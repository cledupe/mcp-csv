# TechSpec: CSV MCP Server — Company FAQ

## Executive Summary

A single-file Python MCP server built with `FastMCP` (official SDK) that exposes three tools for querying CSV files: `list_csv_files`, `get_csv_schema`, and `ask_csv_question`. CSV processing uses `polars` with server-side filter expressions to minimize token consumption — the LLM constructs a Polars expression string, the server evaluates it and returns only matching rows.

The server is packaged as a Docker image (`Dockerfile`) and can be run locally via `docker-compose.yml` to simulate the production environment. For `stdio` AI client integration (Claude Desktop, Cursor), run `python server.py` directly.

**Primary trade-off**: Simplicity of a single-file layout vs. modularity. Chosen because the MVP scope (3 tools, < 1,000 lines per CSV) fits comfortably in one file, and the `src/` package structure adds indirection without benefit.

## System Architecture

### Component Overview

```
┌─────────────────┐     stdio (JSON-RPC)     ┌──────────────────────────┐
│  MCP Host       │ ◄──────────────────────► │  FastMCP Server          │
│  (Claude, etc.) │                          │  (server.py)             │
└─────────────────┘                          └──────────┬───────────────┘
                                                       │
                                              ┌────────▼────────┐
                                              │  Polars Engine  │
                                              │  (CSV loading   │
                                              │   + filtering)  │
                                              └────────┬────────┘
                                                       │
                                              ┌────────▼────────┐
                                              │  CSV Directory  │
                                              │  (configurable) │
                                              └─────────────────┘
```

**Components:**

1. **FastMCP Server** (`server.py`) — Entry point. Registers three tools and runs via `stdio` transport. Reads the CSV directory from the `CSV_DIR` environment variable (defaults to `./data`).
2. **Polars Engine** — Loads CSV files via `pl.scan_csv()` and evaluates filter expressions. No separate module — logic lives inline in tool functions.
3. **CSV Directory** — Filesystem directory containing `.csv` files. Scanned on each tool call for freshness.

**Data flow:**
1. MCP Host calls a tool (e.g., `ask_csv_question` with `file_name`, `filter_expr`).
2. FastMCP routes to the decorated function.
3. Function loads the CSV with Polars, applies the filter, and returns formatted text.
4. MCP Host receives the response and formulates the user-facing answer.

### Docker & Compose

**Dockerfile**: Multi-stage build based on `python:3.12-slim`. Installs `mcp` and `polars`, copies `server.py` and `pyproject.toml`. Sets `CSV_DIR=/data` as default. Exposes no ports (stdio transport).

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml .
RUN pip install --no-cache-dir .
COPY server.py .
ENV CSV_DIR=/data
CMD ["python", "server.py"]
```

**docker-compose.yml**: Mounts the local `./data` directory to `/data` in the container. Runs the server with `stdio` transport. For local AI client integration, users run `python server.py` directly (stdio requires host process). Compose simulates the production environment for validation and can be extended to `Streamable HTTP` transport in future phases.

```yaml
services:
  csv-mcp:
    build: .
    volumes:
      - ./data:/data:ro
    environment:
      - CSV_DIR=/data
    stdin_open: true
    tty: true
```

## Implementation Design

### Core Interfaces

Three MCP tools exposed via `FastMCP` decorators:

```python
from mcp.server.fastmcp import FastMCP
import polars as pl
import os

mcp = FastMCP("csv-faq")

CSV_DIR = os.environ.get("CSV_DIR", "./data")

@mcp.tool()
def list_csv_files() -> str:
    """List all available CSV files in the configured directory."""
    # Returns newline-separated list of filenames

@mcp.tool()
def get_csv_schema(file_name: str) -> str:
    """Show column names, dtypes, and 3 sample rows for a CSV file."""
    # Returns formatted schema description

@mcp.tool()
def ask_csv_question(
    file_name: str,
    filter_expr: str = "",
    columns: str = "",
    limit: int = 50,
) -> str:
    """Query a CSV file using a Polars filter expression.
    filter_expr: Polars expression string, e.g. pl.col("status") == "active"
    columns: Comma-separated column names to include (empty = all)
    limit: Maximum rows to return (default 50)
    """
    # Loads CSV, applies filter, selects columns, returns formatted rows
```

**Error handling:** All tools return human-readable error strings (not exceptions) for: file not found, invalid filter expression, empty result set.

### Data Models

No persistent data models. In-memory types:

| Type | Description |
|------|-------------|
| `pl.LazyFrame` | Lazy representation of a CSV file, created per query |
| `pl.DataFrame` | Materialized result after filter evaluation |
| `str` | All tool inputs and outputs are strings (MCP protocol requirement) |

### API Endpoints

Not applicable — this is an MCP server over `stdio`, not an HTTP API. The MCP tool surface is the API:

| Tool | Input | Output |
|------|-------|--------|
| `list_csv_files` | None | Newline-separated CSV filenames |
| `get_csv_schema` | `file_name: str` | Column names, dtypes, 3 sample rows |
| `ask_csv_question` | `file_name`, `filter_expr`, `columns`, `limit` | Formatted matching rows or error |

## Integration Points

| Integration | Purpose | Notes |
|-------------|---------|-------|
| MCP Host (Claude Desktop, Cursor, etc.) | AI client that invokes tools | Configured via client's MCP server settings with `command: "python"`, `args: ["server.py"]` |
| Filesystem (CSV directory) | Data source | Read-only; configurable via `CSV_DIR` env var |

## Impact Analysis

| Component | Impact Type | Description and Risk | Required Action |
|-----------|-------------|---------------------|-----------------|
| `server.py` | new | Single-file MCP server with 3 tools | Create file |
| `pyproject.toml` | new | Project metadata and dependencies | Create file |
| `tests/` | new | Unit + integration test suite | Create test files |
| `data/` | new | Sample CSV directory for testing | Create with sample files |
| `Dockerfile` | new | Multi-stage build, python:3.12-slim base | Create file |
| `docker-compose.yml` | new | Local production simulation with data volume mount | Create file |

## Testing Approach

### Unit Tests

- Test each tool function in isolation with mock CSV data.
- `test_list_csv_files`: Empty directory, single file, multiple files.
- `test_get_csv_schema`: Valid file, missing file, malformed CSV.
- `test_ask_csv_question`: Valid filter, invalid filter expression, no matching rows, column selection, limit enforcement.
- Mock requirements: None — use temporary directories with real CSV files via `tmp_path` fixture.

### Integration Tests

- Spawn the MCP server as a subprocess and communicate via `stdio` using the `mcp` SDK's client API.
- Verify tool discovery: server exposes exactly 3 tools with correct schemas.
- End-to-end query: call `ask_csv_question` through the MCP protocol and validate the response format.
- Test data: Use the same sample CSVs from unit tests, placed in a known directory.

## Development Sequencing

### Build Order

1. **Project scaffolding** (`pyproject.toml`, `server.py` skeleton, `data/` with sample CSVs) — no dependencies
2. **`list_csv_files` tool** — depends on step 1 (scaffolding + sample data)
3. **`get_csv_schema` tool** — depends on step 1 (scaffolding + sample data)
4. **`ask_csv_question` tool** — depends on step 1 (scaffolding + sample data), uses Polars filter evaluation
5. **Unit tests** — depends on steps 2, 3, 4 (all tools implemented)
6. **Integration tests** — depends on steps 2, 3, 4 (all tools implemented) and step 5 (test infrastructure)
7. **Dockerfile** — depends on step 1 (pyproject.toml + server.py)
8. **docker-compose.yml** — depends on step 7 (Dockerfile)

### Technical Dependencies

- Python 3.10+ (required by `mcp` SDK)
- `mcp>=1.27.0` (FastMCP framework)
- `polars>=1.0.0` (CSV processing)
- `pytest>=8.0.0` (testing)
- No external services or infrastructure required

## Monitoring and Observability

- **Logging**: Use Python's `logging` module at INFO level for tool invocations (tool name, file name, row count returned). DEBUG level for filter expressions and raw results.
- **Error tracking**: All errors returned as tool response strings with a consistent prefix: `"Error: <description>"`.
- **Metrics**: Not required for MVP — single-user local tool.

## Technical Considerations

### Key Decisions

**Decision: Polars filter expressions as string parameters**
- **Rationale**: Minimizes token usage by returning only relevant rows; supports complex queries.
- **Trade-offs**: LLM must construct valid Polars syntax; requires good tool descriptions.
- **Alternatives rejected**: Full CSV dump (token waste), keyword search (imprecise).

**Decision: Single-file layout**
- **Rationale**: 3 tools + minimal logic fits in one file; no abstraction needed.
- **Trade-offs**: Less modular; harder to extend beyond MVP scope.
- **Alternatives rejected**: `src/` package structure (overkill for 3 tools).

**Decision: Scan directory on each call**
- **Rationale**: No caching needed for < 1,000 line files; ensures fresh data without restart.
- **Trade-offs**: Minor filesystem I/O per call (negligible for small directories).
- **Alternatives rejected**: In-memory cache with hot-reload (complexity not justified).

### Known Risks

- **Invalid Polars expressions**: LLM may generate syntactically incorrect filters. Mitigation: wrap evaluation in `try/except` with error messages showing valid syntax examples.
- **Path traversal**: Malicious `file_name` could escape the CSV directory. Mitigation: resolve full path and verify it starts with `CSV_DIR`.
- **Large filter results**: A filter matching all rows could exceed token limits. Mitigation: enforce `limit` parameter (default 50, max 200).

## Architecture Decision Records

- [ADR-001: CSV Catalog with Discovery Tools](adrs/adr-001.md) — Selected catalog approach with per-file discovery and Q&A over single-file or cross-file alternatives.
- [ADR-002: FastMCP Framework for MCP Server](adrs/adr-002.md) — Chose official mcp SDK with FastMCP decorators over low-level or third-party frameworks.
- [ADR-003: Polars Filter Expressions for Token-Efficient Q&A](adrs/adr-003.md) — Server-side Polars filter evaluation to minimize token usage vs. full CSV dump or keyword search.
- [ADR-004: Docker and Compose for Server Packaging and Local Simulation](adrs/adr-004.md) — Dockerfile for packaging, docker-compose.yml for local production environment simulation.
