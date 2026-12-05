FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    DATABASE=/app/instance/lrb.sqlite

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY lrb ./lrb

EXPOSE 8000
CMD gunicorn --bind 0.0.0.0:${PORT} --workers 1 --threads 4 "lrb:create_app()"
