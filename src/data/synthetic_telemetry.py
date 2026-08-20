"""
Synthetic Telemetry Generator

Generates realistic but synthetic telemetry data for medical devices.
Creates transparent, deterministic, rule-based failure labels via sigmoid risk signal.

Reference: PROJECT_BRAIN.md Section 8-9
"""

import logging
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import timedelta
from scipy.special import expit  # sigmoid function
import matplotlib.pyplot as plt
import seaborn as sns

from src import config

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Set random state for reproducibility
np.random.seed(config.RANDOM_STATE)


def generate_telemetry(device_master):
    """
    Generate synthetic telemetry for all devices.

    Returns DataFrame with columns:
    - device_id (from device_master)
    - usage_hours
    - temperature
    - vibration
    - error_code_count
    - last_service_date
    - service_age_days
    """

    logger.info("Generating synthetic telemetry...")

    n_devices = len(device_master)

    # 1. Usage hours (log-normal distribution - right skewed)
    logger.info("  Generating usage_hours...")
    usage_hours = np.random.lognormal(
        mean=np.log(config.TELEMETRY_PARAMS["usage_hours"]["mean"]),
        sigma=1.0,
        size=n_devices,
    )
    usage_hours = np.clip(
        usage_hours,
        config.TELEMETRY_PARAMS["usage_hours"]["min"],
        config.TELEMETRY_PARAMS["usage_hours"]["max"],
    )

    # 2. Temperature (baseline + normal variation + occasional spikes)
    logger.info("  Generating temperature...")
    temp_baseline = config.TELEMETRY_PARAMS["temperature"]["baseline"]
    temp_variation = np.random.normal(0, config.TELEMETRY_PARAMS["temperature"]["variation"], n_devices)
    temp_spikes = np.random.uniform(0, 1, n_devices) < config.TELEMETRY_PARAMS["temperature"]["spike_probability"]
    temp_spike_values = np.random.uniform(
        temp_baseline + config.TELEMETRY_PARAMS["temperature"]["variation"],
        config.TELEMETRY_PARAMS["temperature"]["spike_max"],
        np.sum(temp_spikes),
    )

    temperature = temp_baseline + temp_variation
    temperature[temp_spikes] = temp_spike_values
    temperature = np.clip(temperature, 0, 100)  # Realistic bounds

    # 3. Vibration (gamma-like distribution, non-negative)
    logger.info("  Generating vibration...")
    vibration = np.random.gamma(
        shape=2.0,
        scale=config.TELEMETRY_PARAMS["vibration"]["mean"] / 2.0,
        size=n_devices,
    )
    vibration = np.clip(vibration, config.TELEMETRY_PARAMS["vibration"]["min"], config.TELEMETRY_PARAMS["vibration"]["max"])

    # 4. Error code count (poisson-like)
    logger.info("  Generating error_code_count...")
    error_code_count = np.random.poisson(
        lam=config.TELEMETRY_PARAMS["error_code_count"]["lambda"],
        size=n_devices,
    )
    error_code_count = np.clip(
        error_code_count,
        config.TELEMETRY_PARAMS["error_code_count"]["min"],
        config.TELEMETRY_PARAMS["error_code_count"]["max"],
    )

    # 5. Last service date (random dates in past)
    logger.info("  Generating last_service_date...")
    ref_date = pd.to_datetime(config.TELEMETRY_REFERENCE_DATE)
    days_ago = np.random.randint(
        config.TELEMETRY_PARAMS["last_service_date"]["days_ago_min"],
        config.TELEMETRY_PARAMS["last_service_date"]["days_ago_max"],
        size=n_devices,
    )
    last_service_date = pd.Series([ref_date - pd.Timedelta(days=int(d)) for d in days_ago])

    # 6. Service age (days since service)
    service_age_days = (ref_date - last_service_date).dt.days.values

    # Combine into dataframe
    telemetry_df = pd.DataFrame({
        "device_id": device_master["device_id"].values,
        "usage_hours": usage_hours,
        "temperature": temperature,
        "vibration": vibration,
        "error_code_count": error_code_count,
        "last_service_date": last_service_date.dt.date.values,
        "service_age_days": service_age_days,
    })

    logger.info(f"  Telemetry generated: {len(telemetry_df)} rows")

    return telemetry_df


