"""
Data Loader for Organiser CSVs

Loads devices, manufacturers, and events from organiser data.
Handles joins and data quality issues.
"""

import logging
import pandas as pd
from pathlib import Path
from src import config

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def load_devices():
    """Load devices CSV."""
    devices_path = config.DATA_RAW_DIR / config.ORGANISER_DATA_TABLES["devices"]

    if not devices_path.exists():
        raise FileNotFoundError(f"Devices CSV not found at {devices_path}")

    logger.info(f"Loading devices from {devices_path.name}")
    df = pd.read_csv(devices_path)
    logger.info(f"  Loaded: {len(df):,} rows × {len(df.columns)} columns")

    return df


def load_manufacturers():
    """Load manufacturers CSV."""
    mfr_path = config.DATA_RAW_DIR / config.ORGANISER_DATA_TABLES["manufacturers"]

    if not mfr_path.exists():
        raise FileNotFoundError(f"Manufacturers CSV not found at {mfr_path}")

    logger.info(f"Loading manufacturers from {mfr_path.name}")
    df = pd.read_csv(mfr_path)
    logger.info(f"  Loaded: {len(df):,} rows × {len(df.columns)} columns")

    return df


def load_events():
    """Load events/recalls CSV."""
    events_path = config.DATA_RAW_DIR / config.ORGANISER_DATA_TABLES["events"]

    if not events_path.exists():
        raise FileNotFoundError(f"Events CSV not found at {events_path}")

    logger.info(f"Loading events from {events_path.name}")
    df = pd.read_csv(events_path, dtype={"device_id": "int64"})
    logger.info(f"  Loaded: {len(df):,} rows × {len(df.columns)} columns")

    return df


def build_device_master(devices, manufacturers, events):
    """
    Build device master by joining devices, manufacturers, and calculating recall history.

    Returns clean device master with:
    - device_id (real)
    - device_name (real)
    - device_description (real)
    - manufacturer (real)
    - country (real)
    - risk_class (real, filtered for non-null)
    - recall_history_count (derived)

    Handles missing risk_class per config.HANDLE_MISSING_RISK_CLASS
    """

    logger.info("Building device master...")

    # Start with devices table and keep device_id clean
    dm = devices.copy()

    # 1. Add manufacturer name
    logger.info("  Joining devices with manufacturers...")
    mfr_lookup = manufacturers[["id", "name"]].set_index("id")
    dm["manufacturer"] = dm[config.COLUMN_MAPPINGS["manufacturer_id"]].map(mfr_lookup["name"])

    logger.info(f"    After manufacturer join: {len(dm):,} rows")

    # 2. Calculate recall history count
    logger.info("  Calculating recall history per device...")
    # Group by device_id (from events table)
    recall_counts = (
        events.groupby(config.COLUMN_MAPPINGS["event_device_id"])
        .size()
        .reset_index(name="recall_history_count")
    )
    recall_counts = recall_counts.rename(columns={config.COLUMN_MAPPINGS["event_device_id"]: "device_id"})

    dm = dm.merge(
        recall_counts,
        left_on=config.COLUMN_MAPPINGS["device_id"],
        right_on="device_id",
        how="left",
    )

    # Remove duplicate device_id column if it exists
    if dm.columns.tolist().count("device_id") > 1:
        dm = dm.loc[:, ~dm.columns.duplicated()]

    # Fill NaN recall counts with 0 (devices with no events)
    dm["recall_history_count"] = dm["recall_history_count"].fillna(0).astype(int)

    logger.info(f"    Recall history calculated for {len(dm):,} devices")
    logger.info(f"    Recall history distribution:")
    logger.info(f"      No recalls (0): {(dm['recall_history_count'] == 0).sum():,}")
    logger.info(f"      1-5 recalls: {((dm['recall_history_count'] > 0) & (dm['recall_history_count'] <= 5)).sum():,}")
    logger.info(f"      6-10 recalls: {((dm['recall_history_count'] > 5) & (dm['recall_history_count'] <= 10)).sum():,}")
    logger.info(f"      10+ recalls: {(dm['recall_history_count'] > 10).sum():,}")

    # 3. Handle missing risk_class
    logger.info("  Handling missing risk_class...")

    risk_class_col = config.COLUMN_MAPPINGS["risk_class"]
    risk_class_missing = dm[risk_class_col].isna().sum()

    logger.info(f"    Risk class missing: {risk_class_missing:,} ({risk_class_missing/len(dm)*100:.1f}%)")

    if config.HANDLE_MISSING_RISK_CLASS == "filter":
        # Option 1: Filter to devices with risk_class
        devices_before = len(dm)
        dm = dm[dm[risk_class_col].notna()].copy()
        devices_after = len(dm)

        logger.info(f"    Filtering to devices with non-null risk_class:")
        logger.info(f"      Before: {devices_before:,}")
        logger.info(f"      After: {devices_after:,}")
        logger.info(f"      Removed: {devices_before - devices_after:,} ({(devices_before - devices_after) / devices_before * 100:.1f}%)")

        if devices_after < config.MIN_DEVICES_REQUIRED:
            raise ValueError(
                f"After filtering missing risk_class, only {devices_after:,} devices remain. "
                f"Minimum required: {config.MIN_DEVICES_REQUIRED:,}"
            )

    elif config.HANDLE_MISSING_RISK_CLASS == "fallback":
        # Option 2: Use classification as fallback
        logger.info(f"    Using classification as fallback for missing risk_class...")
        classification_col = config.COLUMN_MAPPINGS["device_classification"]

        if classification_col in dm.columns:
            # Create filled risk_class using classification where risk_class is missing
            dm["risk_class_filled"] = dm[risk_class_col].fillna(dm[classification_col])
            filled_count = (dm[risk_class_col].isna() & dm[classification_col].notna()).sum()
            logger.info(f"      Filled {filled_count:,} with classification")

            dm[risk_class_col] = dm["risk_class_filled"]
            dm = dm.drop("risk_class_filled", axis=1)
        else:
            logger.warning(f"    Classification column not found; keeping original risk_class")

    # 4. Select clean columns for device master
    clean_cols = [
        config.COLUMN_MAPPINGS["device_id"],
        config.COLUMN_MAPPINGS["device_name"],
        config.COLUMN_MAPPINGS["device_description"],
        "manufacturer",
        config.COLUMN_MAPPINGS["country"],
        config.COLUMN_MAPPINGS["risk_class"],
        "recall_history_count",
    ]

    # Rename for clarity
    dm_clean = dm[clean_cols].copy()
    dm_clean.columns = [
        "device_id",
        "device_type",
        "device_description",
        "manufacturer",
        "country",
        "risk_class",
        "recall_history_count",
    ]

    # Remove any remaining NaN rows in critical columns
    dm_clean = dm_clean.dropna(subset=["device_id", "risk_class", "manufacturer"])

    logger.info(f"  Device master complete: {len(dm_clean):,} rows × {len(dm_clean.columns)} columns")

    # Log risk class distribution
    logger.info(f"  Risk class distribution:")
    for risk_class, count in dm_clean["risk_class"].value_counts().items():
        logger.info(f"    {risk_class}: {count:,} ({count/len(dm_clean)*100:.1f}%)")

    return dm_clean


