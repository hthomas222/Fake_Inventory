COMPOSE := docker compose -f docker-compose.yml

.PHONY: build up-and-clean down

build:
	$(COMPOSE) up -d db
	docker ps -a --filter "name=seed_inventory" -q | xargs -r docker rm -f
	$(COMPOSE) run --rm seed_inventory
	$(COMPOSE) up -d --build web
	docker ps -a --filter "name=seed_inventory" -q | xargs -r docker rm -f
	docker image rm python:3.12-slim 2>/dev/null || true

up-and-clean: build

down:
	$(COMPOSE) down