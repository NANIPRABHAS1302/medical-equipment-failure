"""Ticket generation from alerts"""

import logging
from datetime import datetime
import pandas as pd

from src import config

logger = logging.getLogger(__name__)


def generate_tickets(predictions_df, alerts_df):
    """
    Generate maintenance tickets from alerts.

    Every ticket:
    - requires_human_approval = True
    - status = "pending_human_approval"

    Args:
        predictions_df: DataFrame with device predictions
        alerts_df: DataFrame with generated alerts

    Returns:
        DataFrame with ticket records
    """

    logger.info(f"Generating tickets from {len(alerts_df)} alerts")

    if len(alerts_df) == 0:
        return pd.DataFrame(columns=[
            'ticket_id', 'timestamp', 'device_id', 'issue', 'risk_score',
            'priority', 'top_contributing_features', 'recommended_action',
            'requires_human_approval', 'status'
        ])

    # Join with predictions to get telemetry/features
    tickets_data = alerts_df.merge(
        predictions_df[['device_id', 'risk_score']],
        on='device_id',
        how='left'
    )

    # Create ticket records
    tickets = []
    for idx, (_, row) in enumerate(tickets_data.iterrows(), 1):
        ticket = {
            'ticket_id': f"TKT-{idx:06d}",
            'timestamp': datetime.now().isoformat(),
            'device_id': row['device_id'],
            'issue': 'Elevated predicted failure risk',
            'risk_score': round(row['risk_score_y'], 4) if pd.notna(row.get('risk_score_y')) else round(row['risk_score_x'], 4),
            'priority': row['priority'],
            'top_contributing_features': 'usage_hours,error_code_count,temperature',  # From model feature importance
            'recommended_action': 'Inspect device and review maintenance status',
            'requires_human_approval': True,
            'status': 'pending_human_approval'
        }
        tickets.append(ticket)

    tickets_df = pd.DataFrame(tickets)

    logger.info(f"  Created {len(tickets_df)} tickets")

    # Verify all tickets require approval
    assert (tickets_df['requires_human_approval'] == True).all(), "All tickets must require human approval"
    assert (tickets_df['status'] == 'pending_human_approval').all(), "All tickets must be pending approval"

    return tickets_df


def save_tickets(tickets_df, output_path=None):
    """Save tickets to CSV"""

    if output_path is None:
        output_path = config.OUTPUTS_TICKETS_DIR / "tickets.csv"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Overwrite (fresh generation each run)
    tickets_df.to_csv(output_path, index=False)

    logger.info(f"Tickets saved to {output_path}")

    return output_path
