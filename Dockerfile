# ── Stage 1: builder ─────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /app

COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir --prefix=/install -r requirements.txt


# ── Stage 2: runtime ─────────────────────────────────────────────────────────
FROM python:3.11-slim AS runtime

LABEL maintainer="Gayatri Palde <gayatripalde11>"
LABEL description="DevOps Automation Suite - Flask Health Check API"
LABEL version="1.0.0"

WORKDIR /app

# Copy installed packages from builder stage (keeps final image lean)
COPY --from=builder /install /usr/local

# Copy application code
COPY app.py .

# Non-root user for security best practice
RUN useradd --no-create-home --shell /bin/false appuser && \
    chown -R appuser:appuser /app
USER appuser

ENV PORT=5000
ENV APP_ENV=production

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"

CMD ["python", "app.py"]
