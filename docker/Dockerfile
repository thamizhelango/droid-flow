# DroidFlow AI Docker Image
# Agentic AI Platform for Android Automation
# Powered by GELab-Zero + n8n + AI Agents

FROM python:3.11-slim

# Labels
LABEL maintainer="DroidFlow AI Team"
LABEL description="Agentic AI platform for Android automation with GELab-Zero and n8n"
LABEL version="1.0.0"

# Environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DROIDFLOW_HOST=0.0.0.0 \
    DROIDFLOW_PORT=8080

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    # ADB and Android tools
    android-tools-adb \
    # Image processing
    libgl1-mesa-glx \
    libglib2.0-0 \
    # Utilities
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Create app user
RUN groupadd -r droidflow && useradd -r -g droidflow droidflow

# Set working directory
WORKDIR /app

# Copy requirements first for caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY n8n-workflows/ ./n8n-workflows/
COPY config.yaml ./config.yaml

# Create necessary directories
RUN mkdir -p /app/logs /app/screenshots /app/models \
    && chown -R droidflow:droidflow /app

# Switch to non-root user
USER droidflow

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# Default command
CMD ["python", "-m", "src.api.server"]
