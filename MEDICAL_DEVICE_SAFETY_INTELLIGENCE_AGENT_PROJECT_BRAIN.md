# Medical Device Safety Intelligence Agent --- Project Brain

> **Purpose:** This file is the single source of truth for implementing
> the hackathon project. Claude Code should read this file before making
> architectural or implementation decisions.
>
> **Deadline:** Submission is tonight. Prioritise a complete, stable MVP
> over optional sophistication.
>
> **Core framing:** This is an explainable medical-device
> safety/failure-risk **decision-support prototype**, not a certified
> clinical/diagnostic system and not a claim of real-world
> predictive-maintenance validity.

------------------------------------------------------------------------

## 1. Executive Idea

Build an end-to-end AI decision-support system that:

1.  Uses the organiser-provided ICIJ medical-device data as the
    real-world foundation.
2.  Uses real device, manufacturer, country, risk-class and
    recall-history information.
3.  Adds a **mentor-approved, documented synthetic telemetry layer**
    because the public dataset lacks operational telemetry.
4.  Generates a synthetic `failure_flag` using transparent relationships
    rather than random noise.
5.  Trains explainable ML models to predict failure risk.
6.  Uses SHAP/feature importance to explain each prediction.
7.  Uses anomaly detection to identify unusual telemetry/risk patterns.
8.  Converts risk into High/Medium/Low safety/maintenance priority.
9.  Generates alerts when risk crosses a configurable threshold.
10. Generates simulated maintenance/safety tickets.
11. Requires human approval for every ticket.
12. Logs predictions, priorities, alerts, tickets and approvals in an
    audit trail.
13. Provides a Streamlit dashboard.
14. Optionally adds an LLM interface that explains existing model
    outputs.
15. Treats BERT/DeviceBERT as optional only; do not delay the MVP for
    NLP.

------------------------------------------------------------------------

# 2. Mentor-Approved Data Strategy

The mentor's supplied plan explicitly permits a hybrid dataset:

### Real organiser data

Use the ICIJ/Kaggle:

-   devices table
-   manufacturers table
-   events/recall table

Real fields should provide:

-   `device_id`
-   `device_type`
-   `manufacturer`
-   `country`
-   `risk_class`
-   recall/event history

### Synthetic telemetry

Generate:

-   `usage_hours`
-   `temperature`
-   `vibration`
-   `error_code_count`
-   `last_service_date`

Then generate:

-   `failure_flag`

The synthetic layer must be:

-   transparent
-   reproducible
-   seeded
-   rule-based
-   correlated with meaningful variables
-   noisy enough that the task is not trivial
-   clearly documented as synthetic

Do **not** replace the organiser dataset with another dataset.

Do **not** silently hide that telemetry is synthetic.

------------------------------------------------------------------------

# 3. Correct Project Claim

Use this wording:

> **An explainable AI decision-support prototype for medical-device
> failure-risk prediction and safety prioritization, grounded in real
> medical-device and recall information and augmented with a transparent
> synthetic telemetry layer because public data lacks operational sensor
> measurements.**

Do NOT claim:

-   real sensor-based failure prediction
-   clinically validated predictive maintenance
-   remaining useful life (RUL)
-   patient diagnosis
-   clinical certification
-   autonomous maintenance
-   guaranteed real-world failure probability
-   replacement of biomedical/safety professionals

The `failure_flag` is a **synthetic demonstration target**, not a real
observed physical-failure label.

------------------------------------------------------------------------

# 4. Full Architecture

