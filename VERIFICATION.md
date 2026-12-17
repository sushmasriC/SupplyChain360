# Version 3 verification

V3 retains the V2 warehouse, the one-year dataset generator, the PySpark batch, the SQL/NoSQL connectors and the existing dashboard pages. Ask 360 adds six approved report templates with deterministic answers, scope, recommendations, metric-switchable charts, detailed tables, export and collapsible SQL.

- 16 local checks plus two mock integration tests, including supported/unsupported questions, empty results, report metadata, stock ranking and supplier metrics.
- Chromium tests at 1440 and 390 pixels cover all five pages, all six Ask 360 reports, metric changes, chart-to-table selection, CSV download, SQL expand/copy and CSV ingestion/deduplication. Requests route through Flask's test client.
- V2 Spark 3.5.5 local processing previously wrote both Parquet layers and reconciled revenue on 152,676 generated orders across 365 days. Spark pipeline code is unchanged in V3. Dates and counts vary by launch date.
- No live external services were configured. Cloud services, real database networking, live Gemini, Power BI Desktop, Windows launcher, Docker and Streamlit still require testing in their target environments. No public deployment performed.
- Apache ECharts 5.6.0 is bundled locally. See static/LICENSE and static/NOTICE.

## Render-ready release
- 18 automated tests pass, including public mode blocking all ingestion endpoints, maintaining read-only analytics and suppressing Gemini even when a key is configured. Chromium browser tests exercise the private/local and public modes. Waitress was also started locally with HOST=0.0.0.0 and PORT=10000, and /health returned HTTP 200.
- Render configuration has been prepared but not deployed to a user's Render account. Verify the public URL after setup.
