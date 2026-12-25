FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Runtime libraries needed by onnxruntime / OpenCV-based dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Gunicorn reads these from the environment (set in .env / docker-compose.yml)
CMD ["sh", "-c", "exec gunicorn -w ${WORKERS:-1} --threads ${THREADS:-4} -t 300 -b 0.0.0.0:${PORT:-8000} app:app"]
