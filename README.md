# prelegal
a platform for drafting common legal agreements

> **Work in progress**
>
> This project is under active development and is expected to be completed within one week (target: **December 24, 2026**).

## Running it

Needs Docker. The app runs in one container at http://localhost:8000.

```bash
scripts/start-mac.sh      # or start-linux.sh, or start-windows.ps1
scripts/stop-mac.sh       # or stop-linux.sh, or stop-windows.ps1
```

Create an account, then sign in to find your saved documents. The SQLite database is
created from scratch every time the container starts, so accounts and documents are reset too.

## Project structure

- `backend/`: FastAPI app (uv project). Serves `/api/*` and the built frontend.
- `frontend/`: Nuxt app, built as static files. See [frontend/README.md](frontend/README.md).
- `templates/`: Common Paper legal agreement templates (CC BY 4.0).
- `catalog.json`: the name, description and file of each template.
- `scripts/`: start and stop scripts. `Dockerfile` builds the frontend, then the backend image.

## Development

```bash
cd backend && uv run uvicorn app.main:app --reload    # API at http://localhost:8000
cd frontend && npm install && npm run dev            # UI at http://localhost:3000, proxies /api
```

Tests:

```bash
cd backend && uv run pytest
cd frontend && npm test
```
