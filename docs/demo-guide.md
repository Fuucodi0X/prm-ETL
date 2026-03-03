# PRM ETL Demo Guide

## 1. Demo Objective
Demonstrate that PRM ETL can:
1. extract from Oracle and MySQL,
2. run complex join-based queries,
3. produce XML that conforms to XSD contracts,
4. maintain reliable run history and checkpoints.

## 2. Demo Duration
- 10 to 15 minutes

## 3. Demo Script (Step-by-Step)

### Step A: Start Environment
```bash
docker compose up -d --build
```
Show:
```bash
docker compose ps
```
Expected:
- `oracle-db` healthy
- `mysql-db` healthy
- `prm-etl` running

### Step B: Show Config-Centric Design
Open and explain:
- `config/jobs.yaml`
- `config/system.yaml`

Key points to say:
- all extraction logic is centrally configured,
- 3 jobs defined (2 Oracle, 1 MySQL),
- schedule/manual run supported.

### Step C: Show Join Complexity in SQL
Open:
- `sql/oracle_demographic_a.sql`
- `sql/oracle_demographic_b.sql`
- `sql/mysql_demographic_c.sql`

Key points to say:
- each extraction uses at least 3 joins,
- Oracle jobs represent customer and account domains,
- MySQL job represents digital demographic domain.

### Step D: Show XML Contracts
Open:
- `schemas/demographic_a.xsd`
- `schemas/demographic_b.xsd`
- `schemas/demographic_c.xsd`

Key points to say:
- XML structure is explicit and versionable,
- output is validated before file publish.

### Step E: Run the 3 Extractions
```bash
curl -X POST http://localhost:8080/jobs/oracle_customer_data/run
curl -X POST http://localhost:8080/jobs/oracle_account_data/run
curl -X POST http://localhost:8080/jobs/mysql_digital_demographic_data/run
```
Expected:
- each returns JSON with `status` (normally `success`)
- includes `run_id` and `job_id`

### Step F: Show Run History
```bash
curl "http://localhost:8080/jobs/oracle_customer_data/runs?limit=1"
curl "http://localhost:8080/jobs/oracle_account_data/runs?limit=1"
curl "http://localhost:8080/jobs/mysql_digital_demographic_data/runs?limit=1"
```
Expected:
- `status: success`
- `row_count` populated
- `output_file` path populated

### Step G: Show Produced XML Files
```bash
ls -lah out
```
Open one file from each feed and show:
- root element matches XSD
- record elements match schema field names

## 4. Suggested Narration
- "This service is on-prem and can connect to Oracle and MySQL with centralized config."
- "Each feed is extracted through multi-join SQL, then transformed into XML and validated against XSD."
- "Only validated outputs are atomically published for batch consumption."
- "Run history and checkpointing provide reliability and operational traceability."

## 5. Demo Reset Commands
If you need a clean rerun:
```bash
docker compose down -v
docker compose up -d --build
```

If you need to replay just one job from initial watermark, remove its checkpoint:
```bash
docker compose exec -T prm-etl python -c "import sqlite3; c=sqlite3.connect('/app/state/prm_etl_state.sqlite'); c.execute(\"DELETE FROM checkpoints WHERE job_id='mysql_digital_demographic_data'\"); c.commit(); c.close()"
```

## 6. Common Demo Questions and Answers
- Q: "Why did a run succeed with zero rows?"
- A: "Incremental watermark already consumed current data. Reset checkpoint or insert new source rows."

- Q: "How do we add a new extraction type?"
- A: "Add a new job in `config/jobs.yaml`, add SQL template and XSD, no service code changes required for standard flows."

- Q: "How is reliability handled?"
- A: "Retries, run history persistence, checkpointing, XSD validation before publish, and atomic file output."
