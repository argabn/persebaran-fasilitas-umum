FROM python:3.11-slim

COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /bin/uv
WORKDIR /app
ENV UV_PYTHON_DOWNLOADS=never MPLCONFIGDIR=/tmp/matplotlib PATH="/app/.venv/bin:$PATH"

# Library dipasang sebelum kode disalin, supaya tidak diunduh ulang setiap kode berubah.
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-install-project

COPY src ./src
RUN uv sync --locked --no-dev
COPY data/raw ./data/raw

RUN useradd app && mkdir -p data/processed reports && chown -R app data/processed reports
USER app

CMD ["python", "-m", "fasilitas_umum"]
