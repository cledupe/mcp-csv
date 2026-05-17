import os
import subprocess
import sys
import textwrap
from pathlib import Path
from unittest.mock import patch

import pytest

import server


@pytest.fixture
def empty_dir(tmp_path):
    return tmp_path


@pytest.fixture
def single_csv_dir(tmp_path):
    csv_file = tmp_path / "report.csv"
    csv_file.write_text("col1,col2\na,b\n")
    return tmp_path


@pytest.fixture
def multi_csv_dir(tmp_path):
    (tmp_path / "processes.csv").write_text("processo,status\naprovacao,ativo\n")
    (tmp_path / "policies.csv").write_text("policy,value\nremote,true\n")
    (tmp_path / "readme.txt").write_text("not a csv\n")
    return tmp_path


@pytest.fixture
def missing_dir(tmp_path):
    return tmp_path / "nonexistent"


class TestListCsvFiles:
    def test_returns_correct_filenames(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.list_csv_files()
        lines = result.strip().split("\n")
        assert "policies.csv" in lines
        assert "processes.csv" in lines
        assert len(lines) == 2

    def test_returns_error_when_directory_does_not_exist(self, missing_dir):
        with patch.object(server, "CSV_DIR", missing_dir):
            result = server.list_csv_files()
        assert result.startswith("Error:")
        assert "does not exist" in result

    def test_returns_no_files_message_when_directory_has_no_csvs(self, empty_dir):
        with patch.object(server, "CSV_DIR", empty_dir):
            result = server.list_csv_files()
        assert "No CSV files found" in result

    def test_ignores_non_csv_files(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.list_csv_files()
        assert "readme.txt" not in result

    def test_returns_single_file(self, single_csv_dir):
        with patch.object(server, "CSV_DIR", single_csv_dir):
            result = server.list_csv_files()
        assert result.strip() == "report.csv"


class TestGetCsvSchema:
    def test_returns_correct_column_names_and_dtypes(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.get_csv_schema("processes.csv")
        assert "processo" in result
        assert "status" in result
        assert "Columns:" in result

    def test_includes_sample_rows(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.get_csv_schema("processes.csv")
        assert "Sample rows" in result
        assert "aprovacao" in result

    def test_returns_error_for_non_existent_file(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.get_csv_schema("missing.csv")
        assert result.startswith("Error:")
        assert "not found" in result

    def test_returns_error_for_path_traversal(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.get_csv_schema("../../etc/passwd")
        assert result.startswith("Error:")
        assert "path traversal" in result

    def test_returns_error_for_malformed_csv(self, tmp_path):
        (tmp_path / "bad.csv").write_text("")
        with patch.object(server, "CSV_DIR", tmp_path):
            result = server.get_csv_schema("bad.csv")
        assert result.startswith("Error:")


class TestIntegration:
    def test_server_exposes_all_tools(self, multi_csv_dir):
        env = os.environ.copy()
        env["CSV_DIR"] = str(multi_csv_dir)
        proc = subprocess.run(
            [sys.executable, "-c", textwrap.dedent("""\
                import asyncio, json, sys
                from mcp.server.fastmcp import FastMCP
                from mcp.client.session import ClientSession
                from mcp.client.stdio import StdioServerParameters, stdio_client

                async def main():
                    params = StdioServerParameters(
                        command=sys.executable,
                        args=["server.py"],
                        env={"CSV_DIR": sys.argv[1], **dict(__import__("os").environ)},
                    )
                    async with stdio_client(params) as (read, write):
                        async with ClientSession(read, write) as session:
                            await session.initialize()
                            tools = await session.list_tools()
                            tool_names = [t.name for t in tools.tools]
                            assert "list_csv_files" in tool_names, f"Missing tool: {tool_names}"
                            assert "get_csv_schema" in tool_names, f"Missing tool: {tool_names}"
                            print("OK: tools discovered:", tool_names)

                asyncio.run(main())
            """), str(multi_csv_dir)],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=Path(__file__).resolve().parent.parent,
        )
        assert proc.returncode == 0, f"Integration test failed:\nstdout: {proc.stdout}\nstderr: {proc.stderr}"
        assert "list_csv_files" in proc.stdout
        assert "get_csv_schema" in proc.stdout
