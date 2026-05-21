.PHONY: install test lint format migrate revision run

install:
	pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check .

format:
	ruff format .

migrate:
	alembic upgrade head

revision:
	alembic revision --autogenerate -m "$(message)"

run:
	uvicorn app.main:app --reload
