# Stage 1: Build application dependencies
FROM python:3.14-slim AS builder

WORKDIR /build

COPY requirements.txt requirements-runtime.txt ./

RUN python3 -m venv /opt/venv && \
    /opt/venv/bin/python3 -m pip install \
    --no-cache-dir \
    -c requirements.txt \
    -r requirements-runtime.txt


# Stage 2: Application runtime
FROM python:3.14-slim AS runtime

WORKDIR /app

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HOME=/home/appuser

RUN groupadd --system appuser && \
    useradd --system \
    --gid appuser \
    --create-home \
    --home-dir /home/appuser appuser

COPY --from=builder /opt/venv /opt/venv

COPY --chown=appuser:appuser app/ ./app/

USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s \
    --timeout=5s \
    --start-period=10s \
    --retries=3 \
    CMD ["python3", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=3).close()"]

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "--error-logfile", "-", "app.app:app"]


# Stage 3: Testing environment
FROM runtime AS test

USER root

COPY requirements.txt .

RUN python3 -m pip install \
    --no-cache-dir -r requirements.txt

COPY --chown=appuser:appuser tests/ ./tests/

USER appuser

HEALTHCHECK NONE

CMD ["python3", "-m", "pytest", "-v", "-p", "no:cacheprovider"]



# Stage 4: Final production image
FROM runtime AS production

USER root

RUN /opt/venv/bin/python3 -m pip uninstall -y pip && \
    /usr/local/bin/python3 -m pip uninstall -y pip

USER appuser