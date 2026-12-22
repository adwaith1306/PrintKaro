FROM python:3.12-alpine3.25 AS updated-base

RUN apk upgrade --no-cache

FROM updated-base AS builder

WORKDIR /build

COPY requirements.txt .

RUN pip install --no-cache-dir \
    --no-compile \
    --only-binary=:all: \
    --prefix=/install \
    -r requirements.txt

FROM updated-base AS runtime

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DATA_DIR=/data
ENV HOME=/home/appuser

RUN addgroup -g 1000 appuser && \
    adduser -D -u 1000 -G appuser appuser

COPY --from=builder /install /usr/local

WORKDIR /opt/printkaro/app/upload-api

COPY --chown=1000:1000 . .

RUN mkdir -p /data/uploads /data/thumbs && \
    chown -R 1000:1000 /data

USER 1000:1000

EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
