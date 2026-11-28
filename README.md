# Medical Device Safety Intelligence Agent

An explainable AI decision-support prototype for medical-device failure-risk prediction and safety prioritization.

**Status:** Implementation in progress (started 2026-08-20)

---

## Project Overview

This hackathon project demonstrates an **auditable, human-in-the-loop safety workflow** for medical devices:

```
REAL ORGANISER DATA
        ↓
SYNTHETIC TELEMETRY LAYER
        ↓
ML FAILURE RISK PREDICTION
        ↓
EXPLAINABILITY (SHAP)
        ↓
ANOMALY DETECTION
        ↓
PRIORITIZATION
        ↓
ALERTS & TICKETS
        ↓
HUMAN APPROVAL REQUIRED
        ↓
AUDIT TRAIL
        ↓
STREAMLIT DASHBOARD
```

---

## Key Characteristics

✅ **Grounded in Real Data:** Uses organiser-provided ICIJ medical device dataset (devices, manufacturers, recalls)

✅ **Transparent Synthetic Augmentation:** Adds synthetic telemetry (usage_hours, temperature, vibration, errors, service_age) because public datasets lack operational sensors

✅ **Explainable Predictions:** SHAP analysis shows top three factors contributing to each risk score

✅ **Anomaly Detection:** Isolation Forest identifies unusual telemetry patterns

✅ **Human-in-the-Loop:** Every ticket requires human approval before any action

✅ **Complete Audit Trail:** Logs all predictions, explanations, anomalies, prioritization, alerts, tickets, and approvals

❌ **NOT Clinical Software:** Not certified, not validated, not a medical device. Decision-support prototype only.

---

<!-- ARCHITECTURE:START -->
## System Architecture

> [!CAUTION]
> **Medical Prototype Disclaimer:** *Research prototype only — not a certified medical device and not intended for clinical or medical advice.*

<p align="center"><img src="docs/architecture.svg" width="100%" alt="Advanced System Architecture" /></p>

<details>
<summary>Developer Deep-Dive: Data Contracts &amp; Mermaid Spec</summary>

### Component Data Contracts &amp; Failure Modes

| Layer | Component | Input → Output | Failure / Fallback |
|---|---|---|---|
| Telemetry Ingestion | **Clinical Device Telemetry Stream** (`telemetry_loader.py`) | Raw sensor & log events -> Validated Telemetry JSON | Quarantines malformed packets and backfills timestamps from local queue |
| Feature Pipeline | **Health Indicator & Lag Preprocessor** (`preprocess.py`) | Telemetry JSON -> Normalized Feature Vector | Applies median/forward-fill imputation when transient sensor gaps occur |
| Ensemble ML Engine | **Random Forest + Gradient Boosting Ensemble** (`risk_model.py`) | Feature Vector -> Calibrated Risk Score + drivers | Falls back to deterministic threshold rules if model artifact is unavailable |
| Ensemble ML Engine | **Flask REST API (POST /predict)** (`app.py`) | Risk Score -> Structured REST/JSON payload | Returns HTTP 400 with field-level schema diagnostics on invalid requests |
| Monitoring & Alerts | **JS Monitoring Dashboard** (`static/dashboard.js`) | REST/JSON -> Real-time fleet health views | Displays last-known device snapshot with stale-telemetry indicator |
| Monitoring & Alerts | **Critical Maintenance Alert Branch** (`alerts.py`) | Critical Alert -> Triage ticket & warning banner | Persists unacknowledged critical alerts to local audit log for manual review |

### Mermaid Specification (`docs/architecture.mmd`)

