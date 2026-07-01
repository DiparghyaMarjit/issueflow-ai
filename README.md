# IssueFlow AI

> AI-powered project management — plan, track, and ship work with intelligent task assistance.

IssueFlow AI is a full-stack Jira-like application with Kanban boards, backlog management, team collaboration, and Gemini-powered features for task descriptions, comment summaries, bug analysis, priority suggestions, and complexity estimation.

---

## Project Overview

IssueFlow AI helps software teams manage projects end-to-end:

- **Organizations & projects** — multi-tenant workspace structure
- **Tasks** — epics, stories, bugs, and subtasks with status workflows
- **Comments & notifications** — async collaboration on work items
- **AI assistance** — Google Gemini integration via a pluggable LLM layer
- **Authentication** — JWT access tokens, refresh token rotation, email verification, password reset

The codebase follows **clean architecture** on the backend (routers → services → repositories → models) and **component-driven UI** on the frontend (Next.js App Router, Shadcn UI, React Query).

---

## Architecture

```mermaid
flowchart TB
    subgraph Client
        FE[Next.js Frontend<br/>Vercel]
    end

    subgraph API
        BE[FastAPI Backend<br/>Render]
        LLM[Gemini LLM Provider]
    end

    subgraph Data
        PG[(Supabase PostgreSQL)]
        RD[(Redis Cache)]
        S3[(AWS S3 Storage)]
    end

    FE -->|HTTPS / REST| BE
    BE --> PG
    BE --> RD
    BE --> S3
    BE --> LLM
```

| Layer | Responsibility |
|-------|----------------|
| **Frontend** | UI, client state, JWT storage, API client |
| **API (FastAPI)** | Auth, RBAC, validation, business logic |
| **Services** | Domain rules, AI orchestration, email |
| **Repositories** | SQLAlchemy data access |
| **Infrastructure** | Postgres, Redis, S3, Gemini |

---

## Screenshots

> Add screenshots after deploying to production.

| Dashboard | Kanban Board | AI Assistant |
|-----------|--------------|--------------|
| ![Dashboard](./docs/screenshots/dashboard.png) | ![Board](./docs/screenshots/board.png) | ![AI](./docs/screenshots/ai.png) |

_Placeholder paths — replace with actual screenshots in `docs/screenshots/`._

---

## Tech Stack

| Area | Technologies |
|------|--------------|
| **Backend** | Python 3.12, FastAPI, SQLAlchemy 2 (async), Alembic, Pydantic v2 |
| **Frontend** | Next.js 15, React 19, TypeScript, Tailwind CSS, Shadcn UI |
| **State / Data** | React Query, Axios |
| **Database** | PostgreSQL (Supabase) |
| **Cache** | Redis (Upstash / Render) |
| **Storage** | AWS S3 |
| **AI** | Google Gemini (`gemini-2.0-flash`) |
| **Auth** | JWT + bcrypt, refresh token rotation |
| **Testing** | Pytest, Jest, React Testing Library |
| **Deployment** | Render, Vercel, Docker |

---

## Installation

### Prerequisites

- Python 3.12+
- Node.js 22+
- Docker & Docker Compose (recommended)
- PostgreSQL 16 (or use Docker)

### Clone & configure

