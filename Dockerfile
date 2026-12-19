# Stage 1: build the Nuxt frontend into static files.
FROM node:24-slim AS frontend
WORKDIR /src
COPY catalog.json ./
COPY templates ./templates
COPY frontend ./frontend
RUN cd frontend && npm ci && npm run generate

# Stage 2: FastAPI serves the API and the static frontend.
# The repository layout is kept (/srv/backend next to /srv/templates and /srv/catalog.json)
# because the backend reads the templates relative to its own location.
FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
WORKDIR /srv/backend
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev
COPY catalog.json /srv/
COPY templates /srv/templates
COPY backend/app ./app
COPY --from=frontend /src/frontend/.output/public ./static
ENV PATH="/srv/backend/.venv/bin:$PATH" \
    PRELEGAL_DB_PATH=/tmp/prelegal.db
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
