# SupplyChain 360

### End-to-End Data Engineering & Business Intelligence Platform

SupplyChain 360 is a cloud-ready data engineering platform that transforms raw supply chain data into actionable business insights through automated ETL pipelines, dimensional data warehousing, scalable batch processing and interactive analytics.

## Live Demo

- **Application:** [SupplyChain 360](https://supplychain-360.onrender.com)
- **GitHub:** [Source Code](https://github.com/sushmasriC/SupplyChain360)

> The application is hosted on Render's free tier. The first request after a period of inactivity may take longer to load.

---

## Problem Statement

Retail and supply chain organizations generate large volumes of data from customer orders, warehouses, inventory systems, suppliers and shipment operations.

When this data is distributed across multiple sources, organizations face challenges such as:

- Inconsistent and duplicate records
- Limited visibility into inventory levels
- Difficulty monitoring supplier performance
- Delayed and inefficient business reporting
- Increased complexity in processing large datasets
- Difficulty extracting meaningful business insights

SupplyChain 360 addresses these challenges through a centralized data engineering and analytics platform.

## Proposed Solution

The platform integrates multiple data sources, performs automated data validation and transformation, stores structured data in a dimensional warehouse and provides interactive business intelligence dashboards.

The system follows a batch ETL architecture with an additional PySpark processing workflow for scalable transformations and analytical data exports.

---

## Key Features

### Operations Analytics

- Revenue and contribution analysis
- Order and shipment performance
- Interactive sales trend visualization
- Product category analysis
- Warehouse-level performance comparison
- Previous-period performance comparisons
- Automated business summaries

### Inventory Intelligence

- Warehouse-wise inventory monitoring
- Low-stock and surplus-stock identification
- Inventory valuation
- Demand-based stock coverage estimation
- Product-level filtering
- Inventory replenishment recommendations

### Supplier Analytics

- Supplier performance ranking
- On-time delivery analysis
- Delayed shipment monitoring
- Average delivery delay calculation
- Freight cost analysis
- Warehouse-level supplier breakdown

### Data Engineering Pipelines

- CSV and JSON data ingestion
- REST API integration
- Batch ETL processing
- Data validation and cleansing
- Duplicate record prevention
- Incremental data loading
- Rejected record tracking
- Pipeline execution monitoring
- Data quality reporting

### Ask 360 — Intelligent Analytics Assistant

A natural-language analytics interface that allows users to explore warehouse data without manually writing SQL.

Features include:

- Natural-language analytical questions
- Controlled SQL query selection
- Human-readable business insights
- Actionable recommendations
- Interactive result charts
- Detailed result tables
- Expandable SQL query viewer
- CSV result export
- Optional Gemini integration

Example questions:

- Which warehouse has the lowest stock?
- Which supplier has the highest average delivery delay?
- Which supplier has the most late shipments?
- Which city generates the highest revenue?
- What was our revenue last month?
- Which products sell the most units?

---

## System Architecture

```mermaid
flowchart TD
    A[CSV / JSON / REST APIs / Synthetic Data] --> B[Python Data Ingestion]
    B --> C[Raw Data Storage - JSON Lines]
    C --> D[Validation and Transformation]
    D --> E[Dimensional Data Warehouse - SQLite]

    E --> F[SQL Analytics]
    F --> G[Flask REST API]
    G --> H[Interactive BI Dashboards]
    G --> I[Ask 360 Analytics Assistant]

    E --> J[Warehouse Snapshot Export]
    J --> K[PySpark Batch Processing]
    K --> L[Silver and Gold Parquet Layers]

    J --> M[PostgreSQL Reporting Replica]
    J --> N[Power BI Reports]
    C --> O[MongoDB Integration]

    L --> P[Optional AWS S3 Publishing]

    H --> Q[Render Cloud Deployment]
    I --> Q
```

---

## Data Engineering Workflow

| Stage | Process |
|---|---|
| Extraction | Collect data from files, APIs and synthetic sources |
| Ingestion | Preserve source records in JSON Lines format |
| Validation | Identify missing, invalid and duplicate records |
| Transformation | Clean, standardize and structure business data |
| Loading | Store validated records in fact and dimension tables |
| Processing | Execute SQL analytics and PySpark batch transformations |
| Visualization | Generate interactive dashboards and business reports |
| Deployment | Serve the application through a cloud-hosted web service |

---

## Dataset Overview

The platform automatically generates a synthetic retail dataset covering one year of business operations.

| Entity | Approximate Volume |
|---|---:|
| Sales orders | 150,000+ |
| Shipments | 150,000+ |
| Inventory records | 131,400 |
| Warehouses | 6 |
| Suppliers | 8 |
| Products | 60 |
| Customer IDs | 500 |
| Historical coverage | 365 days |

The dataset represents warehouses across Hyderabad, Mumbai, Bengaluru, Delhi, Chennai and Pune.

An additional benchmark generator supports one million orders and one million shipment records for larger-scale demonstrations.

All data is synthetic. No real customer or confidential business information is used.

---

## Data Warehouse Design

The project implements dimensional modelling using multiple fact tables and shared dimension tables.

### Fact Tables

| Table | Description |
|---|---|
| `fact_sales` | Order quantities and selling prices |
| `fact_shipment` | Shipment delays and freight expenses |
| `fact_inventory` | Daily warehouse inventory snapshots |

### Dimension Tables

| Table | Description |
|---|---|
| `dim_customer` | Customer information and segmentation |
| `dim_product` | Product details and categories |
| `dim_supplier` | Supplier information |
| `dim_warehouse` | Warehouse and geographical information |
| `dim_date` | Calendar attributes |
| `product_history` | Historical product cost versions |

### Data Warehousing Concepts

- Dimensional modelling
- Fact and dimension tables
- Surrogate keys
- Slowly Changing Dimensions — Types 1 and 2
- Referential integrity
- Indexing and query optimization
- Reporting views
- Materialized reporting marts in PostgreSQL
- Data reconciliation

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Backend | Flask, Waitress |
| Frontend | HTML, CSS, JavaScript |
| Data Visualization | Apache ECharts |
| Relational Database | SQLite, PostgreSQL |
| NoSQL Integration | MongoDB |
| Data Processing | Apache Spark, PySpark |
| Data Analysis | Pandas, NumPy |
| Storage Formats | CSV, JSON Lines, Apache Parquet |
| Business Intelligence | Power BI |
| Analytics Assistant | SQL Templates, Optional Gemini API |
| Cloud Integration | AWS S3 |
| Containerization | Docker |
| Deployment | Render |
| Version Control | Git, GitHub |
| Testing | unittest, Playwright, mongomock |

The main web application uses SQLite for lightweight deployment. PostgreSQL, MongoDB, PySpark, Power BI and AWS S3 integrations are available as separate workflows.

---

## About PySpark Processing

The project includes a separate PySpark batch processing pipeline designed to demonstrate scalable data processing.

The workflow performs:

- Warehouse snapshot ingestion
- DataFrame transformations
- Duplicate removal
- Fact and dimension joins
- Spark SQL aggregations
- Window functions
- RDD-based revenue reconciliation
- Partitioned Parquet generation

### Storage Layers

| Layer | Purpose |
|---|---|
| Bronze | Original source records preserved in JSON Lines |
| Silver | Cleaned and transformed analytical records |
| Gold | Aggregated business-ready analytical datasets |

---

## Installation and Setup

### Prerequisites

- Python 3.12 recommended
- Git
- Java 17 for optional PySpark processing

### Clone the Repository

```bash
git clone https://github.com/sushmasriC/SupplyChain360.git
cd SupplyChain360
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Run the Application

```bash
python app.py
```

Open the application at:

```text
http://127.0.0.1:8080
```

Alternatively, Windows users can launch the project using:

```powershell
.\start.bat
```

The initial dataset and warehouse are generated automatically during the first execution.

No API key or external database is required to run the core application.

---

## Optional Integrations

Install additional dependencies:

```bash
python -m pip install -r full.txt
```

### Export Warehouse Snapshots

```bash
python export.py
```

### Run PySpark Processing

```bash
spark-submit --master local[2] export.py --spark
```

### Export to PostgreSQL

Configure the `PG_DSN` environment variable and execute:

```bash
python export.py --postgres
```

### MongoDB Integration

Configure the `MONGO_URI` environment variable and execute:

```bash
python export.py --mongo
```

To ingest supported MongoDB inbox documents:

```bash
python mongo_source.py
```

### Power BI Integration

```bash
python powerbi.py
```

Open the generated Power BI project:

```text
PowerBI/Operations.pbip
```

The reporting dataset can also be imported manually from the generated CSV files.

### Streamlit Pipeline Monitor

```bash
streamlit run monitor.py --server.address 127.0.0.1
```

### Large Dataset Benchmark

```bash
python scale.py
```

This generates a separate benchmark dataset containing one million orders and one million shipments.

### AWS S3 Publishing

Configure AWS credentials and the `SC_BUCKET` environment variable before running:

```bash
python publish.py
```

Cloud publishing may incur service charges.

---

## Project Structure

```text
SupplyChain360/
│
├── app.py                 # Flask application and REST endpoints
├── pipeline.py            # Data ingestion, ETL and validation
├── business_reports.py    # Analytical SQL reports and insights
├── schema.sql             # Dimensional data warehouse schema
├── postgres.sql           # PostgreSQL reporting mart
├── export.py              # Spark and database exports
├── mongo_source.py        # MongoDB data ingestion
├── powerbi.py             # Power BI project generation
├── monitor.py             # Pipeline monitoring
├── schedule.py            # Scheduled API ingestion
├── scale.py               # Large-scale dataset generator
├── publish.py             # AWS S3 publishing
│
├── static/
│   ├── index.html         # Application interface
│   ├── ui.js              # Dashboard functionality
│   ├── analytics.js       # Interactive visualizations
│   ├── ask.js             # Analytics assistant interface
│   └── example.csv        # Sample input file
│
├── PowerBI/               # Business intelligence report project
├── data/                  # Automatically generated local data
│
├── test_project.py        # Core functionality tests
├── test_connectors.py     # Mock integration tests
├── browser_test.py        # Browser-based UI tests
│
├── requirements.txt       # Core dependencies
├── full.txt               # Optional integration dependencies
├── Dockerfile
├── compose.yaml
├── render.yaml
├── DEPLOY_RENDER.md
├── VERIFICATION.md
└── README.md
```

---

## Testing and Verification

The project includes 18 automated tests covering:

- Database initialization
- Data ingestion and validation
- Duplicate prevention
- Dashboard metric accuracy
- Revenue reconciliation
- Slowly Changing Dimensions
- Supplier analysis
- Inventory calculations
- SQL report functionality
- Data export
- Public access restrictions
- Mock external integrations

Run the tests:

```bash
python -m pip install mongomock
python -m unittest -v
```

Browser testing is also available using Playwright:

```bash
python -m pip install playwright
python -m playwright install chromium
python browser_test.py
```

The project was tested across desktop and mobile viewports.

Additional verification details and integration limitations are documented in `VERIFICATION.md`.

---

## Cloud Deployment

SupplyChain 360 is deployed through Render using GitHub-based continuous deployment and an infrastructure configuration defined in `render.yaml`.

### Deployment Features

- Cloud-hosted Flask application
- Automated builds from GitHub
- Environment-based configuration
- Health check endpoint
- Automatic synthetic dataset generation
- Public read-only demonstration mode

**Live Application:** [https://supplychain-360.onrender.com](https://supplychain-360.onrender.com)

For deployment instructions, refer to [DEPLOY_RENDER.md](DEPLOY_RENDER.md).

The public deployment supports dashboards, analytics, SQL reports and CSV exports. Data ingestion and simulation operations are available in local mode.

---

## Current Scope and Future Enhancements

The current implementation provides a working batch data engineering and analytics platform using synthetic business data.

Potential future enhancements include:

- Fully managed cloud data warehouses
- Real-time streaming with Apache Kafka
- Apache Airflow pipeline orchestration
- Predictive inventory and demand forecasting
- Automated anomaly detection
- Persistent cloud database integration
- Role-based access control
- Advanced data governance and cataloguing
- Expanded natural-language analytics

---

## Conclusion

SupplyChain 360 demonstrates how data engineering can transform raw operational data into reliable, centralized and actionable business intelligence.

By combining automated ETL, dimensional warehousing, SQL analytics, PySpark batch processing and interactive visualization, the platform provides an end-to-end foundation for modern data-driven supply chain management.
