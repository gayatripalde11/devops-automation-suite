import logging
import os
import platform
import time
from datetime import datetime

import psutil
from flask import Flask, jsonify, request

app = Flask(__name__)

# ── Structured JSON logging ──────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format='{"time":"%(asctime)s","level":"%(levelname)s","message":"%(message)s"}',
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger(__name__)

START_TIME = time.time()


# ── Helper ───────────────────────────────────────────────────────────────────
def get_uptime():
    seconds = int(time.time() - START_TIME)
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours}h {minutes}m {seconds}s"


# ── Routes ───────────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    """Basic liveness check — returns UP if the service is running."""
    logger.info("Health check requested from %s", request.remote_addr)
    return jsonify({
        "status": "UP",
        "service": "devops-automation-suite",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "uptime": get_uptime(),
    }), 200


@app.route("/metrics", methods=["GET"])
def metrics():
    """Returns real-time CPU, memory, disk, and network stats via psutil."""
    logger.info("Metrics requested from %s", request.remote_addr)

    cpu_percent   = psutil.cpu_percent(interval=1)
    memory        = psutil.virtual_memory()
    disk          = psutil.disk_usage("/")
    net           = psutil.net_io_counters()

    data = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "cpu": {
            "percent_used": cpu_percent,
            "core_count":   psutil.cpu_count(logical=True),
        },
        "memory": {
            "total_gb":     round(memory.total   / (1024 ** 3), 2),
            "used_gb":      round(memory.used    / (1024 ** 3), 2),
            "available_gb": round(memory.available / (1024 ** 3), 2),
            "percent_used": memory.percent,
        },
        "disk": {
            "total_gb":  round(disk.total / (1024 ** 3), 2),
            "used_gb":   round(disk.used  / (1024 ** 3), 2),
            "free_gb":   round(disk.free  / (1024 ** 3), 2),
            "percent_used": disk.percent,
        },
        "network": {
            "bytes_sent_mb": round(net.bytes_sent / (1024 ** 2), 2),
            "bytes_recv_mb": round(net.bytes_recv / (1024 ** 2), 2),
        },
    }
    logger.info("Metrics collected: CPU=%.1f%% MEM=%.1f%%", cpu_percent, memory.percent)
    return jsonify(data), 200


@app.route("/status", methods=["GET"])
def status():
    """Full system status — combines health + metrics + environment info."""
    logger.info("Status requested from %s", request.remote_addr)

    memory = psutil.virtual_memory()
    disk   = psutil.disk_usage("/")

    # Determine overall system health
    warnings = []
    if psutil.cpu_percent(interval=0.5) > 85:
        warnings.append("High CPU usage detected")
    if memory.percent > 85:
        warnings.append("High memory usage detected")
    if disk.percent > 90:
        warnings.append("Low disk space")

    overall = "DEGRADED" if warnings else "HEALTHY"

    return jsonify({
        "overall_status": overall,
        "warnings":       warnings,
        "environment": {
            "hostname":       platform.node(),
            "os":             platform.system(),
            "os_version":     platform.release(),
            "python_version": platform.python_version(),
            "app_env":        os.getenv("APP_ENV", "development"),
        },
        "uptime":    get_uptime(),
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }), 200


@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "service":  "DevOps Automation Suite",
        "author":   "Gayatri Palde",
        "version":  "1.0.0",
        "endpoints": ["/health", "/metrics", "/status"],
    }), 200


# ── Error handlers ───────────────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found", "status": 404}), 404


@app.errorhandler(500)
def server_error(e):
    logger.error("Internal server error: %s", str(e))
    return jsonify({"error": "Internal server error", "status": 500}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    logger.info("Starting DevOps Automation Suite on port %d", port)
    app.run(host="0.0.0.0", port=port, debug=False)
