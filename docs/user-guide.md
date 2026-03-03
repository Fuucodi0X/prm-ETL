# PRM ETL User Guide

## 1. Purpose
PRM ETL is an on-prem extraction service that:
- connects to Oracle and MySQL,
- runs configured multi-join extraction queries,
- generates XSD-validated XML files,
- drops XML files for downstream batch processing.

Implemented demo jobs:
- `oracle_customer_data`
- `oracle_account_data`
- `mysql_digital_demographic_data`

## 2. Prerequisites
- Docker and Docker Compose (for demo environment)
- Python 3.11+ (for local non-Docker run)
- Network access to target Oracle/MySQL servers (production)

## 3. Project Structure
- `src/prm_etl/`: service code
- `config/jobs.yaml`: job definitions
- `config/system.yaml`: DB and runtime settings
- `sql/*.sql`: extraction SQL templates
- `schemas/*.xsd`: XML contracts
- `out/`: generated XML output
- `state/prm_etl_state.sqlite`: checkpoints and run history

## 4. Quick Start (Docker)
1. Start stack:
```bash
docker compose up -d --build
```
2. Check containers:
```bash
docker compose ps
```
3. Verify API:
```bash
curl http://localhost:8080/health
curl http://localhost:8080/jobs
```

## 5. Run Jobs
Manual trigger:
```bash
curl -X POST http://localhost:8080/jobs/oracle_customer_data/run
curl -X POST http://localhost:8080/jobs/oracle_account_data/run
curl -X POST http://localhost:8080/jobs/mysql_digital_demographic_data/run
```

Check latest run:
```bash
curl "http://localhost:8080/jobs/oracle_customer_data/runs?limit=1"
curl "http://localhost:8080/jobs/oracle_account_data/runs?limit=1"
curl "http://localhost:8080/jobs/mysql_digital_demographic_data/runs?limit=1"
```

## 6. Output Files
Generated XML files are written to `out/`.

Inspect outputs:
```bash
ls -lah out
```

Each successful run returns:
- `status: success`
- `row_count` extracted
- `output_file` path

## 7. Central Configuration
### Jobs
Edit `config/jobs.yaml` to control:
- source (`oracle` or `mysql`)
- schedule (cron)
- SQL file and parameters
- watermark column and initial value
- XML root/record element and XSD
- output directory and filename pattern
- retries and alert recipients

### System
Edit `config/system.yaml` to control:
- runtime checkpoint DB path
- source connection defaults
- alert settings

Environment variables override source credentials, e.g.:
- `PRM_ETL_ORACLE_HOST`, `PRM_ETL_ORACLE_USER`, `PRM_ETL_ORACLE_PASSWORD`
- `PRM_ETL_MYSQL_HOST`, `PRM_ETL_MYSQL_USER`, `PRM_ETL_MYSQL_PASSWORD`

## 8. API Reference
- `GET /health`: liveness
- `GET /ready`: readiness
- `GET /jobs`: list configured jobs
- `POST /jobs/{job_id}/run`: trigger manual run
- `GET /jobs/{job_id}/runs?limit=N`: run history
- `GET /metadata/{source}/tables`: list DB tables
- `GET /metadata/{source}/tables/{table}/columns`: list table columns

## 9. Incremental Extraction Behavior
- Each job stores watermark in `state/prm_etl_state.sqlite`.
- On success, checkpoint advances to newest watermark in extracted data.
- If no new rows exist after last checkpoint, run may succeed with `row_count: 0`.

To replay a job from scratch in demo, remove its checkpoint entry.

## 10. Run Locally (Without Docker)
1. Create virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
```
2. Install:
```bash
pip install -e .[dev]
```
3. Start service:
```bash
python -m prm_etl
```

## 11. Troubleshooting
### API not reachable
- Check `docker compose ps` and `docker compose logs prm-etl`.

### Oracle/MySQL job fails
- Validate credentials in env or `config/system.yaml`.
- Check DB container logs:
```bash
docker compose logs oracle-db
docker compose logs mysql-db
```

### XML validation errors
- Check XSD in `schemas/`.
- Ensure SQL aliases match expected XML element names.

### Repeated dependency download in Docker build
- The project now uses cached dependency layers.
- Ensure you build with BuildKit-enabled Docker and do not disable cache.
