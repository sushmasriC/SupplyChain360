# SupplyChain 360
See MODULES.md for the HCLTech syllabus mapping and how to read the charts. For a clean upgrade stop the old app first and extract into a new directory. Do not copy the old .venv or data folders.
### HCLTech Cloud Data Engineer training · Retail operations and business intelligence

**Quick start on Windows** — Extract the ZIP, install Python 3.12 with Python on PATH, and double-click **start.bat**. Allow the first installation to finish. Keep the terminal open. Visit http://127.0.0.1:8080 if the browser opens early. Stop with Ctrl+C. First installation needs internet. Run from a fresh folder. A previously seeded database is never expanded automatically. The basic dashboard works offline after installation.

For macOS/Linux or a manual launch, open a terminal in this folder.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

On Windows use `python` and activate with `.venv\Scripts\activate.bat` in Command Prompt. The rest of the commands assume an activated environment.

## Five-minute demo

1. Overview → Hyderabad → 7 days. Hover on chart points. Switch revenue to profit. Check that category and product totals reconcile. Export warehouse performance.
2. Inventory → Reorder. Search for a city or product. Each row is one product at one warehouse. Below 25 units triggers reorder. Above 180 means surplus.
3. Suppliers → compare the on-time rank, delayed shipment count and average delay including zero-delay shipments.
4. Pipelines → Simulate next day. This advances the dataset clock, adds one daily stock snapshot and deliberately rejects one malformed row. Download the example CSV and import it twice. The second run skips the existing ID. The sample has a fixed date. Change it to the latest order date to include it in the current report window.
5. Ask 360 → Lowest stock. Read the answer and recommended next step. Hover or click a chart bar to inspect and highlight a result row. Download the result CSV. Expand **View SQL query** to inspect or copy the read-only query. Try Supplier delays and Most late shipments to compare average delay and raw late counts. The assistant reports all warehouses independently of dashboard filters. The previous month is relative to the latest order date; stock refers to the latest inventory snapshot.

## Architecture & data dictionary

Python sources → immutable JSON Lines batches in data/raw → validation, deduplication and transaction in SQLite → sales and stock reporting views → Flask/Waitress dashboard. Optional snapshot jobs feed PySpark, PostgreSQL, MongoDB and Power BI. The web app reads SQLite. Explicitly republish downstream snapshots after changes. Use one application instance and a persistent local volume.

- Initial data is synthetic. There are 365 days, six Indian warehouses, eight vendors, 60 products and 500 customer IDs. Inventory is independently simulated. Ingesting an order does not decrement inventory. The application models completed shipments only. A true fulfillment rate needs open and cancelled orders.
- fact_sales has one product per completed order. Revenue = quantity × selling price. Contribution = revenue − versioned unit cost × quantity − freight. INR amounts use whole rupees. fact_shipment stores one delay in days and one freight amount per order. fact_inventory is a daily snapshot, so avoid summing across dates.
- dim_product name corrections overwrite the current label (Type 1). Updating cost creates dated versions in product_history (Type 2, daily granularity, exclusive end date). Same-day corrections replace that day's cost. Existing facts retain their surrogate key. dim_date, dim_customer, dim_supplier and dim_warehouse supply calendar, customer segment, vendor and geographic attributes.
- Dashboard windows end on the maximum accepted order day. Duplicates use first-write-wins. Quality = loaded / (loaded + rejected) for the latest 50 runs. Raw records persist even when a load rolls back. Runs record completion UTC, duration, errors and counts. Rejection details live in rejects. Preserve both data/raw and warehouse.db for audits.
- Inspect schema.sql for constraints, indexes and joins. postgres.sql adds a materialized daily mart and refresh procedure. The PostgreSQL target is a reporting replica without the SQLite triggers and constraints.

## Inputs

CSV example in static/example.csv. Supply a header and UTF-8 records with these fields.

| Field | Allowed values |
|---|---|
| order_id | Unique text up to 100 characters |
| day | YYYY-MM-DD |
| warehouse, supplier, product, customer | IDs 1–6, 1–8, 1–60, 1–500 respectively |
| qty, price | Positive integers up to 10000 and 1000000 |
| delay, freight | Nonnegative integers up to 365 and 1000000 |

