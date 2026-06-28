FROM python:3.11-slim

# Install system dependencies, especially ffmpeg for Whisper
RUN apt-get update && apt-get install -y \
    ffmpeg \
    curl \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Poetry
RUN pip install poetry==1.7.1
RUN poetry config virtualenvs.create false

# Copy dependencies first for caching
COPY pyproject.toml poetry.lock ./
RUN poetry install --no-root --no-dev

# Copy application
COPY . .

# Environment variables
ENV PYTHONUNBUFFERED=1

# Expose API port
EXPOSE 8000

# Start server
CMD ["uvicorn", "graphrag_nexus.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