``` text
                ORGANISER ICIJ DATA
                        |
       +----------------+----------------+
       |                |                |
    devices        manufacturers       events
       |                |                |
       +----------------+----------------+
                        |
                        v
               DATA PREPARATION / ETL
                        |
              +---------+---------+
              |                   |
              v                   v
        DEVICE MASTER       RECALL HISTORY
              |             COUNT PER DEVICE
              +---------+---------+
                        |
                        v
             SYNTHETIC TELEMETRY ENGINE
                        |
       +--------+-------+-------+--------+
       |        |       |       |        |
       v        v       v       v        v
 usage_hours temperature vibration errors service_age
       |        |       |       |        |
       +--------+-------+-------+--------+
                        |
                        v
              FAILURE PROBABILITY
                        |
               controlled noise
                        |
                        v
                   failure_flag
                        |
                        v
               FINAL TRAINING DATA
                        |
            +-----------+-----------+
            |                       |
            v                       v
       TABULAR ML             OPTIONAL NLP
            |                       |
  Logistic Regression        DeviceBERT/BERT
  Random Forest              text/entity features
  XGBoost optional                 |
            |                       |
            +-----------+-----------+
                        |
                        v
                    RISK SCORE
                        |
              +---------+---------+
              |                   |
              v                   v
             SHAP            ANOMALY MODEL
              |              Isolation Forest
              |                   |
              +---------+---------+
                        |
                        v
                PRIORITY ENGINE
                        |
                 LOW/MEDIUM/HIGH
                        |
              +---------+---------+
              |                   |
              v                   v
          ALERT AGENT        TICKET AGENT
                                  |
                                  v
                         HUMAN APPROVAL
                                  |
                                  v
                              AUDIT LOG
                                  |
                    +-------------+-------------+
                    |                           |
                    v                           v
              STREAMLIT DASHBOARD          OPTIONAL LLM
                                             AGENT
```

------------------------------------------------------------------------

# 5. Repository Structure

Use a clean structure such as:

``` text
medical-device-safety-agent/
├── README.md
├── PROJECT_BRAIN.md
├── requirements.txt
├── .gitignore
├── .env.example
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── demo/
│
├── notebooks/
│   └── research_prototype.ipynb
│
├── src/
│   ├── config.py
│   ├── data/
│   │   ├── loader.py
│   │   ├── audit.py
│   │   ├── cleaning.py
│   │   ├── joins.py
│   │   ├── recall_history.py
│   │   └── synthetic_telemetry.py
│   ├── models/
│   │   ├── train.py
│   │   ├── predict.py
│   │   ├── evaluate.py
│   │   └── anomaly.py
│   ├── explainability/
│   │   └── shap_explainer.py
│   ├── agents/
│   │   ├── prioritization.py
│   │   ├── alert.py
│   │   ├── ticket.py
│   │   └── audit.py
│   ├── nlp/
│   │   └── devicebert.py
│   └── api/
│       └── app.py
│
├── models/
├── outputs/
│   ├── predictions/
│   ├── explanations/
│   ├── alerts/
│   ├── tickets/
│   ├── audit/
│   └── figures/
│
├── dashboard/
│   └── app.py
│
├── tests/
└── docs/
    ├── DATA_AUDIT.md
    ├── DATA_METHODOLOGY.md
    ├── MODEL_METHODOLOGY.md
    ├── LIMITATIONS.md
    └── DEMO_SCRIPT.md
```

Adapt if needed, but keep responsibilities modular.

------------------------------------------------------------------------

# 6. First Implementation Step: Inspect Real Data

Before writing assumptions into code, inspect the actual organiser
files.

Determine:

1.  filenames
2.  row counts
3.  columns
4.  dtypes
5.  missingness
6.  duplicate records
7.  device identifier
8.  manufacturer identifier
9.  event/device relationship
10. risk-class field
11. device name/type fields
12. country field
13. date fields
14. text fields
15. event fields

Create `docs/DATA_AUDIT.md`.

**Never guess a column name when it can be inspected.**

------------------------------------------------------------------------

# 7. Device Master

Create a real-data device master containing, where available:

``` text
device_id
device_type
manufacturer
country
risk_class
```

Join events to devices and derive:

``` text
recall_history_count
```

Definition:

> Number of available organiser-dataset safety/recall events associated
> with the device.

Devices without matching events should normally receive:

``` text
recall_history_count = 0
```

Document unmatched joins.

Optional derived fields:

``` text
manufacturer_event_count
manufacturer_device_count
```

Do not use raw IDs as predictive features.

------------------------------------------------------------------------

# 8. Synthetic Telemetry Generator

Implement `src/data/synthetic_telemetry.py`.

Required fields:

``` text
usage_hours
temperature
vibration
error_code_count
last_service_date
failure_flag
```

Use fixed seed:

``` python
RANDOM_STATE = 42
```

The generator must be reproducible.

## Desired qualitative relationships

Higher:

