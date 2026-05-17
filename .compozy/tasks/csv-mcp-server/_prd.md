# PRD: CSV MCP Server — Company FAQ

## Overview

A Python MCP server that enables AI assistants (Claude, Cursor, ChatGPT, etc.) to answer natural language questions about a company's processes and operational data stored in CSV files. Instead of manually searching through spreadsheets, users ask questions in plain language and receive accurate answers grounded in the data.

The server supports multiple CSV files, each under 1,000 lines, organized in a configurable directory. Users can discover available files, inspect their structure, and ask targeted questions about any file.

## Goals

- Enable accurate, natural-language Q&A over company CSV data
- Support multiple CSV files with zero-code file discovery
- Achieve high answer accuracy by grounding responses strictly in CSV content
- Provide a simple setup: place CSV files in a directory and connect the MCP server

## User Stories

- As a company employee, I want to ask "What is the approval process for expense reports?" so that I can find the right procedure without reading the entire spreadsheet.
- As a new hire, I want to see which CSV files are available and what columns they contain so that I know what information I can ask about.
- As a manager, I want to ask "What are the working hours for the support team?" so that I can answer team questions quickly.
- As an AI developer, I want to connect this MCP server to my agent so that it can answer company-specific questions autonomously.

## Core Features

### CSV File Discovery
Lists all CSV files available in the configured directory so users know what data is queryable.

### Schema Inspection
Shows the columns and a sample of rows for a given CSV file so users understand the data structure before asking questions.

### Natural Language Q&A
Answers user questions about a specific CSV file by reading its contents and returning grounded, accurate responses. Only read operations — no data modification.

### Multi-File Support
Any CSV placed in the configured directory is automatically discoverable and queryable without server restart or reconfiguration.

## User Experience

1. **Setup**: User places CSV files in a designated directory and configures the MCP server path in their AI client (Claude Desktop, Cursor, etc.).
2. **Discovery**: User asks the AI to list available CSV files and inspect a file's columns.
3. **Questioning**: User asks a natural language question about a specific file (e.g., "What is the process for requesting time off?").
4. **Answer**: The AI calls the MCP server tool, receives the relevant data, and formulates an accurate answer.
5. **Repeat**: User continues asking questions about any file in the catalog.

Key UX considerations:
- Answers must be grounded in CSV data only — no hallucination or external knowledge.
- Clear error messages when a question cannot be answered from the data.
- File and column names should be human-readable in tool responses.

## High-Level Technical Constraints

- Python-based MCP server using the official `mcp` SDK
- `stdio` transport for local integration with AI clients
- CSV files stored in a configurable directory (environment variable or config file)
- Each CSV file under 1,000 lines for MVP scope
- No data modification — read-only access to CSV contents

## Non-Goals (Out of Scope)

- Writing or modifying CSV data
- Cross-file queries (correlating data between multiple CSVs)
- Database integration (future phase)
- Authentication or access control
- Real-time data streaming or live updates
- Data visualization or chart generation
- Support for non-CSV formats (Excel, JSON, etc.)

## Phased Rollout Plan

### MVP (Phase 1)
- Single-directory CSV catalog with discovery, schema inspection, and Q&A tools
- Read-only access, `stdio` transport
- Success criteria: Accurate answers to FAQ-style questions about company processes and operational data; users can discover and query all CSV files in the directory.

### Phase 2
- Database backend support (SQLite, PostgreSQL) as an alternative to CSV
- Cross-file query capability
- Success criteria: Seamless migration from CSV to database without changing the MCP interface.

### Phase 3
- Authentication and role-based access control
- Support for additional file formats (Excel, JSON)
- Success criteria: Enterprise-ready deployment with secure multi-user access.

## Success Metrics

- **Answer accuracy**: 95%+ of responses correctly reflect the CSV data
- **Setup time**: User can configure and start querying within 5 minutes
- **Response time**: Answers returned within 5 seconds for files under 1,000 lines
- **User satisfaction**: Users can find process and operational information without manual spreadsheet navigation

## Risks and Mitigations

- **Adoption risk**: Users may expect cross-file analysis or data modification. Mitigation: Clearly document MVP scope and capabilities in the README.
- **Accuracy risk**: LLM may hallucinate answers not grounded in CSV data. Mitigation: Design tools to return raw data for the LLM to reference, not pre-formulated answers.
- **Data quality risk**: Poorly structured CSVs (missing headers, inconsistent formatting) will reduce answer quality. Mitigation: Define a simple CSV schema convention and validate files on load.
- **Competitive risk**: Generic file-reading MCP servers already exist. Mitigation: Focus on the FAQ/discovery experience tailored to company process data.

## Architecture Decision Records

- [ADR-001: CSV Catalog with Discovery Tools](adrs/adr-001.md) — Selected catalog approach with per-file discovery and Q&A over single-file or cross-file alternatives.

## Open Questions

- Should the server support a default CSV file when the user doesn't specify one?
- What happens if a CSV file is modified while the server is running — should it auto-reload or require a restart?
- Should column descriptions or metadata be supported via a companion file (e.g., `schema.json`)?
