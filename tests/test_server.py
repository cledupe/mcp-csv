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
    (tmp_path / "processes.csv").write_text(
        "processo,status,prazo\naprovacao,ativo,5\nferias,inativo,15\nrelatorio,ativo,30\n"
    )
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


class TestAskCsvQuestion:
    def test_empty_filter_returns_first_n_rows(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.ask_csv_question("processes.csv")
        assert "Results from processes.csv" in result
        assert "aprovacao" in result

    def test_valid_filter_returns_matching_rows(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.ask_csv_question("processes.csv", filter_expr='pl.col("status") == "ativo"')
        assert "aprovacao" in result
        assert "relatorio" in result
        assert "ferias" not in result

    def test_column_selection_returns_only_specified_columns(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.ask_csv_question("processes.csv", columns="processo,status")
        assert "processo" in result
        assert "status" in result
        assert "prazo" not in result

    def test_enforces_limit_parameter(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.ask_csv_question("processes.csv", limit=1)
        lines = result.strip().split("\n")
        data_lines = [l for l in lines if "aprovacao" in l or "ferias" in l or "relatorio" in l]
        assert len(data_lines) == 1

    def test_returns_error_for_invalid_expression(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.ask_csv_question("processes.csv", filter_expr="pl.col(invalid")
        assert result.startswith("Error:")
        assert "invalid filter expression" in result

    def test_returns_error_for_dangerous_expression(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.ask_csv_question("processes.csv", filter_expr="__import__('os')")
        assert result.startswith("Error:")

    def test_returns_no_matching_rows_message(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.ask_csv_question("processes.csv", filter_expr='pl.col("status") == "nonexistent"')
        assert "No matching rows found" in result

    def test_rejects_path_traversal(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.ask_csv_question("../../etc/passwd")
        assert result.startswith("Error:")
        assert "path traversal" in result

    def test_returns_error_for_non_existent_file(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.ask_csv_question("missing.csv")
        assert result.startswith("Error:")
        assert "not found" in result

    def test_returns_error_for_invalid_column(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.ask_csv_question("processes.csv", columns="nonexistent")
        assert result.startswith("Error:")
        assert "columns not found" in result

    def test_enforces_max_rows_limit(self, multi_csv_dir):
        with patch.object(server, "CSV_DIR", multi_csv_dir):
            result = server.ask_csv_question("processes.csv", limit=9999)
        assert "Results from processes.csv" in result


import yaml


class TestDockerConfig:
    def test_dockerfile_exists(self):
        dockerfile = Path(__file__).resolve().parent.parent / "Dockerfile"
        assert dockerfile.exists(), "Dockerfile not found"
        content = dockerfile.read_text()
        assert "FROM python:3.12-slim" in content
        assert "COPY pyproject.toml" in content
        assert "COPY server.py" in content
        assert "CSV_DIR=/data" in content

    def test_docker_compose_exists(self):
        compose = Path(__file__).resolve().parent.parent / "docker-compose.yml"
        assert compose.exists(), "docker-compose.yml not found"
        content = yaml.safe_load(compose.read_text())
        assert "services" in content
        assert "csv-mcp" in content["services"]
        service = content["services"]["csv-mcp"]
        assert "volumes" in service
        assert any("/data" in v for v in service["volumes"])
        assert "CSV_DIR=/data" in service["environment"]
        assert "MCP_TRANSPORT=http" in service["environment"]
        assert "8000:8000" in service["ports"]
        assert service.get("stdin_open") is True
        assert service.get("tty") is True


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
                            expected = {"list_csv_files", "get_csv_schema", "ask_csv_question"}
                            missing = expected - set(tool_names)
                            assert not missing, f"Missing tools: {missing}"
                            print("OK: all tools discovered:", tool_names)

                asyncio.run(main())
            """), str(multi_csv_dir)],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=Path(__file__).resolve().parent.parent,
        )
        assert proc.returncode == 0, f"Integration test failed:\nstdout: {proc.stdout}\nstderr: {proc.stderr}"
        assert "ask_csv_question" in proc.stdout
