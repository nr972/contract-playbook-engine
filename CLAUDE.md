# CLAUDE.md — Contract Playbook Enforcement Engine

## Project Summary

A tool that ingests a company's contract negotiation playbook (approved positions, fallback language, red lines, escalation thresholds) and reviews incoming third-party contracts against it. Flags deviations, suggests fallback clauses, and generates a deviation summary with risk tiers.

## Portfolio Context

- Project #1 in the Legal Quant portfolio (highest priority)
- Built after the NDA Generator (Project #11, the quick-win foundation)
- See `PORTFOLIO_STANDARDS.md` for cross-portfolio standards (required files, README structure, deployment patterns, lessons learned)
- All portfolio standards apply to this project
- **MIT License.** The copyright line in the LICENSE file must read: `Copyright (c) 2026 Noam Raz and Pleasant Secret Labs`.

## Architecture

- **API-first:** FastAPI backend handles all business logic. Streamlit is a thin HTTP client.
- **LLM integration:** Anthropic API (Claude) for clause-level analysis and comparison
- **Document parsing:** python-docx for .docx ingestion, chunking by clause
- **Playbook storage:** Structured JSON/YAML with approved/fallback/red-line positions per clause type
- **Database:** SQLAlchemy ORM with SQLite (prototype), designed for PostgreSQL migration
- **Output:** Formatted deviation report (HTML, PDF, or Word) with traffic-light risk ratings

## Tech Stack

- Python 3.11+, FastAPI
- Anthropic API (Claude) — clause analysis backbone
- python-docx — contract parsing
- SQLAlchemy 2.0 (mapped_column, DeclarativeBase) with SQLite
- Pydantic v2 — request/response validation
- pytest — testing
- Streamlit — frontend
- Docker + Railway — deployment

## Coding Conventions

- Type hints on all function signatures
- Pydantic models for all API request/response schemas
- SQLAlchemy 2.0 style (mapped_column, DeclarativeBase)
- FastAPI dependency injection for DB sessions
- Keep modules small and focused — don't over-engineer
- Minimum complexity for the current task

## Security Requirements

- Never commit real company data, playbooks, client names, or internal policies
- All sample data must be synthetic
- Sanitize all user-uploaded file content before processing
- Validate and limit file uploads (size, type)
- Use parameterized queries via SQLAlchemy ORM (no raw SQL)
- Store API keys in environment variables only (.env excluded via .gitignore)
- Sanitize LLM outputs before rendering in reports (prevent injection)
- Rate-limit API endpoints in production

## Project Structure (planned)

```
contract-playbook-engine/
├── api/                    # FastAPI backend
│   ├── main.py             # App entry point, CORS, lifespan
│   ├── routers/            # API route modules
│   ├── models/             # SQLAlchemy ORM models
│   ├── schemas/            # Pydantic request/response schemas
│   ├── services/           # Business logic (playbook comparison, LLM calls, report generation)
│   └── dependencies.py     # FastAPI dependency injection (DB sessions, etc.)
├── cpe_frontend/               # Streamlit app
│   └── app.py
├── data/
│   ├── sample/             # Synthetic sample playbooks and contracts
│   └── generated/          # Generated reports (gitignored)
├── tests/                  # pytest tests
├── start.sh                # One-command launch (macOS/Linux)
├── start.bat               # One-command launch (Windows)
├── Dockerfile              # Standard container
├── Dockerfile.railway      # Railway single-container deploy
├── docker-compose.yml      # Multi-service compose
├── railway.json            # Railway config
├── railway_start.sh        # Railway startup script
├── pyproject.toml          # PEP 621 package config
├── CLAUDE.md               # This file
├── README.md               # User-facing docs (non-technical first)
├── PORTFOLIO_STANDARDS.md  # Cross-portfolio standards
├── LICENSE                 # MIT
└── .gitignore
```

## Commands

- **Run API:** `uvicorn api.main:app --reload --port 8000`
- **Run frontend:** `streamlit run cpe_frontend/app.py --server.port 8501`
- **Run tests:** `pytest tests/`
- **Run all (dev):** `./start.sh`
- **Docker:** `docker compose up`

## Target Audience

Non-technical legal professionals. Design principle: "Can a lawyer with no engineering background use this in under 2 minutes?"

## Deployment

Three-tier access: hosted URL > startup script > Docker. See PORTFOLIO_STANDARDS.md for details.
