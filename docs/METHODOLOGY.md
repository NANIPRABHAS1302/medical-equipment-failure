# Methodology — Medical Device Safety Intelligence Agent

**Date:** 2026-08-20  
**Status:** MVP Complete

---

## 1. Project Approach

This project demonstrates an **explainable, human-in-the-loop decision-support workflow** for medical-device failure-risk prediction. It combines:

- **Real organiser data** (device catalog, manufacturers, recall history)
- **Synthetic telemetry** (operational sensor measurements)
- **Explainable ML** (predictions + SHAP explanations)
- **Anomaly detection** (unusual device patterns)
- **Prioritization** (risk-based triage)
- **Human approval** (mandatory review gate)
- **Complete audit** (all actions logged)

---

## 2. Data Pipeline

### 2.1 Organiser Data (Real)

**Source:** Kaggle "Faulty Medical Devices – Global Dataset"

**Tables:**
1. **Devices** (118,249 rows)
   - device_id, name, description
   - risk_class (70% missing — filtered)
   - manufacturer_id, country
   - recall references

2. **Manufacturers** (31,827 rows)
   - id, name, parent_company, address

3. **Events/Recalls** (124,969 rows)
   - id, device_id (join key)
   - date, type, action, reason, status

**Data Quality Issues:**
- risk_class heavily missing (70%)
- **Decision**: Filtered to 32,946 devices with valid risk_class
- Other fields sparse but acceptable

### 2.2 Device Master (Real + Derived)

**Process:**
1. Load devices, manufacturers, events
2. Join manufacturers on device.manufacturer_id
3. Calculate recall_history_count per device (count events)
4. Filter for non-null risk_class
5. Drop devices with missing manufacturer info

**Output:** `data/processed/device_master.csv`
- 32,946 rows (78% of original after filtering)
- Columns: device_id, device_type, device_description, manufacturer, country, risk_class, recall_history_count

**Risk Class Distribution:**
- Class 2: 74.9% (regulatory class II)
- Class 1: 17.2% (regulatory class I)
- Class 3: 6.8% (regulatory class III)
- Other: 1.0%

### 2.3 Synthetic Telemetry (Synthetic)

**Rationale:** Public datasets lack operational sensor measurements. Synthetic telemetry demonstrates ML architecture without claiming real-world validity.

**Features Generated (Transparent & Documented):**

1. **usage_hours** (log-normal, right-skewed)
   - Range: [10, 5000] hours
   - Mean: ~1500
   - Interpretation: Device cumulative operation time

2. **temperature** (baseline + noise + spikes)
   - Baseline: 37°C (device operating temperature)
   - Variation: ±5°C normal, occasional spikes to 60°C
   - Range: [0, 100]
   - Interpretation: Device core temperature measurement

3. **vibration** (gamma-like, non-negative)
   - Range: [0, 50] units
   - Mean: ~5
   - Interpretation: Mechanical vibration signature

4. **error_code_count** (Poisson-like count)
   - Range: [0, 100]
   - Mean: ~5
   - Interpretation: Accumulated hardware/software error events

5. **last_service_date** (random historical dates)
   - Range: [1, 1000] days ago
   - Interpretation: Most recent maintenance date

6. **service_age_days** (derived)
   - Calculated from last_service_date and reference date (2026-08-20)
   - Range: [1, 1000] days
   - Interpretation: Days since last service

---

## 3. Target Generation (Synthetic Failure Flag)

**Principle:** Rule-based risk signal with sigmoid transformation + stochastic sampling. **NOT random, NOT single threshold.**

**Risk Signal Formula:**

```
risk_signal = base_risk
            + risk_class_effect(risk_class)
            + recall_history_effect × recall_history_count
            + usage_effect × usage_hours
            + error_effect × error_code_count
            + temperature_effect × max(temperature - 37°C, 0)
            + vibration_effect × vibration
            + service_age_effect × service_age_days
            + noise ~ N(0, 1.0)
```

**Parameters:**
- base_risk: -2.0 (negative bias toward no-failure)
- recall_history_effect: 0.3 per recall
- usage_effect: 0.0005 per hour
- error_effect: 0.05 per error
- temperature_effect: 0.08 per degree above baseline
- vibration_effect: 0.02 per unit
- service_age_effect: 0.002 per day

**Conversion:**
```
failure_probability = sigmoid(risk_signal)
failure_flag ~ Bernoulli(failure_probability)
```

