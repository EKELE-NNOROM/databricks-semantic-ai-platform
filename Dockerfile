# API service image for the Semantic AI Platform
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN pip install --no-cache-dir -e .

ENV DSAP_ENV=docker
ENV DSAP_DATA_DIR=/app/data
ENV DSAP_VECTOR_PERSIST_DIR=/app/data/vector_store

EXPOSE 8000
CMD ["sh", "-c", "python -m scripts.run_e2e && python -m api.main"]
