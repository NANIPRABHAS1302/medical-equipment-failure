"""Audit logging for all system actions"""

import logging
from datetime import datetime
from pathlib import Path
import pandas as pd
import uuid

from src import config

logger = logging.getLogger(__name__)


class AuditLogger:
    """Simple audit logger that appends events to CSV"""

    def __init__(self, log_path=None):
        if log_path is None:
            log_path = config.OUTPUTS_AUDIT_DIR / "audit_log.csv"

        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

        # Initialize CSV with headers if it doesn't exist
        if not self.log_path.exists():
            self._initialize_log()

    def _initialize_log(self):
        """Create audit log with headers"""
        df = pd.DataFrame(columns=[
            'timestamp',
            'event_id',
            'device_id',
            'actor',
            'action',
            'risk_score',
            'priority',
            'recommendation',
            'ticket_id',
            'approval_status',
            'details'
        ])
        df.to_csv(self.log_path, index=False)

    def log_event(self, action, device_id=None, actor="system",
                  risk_score=None, priority=None, recommendation=None,
                  ticket_id=None, approval_status=None, details=None):
        """Log a single event"""

        event = {
            'timestamp': datetime.now().isoformat(),
            'event_id': f"EVT-{str(uuid.uuid4())[:8].upper()}",
            'device_id': device_id if device_id else '',
            'actor': actor,
            'action': action,
            'risk_score': risk_score if risk_score is not None else '',
            'priority': priority if priority else '',
            'recommendation': recommendation if recommendation else '',
            'ticket_id': ticket_id if ticket_id else '',
            'approval_status': approval_status if approval_status else '',
            'details': details if details else ''
        }

        # Append to CSV
        df = pd.DataFrame([event])
        df.to_csv(self.log_path, mode='a', header=False, index=False)

        logger.info(f"Logged: {action} for device {device_id}")

        return event


def log_prediction_created(logger_instance, num_predictions):
    """Log batch prediction creation"""
    logger_instance.log_event(
        action="PREDICTIONS_CREATED",
        details=f"Generated {num_predictions} predictions"
    )


def log_priorities_assigned(logger_instance, num_devices):
    """Log priority assignment"""
    logger_instance.log_event(
        action="PRIORITIES_ASSIGNED",
        details=f"Assigned priorities for {num_devices} devices"
    )


def log_alerts_created(logger_instance, num_alerts):
    """Log alert creation"""
    logger_instance.log_event(
        action="ALERTS_CREATED",
        details=f"Generated {num_alerts} alerts"
    )


def log_tickets_created(logger_instance, num_tickets):
    """Log ticket creation"""
    logger_instance.log_event(
        action="TICKETS_CREATED",
        details=f"Generated {num_tickets} tickets"
    )
