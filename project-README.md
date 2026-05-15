# DevOps Automation Suite

> End-to-end DevOps pipeline — Flask health-check API deployed to AWS EC2 via Jenkins CI/CD, provisioned with Ansible, and monitored with an ELK stack.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=flat&logo=flask&logoColor=white)
![Jenkins](https://img.shields.io/badge/Jenkins-CI%2FCD-D24939?style=flat&logo=jenkins&logoColor=white)
![Ansible](https://img.shields.io/badge/Ansible-Automation-EE0000?style=flat&logo=ansible&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?style=flat&logo=docker&logoColor=white)
![AWS](https://img.shields.io/badge/AWS-EC2-232F3E?style=flat&logo=amazonaws&logoColor=white)
![ELK](https://img.shields.io/badge/ELK-Observability-005571?style=flat&logo=elasticsearch&logoColor=white)

---

## Architecture

```
GitHub Push
    │
    ▼
Jenkins Pipeline
    ├── Lint (flake8)
    ├── Test (pytest — 15 tests)
    ├── Docker Build & Push → DockerHub
    └── Ansible Deploy
            │
            ▼
        AWS EC2 (t2.micro)
            ├── Flask App  :5000
            └── Logs ──────────────► ELK Stack
                                        ├── Filebeat  (log shipper)
                                        ├── Elasticsearch (storage)
                                        └── Kibana    :5601 (dashboard)
```

---

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Service info & available endpoints |
| `/health` | GET | Liveness check — returns UP/DOWN |
| `/metrics` | GET | CPU, memory, disk, network stats |
| `/status` | GET | Full system status with warnings |

### Sample response — `/metrics`
```json
{
  "timestamp": "2025-05-10T10:30:00Z",
  "cpu": { "percent_used": 12.5, "core_count": 2 },
  "memory": { "total_gb": 1.0, "used_gb": 0.6, "percent_used": 62.3 },
  "disk": { "total_gb": 20.0, "free_gb": 14.2, "percent_used": 29.0 },
  "network": { "bytes_sent_mb": 45.2, "bytes_recv_mb": 120.8 }
}
```

---

## Project Structure

```
devops-automation-suite/
├── app/
│   ├── app.py              # Flask API (health, metrics, status)
│   ├── requirements.txt    # Python dependencies
│   ├── test_app.py         # 15 pytest unit tests
│   └── Dockerfile          # Multi-stage Docker build
├── ansible/
│   ├── inventory.ini       # EC2 host config
│   ├── provision.yml       # Install Docker on EC2
│   └── deploy.yml          # Pull image & run container
├── jenkins/
│   └── Jenkinsfile         # 7-stage CI/CD pipeline
├── elk/
│   ├── docker-compose.yml  # ELK + app stack
│   └── filebeat.yml        # Log shipper config
└── README.md
```

---

## Quick Start

### 1. Run locally with Docker

```bash
git clone https://github.com/gayatripalde11/devops-automation-suite.git
cd devops-automation-suite/app

docker build -t devops-automation-suite .
docker run -p 5000:5000 devops-automation-suite

# Test the API
curl http://localhost:5000/health
curl http://localhost:5000/metrics
curl http://localhost:5000/status
```

### 2. Run tests

```bash
cd app
pip install -r requirements.txt
pytest test_app.py -v
```

### 3. Spin up full ELK monitoring stack

```bash
cd elk
docker-compose up -d

# Wait ~60 seconds for ELK to start, then:
# App:           http://localhost:5000
# Kibana:        http://localhost:5601
# Elasticsearch: http://localhost:9200
```

### 4. Deploy to AWS EC2 with Ansible

```bash
# 1. Update ansible/inventory.ini with your EC2 IP
# 2. Set your .pem key path

# Provision EC2 (run once)
cd ansible
ansible-playbook provision.yml -i inventory.ini

# Deploy app
ansible-playbook deploy.yml -i inventory.ini
```

---

## Jenkins Pipeline Stages

| Stage | What it does |
|---|---|
| Checkout | Pulls latest code from GitHub |
| Lint | Runs flake8 Python linter |
| Test | Runs 15 pytest unit tests, publishes JUnit results |
| Docker Build | Builds multi-stage Docker image |
| Docker Push | Pushes to DockerHub with build tag |
| Deploy | Triggers Ansible deploy playbook on EC2 |
| Smoke Test | Hits `/health` endpoint to verify live deployment |

---

## Jenkins Setup

1. Install Jenkins with Docker support
2. Add DockerHub credentials (ID: `dockerhub-credentials`)
3. Create a Pipeline job pointing to this repo
4. Add your EC2 SSH key to Jenkins credentials
5. Run the pipeline — all 7 stages should go green

---

## Monitoring — Kibana Dashboard

After starting the ELK stack, import the dashboard:

1. Open Kibana at `http://localhost:5601`
2. Go to **Stack Management → Saved Objects → Import**
3. Import `elk/dashboard.json`
4. Open **Dashboards → DevOps Suite Monitor**

The dashboard shows real-time request rate, endpoint hit counts, and log level distribution.

---

## Author

**Gayatri Palde** — DevOps Engineer at Wipro Technologies

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/gayatripalde11)
[![GitHub](https://img.shields.io/badge/GitHub-gayatripalde11-181717?style=flat&logo=github)](https://github.com/gayatripalde11)
