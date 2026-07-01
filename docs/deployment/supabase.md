# Supabase PostgreSQL Setup

IssueFlow AI uses Supabase as managed PostgreSQL in production.

## Create project

1. Go to [supabase.com](https://supabase.com) → **New Project**.
2. Choose region close to your Render service.
3. Save the database password securely.

## Connection string for async SQLAlchemy

IssueFlow uses **asyncpg**. Use the Supabase **Transaction pooler** (port **6543**):

```env
DATABASE_URL=postgresql+asyncpg://postgres.[project-ref]:[password]@aws-0-[region].pooler.supabase.com:6543/postgres
```

Find this under **Project Settings → Database → Connection string → URI** and:

- Replace `postgresql://` with `postgresql+asyncpg://`
- Use the **pooler** host (not direct `db.*.supabase.co` for serverless/high concurrency)

## Run migrations

### From local machine

```bash
cd backend
export DATABASE_URL="postgresql+asyncpg://..."
alembic upgrade head
```

### From Render

Migrations run on deploy via `scripts/start-prod.sh`.

## Test database (CI / local)

```bash
docker compose -f docker-compose.test.yml up -d
export TEST_DATABASE_URL=postgresql+asyncpg://issueflow:issueflow@localhost:5433/issueflow_test
cd backend && pytest
```

## Security

- Enable **SSL** (Supabase enforces this on pooler connections).
- Do not expose the service role key to the frontend.
- Use Row Level Security only if you add direct Supabase client access; the FastAPI backend uses a service connection with application-level authorization.

## Backups

Supabase Pro includes daily backups. For free tier, export periodically:

```bash
pg_dump "$DATABASE_URL" > backup.sql
```

## Connection limits

- Use pooler URL to stay within connection limits.
- Tune `DATABASE_POOL_SIZE` (default 10) based on Render instance size.
