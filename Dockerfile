# Python base image
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# System deps
RUN apt-get update && apt-get install -y build-essential libpq-dev && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install deps
COPY requirements.txt /app/
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy project
COPY . /app

# Expose port
EXPOSE 8000

# Django collects static (safe if none)
RUN python manage.py collectstatic --noinput || true

# Run server
CMD ["gunicorn", "employee_backend.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]
