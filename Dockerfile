# Python version matches .python-version / requires-python
FROM python:3.12-slim

# Install uv (package manager) into the image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Non-root user
RUN useradd --create-home --uid 1000 appuser

# Copy dependency metadata first
COPY pyproject.toml uv.lock README.md ./

# Install only runtime deps
RUN uv sync --frozen --no-dev --no-install-project

# Copy the application source + migrations
# but useful if needed later to run migrate from the same image
COPY src ./src
COPY migrations ./migrations
COPY scripts ./scripts

# Install the project itself into the venv created by uv sync
RUN uv sync --frozen --no-dev

# Change ownership of the app directory to the appuser
RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

# Production-style: no --reload
CMD ["/app/.venv/bin/uvicorn", "py_url_shortner_diplomat.main:app", "--host", "0.0.0.0", "--port", "8000"]