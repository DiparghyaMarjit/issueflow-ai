# Deploy Backend to Render

## Prerequisites

- GitHub repository connected to Render
- Supabase PostgreSQL connection string (see [supabase.md](./supabase.md))
- Redis URL (see [redis.md](./redis.md))

## Option A: Blueprint (recommended)

1. In Render Dashboard → **New** → **Blueprint**.
2. Point to your repo; Render reads `render.yaml` at the repo root.
3. Set sync=false secrets in the dashboard:
   - `DATABASE_URL`
   - `REDIS_URL`
   - `CORS_ORIGINS` (e.g. `https://your-app.vercel.app`)
   - `FRONTEND_URL`
   - `GEMINI_API_KEY`
   - `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `S3_BUCKET_NAME`

## Option B: Manual Web Service

1. **New Web Service** → connect repo.
2. **Root Directory:** leave empty (Docker context is `./backend`).
3. **Environment:** Docker.
4. **Dockerfile Path:** `./backend/Dockerfile`.
5. **Health Check Path:** `/api/v1/health`.
6. **Start Command:** handled by `scripts/start-prod.sh` (runs Alembic + Uvicorn).

## Environment variables

```env
APP_ENV=production
APP_DEBUG=false
SECRET_KEY=<generate-32+-char-secret>
DATABASE_URL=postgresql+asyncpg://postgres.[ref]:[password]@aws-0-[region].pooler.supabase.com:6543/postgres
REDIS_URL=rediss://default:[password]@[host]:6379
CORS_ORIGINS=https://your-app.vercel.app
FRONTEND_URL=https://your-app.vercel.app
AI_ENABLED=true
AI_PROVIDER=gemini
GEMINI_API_KEY=<your-key>
GEMINI_MODEL=gemini-2.0-flash
AWS_ACCESS_KEY_ID=<key>
AWS_SECRET_ACCESS_KEY=<secret>
AWS_REGION=us-east-1
S3_BUCKET_NAME=issueflow-attachments
```

## Database migrations

Migrations run automatically on container start via `backend/scripts/start-prod.sh`.

To run manually in Render Shell:

```bash
alembic upgrade head
```

## Scaling

- **Starter** plan: 512 MB RAM, suitable for demos.
- Increase **WEB_CONCURRENCY** (default `2`) for more Uvicorn workers on larger instances.
- Use Supabase connection pooler to avoid exhausting Postgres connections.

## Custom domain

1. Render → Service → **Settings** → **Custom Domains**.
2. Add `api.yourdomain.com`.
3. Update Vercel `NEXT_PUBLIC_API_URL` and backend `CORS_ORIGINS`.

## Logs & monitoring

- View logs in Render Dashboard → **Logs**.
- Set up Render health check alerts on `/api/v1/health`.
