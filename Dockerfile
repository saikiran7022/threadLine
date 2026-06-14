FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY . .

# Ensure data directory exists (DB lives here at runtime)
RUN mkdir -p data

# Expose API port
EXPOSE 8000

# On startup: initialize DB (idempotent), then serve
CMD ["sh", "-c", "python -m pipeline.db && uvicorn api.main:app --host 0.0.0.0 --port 8000"]
