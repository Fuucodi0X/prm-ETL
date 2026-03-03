# PRM ETL Service

On-prem ETL service that extracts demographic data from Oracle/MySQL, performs join-based extraction queries, and produces XSD-validated XML files for PRM ACI batch processing.

## Features
- 3 extraction jobs from centralized config:
  - Oracle `customer` demographic feed
  - Oracle `account` demographic feed
  - MySQL `digital_demographic` feed
- Incremental extraction with watermark checkpoints
- Scheduled runs (cron) and manual trigger API
- XML generation and schema validation with concrete XSD contracts
- Atomic output file drop to shared folder
- Retry with backoff and SMTP failure alerts

## Demo Environment (Docker Compose)
The repo includes a full local demo stack:
- Oracle XE container with seeded customer/account relational data
- MySQL 8 container with seeded digital demographic relational data
- PRM ETL service container

### Start demo stack
```bash
docker compose up --build
```

### Services
- ETL API: `http://localhost:8080`
- Oracle: `localhost:1521` (service `XEPDB1`)
- MySQL: `localhost:3306`

### Demo credentials
- Oracle app user: `ETL_DEMO / etl_demo_password`
- MySQL app user: `etl_user / etl_password`

### Trigger extraction jobs
```bash
curl -X POST http://localhost:8080/jobs/oracle_customer_data/run
curl -X POST http://localhost:8080/jobs/oracle_account_data/run
curl -X POST http://localhost:8080/jobs/mysql_digital_demographic_data/run
```

Generated XML files are written to `./out`.

## Join Complexity in Demo SQL
Each extraction query intentionally contains at least 3 joins:
- `sql/oracle_demographic_a.sql`: 4 joins + 1 left join
- `sql/oracle_demographic_b.sql`: 5 joins
- `sql/mysql_demographic_c.sql`: 4 joins

## XML Contracts
- `schemas/demographic_a.xsd` -> `CustomerDemographics/CustomerRecord`
- `schemas/demographic_b.xsd` -> `AccountDemographics/AccountRecord`
- `schemas/demographic_c.xsd` -> `DigitalDemographics/DigitalRecord`

## Project layout
- `src/prm_etl/`: service implementation
- `config/`: central configuration
- `sql/`: extraction SQL templates
- `schemas/`: XML contracts (XSD)
- `docker/`: demo DB initialization scripts
- `deployment/`: systemd artifacts for VM deployment

## Documentation
- Usage guide: `docs/user-guide.md`
- Demo presentation guide: `docs/demo-guide.md`
- Operational runbook: `docs/runbook.md`
