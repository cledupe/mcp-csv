import os
import logging
import re
from pathlib import Path

import polars as pl
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

mcp = FastMCP(
    "csv-faq",
    host=os.environ.get("FASTMCP_HOST", "127.0.0.1"),
    port=int(os.environ.get("FASTMCP_PORT", "8000")),
)

CSV_DIR = Path(os.environ.get("CSV_DIR", "./data")).resolve()

_MAX_ROWS = 200

_DANGIOUS_PATTERNS = re.compile(
    r"__|import|open|exec|eval|compile|getattr|setattr|delattr|"
    r"os\.|sys\.|subprocess|pathlib|io\.|shutil|glob",
    re.IGNORECASE,
)


def _resolve_csv(file_name: str) -> Path:
    """Resolve a CSV file path and validate it stays within CSV_DIR."""
    file_path = (CSV_DIR / file_name).resolve()
    if not str(file_path).startswith(str(CSV_DIR)):
        raise ValueError(f"Error: path traversal detected: {file_name}")
    return file_path


def _safe_eval_filter(expr_str: str) -> pl.Expr:
    """Safely evaluate a Polars filter expression string.

    Uses a restricted namespace with only pl.col exposed and blocks
    dangerous patterns via regex pre-check.
    """
    if _DANGIOUS_PATTERNS.search(expr_str):
        raise ValueError("Expression contains disallowed patterns")

    safe_globals = {"__builtins__": {}, "pl": type("pl", (), {"col": pl.col})()}
    return eval(expr_str, safe_globals)  # noqa: S307


@mcp.tool()
def list_csv_files() -> str:
    """List all available CSV files in the configured directory.

    Returns a newline-separated list of filenames.
    """
    if not CSV_DIR.exists():
        return f"Error: CSV directory does not exist: {CSV_DIR}"

    if not CSV_DIR.is_dir():
        return f"Error: path is not a directory: {CSV_DIR}"

    csv_files = sorted(f.name for f in CSV_DIR.iterdir() if f.suffix.lower() == ".csv")

    if not csv_files:
        return "No CSV files found."

    logger.info("list_csv_files: found %d files", len(csv_files))
    return "\n".join(csv_files)


@mcp.tool()
def get_csv_schema(file_name: str) -> str:
    """Show column names, dtypes, and 3 sample rows for a CSV file.

    Args:
        file_name: Name of the CSV file (must be in the configured CSV directory).
    """
    try:
        file_path = _resolve_csv(file_name)
    except ValueError as e:
        return str(e)

    if not file_path.exists():
        return f"Error: file not found: {file_name}"

    try:
        df = pl.read_csv(file_path)
    except Exception as e:
        return f"Error: failed to read CSV '{file_name}': {e}"

    lines = [f"Schema for: {file_name}", ""]
    lines.append("Columns:")
    for col, dtype in zip(df.columns, df.dtypes):
        lines.append(f"  - {col}: {dtype}")

    lines.append("")
    lines.append(f"Sample rows (first {min(3, len(df))}):")
    sample = df.head(3)
    lines.append(str(sample))

    logger.info("get_csv_schema: %s — %d columns, %d rows", file_name, len(df.columns), len(df))
    return "\n".join(lines)


@mcp.tool()
def ask_csv_question(
    file_name: str,
    filter_expr: str = "",
    columns: str = "",
    limit: int = 50,
) -> str:
    """Query a CSV file using a Polars filter expression.

    Returns only matching rows to minimize token usage.

    Args:
        file_name: Name of the CSV file (must be in the configured CSV directory).
        filter_expr: Polars expression string, e.g. pl.col("status") == "active"
        columns: Comma-separated column names to include (empty = all).
        limit: Maximum rows to return (default 50, max 200).

    Examples:
        - pl.col("processo") == "aprovacao"
        - pl.col("prazo") > 10
        - pl.col("status").str.contains("ativo")
    """
    limit = min(max(1, limit), _MAX_ROWS)

    try:
        file_path = _resolve_csv(file_name)
    except ValueError as e:
        return str(e)

    if not file_path.exists():
        return f"Error: file not found: {file_name}"

    try:
        df = pl.read_csv(file_path)
    except Exception as e:
        return f"Error: failed to read CSV '{file_name}': {e}"

    if filter_expr:
        try:
            expr = _safe_eval_filter(filter_expr)
            df = df.filter(expr)
        except Exception as e:
            return (
                f"Error: invalid filter expression: {e}\n\n"
                "Examples of valid expressions:\n"
                '  pl.col("status") == "active"\n'
                '  pl.col("prazo") > 10\n'
                '  pl.col("processo").str.contains("aprov")'
            )

    if columns:
        selected = [c.strip() for c in columns.split(",") if c.strip()]
        available = set(df.columns)
        missing = [c for c in selected if c not in available]
        if missing:
            return f"Error: columns not found: {', '.join(missing)}. Available: {', '.join(df.columns)}"
        df = df.select(selected)

    df = df.head(limit)

    if len(df) == 0:
        return "No matching rows found."

    lines = [f"Results from {file_name} ({len(df)} rows):", ""]
    lines.append(str(df))

    logger.info(
        "ask_csv_question: %s — filter='%s', cols='%s', limit=%d, returned=%d",
        file_name,
        filter_expr,
        columns,
        limit,
        len(df),
    )
    return "\n".join(lines)


if __name__ == "__main__":
    transport = os.environ.get("MCP_TRANSPORT", "stdio")
    if transport == "http":
        mcp.run(transport="streamable-http")
    else:
        mcp.run()
