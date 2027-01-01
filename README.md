
# EDXSO DevSecOps & Product Security Assignment

[DevSecOps Security Scanning]

A containerized backend that simulates video generation, built to show asynchronous job processing, credit integrity, failure recovery, monitoring and security automation.

## Highlights

| Problem | How it is addressed |
|---|---|
| Long-running requests | Jobs run asynchronously on Celery workers with status tracking |
| Duplicate submissions | Idempotent job creation |
| Incorrect billing | Credit reservation and settlement |
| Worker crashes | Worker failure recovery (prototype) |
| Unauthorized access | Authentication and object-level authorization |
| API abuse | Redis-backed rate limiting |
| Limited visibility | Prometheus metrics, Grafana and operational alerts |

## Architecture

```mermaid
flowchart LR
    Client --> API[FastAPI]
    API --> DB[(PostgreSQL)]
    API --> Redis[(Redis)]
    Redis --> Worker[Celery worker]
    Worker --> DB
    Prometheus --> API
    Prometheus --> Exporter[Metrics exporter]
    Exporter --> DB
    Grafana --> Prometheus
```

Details: [Architecture](docs/architecture.md)

## Security Pipeline

GitHub Actions runs on every push and pull request to `main`.

| Check | Tool | Purpose |
|---|---|---|
| Dependency scan | pip-audit | Known vulnerabilities in Python packages |
| Secret detection | Gitleaks | Secrets anywhere in Git history |
| Image scan | Trivy | HIGH and CRITICAL vulnerabilities in both images |

The image gate uses `--ignore-unfixed`, so it blocks only vulnerabilities that have an available fix. Unfixed vulnerabilities may still be present and should be reviewed periodically. Scan reports are saved as workflow artifacts.

## Technology Stack

- **API:** Python, FastAPI
- **Background jobs:** Celery, Redis
- **Database:** PostgreSQL, SQLAlchemy
- **Infrastructure:** Docker, Docker Compose
- **Monitoring:** Prometheus, Grafana
- **Load testing:** Grafana k6
- **CI/CD:** GitHub Actions

## Quick Start

```bash
git clone https://github.com/Ketanj20/EDXSO-DEVSECOPS.git
cd EDXSO-DEVSECOPS
cp .env.example .env   # then set local test credentials
docker compose up -d --build
```

| Service | URL |
|---|---|
| API docs | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/generate` | Submit generation job |
| GET | `/api/jobs/{job_id}` | Check job status |
| GET | `/api/credits` | View user credits |
| GET | `/metrics` | Prometheus metrics |

## Documentation and Evidence

- [Security Findings](docs/security-findings.md)
- [Security Triage Runbook](docs/trust.md)
- [Deployment Runbook](docs/deployment-runbook.md)
- [Load Test Report](docs/load-test-report.md)
- [Incident Postmortem](docs/incident-postmortem.md)

Test results are in `load-tests/results/` and screenshots are in `docs/`.

## Limitations and Next Steps

| Current limitation | Next step |
|---|---|
| Video generation is simulated | Add a real generation service and object storage |
| HTTP Basic authentication for the local demo | HTTPS with stronger authentication and session management |
| Worker recovery is a prototype | Durable dispatch, heartbeats and retry backoff |

## AI Assistance Disclosure

ChatGPT and GitHub Copilot helped draft implementation examples, documentation and testing procedures. Code, test results and security findings should be independently verified.