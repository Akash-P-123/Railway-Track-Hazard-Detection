
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HOST=0.0.0.0 \
    PORT=7860 \
    DATABASE_PATH=/app/data/railway.db \
    ARTIFACT_DIR=/app/artifacts \
    YOLO_CONFIG_DIR=/app/.config/Ultralytics

WORKDIR /app

# System libraries required by image processing
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install CPU-only PyTorch to avoid NVIDIA/CUDA packages
RUN pip install --no-cache-dir \
    torch torchvision \
    --index-url https://download.pytorch.org/whl/cpu

# Install application dependencies
COPY requirements-docker.txt .

RUN pip install --no-cache-dir -r requirements-docker.txt

# Copy application source
COPY . .

# Create application directories and non-root user
RUN useradd --create-home appuser \
    && mkdir -p /app/data /app/artifacts /app/.config/Ultralytics \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 7860

CMD ["python", "app.py"]
