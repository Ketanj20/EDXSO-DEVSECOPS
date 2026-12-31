
# EDXSO DevSecOps & Product Security Assignment

A containerized video generation backend demonstrating asynchronous job processing, credit integrity, failure recovery, monitoring, security controls and automated vulnerability scanning.

## Technology Stack

- **API:** Python, FastAPI
- **Background jobs:** Celery, Redis
- **Database:** PostgreSQL, SQLAlchemy
- **Infrastructure:** Docker, Docker Compose
- **Monitoring:** Prometheus, Grafana
- **Security:** Redis rate limiting, HTTP authentication, authorization, pip-audit, Gitleaks, Trivy
- **Load testing:** Grafana k6
- **CI/CD:** GitHub Actions

## Features

- Asynchronous video generation simulation
- Job status tracking
- Idempotent job creation
- Credit reservation and settlement
- Worker failure recovery
- Database-backed job metrics
- API monitoring and operational alerts
- Authentication and object-level authorization
- Rate limiting
- Automated security scanning

## Quick Start

1. Clone the repository.
2. Copy `.env.example` to `.env`.
3. Configure local test credentials.
4. Run `docker compose up -d --build`.
5. Open FastAPI at `http://localhost:8000/docs`.
6. Open Prometheus at `http://localhost:9090`.
7. Open Grafana at `http://localhost:3000`.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/generate` | Submit generation job |
| GET | `/api/jobs/{job_id}` | Check job status |
| GET | `/api/credits` | View user credits |
| GET | `/metrics` | Prometheus metrics |

## Documentation

- [Architecture](docs/architecture.md)
- [Security Findings](docs/security-findings.md)
- [Security Triage Runbook](docs/trust.md)
- [Deployment Runbook](docs/deployment-runbook.md)
- [Load Test Report](docs/load-test-report.md)
- [Incident Postmortem](docs/incident-postmortem.md)

## Evidence

 Test results are stored in  `load-tests/results/` and Screenshots are in /docs.

## Limitations

The application simulates video generation. It does not produce real videos or provide production object storage.

HTTP Basic authentication is used for the local demo. Production deployment requires HTTPS and a stronger authentication and session-management design.

The worker recovery system is a prototype and should be enhanced with durable dispatch, heartbeats and retry backoff before production use.

## AI Assistance Disclosure

ChatGPT and CoPilot  assistance was used to help draft implementation examples, documentation and testing procedures. The submitted code, test results and security findings should be independently verified by the user.
