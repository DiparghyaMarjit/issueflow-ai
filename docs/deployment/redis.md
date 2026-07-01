# Redis Setup

Redis is used for caching, rate limiting, and background job coordination (extensible).

## Local development

Included in root `docker-compose.yml`:

```yaml
redis:
  image: redis:7-alpine
  ports:
    - "6379:6379"
```

```env
REDIS_URL=redis://localhost:6379/0
```

## Production options

### Upstash (recommended for serverless)

1. Create database at [upstash.com](https://upstash.com).
2. Copy the **Redis URL** (TLS):

```env
REDIS_URL=rediss://default:[password]@[endpoint].upstash.io:6379
```

### Render Redis

1. Render Dashboard → **New Redis**.
2. Link to your web service.
3. Use the internal `REDIS_URL` from the Redis instance.

## Backend configuration

Set in Render environment:

```env
REDIS_URL=rediss://...
```

The backend reads `REDIS_URL` from `app/core/config.py`. Wire cache clients in services as you add features (session cache, AI response cache, Celery broker, etc.).

## Verify connectivity

From Render Shell (once redis client is integrated):

```bash
python -c "import os; print(os.environ.get('REDIS_URL', 'not set'))"
```

## Security

- Always use TLS (`rediss://`) in production.
- Restrict network access (Upstash IP allowlist or Render private network).