```mermaid
flowchart LR
  subgraph ingestion["Telemetry Ingestion"]
    telemetry_stream["Clinical Device Telemetry Stream<br/>[Sensor · Maint Logs]<br/>Usage · Temp · Voltage · Faults"]
  end
  subgraph features["Feature Pipeline"]
    lag_preprocessor["Health Indicator & Lag Preprocessor<br/>[Pandas · Scikit-learn]<br/>Rolling degradation features"]
  end
  subgraph ml_engine["Ensemble ML Engine"]
    ensemble_ml{"Random Forest + Gradient Boosting Ensemble<br/>[RF · GBDT · SHAP]<br/>Failure risk scoring"}
    flask_api["Flask REST API (POST /predict)<br/>[Python · Flask]<br/>POST /predict · JSON risk payload"]
  end
  subgraph monitoring["Monitoring & Alerts"]
    monitoring_ui[("JS Monitoring Dashboard<br/>[HTML · CSS · Vanilla JS]<br/>Real-time device health status")]
    critical_alert["Critical Maintenance Alert Branch<br/>[Threshold Trigger]<br/>High-risk maintenance escalation"]
  end
  telemetry_stream -->|"Telemetry JSON"| lag_preprocessor
  lag_preprocessor -->|"Feature Vector"| ensemble_ml
  ensemble_ml -->|"Risk Score"| flask_api
  flask_api -->|"REST/JSON"| monitoring_ui
  flask_api -.->|"Critical Alert"| critical_alert
  classDef data fill:#3B1F06,stroke:#F59E0B,color:#F8FAFC;
  classDef process fill:#13203A,stroke:#38BDF8,color:#F8FAFC;
  classDef decision fill:#1E1B4B,stroke:#818CF8,color:#F8FAFC;
  classDef error fill:#3F0A0A,stroke:#FF2A2A,color:#F8FAFC;
  classDef output fill:#042F2E,stroke:#10B981,color:#F8FAFC;
  classDef start fill:#064E3B,stroke:#10B981,color:#F8FAFC;
  class telemetry_stream start;
  class lag_preprocessor process;
  class ensemble_ml decision;
  class flask_api process;
  class monitoring_ui output;
  class critical_alert error;
```

</details>
<!-- ARCHITECTURE:END -->
## Quick Start

### Phase 0: Data Acquisition & Inspection (CURRENT)

1. **Download organiser dataset**
   ```bash
   # See: DATA_DOWNLOAD_INSTRUCTIONS.md
   # Download Kaggle dataset to: data/raw/
   ```

2. **Inspect data schema**
   ```bash
   python src/scripts/inspect_data.py
   ```

3. **Create data audit document**
   ```bash
   # Review output and create: docs/DATA_AUDIT.md
   # This documents actual schema and join strategy
   ```

### Phase 1: Data Preparation (After Phase 0 Confirmed)

- Build device master from organiser data
- Calculate recall history per device
- Prepare for synthetic telemetry

### Phase 2: Synthetic Telemetry (After Phase 1 Confirmed)

- Generate realistic but synthetic sensor data
- Generate synthetic failure labels via rule-based risk signal
- Validate distributions

### Phase 3: ML Pipeline (After Phase 2 Validated)

- Train Logistic Regression (baseline)
- Train Random Forest (primary model)
- Generate risk scores
- Compute SHAP explanations
- Anomaly detection (Isolation Forest)

### Phase 4: Agents (After ML Validated)

- Prioritization engine
- Alert agent
- Ticket agent with human approval
- Audit logging

### Phase 5: Dashboard (After Agents Work)

- Streamlit dashboard
- KPIs, charts, device table, detail views, ticket queue, audit trail
- Disclaimer prominently displayed

### Phase 6: Documentation & Tests (Final)

- Complete documentation
- Test suite
- Demo script

---

## Important Limitations

⚠️ **Synthetic Data:** Telemetry and failure labels are synthetically generated, not measured from real devices

⚠️ **Not Clinically Validated:** No human validation, no real-world testing, no regulatory approval

⚠️ **Not Real Prediction:** Model performance does not establish real-world failure prediction capability

⚠️ **Prototype Only:** This is a demonstration of architecture and workflow, not production software

⚠️ **Human Approval Required:** Every maintenance recommendation must be reviewed and approved by a human before action

---

## Project Structure

