# Deploy the SupplyChain 360 portfolio demo

1. Extract this folder. Create a public or private GitHub repository named SupplyChain360 (without an initial README). Commit and push the project source from this folder. Keep data/, .venv/, benchmark/, .env and credentials excluded.
2. In Render (https://dashboard.render.com/) choose New → Blueprint, connect that repo and choose its main branch. Render reads render.yaml, which specifies a free Python web service. Review the resource settings before creating it. Alternatively choose New → Web Service and use the manual configuration below.
3. Open the generated onrender.com address when the deployment is live. The health URL ends with /health.

| Setting | Value |
|---|---|
| Runtime | Python |
| Branch | main |
| Root directory | Blank (when app.py is at repository root) |
| Build command | pip install -r requirements.txt |
| Start command | python app.py |
| Instance | Free |
| Health Check Path | /health |
| HOST | 0.0.0.0 |
| PUBLIC_DEMO | 1 |
| SEED | 1 |

The .python-version file selects Python 3.12. Render supplies PORT automatically. No API key or database service is required. The one-year dataset is generated on first launch. On a free instance the file system is ephemeral; records are regenerated whenever the service starts without a database. The public demo deliberately disables updates and calls to Gemini. The analytics, SQL assistant, charts, result tables and CSV exports still work.

Local mode is unchanged: run start.bat on Windows; with PUBLIC_DEMO unset, ingestion, simulation and API sync remain available. For a private write-enabled hosted demo, keep APP_PASSWORD configured and PUBLIC_DEMO unset; use persistent storage if you need retained changes.

This configuration deploys the Flask/SQLite showcase. PySpark, MongoDB, PostgreSQL, Power BI and S3 remain separate optional workflows; they are not deployed as managed cloud services by this Blueprint. Review Render's current service limits.
