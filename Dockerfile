FROM --platform=linux/amd64 python:3.11-slim


# Install system dependencies for Playwright
RUN apt-get update && apt-get install -y \
   wget \
   gnupg \
   libnss3 \
   libnspr4 \
   libatk1.0-0 \
   libatk-bridge2.0-0 \
   libcups2 \
   libdrm2 \
   libxkbcommon0 \
   libxcomposite1 \
   libxdamage1 \
   libxfixes3 \
   libxrandr2 \
   libgbm1 \
   libasound2 \
   libxshmfence1 \
   libglib2.0-0 \
   libnss3 \
   libx11-6 \
   libx11-xcb1 \
   libxcb1 \
   libxcomposite1 \
   libxcursor1 \
   libxdamage1 \
   libxext6 \
   libxfixes3 \
   libxi6 \
   libxrandr2 \
   libxrender1 \
   libxss1 \
   libxtst6 \
   fonts-liberation \
   libappindicator3-1 \
   xdg-utils \
   && rm -rf /var/lib/apt/lists/*


WORKDIR /app


# Copy requirements and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


# Install Playwright browsers (skip deps - we installed them manually)
RUN playwright install chromium


# Copy application files
COPY scraper.py .
COPY run.py .
COPY export_to_excel.py .
COPY database.py .
COPY config.py .


# Create directories for data
RUN mkdir -p /app/exports


# Run the scraper
CMD ["python", "run.py"]