```
medical-device-safety-agent/
├── README.md                          # This file
├── MEDICAL_DEVICE_SAFETY_INTELLIGENCE_AGENT_PROJECT_BRAIN.md  # Full spec
├── DATA_DOWNLOAD_INSTRUCTIONS.md      # How to get organiser data
├── .gitignore
│
├── data/
│   ├── raw/                           # Organiser CSV files (not tracked)
│   ├── processed/                     # Cleaned, joined data
│   └── demo/                          # Demo scenarios
│
├── docs/
│   ├── DATA_AUDIT.md                  # Schema discovery (to be created)
│   ├── DATA_METHODOLOGY.md            # Data preparation methodology
│   ├── MODEL_METHODOLOGY.md           # ML training & evaluation
│   ├── LIMITATIONS.md                 # Complete limitations statement
│   └── DEMO_SCRIPT.md                 # Step-by-step demo walkthrough
│
├── src/
│   ├── config.py                      # Centralized configuration
│   ├── data/
│   │   ├── loader.py                  # Load organiser data
│   │   ├── cleaning.py                # Clean & validate
│   │   ├── joins.py                   # Join devices + manufacturers + events
│   │   ├── recall_history.py          # Calculate recall history
│   │   └── synthetic_telemetry.py     # Generate synthetic telemetry & failure_flag
│   ├── models/
│   │   ├── train.py                   # Train LR & RF
│   │   ├── predict.py                 # Generate predictions
│   │   ├── evaluate.py                # Compute metrics
│   │   └── anomaly.py                 # Train Isolation Forest
│   ├── explainability/
│   │   └── shap_explainer.py          # SHAP explanations
│   ├── agents/
│   │   ├── prioritization.py          # Priority engine
│   │   ├── alert.py                   # Alert agent
│   │   ├── ticket.py                  # Ticket agent
│   │   └── audit.py                   # Audit logging
│   ├── nlp/
│   │   └── devicebert.py              # Optional: DeviceBERT (P2)
│   ├── api/
│   │   └── app.py                     # Optional: FastAPI (P2)
│   └── scripts/
│       └── inspect_data.py            # Data inspection (Phase 0)
│
├── models/                            # Saved trained models
│   ├── logistic_regression/
│   ├── random_forest/
│   └── anomaly/
│
├── outputs/
│   ├── predictions/                   # predictions.csv
│   ├── explanations/                  # shap_explanations.csv
│   ├── alerts/                        # alerts.csv
│   ├── tickets/                       # tickets.csv
│   ├── audit/                         # audit_log.csv
│   └── figures/                       # Validation plots
│
├── dashboard/
│   └── app.py                         # Streamlit dashboard
│
├── tests/
│   ├── test_data.py                   # Data validation tests
│   ├── test_models.py                 # Model tests
│   ├── test_explainability.py         # SHAP/feature importance tests
│   ├── test_agents.py                 # Agent workflow tests
│   └── test_dashboard.py              # Dashboard tests
│
└── notebooks/
    └── research_prototype.ipynb       # Optional: experimental notebooks
```

---

## Technology Stack

**Required:**
- Python 3.8+
- pandas, NumPy
- scikit-learn (Logistic Regression, Random Forest, Isolation Forest)
- SHAP (explainability)
- Streamlit (dashboard)
- Plotly (interactive charts)
- joblib (model serialization)
- PyYAML (configuration)

**Optional (P2):**
- xgboost
- transformers, torch (DeviceBERT)
- FastAPI (REST API)

---

## Next Steps

1. **Download organiser data** → See `DATA_DOWNLOAD_INSTRUCTIONS.md`
2. **Run data inspection** → `python src/scripts/inspect_data.py`
3. **Create data audit** → Document schema in `docs/DATA_AUDIT.md`
4. **Confirm schema** → Verify with project lead
5. **Begin Phase 1** → Data preparation and device master

---

## Deadline

**Submission: TONIGHT (2026-08-20)**

Priority: MVP completeness > optional sophistication

---

## References

- **Project Specification:** `MEDICAL_DEVICE_SAFETY_INTELLIGENCE_AGENT_PROJECT_BRAIN.md`
- **Organiser Dataset:** https://www.kaggle.com/datasets/vladimirmijatovic/faulty-medical-devices-global-dataset
- **Data Download:** See `DATA_DOWNLOAD_INSTRUCTIONS.md`

---

## Limitations & Disclaimer

This is a **decision-support prototype**, not certified medical software. It is not clinically validated, does not predict real-world failures, and must never be used for autonomous maintenance decisions. Every recommendation requires human review and approval before implementation. The telemetry data is synthetically generated for demonstration purposes only.

See `docs/LIMITATIONS.md` for the complete limitations statement.

---

**Last Updated:** 2026-08-20
**Status:** Phase 0 - Data Acquisition & Inspection

## System Architecture

<p align="center"><img src="docs/architecture.svg" width="100%" alt="Animated architecture"/></p>

