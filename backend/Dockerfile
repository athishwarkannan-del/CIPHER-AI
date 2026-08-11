FROM python:3.11-slim

WORKDIR /app

# Install system utilities
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Seed DB on start
RUN python scripts/seed_db.py

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.5", "--port", "8000"]
