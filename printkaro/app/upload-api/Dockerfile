FROM python:3.12-slim AS updated-base

RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

FROM updated-base AS builder

WORKDIR /build

COPY requirements.txt .

RUN pip install --no-cache-dir \
    --no-compile \
    --prefix=/install \
    -r requirements.txt

FROM scratch AS runtime

COPY --from=updated-base / /

ENV PATH="/usr/local/bin:/usr/local/sbin:/usr/sbin:/usr/bin:/sbin:/bin"
ENV LANG=C.UTF-8
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DATA_DIR=/data
ENV HOME=/home/appuser

RUN groupadd -g 1000 appuser && \
    useradd -u 1000 -g 1000 -m appuser

COPY --from=builder /install /usr/local

WORKDIR /opt/printkaro/app/upload-api

COPY --chown=1000:1000 . .

RUN mkdir -p /data/uploads /data/thumbs && \
    chown -R 1000:1000 /data

USER 1000:1000

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]

