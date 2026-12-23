FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Mount volume o day de giu data/state sau khi container exit
VOLUME ["/app/data", "/app/state"]

CMD ["python", "-m", "src.main"]