**Key Properties:**
- ✅ Transparent: All components documented
- ✅ Interpretable: Each term has clear meaning
- ✅ Reproducible: Fixed seed (RANDOM_STATE=42)
- ✅ Realistic: Non-trivial with noise
- ✅ No leakage: failure_probability NOT used as feature

**Distribution:**
- Class 0 (no failure): 33.5% (11,053 devices)
- Class 1 (failure): 66.5% (21,893 devices)

---

## 4. ML Pipeline

### 4.1 Feature Engineering

**Base Features:**
1. risk_class (encoded as integer: 1, 2, 3, etc.)
2. usage_hours
3. temperature
4. vibration
5. error_code_count
6. service_age_days
7. recall_history_count

**Encoding:**
- risk_class: Label-encoded (6 classes)
- Numeric features: Used as-is

**Scaling:**
- Logistic Regression: StandardScaler (mean=0, std=1)
- Random Forest: No scaling needed

### 4.2 Train/Test Split

**Strategy:**
- 80% training (26,356 samples)
- 20% testing (6,590 samples)
- Stratified on failure_flag (preserve class distribution)
- Random state: 42 (reproducible)

### 4.3 Models

#### Model 1: Logistic Regression (Baseline)

**Purpose:** Interpretable baseline, coefficient-based explanation

**Results (Test Set):**
- Accuracy: 69.27%
- Balanced Accuracy: 72.89%
- Precision: 72.21%
- Recall: 87.87%
- F1: 78.95%
- ROC-AUC: 70.60%

**Interpretation:**
- Good recall (catches 88% of failures)
- Acceptable false positive rate
- Interpretable coefficients per feature

#### Model 2: Random Forest (Primary)

**Purpose:** Nonlinear relationships, feature importance, production model

**Configuration:**
- n_estimators: 100 trees
- max_depth: 15
- min_samples_split: 5

**Results (Test Set):**
- Accuracy: 69.06%
- Balanced Accuracy: 72.44%
- Precision: 71.51%
- Recall: 87.01%
- F1: 78.47%
- ROC-AUC: 69.56%

**Interpretation:**
- Comparable to LR
- Better suited for production (faster, robust)
- Feature importance available
- Used for all risk_score predictions

---

## 5. Risk Score Generation

**Definition:**
```
risk_score = P(failure_flag = 1 | features)
```

**Range:** [0, 1] displayed as percentage

**Example:** risk_score = 0.87 → "87% predicted risk"

**Important:** This is a **predicted probability from synthetic data**, not a real-world failure rate or medical probability.

---

## 6. Explainability

### 6.1 SHAP Explanations

**Method:** SHAP (SHapley Additive exPlanations) for Random Forest

**Output per Device:** Top 3 contributing features with directionality

**Example:**
```
Device DEV-1024
Risk: 87%

Top Drivers:
1. error_code_count: High errors increase risk
2. usage_hours: High usage increases risk
3. temperature: Elevated temperature increases risk
```

**Fallback:** If SHAP unavailable, use Random Forest feature importance

---

## 7. Anomaly Detection

**Method:** Isolation Forest (IsolationForest from sklearn)

**Features:**
- usage_hours
- temperature
- vibration
- error_code_count
- service_age_days
- recall_history_count

**Configuration:**
- n_estimators: 100
- contamination: 5% (expect 5% anomalous devices)

**Output:** anomaly_score ∈ [-1, 1]
- Negative values: Anomalous
- Positive values: Normal

**Interpretation:**
- **NOT** "device is broken"
- **IS** "unusual telemetry/risk pattern for this device type"

---

## 8. Prioritization Engine

**Inputs:**
1. risk_score (0-1)
2. risk_class
3. service_age_days
4. recall_history_count

**Rules:**

```
IF risk_score >= 0.75:
    priority = HIGH
ELSE IF risk_score >= 0.45:
    priority = MEDIUM
ELSE:
    priority = LOW
```

**Optional Enhancement:**
- If service_age_days > 180, boost priority one level

**Output:** Priority ∈ {LOW, MEDIUM, HIGH}

---

## 9. Alert & Ticket Workflow

### 9.1 Alert Generation

**Trigger:** risk_score >= 0.75

**Schema:**
```json
{
  "timestamp": "2026-08-20T13:52:42",
  "device_id": "DEV-12530",
  "risk_score": 0.87,
  "priority": "HIGH",
  "alert_type": "HIGH_FAILURE_RISK",
  "status": "OPEN"
}
```

### 9.2 Ticket Generation

**Trigger:** Alert created

