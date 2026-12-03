<div align="center">

# Data Center Intelligence
### Infrastructure economics · Capacity forecasting · Operational risk

![Python](https://img.shields.io/badge/Python-3.11-blue) ![SQL](https://img.shields.io/badge/SQL-SQLite-4479A1) ![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red) ![Data](https://img.shields.io/badge/Data-Synthetic-orange)

</div>

## Executive overview
A reproducible decision-support prototype for a fictional three-site data center portfolio. It connects infrastructure utilization, energy economics, supplier reliability and capacity planning to capital allocation.

## Business questions
- Which facilities face capacity constraints within six months?
- What savings could cooling efficiency improvements generate?
- Which sites need supplier or reliability intervention?
- Does a proposed expansion produce positive incremental cash flow?

## Architecture
```mermaid
flowchart LR
 A[Synthetic telemetry] --> B[Python KPI engine]
 B --> C[SQLite analytics]
 B --> D[Demand forecast]
 C --> E[Streamlit dashboard]
 D --> E
 B --> F[Investment scenarios]
 F --> E
```

## Run locally
```bash
pip install -r requirements.txt
python model.py
python -m unittest discover -s tests
streamlit run app.py
```

## Metrics and assumptions
PUE = total facility energy / IT energy. Energy cost uses facility kWh and a fixed tariff. Utilization is demand divided by installed capacity. Forecasts use a linear regression on 24 monthly observations per site, with a four-month holdout MAE. Risk flags use explicit illustrative thresholds, not calibrated probabilities. Expansion economics use incremental annual net cash flow, five-year NPV and simple payback. All records and assumptions are synthetic; results are scenarios, not realized savings or engineering recommendations.

## Executive decision playbook
Prioritize capacity review when projected demand exceeds 90% of installed capacity; investigate energy inefficiency when PUE exceeds 1.5; review suppliers below 95% on-time delivery. Validate engineering feasibility and actual tariffs before approving capital. Forecasts are not suitable for production without external validation.

## Repository
- `model.py` — deterministic data generator, KPIs, forecasts, SQLite export and investment model
- `app.py` — interactive dashboard and scenario controls
- `sql/analysis.sql` — portfolio and supplier queries
- `tests/test_model.py` — unit tests
- `docs/resume.md` — portfolio description

Generated data and database are written to `data/` when the model runs. No external credentials are required.
