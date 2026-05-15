import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


# ── /health ──────────────────────────────────────────────────────────────────

def test_health_returns_200(client):
    response = client.get("/health")
    assert response.status_code == 200


def test_health_status_is_up(client):
    data = client.get("/health").get_json()
    assert data["status"] == "UP"


def test_health_has_uptime(client):
    data = client.get("/health").get_json()
    assert "uptime" in data


def test_health_has_timestamp(client):
    data = client.get("/health").get_json()
    assert "timestamp" in data


# ── /metrics ─────────────────────────────────────────────────────────────────

def test_metrics_returns_200(client):
    response = client.get("/metrics")
    assert response.status_code == 200


def test_metrics_has_cpu(client):
    data = client.get("/metrics").get_json()
    assert "cpu" in data
    assert "percent_used" in data["cpu"]


def test_metrics_has_memory(client):
    data = client.get("/metrics").get_json()
    assert "memory" in data
    assert "percent_used" in data["memory"]


def test_metrics_has_disk(client):
    data = client.get("/metrics").get_json()
    assert "disk" in data
    assert "free_gb" in data["disk"]


def test_metrics_has_network(client):
    data = client.get("/metrics").get_json()
    assert "network" in data


# ── /status ──────────────────────────────────────────────────────────────────

def test_status_returns_200(client):
    response = client.get("/status")
    assert response.status_code == 200


def test_status_has_overall_status(client):
    data = client.get("/status").get_json()
    assert data["overall_status"] in ["HEALTHY", "DEGRADED"]


def test_status_has_environment(client):
    data = client.get("/status").get_json()
    assert "environment" in data
    assert "hostname" in data["environment"]


# ── / index ──────────────────────────────────────────────────────────────────

def test_index_returns_200(client):
    response = client.get("/")
    assert response.status_code == 200


def test_index_lists_endpoints(client):
    data = client.get("/").get_json()
    assert "/health" in data["endpoints"]
    assert "/metrics" in data["endpoints"]
    assert "/status" in data["endpoints"]


# ── 404 ──────────────────────────────────────────────────────────────────────

def test_404_on_unknown_route(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
