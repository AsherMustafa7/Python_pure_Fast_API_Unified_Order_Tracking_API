# Use Python 3.13 as the base environment
FROM python:3.13-slim

# Set the working directory inside the container
WORKDIR /app

# Copy uv from its official image
COPY --from=ghcr.io/astral-sh/uv:0.13.10 /uv /uvx /bin/

# Configure uv
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

# Copy dependency configuration
COPY pyproject.toml uv.lock ./

# Install dependencies without installing our project yet
RUN uv sync --frozen --no-dev --no-install-project

# Copy application source code
COPY src/ ./src/

# Install the project
RUN uv sync --frozen --no-dev

# Add the virtual environment to PATH
ENV PATH="/app/.venv/bin:$PATH"

# Expose application port
EXPOSE 8000

# Start FastAPI using Uvicorn
CMD ["uvicorn", "unified_order_tracking_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
