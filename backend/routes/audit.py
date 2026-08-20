"""Audit trail endpoints"""

from fastapi import APIRouter
from services.data_service import DataService

router = APIRouter()

@router.get("")
async def list_audit_events():
    """Get audit log"""
    audit = DataService.get_audit_log()

    if len(audit) == 0:
        return {"total": 0, "events": []}

    # Sort by timestamp descending
    audit_sorted = audit.sort_values('timestamp', ascending=False)

    items = []
    for _, row in audit_sorted.iterrows():
        items.append({
            "timestamp": str(row['timestamp']),
            "event_id": row['event_id'],
            "device_id": str(row['device_id']) if row['device_id'] else None,
            "actor": row['actor'],
            "action": row['action'],
            "priority": str(row['priority']) if row['priority'] else None,
            "details": row['details']
        })

    return {"total": len(items), "events": items}
