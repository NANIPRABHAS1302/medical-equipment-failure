"""Alert endpoints"""

from fastapi import APIRouter
from services.data_service import DataService

router = APIRouter()

@router.get("")
async def list_alerts():
    """Get all alerts"""
    alerts = DataService.get_alerts()

    if len(alerts) == 0:
        return {"total": 0, "alerts": []}

    items = []
    for _, row in alerts.iterrows():
        items.append({
            "alert_id": row['alert_id'],
            "device_id": int(row['device_id']),
            "risk_score": float(row['risk_score']),
            "priority": row['priority'],
            "alert_type": row['alert_type'],
            "status": row['status'],
            "timestamp": str(row['timestamp'])
        })

    return {"total": len(items), "alerts": items}
