# PRM ETL Runbook

## Demo Quickstart
1. Run `docker compose up --build`.
2. Wait for Oracle and MySQL health checks to pass.
3. Verify service:
   - `GET /health`
   - `GET /ready`
4. Trigger test runs:
   - `POST /jobs/oracle_customer_data/run`
   - `POST /jobs/oracle_account_data/run`
   - `POST /jobs/mysql_digital_demographic_data/run`
5. Review generated XML files in `out/`.

## API Operations
- List jobs: `GET /jobs`
- Trigger run: `POST /jobs/{job_id}/run`
- Run history: `GET /jobs/{job_id}/runs?limit=50`
- Oracle metadata:
  - `GET /metadata/oracle/tables`
  - `GET /metadata/oracle/tables/{table}/columns`
- MySQL metadata:
  - `GET /metadata/mysql/tables`
  - `GET /metadata/mysql/tables/{table}/columns`

## Data Model Notes
- Oracle customer extraction joins:
  - `CUSTOMERS`
  - `CUSTOMER_SEGMENTS`
  - `CUSTOMER_ADDRESS_MAP`
  - `ADDRESSES`
  - `CONTACT_CHANNELS`
- Oracle account extraction joins:
  - `ACCOUNTS`
  - `CUSTOMERS`
  - `ACCOUNT_PRODUCTS`
  - `BRANCHES`
  - `ACCOUNT_STATUS`
- MySQL digital extraction joins:
  - `digital_customer_identity`
  - `digital_channel_profile`
  - `digital_device_registry`
  - `digital_consent_preferences`
  - `digital_engagement_metrics`

## Failure Handling
- Each job retries up to `retry.max_attempts` with `retry.backoff_seconds`.
- Checkpoint is committed only after XML passes XSD validation and file publish succeeds.
- On retry exhaustion, SMTP alert is sent if alert config is reachable.

## Production Notes
- Use dedicated read-only DB users.
- Replace demo credentials immediately.
- Keep config and secrets outside version control.