def generate_failure_flag(device_master, telemetry_df):
    """
    Generate synthetic failure flags using rule-based risk signal with sigmoid.

    Formula (from PROJECT_BRAIN.md Section 8):
    risk_signal = base_risk
                + risk_class_effect
                + recall_history_effect
                + usage_effect
                + error_effect
                + temperature_effect
                + vibration_effect
                + service_age_effect
                + noise

    failure_probability = sigmoid(risk_signal)
    failure_flag ~ Bernoulli(failure_probability)
    """

    logger.info("Generating synthetic failure flags...")

    # Merge device_master and telemetry (keep all device_master columns)
    df = device_master.copy()
    df = df.merge(telemetry_df, on="device_id", how="left")

    n = len(df)

    # Initialize risk signal
    risk_signal = np.zeros(n)

    # Base risk
    base_risk = config.FAILURE_PROBABILITY_PARAMS["base_risk"]
    risk_signal += base_risk
    logger.info(f"  Base risk: {base_risk}")

    # Risk class effect (encode risk classes)
    logger.info("  Risk class effects:")
    risk_class_mapping = {}
    for i, risk_class in enumerate(sorted(df["risk_class"].unique())):
        # Heuristic: higher risk class number = higher failure risk
        # Class 1 < Class 2 < Class 3
        effect = 0.5 * (i / len(df["risk_class"].unique()))  # Scale from 0 to 0.5
        risk_class_mapping[risk_class] = effect
        logger.info(f"    {risk_class}: {effect:.3f}")

    risk_signal += df["risk_class"].map(risk_class_mapping).fillna(0).values

    # Recall history effect (higher recalls = higher risk)
    recall_effect = config.FAILURE_PROBABILITY_PARAMS["recall_history_effect"]
    risk_signal += df["recall_history_count"].values * recall_effect
    logger.info(f"  Recall history effect: {recall_effect} per recall")

    # Usage effect (higher usage = higher risk)
    usage_effect = config.FAILURE_PROBABILITY_PARAMS["usage_effect"]
    risk_signal += df["usage_hours"].values * usage_effect
    logger.info(f"  Usage effect: {usage_effect} per hour")

    # Error effect (more errors = higher risk)
    error_effect = config.FAILURE_PROBABILITY_PARAMS["error_effect"]
    risk_signal += df["error_code_count"].values * error_effect
    logger.info(f"  Error effect: {error_effect} per error")

    # Temperature effect (elevated temperature = higher risk)
    temp_baseline = config.TELEMETRY_PARAMS["temperature"]["baseline"]
    temp_elevation = np.maximum(df["temperature"].values - temp_baseline, 0)
    temp_effect = config.FAILURE_PROBABILITY_PARAMS["temperature_effect"]
    risk_signal += temp_elevation * temp_effect
    logger.info(f"  Temperature effect: {temp_effect} per degree above baseline ({temp_baseline}°C)")

    # Vibration effect (higher vibration = higher risk)
    vibration_effect = config.FAILURE_PROBABILITY_PARAMS["vibration_effect"]
    risk_signal += df["vibration"].values * vibration_effect
    logger.info(f"  Vibration effect: {vibration_effect} per unit")

    # Service age effect (older service date = higher risk)
    service_age_effect = config.FAILURE_PROBABILITY_PARAMS["service_age_effect"]
    risk_signal += df["service_age_days"].values * service_age_effect
    logger.info(f"  Service age effect: {service_age_effect} per day")

    # Add stochastic noise
    noise_std = config.FAILURE_PROBABILITY_PARAMS["noise_std"]
    noise = np.random.normal(0, noise_std, n)
    risk_signal += noise
    logger.info(f"  Added Gaussian noise: N(0, {noise_std})")

    # Convert to failure probability via sigmoid
    failure_probability = expit(risk_signal)  # sigmoid

    logger.info(f"  Failure probability range: [{failure_probability.min():.4f}, {failure_probability.max():.4f}]")
    logger.info(f"  Failure probability mean: {failure_probability.mean():.4f}")

    # Generate failure flags from Bernoulli distribution
    failure_flag = (np.random.uniform(0, 1, n) < failure_probability).astype(int)

    # Add to dataframe
    df["failure_probability"] = failure_probability
    df["failure_flag"] = failure_flag

    logger.info(f"  Failure flag distribution:")
    logger.info(f"    Class 0 (no failure): {(failure_flag == 0).sum():,} ({(failure_flag == 0).sum() / n * 100:.1f}%)")
    logger.info(f"    Class 1 (failure): {(failure_flag == 1).sum():,} ({(failure_flag == 1).sum() / n * 100:.1f}%)")

    # Validate class balance
    ratio_0 = (failure_flag == 0).sum() / n
    ratio_1 = (failure_flag == 1).sum() / n

    if ratio_0 < config.VALIDATION_MIN_CLASS_RATIO or ratio_0 > config.VALIDATION_MAX_CLASS_RATIO:
        logger.warning(
            f"WARNING: Class 0 ratio {ratio_0:.2%} outside acceptable range "
            f"[{config.VALIDATION_MIN_CLASS_RATIO:.0%}, {config.VALIDATION_MAX_CLASS_RATIO:.0%}]"
        )

    if ratio_1 < config.VALIDATION_MIN_CLASS_RATIO or ratio_1 > config.VALIDATION_MAX_CLASS_RATIO:
        logger.warning(
            f"WARNING: Class 1 ratio {ratio_1:.2%} outside acceptable range "
            f"[{config.VALIDATION_MIN_CLASS_RATIO:.0%}, {config.VALIDATION_MAX_CLASS_RATIO:.0%}]"
        )

    # Note: failure_probability is INTERNAL ONLY and will be dropped before training
    # It's kept here only for documentation and debugging

    return df