-   risk class severity
-   recall history
-   usage
-   error count
-   temperature
-   vibration
-   service age

should generally increase simulated failure risk.

But these variables must overlap across classes and include noise.

## Do NOT implement

``` python
failure_flag = risk_class == "Class I"
```

or:

``` python
failure_flag = usage_hours > threshold
```

or any single deterministic rule.

Instead:

``` text
risk_signal =
    base risk
    + risk_class effect
    + recall history effect
    + usage effect
    + error effect
    + temperature effect
    + vibration effect
    + service-age effect
    + interactions
    + stochastic noise

failure_probability = sigmoid(risk_signal)

failure_flag ~ Bernoulli(failure_probability)
```

The internal `failure_probability` must NOT be included as a model
feature.

------------------------------------------------------------------------

# 9. Telemetry Generation Principles

Telemetry should look realistic but must not be presented as measured
medical-device telemetry.

Suggested conceptual distributions:

-   `usage_hours`: right-skewed/log-normal-like
-   `temperature`: device baseline + variation + occasional elevated
    values
-   `vibration`: non-negative distribution with occasional high values
-   `error_code_count`: count distribution with device-to-device
    variation
-   `last_service_date`: synthetic lifecycle/service assumption

Exact numerical ranges are simulation assumptions, not medical
standards.

Keep generation parameters configurable.

------------------------------------------------------------------------

# 10. Data Validation

After generation, automatically report:

``` text
rows
columns
missing values
duplicates
risk_class distribution
failure_flag distribution
telemetry min/max/mean/median
```

Also inspect:

``` text
P(failure | high usage)
P(failure | low usage)

P(failure | high errors)
P(failure | low errors)

P(failure | Class I)
P(failure | Class II)
P(failure | Class III)
```

Expected direction should exist, but complete separation is undesirable.

Plot:

-   class distribution
-   failure distribution
-   telemetry distributions
-   correlation heatmap
-   failure rate by risk class
-   failure rate by telemetry quantiles

------------------------------------------------------------------------

# 11. Provenance

Internally preserve source provenance where useful:

``` text
device_id → ICIJ
device_type → ICIJ
manufacturer → ICIJ
country → ICIJ
risk_class → ICIJ
recall_history_count → derived from ICIJ events

usage_hours → synthetic
temperature → synthetic
vibration → synthetic
error_code_count → synthetic
last_service_date → synthetic
failure_flag → synthetic
```

This is important for judging and documentation.

------------------------------------------------------------------------

# 12. Final Training Dataset

The requested clean CSV should contain:

``` text
device_id
device_type
manufacturer
country
risk_class
usage_hours
last_service_date
error_code_count
temperature
vibration
failure_flag
recall_history_count
```

Internally, `service_age_days` can be derived from `last_service_date`
and a fixed reference date.

------------------------------------------------------------------------

# 13. Target

Primary target:

``` text
failure_flag
```

Binary:

``` text
0 = simulated lower-risk/no-failure state
1 = simulated failure-risk/failure state
```

This is a synthetic target.

Never present it as an observed physical failure label.

------------------------------------------------------------------------

# 14. Feature Engineering

Initial model features:

``` text
risk_class
usage_hours
temperature
vibration
error_code_count
service_age_days
recall_history_count
```

Optional:

``` text
device_type
manufacturer
country
manufacturer_event_count
manufacturer_device_count
```

For categorical features:

-   one-hot encode low/moderate-cardinality fields
-   avoid raw device IDs
-   avoid high-cardinality manufacturer/device identifiers unless
    handled properly

------------------------------------------------------------------------

# 15. Train/Test Split

For the MVP:

``` text
80% train
20% test
```

Use stratification on `failure_flag`.

Use a fixed random state.

If a genuine temporal setup is later implemented, a temporal split can
be added. Do not call the current random split a real-world future
forecasting evaluation.

------------------------------------------------------------------------

# 16. ML Models

## Model 1 --- Logistic Regression

Purpose:

-   interpretable baseline
-   fast
-   probability output
-   coefficient-based explanation

## Model 2 --- Random Forest

Primary model because it:

-   learns nonlinear relationships
-   handles interactions
-   produces probabilities
-   has feature importance
-   is fast enough for the deadline

