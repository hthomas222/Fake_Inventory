COMPOSE := docker compose -f docker-compose.yml
LOCAL_IMAGE ?= docker.io/library/fake_inventory-fake:latest
DB_IMAGE ?= docker.io/library/postgres:16-alpine
SECRET_NAME ?= db-credentials
DB_USER_FILE ?= secrets/db_user.txt
DB_PASS_FILE ?= secrets/db_password.txt

.PHONY: build kub-build kub-secret kub-deploy kub-down down list container_id kub-info

build:
	$(COMPOSE) up -d db
	docker ps -a --filter "name=seed_inventory" -q | xargs -r docker rm -f
	$(COMPOSE) --profile seed run --rm seed_inventory
	$(COMPOSE) up -d --build
	docker image rm python:3.12-slim 2>/dev/null || true

down:
	$(COMPOSE) down

list:
	docker ps -a --format "table {{.Names}}\t{{.Image}}\t{{.Status}}"

container_id:
	docker ps -a --format "table {{.Names}}\t----->\t{{.ID}}"

# -------------------------------------------------------------------------------

# Kubernetes commands
kub-build: build
	docker image inspect $(LOCAL_IMAGE) >/dev/null
	minikube image load $(LOCAL_IMAGE)
	minikube image load $(DB_IMAGE)

kub-secret:
	kubectl create namespace fake-inventory --dry-run=client -o yaml | kubectl apply -f -
	@if [ -f "$(DB_USER_FILE)" ] && [ -f "$(DB_PASS_FILE)" ]; then \
		kubectl create secret generic $(SECRET_NAME) \
			--from-file=db_user.txt=$(DB_USER_FILE) \
			--from-file=db_password.txt=$(DB_PASS_FILE) \
			-n fake-inventory --dry-run=client -o yaml | kubectl apply -f -; \
	fi

kub-deploy: kub-build kub-secret
	kubectl create deployment postgres --image=$(DB_IMAGE) --replicas=1 --dry-run=client -o yaml | kubectl apply -n fake-inventory -f -
	kubectl create deployment fake --image=$(LOCAL_IMAGE) --replicas=2 --dry-run=client -o yaml | kubectl apply -n fake-inventory -f -
	@DB_C=$$(kubectl get deploy postgres -n fake-inventory -o jsonpath='{.spec.template.spec.containers[0].name}'); \
	APP_C=$$(kubectl get deploy fake -n fake-inventory -o jsonpath='{.spec.template.spec.containers[0].name}'); \
	kubectl patch deployment postgres -n fake-inventory --type=strategic \
		-p "{\"spec\":{\"template\":{\"spec\":{\"containers\":[{\"name\":\"$$DB_C\",\"imagePullPolicy\":\"IfNotPresent\"}]}}}}"; \
	kubectl patch deployment fake -n fake-inventory --type=strategic \
		-p "{\"spec\":{\"template\":{\"spec\":{\"containers\":[{\"name\":\"$$APP_C\",\"imagePullPolicy\":\"IfNotPresent\"}]}}}}"
	@if [ -f "$(DB_USER_FILE)" ] && [ -f "$(DB_PASS_FILE)" ]; then \
		DB_USER=$$(tr -d '[:space:]' < "$(DB_USER_FILE)"); \
		DB_PASS=$$(tr -d '[:space:]' < "$(DB_PASS_FILE)"); \
		kubectl set env deployment/postgres -n fake-inventory POSTGRES_USER="$$DB_USER" POSTGRES_PASSWORD="$$DB_PASS"; \
	fi
	kubectl expose deployment postgres --name=db --port=5432 --target-port=5432 --dry-run=client -o yaml | kubectl apply -n fake-inventory -f - 2>/dev/null || true
	kubectl expose deployment fake --port=5000 --target-port=5000 --dry-run=client -o yaml | kubectl apply -n fake-inventory -f - 2>/dev/null || true
	kubectl rollout status deployment/postgres -n fake-inventory
	kubectl rollout status deployment/fake -n fake-inventory

	kubectl scale deployment/fake --replicas=2 -n fake-inventory
	kubectl rollout status deployment/fake -n fake-inventory

kub-info:
	kubectl get deployments,pods,svc -n fake-inventory -o wide

kub-down:
	kubectl delete namespace fake-inventory --ignore-not-found