def validate_telemetry(df):
    """Validate synthetic telemetry for sanity."""

    logger.info("Validating synthetic data...")

    errors = []

    # Check ranges
    checks = [
        ("usage_hours", 0, 10000),
        ("temperature", 0, 100),
        ("vibration", 0, 100),
        ("error_code_count", 0, 1000),
        ("service_age_days", 0, 10000),
    ]

    for col, min_val, max_val in checks:
        if (df[col] < min_val).any() or (df[col] > max_val).any():
            errors.append(f"  ❌ {col} has values outside [{min_val}, {max_val}]")
        else:
            logger.info(f"  ✅ {col} is within valid range [{min_val}, {max_val}]")

    # Check for NaNs
    nan_cols = df[["usage_hours", "temperature", "vibration", "error_code_count", "service_age_days"]].isna().any()
    if nan_cols.any():
        errors.append(f"  ❌ NaN values found in {nan_cols[nan_cols].index.tolist()}")
    else:
        logger.info(f"  ✅ No NaN values in telemetry columns")

    # Check failure_flag distribution
    if (df["failure_flag"] < 0).any() or (df["failure_flag"] > 1).any():
        errors.append(f"  ❌ failure_flag has invalid values")
    else:
        logger.info(f"  ✅ failure_flag is binary (0/1)")

    if df["failure_flag"].isna().any():
        errors.append(f"  ❌ failure_flag has NaN values")
    else:
        logger.info(f"  ✅ No NaN values in failure_flag")

    if errors:
        logger.error("Validation FAILED:")
        for error in errors:
            logger.error(error)
        raise ValueError("Telemetry validation failed")
    else:
        logger.info("Validation PASSED ✅")

    return True


def create_training_dataset(df):
    """
    Create final training dataset by selecting key features.

    Drops internal failure_probability (target leakage prevention).
    """

    logger.info("Creating final training dataset...")

    # Select final columns in order (matching PROJECT_BRAIN.md Section 12)
    final_cols = [
        "device_id",
        "device_type",
        "manufacturer",
        "country",
        "risk_class",
        "usage_hours",
        "last_service_date",
        "error_code_count",
        "temperature",
        "vibration",
        "failure_flag",
        "recall_history_count",
        "service_age_days",
    ]

    training_df = df[final_cols].copy()

    logger.info(f"  Training dataset: {len(training_df)} rows × {len(training_df.columns)} columns")

    return training_df


