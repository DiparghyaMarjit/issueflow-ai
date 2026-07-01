# Deployment Overview

IssueFlow AI is deployed as a multi-service stack:

| Component | Platform | Purpose |
|-----------|----------|---------|
| Frontend | [Vercel](vercel.md) | Next.js 15 SPA / SSR |
| Backend API | [Render](render.md) | FastAPI + Uvicorn |
| Database | [Supabase PostgreSQL](supabase.md) | Primary data store |
| Cache | [Redis](redis.md) | Sessions, rate limits, job queues |
| File Storage | [AWS S3](aws-s3.md) | Task attachments |

## Recommended deployment order

1. **Supabase** — Create project, run migrations, copy connection string.
2. **Redis** — Provision Upstash or Render Redis; copy `REDIS_URL`.
3. **AWS S3** — Create bucket and IAM user; configure CORS.
4. **Render** — Deploy backend with env vars from steps 1–3.
5. **Vercel** — Deploy frontend with `NEXT_PUBLIC_API_URL` pointing to Render.

## Environment variable matrix

| Variable | Backend | Frontend | Notes |
|----------|---------|----------|-------|
| `DATABASE_URL` | ✓ | | Supabase pooler URL with `postgresql+asyncpg://` |
| `SECRET_KEY` | ✓ | | 32+ char random string |
| `CORS_ORIGINS` | ✓ | | Vercel production URL |
| `FRONTEND_URL` | ✓ | | Used in email links |
| `REDIS_URL` | ✓ | | `rediss://` for TLS |
| `GEMINI_API_KEY` | ✓ | | Google AI Studio key |
| `AWS_*` / `S3_*` | ✓ | | Attachment uploads |
| `NEXT_PUBLIC_API_URL` | | ✓ | Render API base URL |

## Health checks

- Backend: `GET /api/v1/health` → `{ "status": "healthy" }`
- Render uses this path in `render.yaml`.

## CI/CD

GitHub Actions (`.github/workflows/ci.yml`) runs backend pytest and frontend Jest on every push/PR. Connect Render and Vercel to your repository for automatic deploys on merge to `main`.

## Local production smoke test

```bash
docker compose -f docker-compose.yml up --build
cd frontend && npm run build && npm start
curl http://localhost:8000/api/v1/health
```

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| CORS errors | `CORS_ORIGINS` mismatch | Add exact Vercel URL |
| DB connection refused | Wrong pooler mode | Use Supabase **Transaction** pooler for asyncpg |
| 502 on Render | Migrations not run | Check deploy logs; run `alembic upgrade head` |
| AI endpoints 503 | `AI_ENABLED=false` or missing key | Set `AI_ENABLED=true` and `GEMINI_API_KEY` |

See platform-specific guides for step-by-step instructions.
