# --- Etapa 1: Builder (genera e instala la rueda .whl en un venv aislado) ---
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY pyproject.toml ./
COPY src ./src

# Construye el wheel y lo instala junto con sus dependencias de producción
RUN pip install --upgrade pip build && \
    python -m build --wheel --outdir /build/dist && \
    pip install /build/dist/*.whl

# --- Etapa 2: Runtime (imagen ligera sin compiladores ni código fuente suelto) ---
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

RUN groupadd --gid 10001 appgroup && \
    useradd --uid 10001 --gid appgroup --shell /bin/false --create-home appuser

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

CMD ["uvicorn", "orders_api.main:app", "--host", "0.0.0.0", "--port", "8000"]