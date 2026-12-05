FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libsndfile1 \
    ffmpeg \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd --system app && useradd --system --gid app --home-dir /app app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY appv2.py ./appv2.py
COPY templates ./templates
COPY audio/deepfake_audio_model.pkl ./audio/deepfake_audio_model.pkl
COPY image/best_model_image_2.keras ./image/best_model_image_2.keras

RUN mkdir -p /app/uploads && chown app:app /app/uploads
ENV PYTHONUNBUFFERED=1 \
    PORT=5000 \
    WORKERS=1 \
    TIMEOUT=600 \
    UPLOAD_FOLDER=/app/uploads

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=10s --start-period=120s --retries=3 \
  CMD curl --fail --silent "http://127.0.0.1:${PORT:-5000}/health" || exit 1

USER app
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-5000} --workers ${WORKERS:-1} --timeout ${TIMEOUT:-600} --access-logfile - --error-logfile - appv2:app"]
