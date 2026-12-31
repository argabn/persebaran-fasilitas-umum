.PHONY: setup data notebook warehouse stop lint format test check

setup:
	uv sync --locked

data:
	uv run python -m fasilitas_umum

notebook:
	uv run jupyter nbconvert --to notebook --execute --inplace notebooks/analisis_fasilitas_umum.ipynb

warehouse:
	docker compose up -d --wait db
	docker compose run --rm --build pipeline

stop:
	docker compose down

lint:
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy

format:
	uv run ruff check --fix .
	uv run ruff format .

test:
	uv run pytest

check: lint test
