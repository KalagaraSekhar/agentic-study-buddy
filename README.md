# NVIDIA Agentic Study Buddy

An AI-powered personalized learning platform built with **NVIDIA Nemotron**, **NVIDIA NeMo Fabric**, **FastAPI**, and **React**.

The project combines an agentic study assistant with learning workflows and a web interface.

## Highlights

- Agent orchestration using NVIDIA NeMo Fabric and the Deep Agents adapter.
- NVIDIA Nemotron model integration through the NVIDIA API.
- FastAPI backend with versioned REST endpoints.
- React + Vite frontend with a 3D login experience.
- Study-planning, quiz, conversation, memory, settings, and performance API modules.
- SQLite-backed application data and automated Python tests.

> This repository reflects the source included in this upload. Deployment, production hardening, and third-party service availability must be configured and validated separately.

## Architecture

```text
React + Vite frontend
        |
        | HTTP / JSON
        v
FastAPI backend (/api/v1)
        |
        v
Agent service / NVIDIA NeMo Fabric
        |
        v
NVIDIA Nemotron API

SQLite is used by the current application modules for persistence.
```

## Tech stack

**Frontend:** React, Vite, React Router, Axios, Tailwind CSS, Three.js, React Three Fiber, Drei, Framer Motion, Recharts.

**Backend:** Python, FastAPI, Pydantic, SQLite, NVIDIA NeMo Fabric, LangChain Core.

## Repository layout

```text
api/                 FastAPI application, routes, schemas, and services
study_buddy/         Agent tools and learning-domain modules
agent/               Agent package
tests/                Python automated tests
frontend/            React + Vite application
first_agent.py       NeMo Fabric agent configuration and entry point
```

## Prerequisites

- Python 3.12 recommended
- Node.js and npm compatible with the Vite version in `frontend/package.json`
- NVIDIA API key with access to the configured Nemotron model

## Configuration

Create a `.env` file in the project root (never commit it):

```env
NVIDIA_API_KEY=your_nvidia_api_key
JWT_SECRET_KEY=replace_with_a_long_random_secret
```

The backend reads the NVIDIA key from the environment. Keep real credentials out of source control, screenshots, logs, and issue reports.

## Run locally

### Backend

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

API documentation: http://127.0.0.1:8000/docs

### Frontend

```bash
cd frontend
npm ci
npm run dev
```

The Vite development server normally runs at http://localhost:5173. Configure the frontend API base URL using its supported Vite environment variable if your local setup differs.

## Tests

With the backend dependencies installed:

```bash
pytest -q
```

## Security notes

- `.env` files, local databases, virtual environments, build outputs, caches, and credentials are excluded by `.gitignore`.
- Use a unique, high-entropy `JWT_SECRET_KEY` outside development.
- Review CORS, authentication, authorization, data isolation, rate limits, logging, and database backup policies before public production deployment.

## License

No license has been added yet. Unless a license is added, normal copyright restrictions apply to reuse and redistribution.
