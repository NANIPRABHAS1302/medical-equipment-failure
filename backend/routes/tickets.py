"""Ticket endpoints"""

from fastapi import APIRouter
from services.data_service import DataService

router = APIRouter()

@router.get("")
async def list_tickets():
    """Get all tickets"""
    tickets = DataService.get_tickets()

    if len(tickets) == 0:
        return {"total": 0, "tickets": []}

    items = []
    for _, row in tickets.iterrows():
        items.append({
            "ticket_id": row['ticket_id'],
            "device_id": int(row['device_id']),
            "risk_score": float(row['risk_score']),
            "priority": row['priority'],
            "issue": row['issue'],
            "recommended_action": row['recommended_action'],
            "requires_human_approval": bool(row['requires_human_approval']),
            "status": row['status'],
            "timestamp": str(row['timestamp'])
        })

    return {"total": len(items), "tickets": items}

@router.get("/{ticket_id}")
async def get_ticket(ticket_id: str):
    """Get single ticket"""
    tickets = DataService.get_tickets()

    result = tickets[tickets['ticket_id'] == ticket_id]
    if len(result) == 0:
        return {"error": "Ticket not found"}

    row = result.iloc[0]
    return {
        "ticket_id": row['ticket_id'],
        "device_id": int(row['device_id']),
        "risk_score": float(row['risk_score']),
        "priority": row['priority'],
        "issue": row['issue'],
        "recommended_action": row['recommended_action'],
        "requires_human_approval": bool(row['requires_human_approval']),
        "status": row['status'],
        "timestamp": str(row['timestamp'])
    }
