FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY server.py .

RUN groupadd -r appuser && useradd -r -g appuser appuser
USER appuser

EXPOSE 8080
CMD ["python3", "server.py"]