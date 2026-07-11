.PHONY: dev up down test lint

dev:
	docker compose -f docker/docker-compose.dev.yml up -d

up:
	docker compose -f docker/docker-compose.dev.yml up

down:
	docker compose -f docker/docker-compose.dev.yml down

test:
	cd backend && pytest tests/ -v

lint:
	cd backend && ruff check .

format:
	cd backend && ruff format .
