# Base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Nonaktifkan bytecode dan buffering
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy lock file dan pyproject.toml / uv.lock
COPY pyproject.toml uv.lock* ./

# Install pip-tools atau poetry jika dibutuhkan
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir poetry

# Install dependencies dari lock file
RUN poetry install --no-root --only main

# Copy source code
COPY . .

# Expose port FastAPI
EXPOSE 8000

# Jalankan uvicorn dengan 4 worker
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4", "--no-access-log"]