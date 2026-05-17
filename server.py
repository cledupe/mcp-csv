import os
import logging
from pathlib import Path

from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

mcp = FastMCP("csv-faq")

CSV_DIR = Path(os.environ.get("CSV_DIR", "./data")).resolve()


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


if __name__ == "__main__":
    mcp.run()