**Schema:**
```json
{
  "ticket_id": "TKT-000001",
  "timestamp": "2026-08-20T13:52:42",
  "device_id": "DEV-12530",
  "issue": "Elevated predicted failure risk",
  "risk_score": 0.87,
  "priority": "HIGH",
  "top_contributing_features": ["error_code_count", "usage_hours", "temperature"],
  "recommended_action": "Inspect device and review maintenance status",
  "requires_human_approval": true,
  "status": "pending_human_approval"
}
```

### 9.3 Human Approval Gate

**MANDATORY:** No ticket can be closed or approved without human review.

**System Guarantee:**
```
requires_human_approval = true (always)
status = "pending_human_approval" (initial)
```

**Possible transitions:**
- pending_human_approval → approved (human accepts)
- pending_human_approval → rejected (human rejects)

---

## 10. Audit Trail

**Every major action is logged with timestamp, actor, action type, details.**

**Actions:**
- MODELS_TRAINED
- PREDICTIONS_GENERATED
- PRIORITIES_ASSIGNED
- ALERTS_CREATED
- TICKETS_CREATED
- TICKET_APPROVED
- TICKET_REJECTED

**Log Location:** `outputs/audit/audit_log.csv`

**Schema:**
```
timestamp, event_id, device_id, actor, action, risk_score, priority, details
```

---

## 11. Dashboard

**Tool:** Streamlit (interactive, Python-native)

**Key Views:**
1. **KPI Cards:** Total devices, high/medium-risk counts, active alerts
2. **Risk Distribution:** Bar chart of priorities
3. **Risk Score Distribution:** Histogram
4. **Risk by Class:** Failure rate per risk_class
5. **Feature Correlation:** Top drivers
6. **Device Lookup:** Select device, view full details + telemetry
7. **Ticket Queue:** Pending human approvals
8. **Audit Trail:** Recent system actions

**Prominent Disclaimer:** "NOT clinically certified, synthetic telemetry, human approval required"

---

## 12. Limitations & Important Disclaimers

### What This System IS:
✅ Decision-support prototype  
✅ Explainable ML demonstration  
✅ Auditable workflow example  
✅ Human-in-the-loop architecture  

### What This System IS NOT:
❌ Certified medical device  
❌ Clinically validated predictor  
❌ Real-world failure rate estimator  
❌ Autonomous maintenance decision maker  
❌ Patient diagnostic tool  

### Key Limitations:
1. **Synthetic data:** Telemetry is generated, not measured
2. **No validation:** No external testing against real failures
3. **Limited scope:** Single country, FDA-regulated devices focus
4. **Demonstration only:** Parameters tuned for learning, not production
5. **No real-world claims:** Cannot guarantee prediction accuracy
6. **Human oversight required:** Every recommendation needs review

### Real-World Deployment Requirements:
- Validated telemetry data from actual devices
- Domain expert review and sign-off
- Regulatory (FDA) review and approval process
- Extensive external validation studies
- Maintenance and monitoring framework
- Clear liability and governance model

---

## 13. Technical Stack

**Language:** Python 3.8+

**Core Libraries:**
- pandas: Data manipulation
- numpy: Numerical computing
- scikit-learn: ML models (LR, RF, Isolation Forest)
- SHAP: Explainability
- Streamlit: Dashboard
- joblib: Model serialization
- matplotlib, seaborn, plotly: Visualization

**Infrastructure:**
- Git: Version control
- CSV: Data storage (for simplicity and portability)
- Joblib: Serialized models

---

## 14. Reproducibility

**Determinism:**
- Fixed RANDOM_STATE = 42 throughout
- Seeded all RNG operations
- Saved models for consistent predictions

**Reconstruction:**
```bash
# From scratch
python -m src.data.loader          # Phase 1
python -m src.data.synthetic_telemetry  # Phase 2
python -m src.models.train         # Phase 3
streamlit run dashboard/app.py      # Phase 5
```

**Outputs:**
- data/processed/device_master.csv
- data/processed/medical_device_training.csv
- models/logistic_regression/model.joblib
- models/random_forest/model.joblib
- outputs/predictions/predictions.csv
- outputs/audit/audit_log.csv

---

## 15. Future Enhancements

**P1 (If time permits):**
- Isolation Forest anomaly detection full integration
- ROC/PR curve visualizations
- Temporal forecasting (predict future risk over time)
- Device drill-down analytics

**P2 (Post-MVP):**
- XGBoost ensemble
- LLM explanation agent (Claude API)
- DeviceBERT for recall text analysis
- FastAPI REST backend
- PostgreSQL audit trail
- Real-time monitoring dashboard

---

**Document Complete:** 2026-08-20  
**Status:** FINAL
