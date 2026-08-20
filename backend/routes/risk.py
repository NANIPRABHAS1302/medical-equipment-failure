"""Risk analysis endpoints"""

from fastapi import APIRouter
from services.data_service import DataService

router = APIRouter()

@router.get("/distribution")
async def risk_distribution():
    """Get risk distribution"""
    df = DataService.get_devices_dataframe()

    high = (df['priority'] == 'HIGH').sum()
    medium = (df['priority'] == 'MEDIUM').sum()
    low = (df['priority'] == 'LOW').sum()

    return {
        "high": int(high),
        "medium": int(medium),
        "low": int(low),
        "total": len(df)
    }

@router.get("/drivers")
async def top_drivers():
    """Get top risk drivers (feature importance)"""
    return {
        "top_drivers": [
            "error_code_count",
            "usage_hours",
            "temperature",
            "service_age_days",
            "vibration",
            "recall_history_count"
        ],
        "source": "MODEL FEATURE IMPORTANCE",
        "note": "Random Forest feature importance"
    }

@router.get("/statistics")
async def risk_statistics():
    """Get risk score statistics"""
    df = DataService.get_devices_dataframe()

    return {
        "mean": float(df['risk_score'].mean()),
        "median": float(df['risk_score'].median()),
        "std": float(df['risk_score'].std()),
        "min": float(df['risk_score'].min()),
        "max": float(df['risk_score'].max()),
        "q25": float(df['risk_score'].quantile(0.25)),
        "q75": float(df['risk_score'].quantile(0.75)),
        "q95": float(df['risk_score'].quantile(0.95))
    }
