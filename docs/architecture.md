
flowchart TD
    U[Authenticated API Client] --> API[FastAPI Backend]
    API --> AUTH[Authentication and Rate Limiting]
    AUTH --> DB[(PostgreSQL)]
    API --> R[(Redis Broker)]
    R --> W[Celery Worker]
    W --> DB
    REC[Recovery Service] --> DB
    REC --> R

    API --> P[Prometheus]
    EXP[Metrics Exporter] --> P
    DB --> EXP
    R --> EXP
    P --> G[Grafana]

    GH[GitHub Actions] --> PA[pip-audit]
    GH --> GL[Gitleaks]
    GH --> TR[Trivy]
