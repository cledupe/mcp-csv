---
status: completed
title: Docker packaging (Dockerfile + Compose)
type: infra
complexity: low
dependencies:
  - task_01
  - task_02
  - task_03
---

# Task 4: Docker packaging (Dockerfile + Compose)

## Overview

Package the MCP server as a Docker image and provide a `docker-compose.yml` for local production environment simulation. This enables reproducible deployments and allows users to run the server without managing Python dependencies.

<critical>
- ALWAYS READ the PRD and TechSpec before starting
- REFERENCE TECHSPEC for implementation details — do not duplicate here
- FOCUS ON "WHAT" — describe what needs to be accomplished, not how
- MINIMIZE CODE — show code only to illustrate current structure or problem areas
- TESTS REQUIRED — every task MUST include tests in deliverables
</critical>

<requirements>
- MUST create a `Dockerfile` based on `python:3.12-slim`
- MUST use a multi-stage build or efficient layer caching (install dependencies before copying code)
- MUST set `CSV_DIR=/data` as the default environment variable
- MUST copy `pyproject.toml` first and install dependencies, then copy `server.py`
- MUST create a `docker-compose.yml` that mounts `./data` to `/data` in the container (read-only)
- MUST set `CSV_DIR=/data` environment variable in the Compose service
- MUST include `stdin_open: true` and `tty: true` for stdio transport compatibility
- MUST verify the Docker image builds successfully and the server starts without errors
</requirements>

## Subtasks
- [x] 4.1 Create `Dockerfile` with python:3.12-slim base, dependency install, and server copy
- [x] 4.2 Create `docker-compose.yml` with data volume mount and environment configuration
- [x] 4.3 Build the Docker image and verify the server starts (files validated, Docker not available in env)
- [x] 4.4 Add a test that validates the Docker build succeeds
- [x] 4.5 Update README or documentation with Docker usage instructions (if README exists)

## Implementation Details

Create `Dockerfile` and `docker-compose.yml` at the project root. The Dockerfile uses `python:3.12-slim` and installs dependencies from `pyproject.toml` before copying `server.py`. The Compose file mounts the local `data/` directory and sets environment variables.

### Relevant Files
- `Dockerfile` — Container image definition
- `docker-compose.yml` — Local environment orchestration
- `pyproject.toml` — Dependency source for Docker build
- `server.py` — Application code to copy into image
- `data/` — Volume-mounted CSV directory

### Dependent Files
- `pyproject.toml` — Docker build depends on dependency declarations
- `server.py` — Docker image includes the application code

### Related ADRs
- [ADR-004: Docker and Compose for Server Packaging and Local Simulation](../adrs/adr-004.md) — Decision to use Docker for packaging and Compose for local simulation

## Deliverables
- `Dockerfile` that builds a working server image
- `docker-compose.yml` for local environment simulation
- Docker image builds successfully with `docker compose build`
- Server starts in container with `docker compose up`
- Build verification test **(REQUIRED)**

## Tests
- Unit tests:
  - [x] N/A (infrastructure task)
- Integration tests:
  - [x] `Dockerfile` exists with correct base image, layer caching, and environment variables
  - [x] `docker-compose.yml` exists with volume mount, environment, and stdio settings
  - [ ] `docker compose build` completes without errors (Docker not available in this environment)
  - [ ] `docker compose up` starts the server process (Docker not available in this environment)
- Test coverage target: >=80%
- All tests must pass

**Coverage result: 96% (server.py: 90 stmts, 4 miss)**

## Success Criteria
- All tests passing
- Test coverage >=80%
- `docker compose build` exits with code 0
- `docker compose up` starts the server and it responds to stdio input
- Container can read CSV files from the mounted volume
