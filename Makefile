# Single human interface to the stack. `make help` lists everything.
.DEFAULT_GOAL := help

.PHONY: help up down logs logs-app ps rebuild dev clean

help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

up:  ## Build and start the stack (app + grafana) in the background
	docker compose up -d --build

down:  ## Stop and remove the stack
	docker compose down

logs:  ## Tail logs from all services
	docker compose logs -f

logs-app:  ## Tail ONLY the app's JSON logs (your M1 telemetry)
	docker compose logs -f app

ps:  ## Show running services
	docker compose ps

rebuild:  ## Rebuild the app image from scratch (no cache)
	docker compose build --no-cache app

dev:  ## Run the app locally with autoreload (no Docker) on :8000
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

clean:  ## Stop stack AND delete the grafana volume (wipes dashboards!)
	docker compose down -v