def plot_distributions(df, output_dir):
    """Create validation plots for synthetic data."""

    logger.info("Creating validation plots...")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Set style
    sns.set_style("whitegrid")

    # 1. Failure flag distribution
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    fig.suptitle("Synthetic Data Validation", fontsize=16, fontweight="bold")

    # Failure flag
    ax = axes[0, 0]
    counts = df["failure_flag"].value_counts()
    ax.bar(counts.index, counts.values, color=["green", "red"])
    ax.set_title("Failure Flag Distribution")
    ax.set_xlabel("Failure Flag")
    ax.set_ylabel("Count")
    for i, v in enumerate(counts.values):
        ax.text(i, v + 100, f"{v}\n({v/len(df)*100:.1f}%)", ha="center")

    # Risk class
    ax = axes[0, 1]
    risk_class_counts = df["risk_class"].value_counts().sort_index()
    ax.bar(risk_class_counts.index, risk_class_counts.values, color="steelblue")
    ax.set_title("Risk Class Distribution")
    ax.set_xlabel("Risk Class")
    ax.set_ylabel("Count")

    # Usage hours
    ax = axes[0, 2]
    ax.hist(df["usage_hours"], bins=50, color="skyblue", edgecolor="black")
    ax.set_title("Usage Hours Distribution")
    ax.set_xlabel("Usage Hours")
    ax.set_ylabel("Frequency")

    # Temperature
    ax = axes[1, 0]
    ax.hist(df["temperature"], bins=50, color="coral", edgecolor="black")
    ax.set_title("Temperature Distribution")
    ax.set_xlabel("Temperature (°C)")
    ax.set_ylabel("Frequency")

    # Recall history
    ax = axes[1, 1]
    recall_counts = df["recall_history_count"].value_counts().sort_index().head(10)
    ax.bar(recall_counts.index, recall_counts.values, color="lightgreen")
    ax.set_title("Recall History Count (Top 10)")
    ax.set_xlabel("Number of Recalls")
    ax.set_ylabel("Count")

    # Failure rate by risk class
    ax = axes[1, 2]
    failure_by_class = df.groupby("risk_class")["failure_flag"].mean().sort_index()
    ax.bar(failure_by_class.index, failure_by_class.values, color="mediumpurple")
    ax.set_title("Failure Rate by Risk Class")
    ax.set_xlabel("Risk Class")
    ax.set_ylabel("Failure Rate")
    ax.set_ylim(0, 1)
    for i, v in enumerate(failure_by_class.values):
        ax.text(i, v + 0.02, f"{v:.2%}", ha="center")

    plt.tight_layout()
    plt.savefig(output_dir / "telemetry_distributions.png", dpi=100, bbox_inches="tight")
    logger.info(f"  Saved: telemetry_distributions.png")
    plt.close()

    # 2. Correlation heatmap
    numeric_cols = ["usage_hours", "temperature", "vibration", "error_code_count", "recall_history_count", "service_age_days", "failure_flag"]
    corr_matrix = df[numeric_cols].corr()

    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax, cbar_kws={"label": "Correlation"})
    ax.set_title("Feature Correlation Matrix")
    plt.tight_layout()
    plt.savefig(output_dir / "correlation_heatmap.png", dpi=100, bbox_inches="tight")
    logger.info(f"  Saved: correlation_heatmap.png")
    plt.close()


def save_training_dataset(training_df, output_path=None):
    """Save training dataset to CSV."""

    if output_path is None:
        output_path = config.DATA_PROCESSED_DIR / "medical_device_training.csv"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    training_df.to_csv(output_path, index=False)
    logger.info(f"Training dataset saved to {output_path}")

    return output_path


def main():
    """Generate synthetic telemetry, failure flags, and training dataset."""

    config.ensure_directories()

    logger.info("=" * 80)
    logger.info("PHASE 2: SYNTHETIC TELEMETRY GENERATION")
    logger.info("=" * 80)

    try:
        # Load device master
        device_master_path = config.DATA_PROCESSED_DIR / "device_master.csv"
        logger.info(f"Loading device master from {device_master_path}")
        device_master = pd.read_csv(device_master_path)
        logger.info(f"  Loaded: {len(device_master)} devices")

        # Generate telemetry
        telemetry_df = generate_telemetry(device_master)

        # Generate failure flags
        full_df = generate_failure_flag(device_master, telemetry_df)

        # Validate
        validate_telemetry(full_df)

        # Create training dataset
        training_df = create_training_dataset(full_df)

        # Create plots
        plot_distributions(full_df, config.OUTPUTS_FIGURES_DIR)

        # Save
        save_training_dataset(training_df)

        logger.info("=" * 80)
        logger.info("Phase 2 COMPLETE ✅")
        logger.info("=" * 80)
        logger.info(f"\nTraining Dataset Statistics:")
        logger.info(f"  Total devices: {len(training_df):,}")
        logger.info(f"  Failures: {(training_df['failure_flag'] == 1).sum():,} ({(training_df['failure_flag'] == 1).sum() / len(training_df) * 100:.1f}%)")
        logger.info(f"  No failures: {(training_df['failure_flag'] == 0).sum():,} ({(training_df['failure_flag'] == 0).sum() / len(training_df) * 100:.1f}%)")
        logger.info(f"\nOutput: data/processed/medical_device_training.csv")

        return training_df

    except Exception as e:
        logger.error(f"Phase 2 FAILED: {e}")
        raise


if __name__ == "__main__":
    df = main()