```bash
git clone https://github.com/your-org/issueflow-ai.git
cd issueflow-ai

cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

Edit environment files with your secrets (see [`.env.example`](./.env.example)).

### Backend

```bash
cd backend
pip install ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App: [http://localhost:3000](http://localhost:3000)

---

## Docker Setup

Start Postgres, Redis, and the API:

```bash
docker compose up --build
```

Services:

| Service | Port | Description |
|---------|------|-------------|
| `postgres` | 5432 | PostgreSQL 16 |
| `redis` | 6379 | Redis 7 |
| `backend` | 8000 | FastAPI (hot reload) |

Run integration tests against an isolated test database:

```bash
docker compose -f docker-compose.test.yml up -d
cd backend
TEST_DATABASE_URL=postgresql+asyncpg://issueflow:issueflow@localhost:5433/issueflow_test pytest
```

---

## API Documentation

Base URL: `/api/v1`

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Create account |
| POST | `/auth/login` | Obtain tokens |
| POST | `/auth/logout` | Revoke refresh token |
| POST | `/auth/refresh` | Rotate tokens |
| POST | `/auth/forgot-password` | Request reset email |
| POST | `/auth/reset-password` | Reset with token |
| POST | `/auth/verify-email` | Verify email |
| GET | `/auth/me` | Current user profile |

### Organizations & Projects

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/organizations` | Create organization |
| GET | `/organizations` | List organizations |
| POST | `/organizations/{id}/projects` | Create project |
| GET | `/organizations/{id}/projects` | List projects |
| GET/PATCH | `/projects/{id}` | Get / update project |

### Tasks & Comments

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/projects/{id}/tasks` | Create task |
| GET | `/projects/{id}/tasks` | List tasks (paginated) |
| GET/PATCH/DELETE | `/tasks/{id}` | Task CRUD |
| POST | `/tasks/{id}/comments` | Add comment |
| GET | `/tasks/{id}/comments` | List comments |

### AI Features

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/ai/tasks/generate-description` | Generate task description |
| POST | `/ai/comments/summarize` | Summarize comment thread |
| POST | `/ai/bugs/analyze` | Analyze bug report |
| POST | `/ai/tasks/suggest-priority` | Suggest priority |
| POST | `/ai/tasks/estimate-complexity` | Estimate story points |

Interactive OpenAPI docs available at `/docs` in development.

---

## Folder Structure

```
issueflow-ai/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # HTTP routers
│   │   ├── core/            # Config, security, RBAC, enums
│   │   ├── database/        # SQLAlchemy session
│   │   ├── llm/             # Gemini provider + prompts
│   │   ├── middlewares/     # Request ID, error handling
│   │   ├── models/          # ORM models
│   │   ├── repositories/    # Data access layer
│   │   ├── schemas/         # Pydantic DTOs
│   │   ├── services/        # Business logic
│   │   └── utils/           # Helpers
│   ├── alembic/             # Database migrations
│   ├── tests/               # Pytest suite
│   └── scripts/             # Production start script
├── frontend/
│   └── src/
│       ├── app/             # Next.js App Router pages
│       ├── components/      # UI + layout + task components
│       ├── hooks/           # React Query hooks
│       ├── lib/             # API client, auth utilities
│       └── types/           # TypeScript types
├── docs/
│   └── deployment/          # Platform deployment guides
├── .github/workflows/       # CI pipeline
├── docker-compose.yml
├── render.yaml              # Render blueprint
└── README.md
```

---

## Testing

### Backend (Pytest)

```bash
cd backend
pip install ".[dev]"

# Unit tests (no database)
pytest tests/test_health.py tests/test_auth_security.py tests/test_task_transition.py tests/test_ai_service.py -v

# Full integration suite (requires PostgreSQL)
docker compose -f ../docker-compose.test.yml up -d
TEST_DATABASE_URL=postgresql+asyncpg://issueflow:issueflow@localhost:5433/issueflow_test pytest -v --cov=app
```

Coverage areas: **authentication**, **projects**, **tasks**, **comments**, **AI endpoints**.

### Frontend (Jest + RTL)

```bash
cd frontend
npm install
npm test
npm run test:coverage
```

---

## Deployment

Production deployment uses:

| Component | Platform | Guide |
|-----------|----------|-------|
| Backend | Render | [docs/deployment/render.md](./docs/deployment/render.md) |
| Frontend | Vercel | [docs/deployment/vercel.md](./docs/deployment/vercel.md) |
| Database | Supabase | [docs/deployment/supabase.md](./docs/deployment/supabase.md) |
| Cache | Redis | [docs/deployment/redis.md](./docs/deployment/redis.md) |
| Storage | AWS S3 | [docs/deployment/aws-s3.md](./docs/deployment/aws-s3.md) |

See [docs/deployment/README.md](./docs/deployment/README.md) for the full overview and environment variable matrix.

Quick start:

1. Provision Supabase → copy `DATABASE_URL`
2. Deploy backend to Render (`render.yaml` blueprint)
3. Deploy frontend to Vercel with `NEXT_PUBLIC_API_URL`
4. Configure CORS on backend with Vercel URL

---

## Future Improvements

- [ ] Real-time updates via WebSockets / Supabase Realtime
- [ ] Sprint planning and burndown charts
- [ ] Label system and advanced filters
- [ ] S3 presigned upload flow for attachments
- [ ] Redis-backed rate limiting and AI response cache
- [ ] OAuth providers (Google, GitHub)
- [ ] Mobile-responsive PWA
- [ ] E2E tests with Playwright
- [ ] OpenAI / Anthropic LLM providers
- [ ] Multi-language i18n support

---

## License

MIT License — see [LICENSE](./LICENSE) for details.

Copyright (c) 2026 IssueFlow AI
