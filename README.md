# E-Commerce Data Pipeline with ML Forecasting

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Snowflake](https://img.shields.io/badge/Snowflake-29B5E8?logo=snowflake&logoColor=white)
![dbt](https://img.shields.io/badge/dbt-FF694B?logo=dbt&logoColor=white)
![Prefect](https://img.shields.io/badge/Prefect-024DFD?logo=prefect&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)

![Banner](images/banner.png)

---

## Overview

An end-to-end automated data engineering pipeline simulating a live e-commerce environment. This project demonstrates the complete data lifecycle — from ingestion through transformation, orchestration, machine learning forecasting, anomaly detection, and real-time visualization with an AI-powered assistant.

The pipeline runs automatically on a daily schedule, generating synthetic orders, transforming data through multiple layers, detecting anomalies, producing 30-day revenue forecasts, and updating an interactive dashboard — all without manual intervention.

---

## Key Features

- **Automated Daily Pipeline** — Prefect orchestrates ingestion, dbt transformations, anomaly detection, and ML forecasting on a cron schedule
- **Multi-Layer Data Architecture** — Raw → Staging → Mart following medallion architecture best practices
- **Machine Learning Forecasting** — Prophet models predict 30-day revenue trends and 7-day product demand
- **Anomaly Detection** — Isolation Forest flags statistically unusual days in order volume and revenue
- **Interactive Dashboard** — Streamlit application with real-time KPIs, charts, and forecast visualizations
- **AI Assistant** — Groq-powered chatbot answering natural language questions via SQL generation
- **Data Quality Testing** — 36 dbt tests ensuring data integrity across all models
- **Idempotent Ingestion** — MERGE-based loads prevent duplicate records on pipeline retries

---

## Architecture

The pipeline consists of 5 automated phases orchestrated by Prefect, running daily without manual intervention:

![Pipeline Architecture](images/pipeline_architecture.png)

**Data Ingestion** → Python generates 20-50 synthetic orders daily and loads into Snowflake.

**Transformation** → dbt builds a three-layer data model (RAW → STAGING → MART) with data quality tests.

**Anomaly Detection** → Isolation Forest flags statistically unusual days in order volume and revenue.

**ML Forecasting** → Prophet models predict 30-day revenue trends and 7-day product demand.

**Dashboard** → Streamlit displays real-time KPIs, forecasts, anomalies, and an AI assistant.

All phases run automatically each day through Prefect orchestration, ensuring seamless data flow from ingestion to visualization.

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| **Data Warehouse** | Snowflake |
| **Orchestration** | Prefect 3.0 |
| **Transformation** | dbt Core |
| **ML Models** | Prophet, Isolation Forest (scikit-learn) |
| **Dashboard** | Streamlit, Plotly |
| **AI Assistant** | Groq API (llama-3.3-70b-versatile) |
| **Language** | Python 3.10+ |

---

## Project Structure

```
ecommerce/
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── snowflake_setup.sql
├── ingestion/
│   ├── data_generator.py      ← Synthetic order generation
│   ├── ingestion.py            ← Snowflake data loader
│   └── backfill.py             ← One-time 33-day historical backfill
├── dbt/
│   └── ecommerce_dbt/
│       ├── models/
│       │   ├── staging/        ← Views: stg_products, stg_users, stg_orders
│       │   └── mart/           ← Tables: dims, facts, forecasts
│       ├── macros/             ← generate_schema_name override
│       ├── dbt_project.yml
│       └── profiles.yml
├── prefect/
│   └── flows/
│       ├── ingestion_flow.py   ← Daily order generation
│       ├── dbt_flow.py         ← dbt build automation
│       ├── anomaly_flow.py     ← Isolation Forest detection
│       ├── forecast_flow.py    ← Prophet models
│       ├── forecast_backfill.py ← One-time forecast history backfill
│       └── deployments.py      ← Pipeline registration & scheduling
├── dashboard/
│   ├── app.py                  ← Entry point & navigation
│   ├── db.py                   ← Snowflake connection (cached)
│   └── views/
│       ├── summary.py          ← KPIs, revenue trends, top products
│       ├── forecasting.py      ← Prophet forecast visualizations
│       ├── anomaly.py          ← Anomaly log & detection charts
│       └── ai_assistant.py     ← Groq-powered SQL chatbot
└── images/
    ├── banner.png
    ├── pipeline_architecture.png
    ├── data_model_erd.png
    ├── summary_page.png
    ├── forecasting_page.png
    ├── anomaly_page.png
    └── ai_assistant_page.png
```

---

## Data Model

### Star Schema Design

The MART layer follows a **star schema** with fact_orders at the center, connected to three dimension tables. This design optimizes query performance for analytics and dashboard visualizations.

![Data Model ERD](images/data_model_erd.png)

### Snowflake Schema

```
ECOMMERCE
├── RAW
│   ├── RAW_PRODUCTS     (20 rows — static catalog)
│   ├── RAW_USERS        (10 rows — static catalog)
│   └── RAW_ORDERS       (growing daily)
├── STAGING
│   ├── stg_products     (view)
│   ├── stg_users        (view)
│   └── stg_orders       (view)
└── MART
    ├── dim_products      (20 rows)
    ├── dim_customers     (10 rows — Type 1 SCD)
    ├── dim_date          (1,095 rows — 2024-2026)
    ├── fact_orders       (growing daily)
    ├── forecast_revenue  (30 rows per run)
    ├── forecast_demand   (140 rows per run — 20 products × 7 days)
    └── anomaly_log       (refreshed daily)
```

**Key Relationships:**
- `fact_orders.product_id` → `dim_products.product_id` (1:N)
- `fact_orders.user_id` → `dim_customers.user_id` (1:N)
- `fact_orders.order_date` → `dim_date.date_id` (1:N)

---

## Installation

### Prerequisites

- Python 3.10+
- Snowflake account (30-day free trial available)
- Groq API key (free tier available)

### Setup

**1. Clone the repository**
```bash
git clone https://github.com/yourusername/ecommerce-pipeline.git
cd ecommerce-pipeline
```

**2. Install Python dependencies**
```bash
pip install -r ingestion/requirements.txt
pip install -r dbt/requirements.txt
pip install -r prefect/requirements.txt
pip install -r dashboard/requirements.txt
```

**3. Configure Snowflake**

Run the complete SQL setup script in Snowflake:
```bash
# Open snowflake_setup.sql and run it in Snowflake Worksheets
# Creates database, schemas, warehouse, user, and all permissions
```

**4. Set up environment variables**

Copy `.env.example` to `.env` and add your credentials:
```bash
cp .env.example .env
# Then edit .env with your actual Snowflake account and Groq API key
```

**5. Run initial data backfill**
```bash
python ingestion/backfill.py
python ingestion/ingestion.py
```

**6. Build dbt models**
```bash
cd dbt/ecommerce_dbt
dbt build --profiles-dir .
```

**7. Start Prefect**

Terminal 1 — Start Prefect server:
```bash
prefect server start
```

Terminal 2 — Set API URL and start worker:
```bash
prefect config set PREFECT_API_URL=http://127.0.0.1:4200/api
prefect worker start --pool default-agent-pool
```

Terminal 3 — Register deployments:
```bash
cd prefect/flows
python deployments.py
```

**8. Launch dashboard**
```bash
cd dashboard
streamlit run app.py
```

Dashboard opens at `http://localhost:8501`

---

## How It Works

### Daily Pipeline Execution

The pipeline runs automatically every day at **midnight PST** (Pacific Standard Time) via Prefect cron schedule (`0 8 * * *` in UTC):

**Step 1: Ingestion** (2 minutes)
- Generate 20-50 synthetic orders for today
- Load into `RAW.RAW_ORDERS` via MERGE statement
- Retry 3 times with 60s delay on failure

**Step 2: dbt Transformations** (30 seconds)
- Refresh all staging views
- Update mart dimension tables
- Rebuild `fact_orders` with latest data
- Run 36 data quality tests
- Exclude forecast tables (owned by Prophet)

**Step 3: Anomaly Detection** (10 seconds)
- Query daily metrics from `fact_orders`
- Run Isolation Forest (contamination=0.05)
- Flag high-severity anomalies (>2 std dev)
- Write results to `MART.ANOMALY_LOG`

**Step 4: ML Forecasting** (15 seconds)
- Revenue forecast: Prophet on daily totals → 30-day prediction
- Demand forecast: 20 separate Prophet models → 7-day per-product prediction
- Write to `MART.FORECAST_REVENUE` and `MART.FORECAST_DEMAND`
- Preserve forecast history with `RUN_DATE` column

**Total pipeline runtime:** ~3 minutes

---

## Dashboard Pages

### Page 1: Summary

**KPI Cards:**
- Total Revenue (with week-over-week % change)
- Total Orders (with week-over-week % change)
- Average Order Value (with week-over-week % change)

**Charts:**
- 30-day revenue trend (Plotly area chart)
- Revenue by category (horizontal bar chart)
- Top 10 products by quantity sold
- Most frequent customers table

![Summary Page](images/summary_page.png)

---

### Page 2: Forecasting

**Revenue Forecast Chart:**
- Blue line: Actual daily revenue (last 30 days)
- Orange dashed line: Prophet 30-day forecast
- Shaded band: 95% confidence interval
- Green dotted line: Past forecast accuracy tracking
- Vertical line: Today's date

**Demand Forecast Chart:**
- Horizontal bars showing predicted unit sales per product (next 7 days)
- All 20 products ranked by demand

![Forecasting Page](images/forecasting_page.png)

---

### Page 3: Anomaly Monitor

**Daily Order Volume Chart:**
- Bar chart of order count per day (last 30 days)
- Anomalous days highlighted in red
- Normal days in blue

**Anomaly Log Table:**
- Date, metric, actual value, severity (high/medium)
- Color-coded severity badges

**Note:** Data gaps may appear when the local machine is offline overnight, as the pipeline requires the system to be active at midnight PST for scheduled runs.

![Anomaly Page](images/anomaly_page.png)

---

### Page 4: AI Assistant

**Natural Language SQL Agent:**
- Powered by Groq API (llama-3.3-70b-versatile)
- System prompt includes full mart schema DDL
- Two-call pattern: SQL generation → execution → natural language answer
- Messenger-style chat interface with bot avatar

**Example Questions:**
- "What were the top 5 customers this month?"
- "Show me revenue by category"
- "Were there any anomalies today?"

![AI Assistant Page](images/ai_assistant_page.png)

---

## Demo Video

Watch the complete dashboard walkthrough showing real-time interactions, data filtering, and the AI assistant responding to queries.

**[📺 View Full Demo Video](https://drive.google.com/file/d/1xYzCGF8-70UZ0NKCE2iN3rHCIWww5BUp/view?usp=sharing)**
---

## Key Technical Decisions

### Why Hardcoded Product Catalog?

The Fake Store API experienced repeated 523 outages causing pipeline failures. Since the product catalog is static (20 products, 10 users never change), hardcoding eliminates an unreliable external dependency with no added value. In production with a live API, products would be re-fetched daily.

### Why Type 1 SCD for Customers?

Type 1 SCD (overwrite on change) is simpler and sufficient for this use case. Type 2 SCD (preserve history with `valid_from`/`valid_to`) adds significant complexity and is noted as a future improvement if customer history becomes a business requirement.

### Why Separate Staging and Mart Layers?

Staging views provide a clean abstraction over raw data without storing duplicates. Mart tables materialize business-ready models for fast dashboard queries. This follows medallion architecture best practices.

### Why Prophet Over ARIMA or LightGBM?

Prophet handles missing data and outliers gracefully, supports weekly seasonality out-of-the-box, and provides confidence intervals automatically. For 40 days of synthetic data with limited history, Prophet's simplicity and interpretability outweigh the complexity of more sophisticated models.

### Why Refresh Forecast Tables Instead of Appending?

Each daily run produces predictions starting from "today". Old forecasts become stale immediately. Preserving history via `RUN_DATE` enables accuracy tracking while keeping the latest forecast always accessible via `MAX(RUN_DATE)`.

---

## Data Quality & Testing

**dbt Tests (36 total):**
- `unique` — ensures no duplicate primary keys
- `not_null` — validates required fields are never empty
- `accepted_values` — enforces valid status codes (pending/shipped/delivered)

**Test Coverage:**
- All staging models: 100%
- All mart models: 100%
- All dimension keys: tested for uniqueness
- All fact foreign keys: tested for referential integrity

Run tests:
```bash
dbt test --profiles-dir .
```

---

## ML Model Performance

### Revenue Forecast Accuracy (as of April 2025)

| Metric | Value |
|--------|-------|
| **MAE** | $5,927.34 |
| **MAPE** | 52.42% |
| **RMSE** | $7,165.28 |

**Interpretation:**
MAPE of 52% reflects the synthetic random data with limited historical patterns. As the dataset grows daily, forecast accuracy continues to improve — MAE decreased from $6,339 to $5,927 over the past week. The model successfully captures weekly seasonality patterns despite the short training window.

---

## Anomaly Detection

**Model:** Isolation Forest with `contamination=0.05` (expects ~5% of days to be anomalies)

**Metrics Monitored:**
- Daily order count
- Daily revenue

**Severity Classification:**
- **High** — Actual value >2 standard deviations from mean
- **Medium** — Flagged by Isolation Forest but within 2 std dev

**Output:** `MART.ANOMALY_LOG` refreshed daily with flagged dates

---

## Monitoring & Observability

**Prefect Dashboard:** `http://127.0.0.1:4200`
- Flow run history
- Task-level logs
- Retry tracking
- Failure alerts

**Streamlit Dashboard:** `http://localhost:8501`
- Real-time KPI updates
- Anomaly highlights
- Forecast accuracy trends

**Snowflake Query History:**
- All pipeline queries logged
- dbt execution plans
- Prophet writes tracked

---

## Future Enhancements

### 1: Cloud Deployment
- Migrate to AWS/GCP for 24/7 uptime
- Prefect Cloud for managed orchestration
- Streamlit Cloud for public dashboard hosting

### 2: Advanced Features
- Type 2 SCD for customer dimension (preserve address history)
- Real-time ingestion via Kafka/Kinesis
- Product recommendation engine using collaborative filtering
- Customer segmentation (RFM analysis + K-Means)
- Email alerts for high-severity anomalies

### 3: Performance Optimization
- Parallel Prophet model training (20 products → multiprocessing)
- Incremental dbt models for large fact tables
- Snowflake query result caching
- Dashboard lazy loading for faster page switches

---

## Troubleshooting

**Prefect flows not triggering:**
- Ensure Prefect server is running in Terminal 1
- Verify worker is started in Terminal 2
- Check `deployments.py` was run after server restart

**dbt fails with permission error:**
- Run grants in `snowflake_setup.sql` Step 8
- Verify `ECOMMERCE_ROLE` has CREATE TABLE/VIEW privileges

**Dashboard shows "not enough data yet":**
- Forecast requires minimum 14 days of history
- Run `backfill.py` to generate historical orders

**Environment variables not loading:**
- Windows: Set variables manually in terminal before running
- Linux/Mac: Export in `.bashrc` or use `python-dotenv`