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
