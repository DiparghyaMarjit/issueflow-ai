# Deploy Frontend to Vercel

## Prerequisites

- Vercel account linked to GitHub
- Backend deployed on Render with a public URL

## Deploy

1. **Import Project** in Vercel → select your repository.
2. **Root Directory:** `frontend`
3. **Framework Preset:** Next.js (auto-detected)
4. **Build Command:** `npm run build`
5. **Output Directory:** `.next` (default)

## Environment variables

| Name | Value | Environments |
|------|-------|--------------|
| `NEXT_PUBLIC_API_URL` | `https://your-api.onrender.com/api/v1` | Production, Preview |

> `NEXT_PUBLIC_*` variables are embedded at build time. Redeploy after changing them.

## Preview deployments

Vercel creates preview URLs for every PR. Set `CORS_ORIGINS` on the backend to include preview URLs, or use a wildcard pattern during development:

```env
CORS_ORIGINS=https://your-app.vercel.app,https://*.vercel.app
```

(FastAPI CORS does not support wildcards in all setups — add specific preview URLs for production.)

## Custom domain

1. Vercel → Project → **Domains** → add `app.yourdomain.com`.
2. Update backend `CORS_ORIGINS` and `FRONTEND_URL`.

## vercel.json

The repo includes `frontend/vercel.json` with framework metadata. Vercel reads it automatically.

## Verify deployment

1. Open the Vercel URL.
2. Register a test account.
3. Confirm API calls in browser DevTools → Network tab reach your Render backend.

## Troubleshooting

| Issue | Fix |
|-------|-----|
| API calls to `localhost` | Rebuild after setting `NEXT_PUBLIC_API_URL` |
| 401 on all requests | Check token storage; ensure HTTPS on both domains |
| CORS blocked | Add Vercel URL to backend `CORS_ORIGINS` |
