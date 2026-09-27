# Decisio
## Enterprise Vendor Intelligence & Decision Support Platform

Decisio is an end-to-end, AI-powered decision support platform designed for procurement, supply chain, and operations teams. Moving beyond standard BI dashboards, Decisio transforms raw inventory and vendor data into quantified business intelligence and prescriptive, actionable recommendations.

### Key Features
* **ML-Driven Risk Scoring**: Uses `IsolationForest` to identify anomalous vendor behaviors (e.g., severe profit margin deviations, freight cost bloat) and produces a composite risk score.
* **Predictive Analytics**: Forecasting models (Linear Trend/ARIMA) project 30/60/90-day demand trajectories. Logistic regression heuristics predict stockout probabilities for critical Class A inventory.
* **Delivery Delay Modeling**: Quantifies shipment delay probability based on historical lead times, ABC classifications, and vendor risk profiles.
* **Prescriptive Recommendation Engine**: Auto-generates prioritized action cards—identifying business problems, tracing root causes, prescribing explicit actions, and quantifying the financial impact (e.g., "$115K expected savings by pausing reorders").
* **Executive Decision Center**: A "command center" interface that unifies real-time platform health, active decision flows, and vendor risk watchlists.

---

### Architecture & Tech Stack

Decisio implements a strict Clean Architecture:

1. **Data & ETL Layer** (Pandas, Numpy): 
   - Automates data ingestion, cleansing, ABC categorization, and feature engineering.
2. **Database Layer** (SQLite / PostgreSQL, SQLAlchemy):
   - Fully normalized schema separating dimension tables (`dim_vendors`) and fact tables (`fact_vendor_performance`).
3. **Backend API** (FastAPI, Python):
   - High-performance REST APIs decoupling business logic and ML inference from the frontend.
4. **Machine Learning** (scikit-learn):
   - Predictive and anomaly detection modules.
5. **Frontend Application** (Streamlit, Plotly):
   - A dark-themed, enterprise-grade interactive UI designed for executive and operational audiences.

---

### Getting Started

#### 1. Setup Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### 2. Configuration
Copy the `.env.example` file to create your local `.env`.
```bash
cp .env.example .env
```
By default, the platform uses a zero-config SQLite database (`data/decisio.db`). You can override this in `.env` to connect to a PostgreSQL instance.

#### 3. Run the Platform
You can launch both the FastAPI backend and Streamlit frontend simultaneously using the included startup script:
```bash
python start.py
```

Alternatively, you can run them in separate terminals:
- **Backend:** `python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload`
- **Frontend:** `python -m streamlit run frontend/app.py --server.port 8501 --server.headless true`

> **Note**: On the very first run, if the database is empty, the FastAPI backend will automatically trigger the ETL pipeline to ingest data, engineer features, run ML predictions, and populate the database. This may take 30–60 seconds.

---

### API Documentation
Once the backend is running, you can explore the interactive API documentation at:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

### Interview Prep: Full Project Breakdown

#### One-line pitch
**Decisio** is an AI-powered procurement decision platform that ingests vendor and inventory data, computes risk + optimization intelligence, and outputs executive dashboards with actionable recommendations.

#### 1) Architecture (end-to-end)
```text
Raw CSV (data/final_table.csv)
        |
        v
ETL Pipeline (validate -> clean -> feature engineer -> load DB)
        |
        v
SQLite/Postgres (dim_vendors, fact_vendor_performance, kpi_snapshots, recommendations)
        |
        v
FastAPI service layer (analytics + ML endpoints)
        |
        v
Streamlit frontend (8 pages: executive, vendor, inventory, procurement, predictive, recommendations, decision center, reports)
```

#### 2) Core runtime flowchart
```text
App start (backend/main.py)
  -> create tables
  -> check kpi_snapshots count
      -> if empty: run ETL + generate recommendations
  -> expose /api/v1 routes

Frontend page load
  -> frontend/components/api_client.py calls REST endpoints
  -> backend/app/services query DB / run ML helpers
  -> return JSON
  -> Streamlit renders KPIs/charts/cards/tables
```