def validate_device_master(dm):
    """Validate device master for data quality."""
    logger.info("Validating device master...")

    errors = []

    # Check no NaNs in critical columns
    for col in ["device_id", "manufacturer", "country", "risk_class"]:
        nan_count = dm[col].isna().sum()
        if nan_count > 0:
            errors.append(f"  ❌ Column '{col}' has {nan_count:,} NaN values")
        else:
            logger.info(f"  ✅ Column '{col}' is clean (no NaNs)")

    # Check for duplicates
    dup_count = dm.duplicated(subset=["device_id"]).sum()
    if dup_count > 0:
        errors.append(f"  ❌ {dup_count:,} duplicate device_ids")
    else:
        logger.info(f"  ✅ No duplicate device_ids")

    # Check recall history count is sensible
    if (dm["recall_history_count"] < 0).any():
        errors.append(f"  ❌ Negative recall_history_count values found")
    else:
        logger.info(f"  ✅ recall_history_count is valid (min: {dm['recall_history_count'].min()}, max: {dm['recall_history_count'].max()})")

    if errors:
        logger.error("Validation FAILED:")
        for error in errors:
            logger.error(error)
        raise ValueError("Device master validation failed")
    else:
        logger.info("Validation PASSED ✅")

    return True


def save_device_master(dm, output_path=None):
    """Save device master to CSV."""
    if output_path is None:
        output_path = config.DATA_PROCESSED_DIR / "device_master.csv"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    dm.to_csv(output_path, index=False)
    logger.info(f"Device master saved to {output_path}")

    return output_path


def main():
    """Load, build, validate, and save device master."""

    # Ensure output directories exist
    config.ensure_directories()

    logger.info("=" * 80)
    logger.info("PHASE 1: DATA PREPARATION")
    logger.info("=" * 80)

    try:
        # Load organiser data
        devices = load_devices()
        manufacturers = load_manufacturers()
        events = load_events()

        # Build device master
        device_master = build_device_master(devices, manufacturers, events)

        # Validate
        validate_device_master(device_master)

        # Save
        save_device_master(device_master)

        logger.info("=" * 80)
        logger.info("Phase 1 COMPLETE ✅")
        logger.info("=" * 80)
        logger.info(f"\nDevice Master Statistics:")
        logger.info(f"  Total devices: {len(device_master):,}")
        logger.info(f"  Device types (risk classes): {device_master['risk_class'].nunique()}")
        logger.info(f"  Manufacturers: {device_master['manufacturer'].nunique()}")
        logger.info(f"  Countries: {device_master['country'].nunique()}")
        logger.info(f"  Avg recalls per device: {device_master['recall_history_count'].mean():.1f}")
        logger.info(f"\nOutput: data/processed/device_master.csv")

        return device_master

    except Exception as e:
        logger.error(f"Phase 1 FAILED: {e}")
        raise


if __name__ == "__main__":
    dm = main()
