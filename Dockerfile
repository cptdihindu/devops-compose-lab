FROM python:3.12-alpine3.24

WORKDIR /app

RUN apk upgrade --no-cache

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN addgroup -g 10001 appgroup && \
    adduser -D -u 10001 -G appgroup appuser

COPY app.py .

ENV APP_ENV=development
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

USER appuser

EXPOSE 5000

HEALTHCHECK --interval=5s --timeout=3s --start-period=5s --retries=2 CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=2)"]

CMD ["python", "app.py"]
