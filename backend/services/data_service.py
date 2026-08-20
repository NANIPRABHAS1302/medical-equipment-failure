"""Data loading service - wraps existing Python modules"""

import sys
from pathlib import Path
import pandas as pd

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src import config

class DataService:
    """Loads and caches data from existing sources"""

    _df_cache = None
    _alerts_cache = None
    _tickets_cache = None
    _audit_cache = None

    @classmethod
    def get_devices_dataframe(cls):
        """Load main devices dataframe"""
        if cls._df_cache is not None:
            return cls._df_cache

        try:
            device_master = pd.read_csv(config.DATA_PROCESSED_DIR / "device_master.csv")
            training_data = pd.read_csv(config.DATA_PROCESSED_DIR / "medical_device_training.csv")
            predictions = pd.read_csv(config.OUTPUTS_PREDICTIONS_DIR / "predictions.csv")

            df = device_master.merge(
                training_data[['device_id', 'failure_flag', 'usage_hours', 'temperature',
                              'vibration', 'error_code_count', 'service_age_days']],
                on='device_id', how='left'
            )
            df = df.merge(
                predictions[['device_id', 'risk_score', 'priority']],
                on='device_id', how='left'
            )

            cls._df_cache = df
            return df
        except Exception as e:
            raise Exception(f"Failed to load data: {e}")

    @classmethod
    def get_alerts(cls):
        """Load alerts"""
        if cls._alerts_cache is not None:
            return cls._alerts_cache

        try:
            alerts_path = config.OUTPUTS_ALERTS_DIR / "alerts.csv"
            if alerts_path.exists():
                cls._alerts_cache = pd.read_csv(alerts_path)
                return cls._alerts_cache
            return pd.DataFrame()
        except:
            return pd.DataFrame()

    @classmethod
    def get_tickets(cls):
        """Load tickets"""
        if cls._tickets_cache is not None:
            return cls._tickets_cache

        try:
            tickets_path = config.OUTPUTS_TICKETS_DIR / "tickets.csv"
            if tickets_path.exists():
                cls._tickets_cache = pd.read_csv(tickets_path)
                return cls._tickets_cache
            return pd.DataFrame()
        except:
            return pd.DataFrame()

    @classmethod
    def get_audit_log(cls):
        """Load audit log"""
        if cls._audit_cache is not None:
            return cls._audit_cache

        try:
            audit_path = config.OUTPUTS_AUDIT_DIR / "audit_log.csv"
            if audit_path.exists():
                cls._audit_cache = pd.read_csv(audit_path)
                return cls._audit_cache
            return pd.DataFrame()
        except:
            return pd.DataFrame()

    @classmethod
    def get_device_by_id(cls, device_id):
        """Get single device"""
        df = cls.get_devices_dataframe()
        result = df[df['device_id'] == device_id]
        if len(result) == 0:
            return None
        return result.iloc[0]

    @classmethod
    def get_summary(cls):
        """Get fleet summary"""
        df = cls.get_devices_dataframe()
        alerts = cls.get_alerts()
        tickets = cls.get_tickets()

        high_risk = (df['priority'] == 'HIGH').sum()
        medium_risk = (df['priority'] == 'MEDIUM').sum()
        low_risk = (df['priority'] == 'LOW').sum()

        return {
            "total_devices": len(df),
            "high_risk_devices": int(high_risk),
            "medium_risk_devices": int(medium_risk),
            "low_risk_devices": int(low_risk),
            "average_risk": float(df['risk_score'].mean()),
            "active_alerts": len(alerts),
            "pending_tickets": int((tickets['status'] == 'pending_human_approval').sum() if len(tickets) > 0 else 0)
        }
