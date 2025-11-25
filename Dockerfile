FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY tests ./tests
COPY migrations ./migrations
COPY alembic.ini .

RUN apt-get update && \
    apt-get install -y --no-install-recommends postgresql-client curl && \
    rm -rf /var/lib/apt/lists/*

CMD ["sh", "-c", "\
    echo 'Ожидание PostgreSQL...' && \
    until pg_isready -h db -p 5432 -q; do sleep 2; done && \
    echo 'PostgreSQL готова!' && \
    alembic upgrade head && \
    echo 'Сервис запущен на http://localhost:8080' && \
    uvicorn app.main:app --host 0.0.0.0 --port 8080 \
"]