## Model 3 --- XGBoost

Optional only after the MVP works.

Do not sacrifice the dashboard or agent workflow to add XGBoost.

------------------------------------------------------------------------

# 17. Evaluation

Report:

-   accuracy
-   balanced accuracy
-   precision
-   recall
-   F1
-   macro F1
-   ROC-AUC
-   confusion matrix

For safety-oriented demonstration, pay particular attention to:

-   recall
-   precision
-   F1
-   false negatives

Do not focus only on accuracy.

If useful, add:

-   ROC curve
-   precision-recall curve
-   calibration curve
-   Brier score

Do not call the resulting score clinically calibrated.

------------------------------------------------------------------------

# 18. Risk Score

The primary model output is:

``` text
risk_score = predicted probability of failure_flag == 1
```

Example:

``` text
0.87
```

Display:

``` text
87%
```

Label:

``` text
HIGH
```

The UI should call this:

> predicted risk score

rather than implying medically validated probability.

------------------------------------------------------------------------

# 19. Explainability

Use SHAP if practical.

For each device produce:

``` text
device_id
risk_score
top_driver_1
top_driver_2
top_driver_3
```

Example:

``` text
Risk: 87%

Top drivers:
1. error_code_count
2. usage_hours
3. temperature
```

If SHAP becomes unstable or too time-consuming, use:

-   Random Forest feature importance
-   Logistic Regression coefficients

But the preferred implementation is SHAP.

------------------------------------------------------------------------

# 20. Anomaly Detection

Use:

``` text
IsolationForest
```

Inputs:

``` text
usage_hours
temperature
vibration
error_code_count
service_age_days
recall_history_count
```

Never use:

``` text
failure_flag
```

as an anomaly feature.

Output:

``` text
anomaly_score
anomaly_status
```

Interpretation:

> unusual telemetry/risk pattern

NOT:

> confirmed physical malfunction

------------------------------------------------------------------------

# 21. Priority Engine

Priority inputs:

``` text
risk_score
risk_class
days_since_last_service
recall_history_count
anomaly_score
```

A simple configurable policy:

``` text
HIGH:
    risk_score >= high threshold
    OR strong combination of high risk class + elevated risk

MEDIUM:
    risk_score >= medium threshold

LOW:
    otherwise
```

Service overdue can increase priority.

Example configuration:

``` yaml
priority:
  high_risk_threshold: 0.75
  medium_risk_threshold: 0.45
  overdue_service_days: 180
```

These are demonstration/business rules, not medical guidelines.

------------------------------------------------------------------------

# 22. Alert Agent

Deterministic logic:

``` python
if risk_score >= ALERT_THRESHOLD:
    create_alert()
```

Alert schema:

``` json
{
  "timestamp": "...",
  "device_id": "...",
  "risk_score": 0.87,
  "priority": "HIGH",
  "alert_type": "HIGH_FAILURE_RISK",
  "status": "OPEN"
}
```

Alerts must be logged.

------------------------------------------------------------------------

# 23. Ticket Agent

Ticket schema:

``` json
{
  "ticket_id": "TKT-000001",
  "timestamp": "...",
  "device_id": "DEV-1024",
  "issue": "Elevated predicted failure risk",
  "risk_score": 0.87,
  "priority": "HIGH",
  "top_contributing_features": [
    "error_code_count",
    "usage_hours",
    "temperature"
  ],
  "recommended_action": "Inspect device and review maintenance status",
  "requires_human_approval": true,
  "status": "pending_human_approval"
}
```

The system must never automatically approve, close, or complete the
ticket.

------------------------------------------------------------------------

# 24. Human-in-the-Loop

Every ticket:

``` text
requires_human_approval = true
status = pending_human_approval
```

UI should expose:

``` text
[Approve]
[Reject]
```

Even if the hackathon demo only simulates these actions, the workflow
must stop at human approval.

------------------------------------------------------------------------

# 25. Audit Trail

Every major action is logged.

Suggested fields:

``` text
timestamp
event_id
device_id
actor
action
risk_score
priority
recommendation
ticket_id
approval_status
details
```

Actions:

