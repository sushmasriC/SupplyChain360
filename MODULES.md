# HCLTech training checklist

The three core areas are represented. Use this as a demonstration guide. A project demonstrates selected practical topics, not every item in the curriculum.

| Module | Implementation | What to show |
|---|---|---|
| Data warehousing and BI | schema.sql defines sales, shipment and daily inventory facts, dimensions, surrogate keys, product cost history, foreign keys, reporting views and indexes. postgres.sql adds a procedure and materialized daily mart. | Switch 7/30/90/180/365 days, inspect the prior period, choose a category, and explain why daily stock snapshots should not be summed. Show test_scd and Power BI after regeneration. |
| SQL | app.py uses parameter binding, CTEs, joins, conditional measures, grouping, DENSE_RANK and prior-window comparisons. pipeline.py performs incremental inserts, validation, rollback and reconciliation. | Show supplier reliability, then select a bar to inspect late shipments by city. Import the same file twice. |
| NoSQL | mongo_source.py reads a nested MongoDB inbox. export.py upserts tracking documents, indexes shipping.delay and counts delayed events. | Run the mock integration tests, or set MONGO_URI and demonstrate the two connectors separately on a real instance. The web dashboard itself uses SQLite. |
| Python | pipeline.py, app.py, schedule.py and test files cover generators, CSV, JSON, HTTP, logging, transactions and unit tests. monitor.py adds NumPy and Pandas. | Run tests, trigger a demo batch and explain the rejected row. |
| PySpark | export.py reads the relational snapshot, deduplicates, joins, checks revenue with an RDD, aggregates with Spark SQL, computes LAG and partitions Parquet by month. | Run the separate Spark job and inspect data/silver and data/gold. This batch job is not part of a normal web request. |
| End-to-end capstone | File/API ingestion, transformation, durable storage, analytics and optional Gemini-assisted SQL selection and summarization. | Demonstrate a CSV load and Ask 360. Show its business insight, chart, result table and expandable SQL. Without a Gemini key this uses deterministic templates. A live GenAI demonstration requires a configured, tested key. |

Outside scope are a full managed-cloud deployment, streaming, hands-on use of all three clouds, all SCD variants, enterprise governance and comprehensive procedural SQL exercises. publish.py is an optional S3 snapshot uploader.

## Understanding the dashboard

- Sales and contribution are in INR. L means lakh (100,000) and Cr means crore (10 million). Contribution deducts product cost and freight. It excludes other expenses and taxes.
- Compare a selected period against the immediately preceding equal-length window for the same warehouse. An 85% to 87% on-time rate is an increase of 2 percentage points. Missing sales days suppress comparisons. The 365-day demo has no earlier year.
- Zoom with the slider under the chart. This only changes the chart viewport. Use the top controls to change the reporting period. Sales mix filters the products table. Supplier bars filter the warehouse breakdown. Inventory bars filter the inventory table.
- Ask 360 distinguishes average delay (including zero-day delays), late shipment count and late delivery rate. Review both count and rate. A larger supplier may have more late deliveries even with a better on-time rate. The summary identifies where to investigate, not who caused a delay.
- Stock alerts below 25 or above 180 units are fixed demonstration rules. Days of cover use trailing 30 calendar days at each city and product. Fewer than seven days is highlighted. A candidate transfer needs the same product, over 180 units and over 14 days of cover in another visible warehouse. Check actual lead times, pending replenishment and transfer costs. These are illustrative business rules, not forecasts.
- Keep the demo private while write actions are enabled. For a portfolio deployment, add a read-only viewer, protect the importer, and store the database on persistent storage.
