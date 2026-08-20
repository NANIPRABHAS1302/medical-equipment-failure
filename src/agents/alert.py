"""Alert generation from predictions"""

import logging
from datetime import datetime
import pandas as pd
import uuid

from src import config

logger = logging.getLogger(__name__)


def generate_alerts(predictions_df, threshold=None):
    """
    Generate alerts for devices exceeding risk threshold.

    Args:
        predictions_df: DataFrame with columns [device_id, risk_score, priority, ...]
        threshold: Risk score threshold for alert (default from config)

    Returns:
        DataFrame with alert records
    """

    if threshold is None:
        threshold = config.ALERT_THRESHOLD

    logger.info(f"Generating alerts for risk_score >= {threshold}")

    # Filter to devices exceeding threshold
    high_risk = predictions_df[predictions_df['risk_score'] >= threshold].copy()

    logger.info(f"  Found {len(high_risk)} devices exceeding threshold")

    if len(high_risk) == 0:
        return pd.DataFrame(columns=[
            'timestamp', 'alert_id', 'device_id', 'risk_score',
            'priority', 'alert_type', 'status'
        ])

    # Create alert records
    alerts = []
    for idx, (_, row) in enumerate(high_risk.iterrows(), 1):
        alert = {
            'timestamp': datetime.now().isoformat(),
            'alert_id': f"ALT-{idx:06d}",
            'device_id': row['device_id'],
            'risk_score': round(row['risk_score'], 4),
            'priority': row['priority'],
            'alert_type': 'HIGH_FAILURE_RISK',
            'status': 'OPEN'
        }
        alerts.append(alert)

    alerts_df = pd.DataFrame(alerts)

    logger.info(f"  Created {len(alerts_df)} alerts")

    return alerts_df


def save_alerts(alerts_df, output_path=None):
    """Save alerts to CSV"""

    if output_path is None:
        output_path = config.OUTPUTS_ALERTS_DIR / "alerts.csv"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Overwrite (fresh generation each run)
    alerts_df.to_csv(output_path, index=False)

    logger.info(f"Alerts saved to {output_path}")

    return output_path
