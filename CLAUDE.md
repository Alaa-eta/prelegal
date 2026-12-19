# Prelegal Project

## Overview

> This is a SaaS product to allow users to draft legal agreements based on templates in the templates directory. The user can use AI chat in order to establish what document they want and how to fill in the fields. The available documents are covered in the catalog.json file in the project root, included here:

@catalog.json

The product is being built incrementally. It currently supports only the Mutual NDA document, filled in through AI chat. See "Implementation status" below.

## Development process

When instructed to build a feature:

1. Use your Atlassian tools to read the feature instructions from Jira
2. Develop the feature - do not skip any step from the feature-dev 7 step process
3. Thoroughly test the feature with unit tests and integration tests and fix any issues
4. Submit a PR using your github tools

## AI design

When writing code to make calls to LLMs, use your Cerebras skill to use LiteLLM via OpenRouter to the `gpt-oss-120b` model with Cerebras as the inference provider. You should use Structured Outputs so that you can interpret the results and populate fields in the legal document.

There is an OPENROUTER_API_KEY in the .env file in the project root. Write it as `OPENROUTER_API_KEY=sk-or-...` with no quotes or spaces: `docker run --env-file` passes them through literally and OpenRouter then returns 401.

## Technical design

The entire project should be packaged into a Docker container.  
The backend should be in backend/ and be a uv project.   
The frontend should be in frontend/   
The Database should use SQLite and be created from scratch each time the docker container is brought up, allowing for a users table with signup and signin  
The frontend is statically built (`nuxt generate`) and served by FastAPI. 
There should be scripts in scripts/ for:

```bash
# Mac
scripts/start-mac.sh    # Start
scripts/stop-mac.sh     # Stop

# Linux
scripts/start-linux.sh
scripts/stop-linux.sh

# Windows
scripts/start-windows.ps1
scripts/stop-windows.ps1
```

Backend available at http://localhost:8000

## Color Scheme

- Accent Yellow: `#ecad0a`
- Blue Primary: `#209dd7`
- Purple Secondary: `#753991` (submit buttons)
- Dark Navy: `#032147` (headings)
- Gray Text: `#888888`

## Implementation status

Done (merged to main):

- **PL-2**: Common Paper templates in `templates/` and `catalog.json`.
- **PL-3**: Mutual NDA creator (Nuxt 4, client-only, Tailwind v4): live preview (`NdaDocument.vue`) and PDF download. Its form was replaced by the chat in PL-5.
- **PL-4**: V1 foundation.
  - `backend/`: FastAPI (`app/main.py`, `app/db.py`, `app/auth.py`), stdlib `sqlite3`. Serves `/api/*` and the static frontend from `static/`.
  - Database: `users` table (`id`, `email`, `password_hash`, `created_at`), deleted and recreated on every start. Inside Docker it is `/tmp/prelegal.db`.
  - Fake login: `POST /api/login` accepts any email, checks no password, records the user. The frontend keeps the user in localStorage.
  - Frontend routes: `/` sign-in page, `/nda` NDA creator (guarded by `middleware/auth.ts`). Dev server proxies `/api` to :8000.
  - One multi-stage `Dockerfile`; `scripts/` start/stop for Mac, Linux (wraps Mac) and Windows.
  - Tests: `cd backend && uv run pytest`, `cd frontend && npm test` (Vitest).

- **PL-5**: AI chat for the Mutual NDA.
  - `POST /api/chat` (`backend/app/chat.py`): takes `{messages, fields}`, calls gpt-oss-120b via LiteLLM/OpenRouter/Cerebras with Structured Outputs (`ChatTurn`), returns `{reply, fields}` with the complete updated fields. Field models in `backend/app/nda.py` mirror the frontend `NdaFields` (camelCase aliases).
  - Frontend: `NdaChat.vue` + `useNdaChat()` (in `composables/useNda.ts`) on `/nda`. The conversation lives in the browser only; no DB changes.
  - Tests mock `completion`; live check done in Docker.
  - Known issues, deferred: Start over during a pending reply lets the late reply overwrite the reset; `parties` is not enforced to exactly two.

Not yet built: real signup/signin (passwords), documents other than the Mutual NDA, saving documents to the database.
