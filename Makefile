.DEFAULT_GOAL := config
.PHONY: security config up infra-up down ps logs build verify migrate seed shell test lint provision recovery openapi check-contract

config:
	python docker/scripts/check-config.py

up:
	docker compose up -d --build --wait

infra-up:
	docker compose build db redis mailpit
	docker compose up -d --wait db redis mailpit

down:
	docker compose down

ps:
	docker compose ps

logs:
	docker compose logs -f

build:
	docker compose build db redis mailpit backend frontend
	docker build -f Dockerfile.frontend --target build -t forma-build:foundation .
	docker build -f Dockerfile.frontend --target production -t forma-proxy:foundation .

openapi:
	python tools/api/contract.py --write

check-contract:
	python tools/api/contract.py

security: config
	python docker/scripts/verify-security.py

verify: config check-contract
	python docker/scripts/check-images.py
	docker run --rm forma-proxy:foundation -t

test: check-contract
	docker compose run --rm --no-deps frontend node --run test
	python docker/scripts/test-backend.py

recovery:
	python docker/scripts/test-backend.py --recovery

lint:
	docker compose run --rm --no-deps frontend node --run lint
	git diff --check
	python docker/scripts/check-config.py
	docker build -q -f Dockerfile.backend --target test -t forma-lint:f0c .
	docker run --rm forma-lint:f0c sh -ec "ruff check --no-cache . && black --check . && mypy apps config tests"

provision:
	python docker/scripts/database.py provision

migrate:
	python docker/scripts/database.py migrate

seed:
	docker compose exec -T backend python manage.py seed_demo

shell:
	docker compose exec backend python manage.py shell
