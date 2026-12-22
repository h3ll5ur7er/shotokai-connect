# Shotokai Connect: the commands of the monorepo. Run `make` for the list.
SHELL := /bin/bash
.DEFAULT_GOAL := help

# Node comes from nvm in the version named in frontend/.nvmrc.
NODE := . "$${NVM_DIR:-$$HOME/.nvm}/nvm.sh" && nvm install >/dev/null &&
DEV_DATABASE := postgresql+psycopg://sks:sks@localhost:54329/sks
# Where `make dev-model` serves the language model. Without it the search compares spelling.
DEV_MODEL := http://localhost:11434

.PHONY: help
help: ## Show this list
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "} {printf "  %-14s %s\n", $$1, $$2}'

# --- once

.PHONY: setup
setup: ## Install the dependencies of backend and frontend
	cd backend && uv sync
	cd frontend && $(NODE) npm ci

# --- the contract between backend and frontend

.PHONY: openapi
openapi: ## Write api/openapi.json from the backend code (no server needed)
	cd backend && uv run sks export-openapi --output ../api/openapi.json

.PHONY: client
client: ## Generate the Angular API client from api/openapi.json
	cd frontend && $(NODE) npm run generate:api

.PHONY: contract
contract: openapi client ## Both: run after changing the API

# --- quality

.PHONY: test
test: test-backend test-frontend ## Run all tests (the backend ones need Docker)

.PHONY: test-backend
test-backend:
	cd backend && uv run pytest

.PHONY: test-fast
test-fast: ## Backend tests that need no Docker
	cd backend && uv run pytest -m "not integration"

.PHONY: test-frontend
test-frontend:
	cd frontend && $(NODE) npm test

.PHONY: lint
lint: ## Check formatting, lint rules and types
	cd backend && uv run ruff format --check . && uv run ruff check . && uv run mypy
	cd frontend && $(NODE) npm run format:check && npm run lint

.PHONY: format
format: ## Format all sources
	cd backend && uv run ruff format . && uv run ruff check --fix .
	cd frontend && $(NODE) npm run format

# --- development, each in its own terminal

.PHONY: dev-db
dev-db: ## Start the development database and bring it up to date with demo data
	docker compose -f compose.dev.yaml up -d --wait
	cd backend && SKS_DATABASE_URL=$(DEV_DATABASE) uv run sks migrate
	cd backend && SKS_DATABASE_URL=$(DEV_DATABASE) uv run sks seed-demo ../demo/demo-data.json

.PHONY: dev-model
dev-model: ## Optional: start the language model, then let it read the development database
	docker compose -f compose.dev.yaml --profile model up -d
	cd backend && SKS_DATABASE_URL=$(DEV_DATABASE) SKS_EMBEDDING_URL=$(DEV_MODEL) \
		uv run sks embed-missing --wait 1800

.PHONY: dev-api
dev-api: ## Run the backend with reload on http://localhost:8000
	cd backend && SKS_DATABASE_URL=$(DEV_DATABASE) SKS_DEMO_SIGN_IN=true \
		SKS_EMBEDDING_URL=$${SKS_EMBEDDING_URL-$(DEV_MODEL)} \
		uv run uvicorn shotokai_connect.app:create_app --factory --reload

.PHONY: dev-web
dev-web: ## Run the frontend with reload on http://localhost:4200, talking to dev-api
	cd frontend && $(NODE) npm start

# --- the whole thing

.PHONY: up
up: ## Build and start everything with Docker Compose
	docker compose up --build -d --wait
	@echo "Shotokai Connect runs on http://localhost:$${SKS_HTTP_PORT:-8080}"

.PHONY: down
down: ## Stop everything (the data stays)
	docker compose down

.PHONY: logs
logs: ## Follow the logs
	docker compose logs -f

# --- the demo without a backend

.PHONY: demo
demo: ## Build the backend-free demo into frontend/dist/demo/browser
	cd frontend && $(NODE) npm run build:demo

.PHONY: demo-serve
demo-serve: ## Run the backend-free demo with reload on http://localhost:4200
	cd frontend && $(NODE) npm run start:demo