Set **ORDERS_API** in the server environment to a trusted endpoint returning a JSON array with those fields. Use Sync API or run `python schedule.py` in a separate process for an immediate sync and subsequent 24-hour intervals. Keep API batches bounded. Use `SEED=0` on first startup to suppress demo orders. Reference dimensions stay seeded. Set SC_DATA to isolate datasets. No real business or customer data is included.

## Optional integrations

Install `python -m pip install -r full.txt` in a Python 3.12 environment. Use Java 17 for Spark. Commands use environment variables. Only Docker Compose reads .env automatically.

| Command | Result |
|---|---|
| python export.py | Refresh CSVs under data/bi |
| spark-submit --master local[2] export.py --spark | Deduplicate, join, validate revenue via RDD, aggregate using Spark SQL and LAG, write monthly silver and daily gold Parquet. Use Linux or WSL for Spark. |
| python export.py --postgres | Set PG_DSN to a dedicated PostgreSQL database URI. Replaces reporting tables in supply360 in a transaction. Requires CREATE privileges. |
| python export.py --mongo | Set MONGO_URI. Upserts raw shipping events and indexes nested delays in supply360.tracking. |
| python mongo_source.py | Loads supply360.inbox documents with the CSV fields and nested shipping.delay and shipping.freight. Unprocessed documents are reread. Unique order IDs prevent duplicates. |
| streamlit run monitor.py --server.address 127.0.0.1 | Optional Pandas/NumPy run monitor and p95 latency. Keep this local. |
| python powerbi.py | Generate Power BI Desktop project with machine-specific paths. Open PowerBI/Operations.pbip and refresh. Enable PBIP/PBIR support if required. Regeneration overwrites generated definitions, so copy custom reports first. |
| python publish.py | After Spark export, use SC_BUCKET and AWS credentials with PutObject access to a private S3 bucket. Uploads reporting CSVs and Parquet under a UTC prefix. Only consume prefixes with _SUCCESS. Cloud charges may apply. |
| python scale.py | Build a separate benchmark folder containing one million orders and one million shipments. Allow several GB of free space. Set SC_DATA to its absolute path before starting the app or exporting. |

Power BI fallback if a Desktop version rejects the project format — import sales.csv, stock.csv and runs.csv from data/bi. Use the measures in Operations.SemanticModel/model.bim. The three report pages cover sales, inventory and runs. No binary PBIX is included.

**Gemini** — Set GEMINI_API_KEY and optionally GEMINI_MODEL before launch. The assistant restricts generated SQL to six exact templates, validates locally and sends the question and approved report choices for selection, then matching aggregate results for interpretation. Without a key or when selection fails, a keyword matcher uses the same reports. Check displayed results against any generated summary. Questions and aggregate data may leave your device when Gemini is configured.

## Deployment

For a private demo, copy .env.example to .env and set a strong random APP_PASSWORD. Run `docker compose up --build -d`. Open http://127.0.0.1:8080 and use any username with the configured password. `docker compose down` preserves the named volume. The image contains the web app only.

For a cloud VM with Docker Compose, copy this folder without secrets or local data, configure .env on the VM and run the same command. Access through an SSH tunnel with `ssh -L 8080:127.0.0.1:8080 user@your-vm`. Keep port 8080 private. For public access add TLS, individual authentication, role controls, rate limits and backups first. This is a shared training workspace with write access for anyone signed in. No multi-user isolation. Do not commit credentials, raw data or generated local BI paths. Coordinate snapshot jobs so they do not overlap.

## Verification

Run `python test_project.py` for sixteen local tests. Install mongomock for `python test_connectors.py` (mock API, Gemini and MongoDB). For UI tests install playwright, run `python -m playwright install chromium`, then `python browser_test.py`. The UI test routes Chromium requests through Flask's test client. Run tests in a fresh shell without production credentials. Tests use temporary data. No cloud account is needed. Ask 360 now uses deterministic business summaries, explicit scope, metric-switchable charts, full result tables, CSV export and a collapsible SQL viewer. Optional Gemini commentary is separate from the calculated answer.

## Render portfolio deployment

See [DEPLOY_RENDER.md](DEPLOY_RENDER.md). The included render.yaml creates a free read-only portfolio web service. Local operation is unchanged. Public mode leaves the reports, chart interaction, SQL assistant and CSV export available and prevents unauthenticated write operations and paid LLM calls.