``` text
PREDICTION_CREATED
SHAP_EXPLANATION_CREATED
ANOMALY_DETECTED
PRIORITY_ASSIGNED
ALERT_CREATED
TICKET_CREATED
TICKET_APPROVED
TICKET_REJECTED
```

Store:

``` text
outputs/audit/audit_log.csv
```

SQLite may be added but is not required.

------------------------------------------------------------------------

# 26. Dashboard

Use Streamlit.

Required:

## Header

**Medical Device Safety Intelligence Agent**

## Disclaimer

> This is a decision-support tool, not a certified clinical/diagnostic
> device.

## KPI cards

-   total devices
-   high-risk devices
-   medium-risk devices
-   active alerts
-   pending tickets

## Risk distribution

Bar/pie chart.

## Top failure drivers

Global feature importance or SHAP.

## Device table

Columns:

``` text
device_id
device_type
manufacturer
risk_class
risk_score
priority
anomaly_status
top_driver
```

## Device detail

Show:

-   telemetry
-   risk score
-   risk class
-   recall history
-   anomaly score
-   top SHAP drivers
-   priority
-   recommendation

## Ticket panel

Show pending ticket and human-approval state.

## Audit panel

Show recent actions.

------------------------------------------------------------------------

# 27. LLM Agent

The LLM is optional and should be implemented only after the
deterministic system works.

It should NOT predict failure itself.

It should consume:

``` text
risk_score
SHAP explanation
anomaly score
device metadata
recall history
priority
ticket state
```

Possible questions:

``` text
Why is this device high risk?

What are the top five devices requiring attention?

Why was a ticket created?

What are the strongest failure drivers?

Show me unusual devices.

Summarise current safety priorities.
```

The LLM must use available structured outputs and should not invent
facts.

If a fact is unavailable, it must say that it is unavailable.

------------------------------------------------------------------------

# 28. BERT / DeviceBERT Decision

**Do not make BERT part of the MVP.**

The MacBook Air M2 16 GB can technically run supported transformer
workloads, but the submission deadline makes BERT a poor priority.

Optional future enhancement:

``` text
Recall/event text
      ↓
DeviceBERT
      ↓
Device/component/entity features
      ↓
ML feature enrichment
```

DeviceBERT should NOT be presented as a pretrained medical-device
failure predictor.

If the core system is complete early, investigate it. Otherwise skip it.

------------------------------------------------------------------------

# 29. Hardware

Primary machine:

**MacBook Air M2, 16 GB RAM, 256 GB storage.**

Mac should handle:

-   pandas
-   NumPy
-   scikit-learn
-   Logistic Regression
-   Random Forest
-   XGBoost
-   SHAP
-   Isolation Forest
-   TF-IDF
-   Streamlit
-   FastAPI
-   LLM integration

Use Colab GPU only if transformer experimentation is later required.

Do not move the whole project to Colab unnecessarily.

------------------------------------------------------------------------

# 30. Technology Stack

Recommended:

``` text
Python
pandas
NumPy
scikit-learn
SHAP
Streamlit
Plotly
joblib
PyYAML
```

Optional:

``` text
xgboost
FastAPI
transformers
torch
```

Keep the dependency list minimal for the deadline.

------------------------------------------------------------------------

# 31. Configuration

Centralise settings.

Example:

``` yaml
project:
  name: "Medical Device Safety Intelligence Agent"
  random_state: 42

data:
  raw_dir: "data/raw"
  processed_dir: "data/processed"

model:
  primary: "random_forest"
  baseline: "logistic_regression"

priority:
  high_threshold: 0.75
  medium_threshold: 0.45
  overdue_service_days: 180

alerts:
  enabled: true
  threshold: 0.75

tickets:
  human_approval_required: true

dashboard:
  disclaimer: "This is a decision-support tool, not a certified clinical/diagnostic device."
```

Do not scatter magic numbers across files.

------------------------------------------------------------------------

# 32. Outputs

Generate:

``` text
data/processed/device_master.csv
data/processed/medical_device_training.csv

models/logistic_regression/model.joblib
models/random_forest/model.joblib
models/anomaly/model.joblib

outputs/predictions/predictions.csv
outputs/explanations/shap_explanations.csv
outputs/alerts/alerts.csv
outputs/tickets/tickets.csv
outputs/audit/audit_log.csv

outputs/figures/
```

