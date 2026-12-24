#!/bin/bash
# ==============================================================================
#  HASAN CR — Render Build Script (Native Python Runtime)
#  Developed By HASAN CR
# ==============================================================================

set -e

echo "=============================================="
echo "  HASAN CR — Render Build Script"
echo "=============================================="

# Install system packages (ffmpeg, libopus) — Render allows apt-get without sudo
echo "[1/4] Installing system packages..."
apt-get update -y || true
apt-get install -y --no-install-recommends \
    ffmpeg \
    libopus0 \
    libopus-dev \
    curl \
    wget \
    ca-certificates || {
        echo "[WARN] apt-get install failed — will try pip fallbacks"
    }

# Verify ffmpeg
if command -v ffmpeg &> /dev/null; then
    echo "[OK] ffmpeg installed: $(ffmpeg -version | head -n 1)"
else
    echo "[WARN] ffmpeg not found in PATH"
fi

# Verify libopus (via ldconfig)
if ldconfig -p 2>/dev/null | grep -q libopus; then
    echo "[OK] libopus found"
else
    echo "[WARN] libopus not found — opuslib may fail"
fi

# Install yt-dlp (latest from pip for latest YouTube fixes)
echo "[2/4] Installing yt-dlp..."
pip install --no-cache-dir -U yt-dlp

# Install Python requirements
echo "[3/4] Installing Python requirements..."
pip install --no-cache-dir --upgrade pip
pip install --no-cache-dir -r requirements.txt

# Create data dir
echo "[4/4] Creating data directory..."
mkdir -p /app/data || true

echo "=============================================="
echo "  HASAN CR — Build Complete"
echo "=============================================="