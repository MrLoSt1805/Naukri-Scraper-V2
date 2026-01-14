# =========================
# 1. Base Image
# =========================
FROM python:3.11-slim

# =========================
# 2. Environment Variables
# =========================
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV MPLBACKEND=Agg

# =========================
# 3. System Dependencies
# =========================
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    unzip \
    gnupg \
    ca-certificates \
    build-essential \
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libcups2 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libnss3 \
    libx11-xcb1 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    xdg-utils \
    libu2f-udev \
    libvulkan1 \
    libfreetype6 \
    libjpeg62-turbo \
    libpng16-16 \
    libxshmfence1 \
    libxfixes3 \
    libxkbcommon0 \
    libdbus-1-3 \
    && rm -rf /var/lib/apt/lists/*

# =========================
# 4. Set Working Directory
# =========================
WORKDIR /app

# =========================
# 5. Copy Requirements (Cache Friendly)
# =========================
COPY requirements.txt .

# =========================
# 6. Install Python Dependencies
# =========================
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# =========================
# 7. Install Playwright Browsers
# =========================
RUN python -m playwright install chromium

# =========================
# 8. Copy Application Code
# =========================
COPY . .

# =========================
# 9. Default Command
# =========================
CMD ["python", "run.py"]
