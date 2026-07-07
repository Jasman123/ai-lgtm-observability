# syntax=docker/dockerfile:1

# Pinned, slim base. Pinning avoids surprise upgrades breaking the build.
FROM python:3.12-slim

# Keep Python from writing .pyc files and force stdout/stderr to be unbuffered
# so logs appear in `docker logs` immediately (critical for observability).
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install deps first (separate layer) so code changes don't bust the pip cache.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application package.
COPY app ./app

EXPOSE 8000

# Run uvicorn. --host 0.0.0.0 so the port is reachable from outside the
# container. No --reload in the image (that is a local-dev convenience).
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]