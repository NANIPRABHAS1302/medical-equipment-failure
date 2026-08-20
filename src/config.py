"""
Central Configuration for Medical Device Safety Intelligence Agent

All magic numbers, thresholds, random states, and paths are defined here.
Update this file to tune the system behavior.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================================================
# PROJECT
# ============================================================================

PROJECT_NAME = "Medical Device Safety Intelligence Agent"
PROJECT_VERSION = "0.1.0"
SUBMISSION_DATE = "2026-08-20"

# ============================================================================
# RANDOM STATE (REPRODUCIBILITY)
# ============================================================================

RANDOM_STATE = 42  # Fixed seed for all RNG

# ============================================================================
# PATHS
# ============================================================================

PROJECT_ROOT = Path(__file__).parent.parent

DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DATA_DEMO_DIR = PROJECT_ROOT / "data" / "demo"

MODELS_DIR = PROJECT_ROOT / "models"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
DOCS_DIR = PROJECT_ROOT / "docs"

OUTPUTS_PREDICTIONS_DIR = OUTPUTS_DIR / "predictions"
OUTPUTS_EXPLANATIONS_DIR = OUTPUTS_DIR / "explanations"
OUTPUTS_ALERTS_DIR = OUTPUTS_DIR / "alerts"
OUTPUTS_TICKETS_DIR = OUTPUTS_DIR / "tickets"
OUTPUTS_AUDIT_DIR = OUTPUTS_DIR / "audit"
OUTPUTS_FIGURES_DIR = OUTPUTS_DIR / "figures"

# ============================================================================
# DATA CONFIGURATION
# ============================================================================

# Actual organiser CSV files (verified by DATA_AUDIT.md)
ORGANISER_DATA_TABLES = {
    "devices": "devices-1681209661.csv",
    "manufacturers": "manufacturers-1681209657.csv",
    "events": "events-1681209680.csv",
}

# Column name mappings (from DATA_AUDIT.md)
COLUMN_MAPPINGS = {
    "device_id": "id",  # In devices table
    "device_name": "name",  # In devices table
    "device_description": "description",  # In devices table
    "device_classification": "classification",  # In devices table (fallback for risk_class)
    "risk_class": "risk_class",  # In devices table (PRIMARY, but 70% missing)
    "country": "country",  # In devices table
    "manufacturer_id": "manufacturer_id",  # In devices table (links to manufacturers)
    "manufacturer_name": "name",  # In manufacturers table
    "manufacturer_parent": "parent_company",  # In manufacturers table
    "event_id": "id",  # In events table
    "event_device_id": "device_id",  # In events table (JOIN KEY)
    "event_date": "date",  # In events table
    "event_type": "type",  # In events table
    "event_action": "action",  # In events table
    "event_reason": "reason",  # In events table
    "event_status": "status",  # In events table
}

# Train/Test Split
TRAIN_TEST_SPLIT = 0.8  # 80% train, 20% test
STRATIFY_ON_TARGET = True  # Stratify on failure_flag for balanced split

# ============================================================================
# DATA QUALITY HANDLING (from DATA_AUDIT.md)
# ============================================================================

# CRITICAL ISSUE: risk_class is 70% missing in organiser data
# Strategy: Keep only devices with risk_class OR classification available
# Expected result: ~36k-43k devices from original 118k (31-36%)

HANDLE_MISSING_RISK_CLASS = "filter"  # Options: "filter" (remove), "impute", "fallback"
USE_CLASSIFICATION_AS_FALLBACK = True  # Use classification column if risk_class missing
MIN_DEVICES_REQUIRED = 20000  # Fail if fewer than this after filtering

# ============================================================================
# SYNTHETIC TELEMETRY GENERATION
# ============================================================================

# Reference date for calculating service_age_days
# Use submission date if available
TELEMETRY_REFERENCE_DATE = "2026-08-20"

# Synthetic telemetry parameter ranges (adjust as needed)
TELEMETRY_PARAMS = {
    "usage_hours": {
        "min": 10,
        "max": 5000,
        "distribution": "lognormal",
        "mean": 1500,
    },
    "temperature": {
        "baseline": 37.0,  # degrees C
        "variation": 5.0,
        "spike_probability": 0.05,
        "spike_max": 60.0,
    },
    "vibration": {
        "min": 0.0,
        "max": 50.0,
        "mean": 5.0,
        "distribution": "gamma",
    },
    "error_code_count": {
        "min": 0,
        "max": 100,
        "distribution": "poisson",
        "lambda": 5.0,
    },
    "last_service_date": {
        "days_ago_min": 1,
        "days_ago_max": 1000,
    },
}

# Failure probability generation (sigmoid risk signal)
FAILURE_PROBABILITY_PARAMS = {
    "base_risk": -2.0,  # Baseline log-odds (negative = lower base failure rate)
    "risk_class_effect": {
        # "Class I": 1.5,  # (Actual values set after data audit)
        # "Class II": 0.5,
        # "Class III": 0.0,
    },
    "recall_history_effect": 0.3,  # Per recall event
    "usage_effect": 0.0005,  # Per usage hour
    "error_effect": 0.05,  # Per error
    "temperature_effect": 0.08,  # Per degree above baseline
    "vibration_effect": 0.02,  # Per unit vibration
    "service_age_effect": 0.002,  # Per day since service
    "noise_std": 1.0,  # Stochastic noise standard deviation
}

# Failure flag distribution validation
VALIDATION_MIN_CLASS_RATIO = 0.2  # At least 20% in minority class
VALIDATION_MAX_CLASS_RATIO = 0.8  # At most 80% in majority class

# ============================================================================
# MODEL CONFIGURATION
# ============================================================================

# Logistic Regression
LR_PARAMS = {
    "random_state": RANDOM_STATE,
    "max_iter": 1000,
    "solver": "lbfgs",
}

# Random Forest (PRIMARY MODEL)
RF_PARAMS = {
    "n_estimators": 100,
    "random_state": RANDOM_STATE,
    "max_depth": 15,
    "min_samples_split": 5,
    "min_samples_leaf": 2,
    "n_jobs": -1,  # Use all cores
}

# XGBoost (OPTIONAL, P2)
XGBOOST_PARAMS = {
    "n_estimators": 100,
    "random_state": RANDOM_STATE,
    "max_depth": 6,
    "learning_rate": 0.1,
}

# ============================================================================
# EXPLAINABILITY CONFIGURATION
# ============================================================================

# SHAP
SHAP_TIMEOUT_SECONDS = 30  # Timeout for SHAP computation
SHAP_SAMPLE_SIZE = None  # None = all data; set to int for sampling if needed
SHAP_FALLBACK_TO_FEATURE_IMPORTANCE = True  # Use RF feature importance if SHAP fails

# Feature importance
TOP_DRIVERS_COUNT = 3  # Show top 3 contributing factors per device

# ============================================================================
# ANOMALY DETECTION
# ============================================================================

ANOMALY_DETECTION_FEATURES = [
    "usage_hours",
    "temperature",
    "vibration",
    "error_code_count",
    "service_age_days",
    "recall_history_count",
]

ISOLATION_FOREST_PARAMS = {
    "n_estimators": 100,
    "random_state": RANDOM_STATE,
    "contamination": 0.05,  # Assume 5% are anomalous
    "n_jobs": -1,
}

# Anomaly score interpretation
ANOMALY_THRESHOLD = -0.5  # Scores below this are marked as "ANOMALOUS"

# ============================================================================
# PRIORITIZATION ENGINE
# ============================================================================

PRIORITY_THRESHOLDS = {
    "high_threshold": 0.75,  # risk_score >= 0.75 → HIGH
    "medium_threshold": 0.45,  # risk_score >= 0.45 → MEDIUM
    # Below medium_threshold → LOW
}

SERVICE_OVERDUE_DAYS = 180  # Days since service considered "overdue"
BOOST_PRIORITY_FOR_OVERDUE = False  # If True, increase priority if overdue

# ============================================================================
# ALERT CONFIGURATION
# ============================================================================

ALERT_ENABLED = True
ALERT_THRESHOLD = 0.75  # Create alert if risk_score >= threshold

# ============================================================================
# TICKET CONFIGURATION
# ============================================================================

TICKET_HUMAN_APPROVAL_REQUIRED = True  # MANDATORY: Never auto-approve

# ============================================================================
# AUDIT LOGGING
# ============================================================================

AUDIT_LOG_FILE = OUTPUTS_AUDIT_DIR / "audit_log.csv"
AUDIT_LOG_INCLUDE_DETAILS = True  # Include full details in audit log

# ============================================================================
# DASHBOARD CONFIGURATION
# ============================================================================

DASHBOARD_TITLE = "Medical Device Safety Intelligence Agent"
DASHBOARD_DISCLAIMER = (
    "This is a decision-support tool, not a certified clinical/diagnostic device. "
    "Telemetry is synthetically generated. "
    "All recommendations require human review and approval."
)

DASHBOARD_REFRESH_INTERVAL_SECONDS = 5  # Auto-refresh interval

# ============================================================================
# LLM CONFIGURATION (OPTIONAL, P2)
# ============================================================================

LLM_ENABLED = True  # Set to True after core pipeline works
LLM_PROVIDER = "openai"  # Options: "openai", "anthropic"

# Model configuration (from environment or defaults)
# Default: gpt-4o-mini (production-ready)
# Can be overridden with OPENAI_MODEL environment variable
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# API key (from environment only, never hardcoded)
# User must set OPENAI_API_KEY in .env file
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

LLM_MAX_TOKENS = 500

# ============================================================================
# FEATURE ENGINEERING
# ============================================================================

# Base features for ML model
BASE_FEATURES = [
    "risk_class",
    "usage_hours",
    "temperature",
    "vibration",
    "error_code_count",
    "service_age_days",
    "recall_history_count",
]

# Optional features (only if organiser data provides them)
OPTIONAL_FEATURES = [
    "device_type",
    "manufacturer",
    "country",
    "manufacturer_event_count",
    "manufacturer_device_count",
]

# Categorical features requiring one-hot encoding
CATEGORICAL_FEATURES = [
    "risk_class",
    # "device_type",  # if included
    # "country",  # if included
]

# ============================================================================
# VALIDATION & TESTING
# ============================================================================

# Data validation plots
VALIDATION_PLOTS = [
    "class_distribution.png",
    "failure_distribution.png",
    "telemetry_distributions.png",
    "correlation_heatmap.png",
    "failure_by_risk_class.png",
    "failure_by_quantiles.png",
]

# ============================================================================
# EXECUTION MODES
# ============================================================================

DEBUG = False  # Set to True for verbose logging
VERBOSE = True  # Print progress messages

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def ensure_directories():
    """Create all required output directories."""
    for directory in [
        DATA_PROCESSED_DIR,
        DATA_DEMO_DIR,
        MODELS_DIR,
        OUTPUTS_DIR,
        OUTPUTS_PREDICTIONS_DIR,
        OUTPUTS_EXPLANATIONS_DIR,
        OUTPUTS_ALERTS_DIR,
        OUTPUTS_TICKETS_DIR,
        OUTPUTS_AUDIT_DIR,
        OUTPUTS_FIGURES_DIR,
        DOCS_DIR,
    ]:
        directory.mkdir(parents=True, exist_ok=True)


def print_config():
    """Print current configuration."""
    print("=" * 80)
    print("CONFIGURATION")
    print("=" * 80)
    print(f"Project: {PROJECT_NAME} v{PROJECT_VERSION}")
    print(f"Random State: {RANDOM_STATE}")
    print(f"Train/Test Split: {TRAIN_TEST_SPLIT * 100:.0f}% / {(1 - TRAIN_TEST_SPLIT) * 100:.0f}%")
    print(f"Alert Threshold: {ALERT_THRESHOLD:.2f}")
    print(f"Priority - HIGH: >= {PRIORITY_THRESHOLDS['high_threshold']:.2f}")
    print(f"Priority - MEDIUM: >= {PRIORITY_THRESHOLDS['medium_threshold']:.2f}")
    print(f"Priority - LOW: < {PRIORITY_THRESHOLDS['medium_threshold']:.2f}")
    print("=" * 80)


if __name__ == "__main__":
    ensure_directories()
    print_config()
