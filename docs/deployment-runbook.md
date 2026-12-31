
# EDXSO Deployment and Rollback Runbook

## Prerequisites

- Docker Engine / Docker Desktop
- Docker Compose
- Configured local `.env`
- Available ports 8000, 3000 and 9090

## Deploy

1. Pull the approved Git commit.
2. Review `.env.example` for required variables.
3. Confirm secrets are supplied securely.
4. Run `docker compose config --quiet`.
5. Run `docker compose up -d --build`.
6. Check `docker compose ps`.
7. Verify `GET /health`.
8. Verify Prometheus targets and Grafana dashboard.
9. Submit a synthetic generation job.
10. Confirm job completion and credit settlement.

## Rollback

1. Identify the last known-good Git commit or image tag.
2. Preserve current logs and incident evidence.
3. Restore the approved application image or source revision.
4. Recreate affected application containers.
5. Do not remove PostgreSQL or Redis volumes.
6. Verify health and generation workflow.
7. Reconcile jobs affected during the deployment.

## Important

Do not run `docker compose down -v` during rollback.

Database schema migrations may require a separate
backward-compatibility or restore plan.

The current Docker Compose deployment is a local demo.
Production deployment requires additional controls,
including HTTPS, secret management and backups.