------------------------------------------------------------------------

# 33. CLI / Execution Flow

The code should support a simple workflow such as:

``` bash
python -m src.data.audit
python -m src.data.synthetic_telemetry
python -m src.models.train
python -m src.models.evaluate
python -m src.models.predict
streamlit run dashboard/app.py
```

A Makefile may be added:

``` bash
make audit
make data
make train
make evaluate
make dashboard
```

------------------------------------------------------------------------

# 34. Tests

At minimum test:

## Data

-   files load
-   joins work
-   expected columns exist
-   target exists
-   no impossible telemetry values
-   target has both classes

## ML

-   training completes
-   prediction returns probabilities
-   metrics compute

## Explainability

-   SHAP/feature importance produces output

## Agents

-   high risk produces alert
-   high risk can produce ticket
-   ticket requires human approval
-   audit log is updated

## Dashboard

-   app starts
-   data loads
-   disclaimer exists
-   ticket state is displayed

------------------------------------------------------------------------

# 35. Error Handling

Fail clearly.

Examples:

``` text
ERROR: organiser CSV files not found.
ERROR: device/event join key not found.
ERROR: failure_flag contains only one class.
ERROR: trained model not found.
```

If SHAP fails:

``` text
WARNING: SHAP unavailable; falling back to model feature importance.
```

Do not silently fabricate results.

------------------------------------------------------------------------

# 36. Demo Device Scenarios

Create or select at least two records for demonstration.

## High-risk demo

Characteristics:

``` text
high risk class
high recall history
high usage
elevated temperature
elevated vibration
high error count
old service date
```

Expected:

``` text
high risk score
high priority
possibly anomalous
alert created
ticket pending human approval
```

## Low-risk demo

Characteristics:

``` text
lower risk class
low recall history
moderate/low usage
normal temperature
normal vibration
low error count
recent service
```

Expected:

``` text
low risk
low priority
no urgent alert
no urgent ticket
```

Do not hardcode these outputs. They should emerge from the model/rules.

------------------------------------------------------------------------

# 37. Final Demo Flow

1.  Open Streamlit dashboard.
2.  Show total devices and risk distribution.
3.  Select a high-risk device.
4.  Show telemetry and recall history.
5.  Show risk score.
6.  Show top three SHAP/feature drivers.
7.  Show anomaly status.
8.  Show High priority.
9.  Show generated alert.
10. Show simulated ticket.
11. Show `pending_human_approval`.
12. Show audit trail.
13. If LLM is implemented, ask:

-   "Why is this device high risk?"

14. Explain the synthetic telemetry limitation and human-in-the-loop
    design.

------------------------------------------------------------------------

# 38. Judge-Facing Story

### Problem

Safety teams need to identify devices requiring attention.

### Data challenge

Real public medical-device datasets contain device and recall context
but generally lack operational telemetry.

### Solution

Ground the system in real organiser data and add a transparent synthetic
telemetry layer.

### Intelligence

Use explainable ML to estimate failure risk.

### Safety

Use anomaly detection and prioritisation.

### Agentic workflow

Predict → Explain → Prioritise → Alert → Recommend → Human Approve →
Audit.

### Differentiator

The project is not merely a classifier. It demonstrates an auditable
safety workflow with explicit human oversight.

------------------------------------------------------------------------

# 39. Limitations

The README and presentation must explicitly state:

1.  Telemetry is synthetic.
2.  `failure_flag` is synthetic.
3.  Model performance does not establish real-world failure prediction.
4.  No clinical validation has been performed.
5.  No patient data is used.
6.  The system is not a certified clinical/diagnostic device.
7.  Maintenance recommendations are simulated decision-support outputs.
8.  Human approval is mandatory.
9.  Real-world deployment would require validated telemetry, domain
    expertise, regulatory review and extensive external validation.

------------------------------------------------------------------------

# 40. Definition of Done

The project is complete when:

``` text
organiser CSVs
      ↓
data audit
      ↓
device master
      ↓
recall history
      ↓
synthetic telemetry
      ↓
failure_flag
      ↓
Logistic Regression
      ↓
Random Forest
      ↓
risk_score
      ↓
SHAP/feature importance
      ↓
anomaly score
      ↓
priority
      ↓
alert
      ↓
ticket
      ↓
human approval required
      ↓
audit log
      ↓
Streamlit dashboard
```

