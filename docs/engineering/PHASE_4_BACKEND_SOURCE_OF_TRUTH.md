# Phase 4 Backend Source of Truth

## Independent findings

- **Authoritative development backend:** `apps/api/app/` with `apps/api/main.py` exporting `app.main.app` and `apps/api/index.py` exporting the same app.
- **Deployment backend in `vercel.json`:** currently incorrectly points to `backend`, but `backend/app/` is absent. `backend/` contains only `.env`, `.env.example`, `.python-version`, caches and no application entrypoint.
- **Authoritative frontend:** `apps/web/` is the active Next.js application in current package scripts and its `next.config.js` rewrites `/api/*` to FastAPI on port 8000.
- **Legacy frontend:** `_legacy_nextjs/` is retained archive/design history; it is not the authoritative frontend for `apps/web/package.json` or normal root development.
- **Local launcher:** `run.sh` is broken because it starts `backend/app.main:app`; the FastAPI package exists only under `apps/api/app`.
- **Backend entrypoint:** `apps/api/main.py` is `from app.main import app`, valid when working directory is `apps/api` and the `app` package is on `PYTHONPATH`.

## Live verification

- `apps/api/main:app` started successfully on `127.0.0.1:8000`.
- `/health` returned `{"status":"ok"}`.
- Live OpenAPI reported 162 paths and 196 operations.
- `run.sh` and `vercel.json` were corrected to target the active implementation.

## Authority decisions

1. Use `apps/api/app/main.py` as the application implementation.
2. Use `apps/api/main.py` as the deployment entrypoint.
3. Use `apps/web/` as the active frontend.
4. Preserve `_legacy_nextjs/` and `backend/` rather than deleting or merging them.
5. Correct launcher and deployment configuration to point to the authoritative paths.

## Verification commands

- `cd apps/api && ../../venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000`
- `cd apps/web && npm run typecheck`
- `cd apps/web && npm run build`
