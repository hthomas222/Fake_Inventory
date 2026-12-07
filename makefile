COMPOSE := docker compose -f docker-compose.yml

.PHONY: build up-and-clean down list container_id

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

list:
	docker ps -a --format "table {{.Names}}\t{{.Image}}\t{{.Status}}"

container_id:
	docker ps -a --format "table {{.Names}}\t----->\t{{.ID}}"
