.DEFAULT_GOAL := config
.PHONY: config up infra-up down ps logs build verify migrate seed shell test lint

config:
	python docker/scripts/check-config.py

up infra-up:
	docker compose up -d --wait db redis mailpit

down:
	docker compose down

ps:
	docker compose ps

logs:
	docker compose logs -f

build:
	docker compose --profile apps build backend frontend
	docker build -f Dockerfile.frontend --target build -t forma-build:foundation .
	docker build -f Dockerfile.frontend --target production -t forma-proxy:foundation .

verify: config
	python docker/scripts/check-images.py
	docker run --rm forma-proxy:foundation -t

test: verify
	powershell.exe -NoProfile -File docker/scripts/verify-infrastructure.ps1

lint:
	git diff --check
	docker compose --profile apps config --quiet

migrate seed shell:
	$(error $@ requires F0c or later)