#### 3) Repository tree (important files)
```text
/home/runner/work/decisio/decisio
├── backend
│   ├── main.py                      # FastAPI app, startup ETL trigger
│   ├── app
│   │   ├── config.py                # settings (.env)
│   │   ├── database.py              # SQLAlchemy engine/session
│   │   ├── models/vendor.py         # ORM schema
│   │   ├── routers/                 # API endpoints by domain
│   │   ├── services/                # business logic + aggregation
│   │   └── schemas/schemas.py       # pydantic response models
│   ├── etl
│   │   ├── pipeline.py              # orchestration
│   │   ├── cleaning.py
│   │   ├── validation.py
│   │   └── feature_engineering.py
│   └── ml
│       ├── vendor_risk.py
│       ├── stockout_predictor.py
│       ├── demand_forecast.py
│       └── delivery_delay.py
├── frontend
│   ├── app.py                       # landing/home
│   ├── components/                  # API client, charts, theme, KPI cards
│   └── pages/01..08_*.py            # module pages
├── data/final_table.csv             # source dataset
├── start.py                         # starts backend + frontend
├── requirements.txt
├── docker-compose.yml
└── docker-compose.prod.yml
```

#### 4) Backend domain map (what each API area does)
- **Executive**: latest KPI snapshot (`/executive/kpis`)
- **Vendors**: scorecards, ranking, risk distribution, top-risk, ABC
- **Inventory**: stockout/overstock alerts, ABC summary, capital-at-risk
- **Procurement**: spend summary, cost optimization, spend by ABC, bulk pricing
- **Predictive**: demand forecast + delivery delay probability
- **Recommendations**: generate/read action cards

#### 5) ETL + ML logic to explain in interviews
- **Validation**: required columns, null-ratio warnings, extreme margin checks.
- **Cleaning**: whitespace trim, numeric coercion, dedupe on `(VendorNumber, Brand)`, outlier capping.
- **Feature Engineering**:
  - `UnitPurchasePrice`, `UnsoldInventoryValue`, `InventoryTurnover`
  - `FreightCostRatio`, `PricePremium`
  - ABC by spend Pareto (A=top 70%, B=next 20%, C=rest)
  - `OverstockFlag`, `StockoutRiskScore`, `risk_score`, `risk_label`
- **ML modules**:
  - Vendor risk = weighted composite + IsolationForest anomaly signal
  - Stockout risk = logistic-style synthetic probability
  - Demand forecast = projected 30/60/90 day demand
  - Delivery delay predictor = risk + abc_class + purchase-volume heuristic

#### 6) Decision engine (flagship narrative)
`backend/app/services/recommendation_service.py` converts analytics into decisions:
1. detect issue (high vendor risk / stockout / overstock / freight / low margin)
2. describe the business problem
3. identify root cause
4. prescribe action
5. quantify impact value
6. store and rank recommendations

This is the strongest product narrative: **“From raw data to prescriptive action with quantified business impact.”**

#### 7) Two-day interview prep plan
**Day 1**
- Learn the full pipeline and architecture flow above.
- Memorize DB roles: dimension (`dim_vendors`), fact (`fact_vendor_performance`), snapshots (`kpi_snapshots`), actions (`recommendations`).
- Map each API domain to the business question it answers.

**Day 2**
- Rehearse a 5-minute architecture walkthrough.
- Rehearse these deep dives:
  1. ETL + feature engineering
  2. risk scoring + stockout logic
  3. recommendation generation pipeline

#### 8) High-probability interview questions
- **Why FastAPI + Streamlit?**  
  Fast backend APIs + rapid decision-focused UI with clear separation of concerns.

- **How is data freshness handled?**  
  ETL auto-runs on empty DB at startup and can be manually triggered via `/api/v1/pipeline/run`.

- **How do you avoid broken KPIs from dirty data?**  
  Validation warnings, numeric coercion, outlier handling, and NaN/Inf-safe output shaping.

- **What is the business value?**  
  Decisio does not stop at BI dashboards; it generates prescriptive recommendations with quantified savings/impact.
