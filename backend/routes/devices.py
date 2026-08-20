"""Device endpoints"""

from fastapi import APIRouter, Query
from services.data_service import DataService
from typing import Optional

router = APIRouter()

@router.get("")
async def list_devices(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    priority: Optional[str] = None,
    risk_min: float = Query(0.0, ge=0, le=1),
    risk_max: float = Query(1.0, ge=0, le=1),
    search: Optional[str] = None,
    sort: str = Query("risk_score_desc", regex="^(risk_score_desc|risk_score_asc|device_id)$")
):
    """List devices with filters and sorting"""
    df = DataService.get_devices_dataframe()

    if priority:
        df = df[df['priority'] == priority]

    df = df[(df['risk_score'] >= risk_min) & (df['risk_score'] <= risk_max)]

    if search:
        # Search across multiple fields: device_id, device_type, manufacturer
        search_lower = search.lower()
        mask = (
            df['device_id'].astype(str).str.contains(search, na=False, case=False) |
            df['device_type'].astype(str).str.contains(search, na=False, case=False) |
            df['manufacturer'].astype(str).str.contains(search, na=False, case=False)
        )
        df = df[mask]

    # Sort by risk_score descending by default
    if sort == "risk_score_desc":
        df = df.sort_values('risk_score', ascending=False)
    elif sort == "risk_score_asc":
        df = df.sort_values('risk_score', ascending=True)
    elif sort == "device_id":
        df = df.sort_values('device_id', ascending=True)

    total = len(df)
    start = (page - 1) * page_size
    end = start + page_size

    paginated = df.iloc[start:end]

    devices = []
    for _, row in paginated.iterrows():
        devices.append({
            "device_id": int(row['device_id']),
            "device_type": row['device_type'],
            "manufacturer": row['manufacturer'],
            "country": row['country'],
            "risk_class": row['risk_class'],
            "risk_score": float(row['risk_score']),
            "priority": row['priority']
        })

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "devices": devices
    }

@router.get("/{device_id}")
async def get_device(device_id: int):
    """Get device details"""
    device = DataService.get_device_by_id(device_id)

    if device is None:
        return {"error": "Device not found"}

    return {
        "device_id": int(device['device_id']),
        "device_type": device['device_type'],
        "manufacturer": device['manufacturer'],
        "country": device['country'],
        "risk_class": device['risk_class'],
        "risk_score": float(device['risk_score']),
        "priority": device['priority'],
        "usage_hours": float(device['usage_hours']),
        "temperature": float(device['temperature']),
        "vibration": float(device['vibration']),
        "error_code_count": int(device['error_code_count']),
        "service_age_days": int(device['service_age_days']),
        "recall_history_count": int(device['recall_history_count']),
        "failure_flag": int(device['failure_flag'])
    }

@router.get("/summary/overview")
async def summary():
    """Get summary"""
    return DataService.get_summary()
