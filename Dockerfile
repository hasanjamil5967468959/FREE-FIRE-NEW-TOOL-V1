# ==============================================================================
#  HASAN CR — Render Docker Deploy
#  Developed By HASAN CR
# ==============================================================================

FROM python:3.11-slim

# System dependencies: ffmpeg + libopus + curl/wget + build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libopus0 \
    libopus-dev \
    curl \
    wget \
    ca-certificates \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

# Working directory
WORKDIR /app

# Copy requirements first for better cache
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy all project files
COPY . .

# Create data directory for persistent storage (if disk mounted)
RUN mkdir -p /app/data

# Render provides PORT env variable
ENV PORT=8099
ENV DATA_DIR=/app/data

# Expose port (Render auto-detects)
EXPOSE 8099

# Start the server
CMD ["python", "HASAN_CR_server.py"]