# Calling the compose made in the postgres_database folder
COMPOSE := docker compose -f postgres_database/docker-compose.yml

.PHONY: build up-and-clean down list container_id

# Default target
build:
# run the docker compose to build
	$(COMPOSE) up -d db

# Run `seed_inventory` once against the database.
	$(COMPOSE) run --rm seed_inventory

# Remove the python image from docker 

	docker image rm python:3.12-slim

# Alias target so both `make build` and `make up-and-clean` run the same workflow.
up-and-clean: build

# Stop and remove the running Compose containers and network (your `postgres_data`
# named volume stays intact so database rows are preserved).
down:
	$(COMPOSE) down

list:
	docker ps -a --format "table {{.Names}}\t{{.Image}}\t{{.Status}}"

container_id:
	docker ps -a --format "table {{.Names}}\t----->\t{{.ID}}"
