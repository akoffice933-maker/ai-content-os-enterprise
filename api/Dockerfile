FROM python:3.11-slim

# Install system dependencies for Pillow (image processing)
RUN apt-get update && apt-get install -y \
    libjpeg-dev \
    zlib1g-dev \
    libpng-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Create uploads directory
RUN mkdir -p /app/uploads/images

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY news_api.py config_api.py seo_api.py auth.py auth_api.py swagger_server.py ./

EXPOSE 5000 5001

# Default command (can be overridden in docker-compose)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "news_api:app"]
