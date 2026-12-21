# Prelegal Project

## Overview

> This is a SaaS product to allow users to draft legal agreements based on templates in the templates directory. The user can use AI chat in order to establish what document they want and how to fill in the fields. The available documents are covered in the catalog.json file in the project root, included here:

@catalog.json

The product is being built incrementally. It supports all 11 documents in the catalog (the Mutual NDA cover page is part of the Mutual NDA), filled in through AI chat, with user accounts and saved documents. See "Implementation status" below.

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
- **PL-3**: Mutual NDA creator (Nuxt 4, client-only, Tailwind v4): live preview and PDF download. Generalised in PL-5 and PL-6.
- **PL-4**: V1 foundation.
  - `backend/`: FastAPI (`app/main.py`, `app/db.py`, `app/auth.py`), stdlib `sqlite3`. Serves `/api/*` and the static frontend from `static/`.
  - Database file deleted and recreated on every start. Inside Docker it is `/tmp/prelegal.db`.
  - Dev server proxies `/api` to :8000.
  - One multi-stage `Dockerfile`; `scripts/` start/stop for Mac, Linux (wraps Mac) and Windows.
  - Tests: `cd backend && uv run pytest`, `cd frontend && npm test` (Vitest).

- **PL-5**: AI chat replaced the NDA form (gpt-oss-120b via LiteLLM/OpenRouter/Cerebras, Structured Outputs). The conversation lived in the browser only until PL-7 added saving.
- **PL-6**: all catalog documents, plus chat fixes.
  - `backend/app/documents.py`: reads `catalog.json` and each template at import; a document's fields are the `<span class="*_link">` terms it references (possessives stripped, plural duplicates dropped). Roles Provider/Customer/Partner/Company become the two parties (default "Party 1"/"Party 2"); everything else is a term.
  - `POST /api/chat` (`backend/app/chat.py`): takes `{messages, draft, savedId}`. The prompt lists every document with its parties and terms; before a document is chosen the LLM returns `LlmTurn {reply, question, documentId, terms, parties}`; after, it gets that document's own schema (`TURN_MODELS`) where every term and party is a required key, so it cannot skip a field. `to_draft` merges the LLM's non-empty values into the current draft, keeping only the chosen document's fields, so a value is never wiped. Switching documents starts the new one empty (values in the old schema are dropped on that turn); a turn with no document, such as an unsupported request, keeps the current draft. If `question` is empty while fields are missing, a fallback question is generated. Response: `{reply, question, draft, savedId}` (saving added in PL-7).
  - Frontend: `DraftChat.vue`, `DocumentPreview.vue` (generic cover page + the template's Standard Terms), `composables/useDraft.ts` (`useDraft`, `useChat`, `usePdf`), `utils/document.ts` (templates loaded via `import.meta.glob('#templates/*.md')`, names from `#catalog`). Chat input regains focus after each reply.
  - Docker keeps the repo layout under `/srv` so the backend finds `templates/` and `catalog.json`.
  - Known issue, deferred: some field labels taken from templates are terse (e.g. "Agreement", "DPA").
- **PL-7**: accounts, saved documents, polish.
  - Tables `users` (scrypt `password_hash`), `sessions` (random token), `saved_drafts` (user, document, draft JSON, messages JSON, timestamps).
  - `backend/app/auth.py`: `POST /api/signup` (409 if taken), `/api/signin` (401 if wrong), `/api/signout`, `GET /api/me`. The session token is an HttpOnly SameSite=Lax cookie; `CurrentUser` protects the other endpoints.
  - Auto-save: `/api/chat` needs sign-in, takes an optional `savedId`, and once a document is chosen saves the draft and conversation (`app/saved.py`), returning `savedId`. `GET /api/saved` lists the user's documents, `GET /api/saved/{id}` returns one to resume. Other users' documents give 404.
  - Frontend routes: `/` sign in, `/signup`, `/documents` (My documents), `/draft` (new) and `/draft?id=N` (resume). Layouts `default` (app header) and `auth` (brand panel). Draft-only disclaimer banner on the draft page. Sign-out resets the conversation.
  - A chat reply that arrives after Start over or opening another document is ignored (generation counter in `useChat`).
  - Known issue, deferred: Start over during the very first reply can leave that half-started document in My documents; after a server restart, open pages show an error until reloaded instead of going to sign-in.
  - Not yet verified: the Docker image build after PL-7 (Docker Desktop was failing during testing); the static build served by FastAPI was checked instead.
