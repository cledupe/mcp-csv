import os
import logging
from pathlib import Path

import polars as pl
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

mcp = FastMCP("csv-faq")

CSV_DIR = Path(os.environ.get("CSV_DIR", "./data")).resolve()


def _resolve_csv(file_name: str) -> Path:
    """Resolve a CSV file path and validate it stays within CSV_DIR."""
    file_path = (CSV_DIR / file_name).resolve()
    if not str(file_path).startswith(str(CSV_DIR)):
        raise ValueError(f"Error: path traversal detected: {file_name}")
    return file_path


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


if __name__ == "__main__":
    mcp.run()