All of the above must work from a clean setup.

------------------------------------------------------------------------

# 41. Implementation Priority

Because the submission is tonight:

## P0 --- Must have

1.  Inspect organiser CSVs.
2.  Build device master.
3.  Calculate recall history.
4.  Generate synthetic telemetry.
5.  Generate failure flag.
6.  Validate dataset.
7.  Train Logistic Regression.
8.  Train Random Forest.
9.  Generate risk score.
10. Generate explanations.
11. Implement priority.
12. Implement alert.
13. Implement ticket.
14. Require human approval.
15. Audit log.
16. Streamlit dashboard.
17. Disclaimer.

## P1 --- Strongly desirable

18. Isolation Forest.
19. Better model evaluation.
20. Device detail view.
21. Audit-log UI.
22. Demo scenarios.

## P2 --- Only if time remains

23. XGBoost.
24. LLM agent.
25. DeviceBERT/NLP.
26. FastAPI.
27. Advanced model fusion.

**Never sacrifice P0 for P2.**

------------------------------------------------------------------------

# 42. Claude Code Operating Instructions

Before coding:

1.  Inspect the repository.
2.  Inspect the actual organiser CSVs.
3.  Produce `docs/DATA_AUDIT.md`.
4.  Confirm actual columns and relationships.
5.  Adapt field mappings without changing the intended semantics.

During implementation:

-   use modular code
-   use fixed seeds
-   preserve provenance
-   validate every stage
-   avoid raw ID leakage
-   avoid target leakage
-   keep synthetic generation transparent
-   save trained models
-   create reproducible commands
-   keep the dashboard simple
-   prefer reliable classical ML over unnecessary deep learning

Do not:

-   add external training datasets
-   silently replace organiser data
-   invent real failure labels
-   claim synthetic data is measured telemetry
-   claim clinical validation
-   make autonomous maintenance decisions
-   auto-approve tickets
-   add BERT before the core pipeline is stable
-   over-engineer deployment

------------------------------------------------------------------------

# 43. Final System Contract

The system must answer five questions:

### What is the risk?

`risk_score`

### Why?

`SHAP / feature importance`

### Is anything unusual?

`anomaly_score`

### What should be reviewed first?

`priority`

### What action was generated?

`alert/ticket + human approval state`

And:

### Can the AI independently make the final maintenance decision?

**No.**

### Can we see what the system did?

**Yes --- audit log.**

------------------------------------------------------------------------

# 44. Final Architecture Freeze

The MVP architecture is officially:

``` text
REAL ICIJ DEVICE DATA
+
REAL ICIJ MANUFACTURER DATA
+
REAL ICIJ RECALL HISTORY
        |
        v
DEVICE MASTER
        |
        v
DOCUMENTED SYNTHETIC TELEMETRY
        |
        v
SYNTHETIC FAILURE FLAG
        |
        v
LOGISTIC REGRESSION
+
RANDOM FOREST
        |
        v
FAILURE RISK SCORE
        |
        +------------------+
        |                  |
        v                  v
      SHAP           ISOLATION FOREST
        |                  |
        +---------+--------+
                  |
                  v
          SAFETY PRIORITY
                  |
           +------+------+
           |             |
           v             v
         ALERT         TICKET
                         |
                         v
                 HUMAN APPROVAL
                         |
                         v
                    AUDIT LOG
                         |
              +----------+----------+
              |                     |
              v                     v
         STREAMLIT              OPTIONAL LLM
          DASHBOARD                AGENT
```

This is the implementation target.

------------------------------------------------------------------------

# 45. Final Project Philosophy

The project should demonstrate:

> **Predict → Explain → Detect → Prioritise → Alert → Recommend → Human
> Approve → Audit**

The strongest part of the project is the **complete, explainable,
human-in-the-loop workflow**, not the use of the most complicated model.

The synthetic telemetry limitation should be openly disclosed and framed
as the reason for the architecture.

BERT is optional.

A working, reproducible Random Forest + SHAP + anomaly +
prioritisation + alert + ticket + dashboard system is the required
target for the submission.
