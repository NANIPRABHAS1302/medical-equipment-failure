"""
KALMAN Medical Equipment Safety Intelligence
FastAPI Backend

Wraps existing Python ML pipeline and provides REST API
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from dotenv import load_dotenv
import os

# Load environment
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="KALMAN API",
    description="Medical Equipment Safety Intelligence API",
    version="1.0.0"
)

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routes
from routes import health, devices, risk, alerts, tickets, audit, ai

# Include routes
app.include_router(health.router, prefix="/api")
app.include_router(devices.router, prefix="/api/devices")
app.include_router(risk.router, prefix="/api/risk")
app.include_router(alerts.router, prefix="/api/alerts")
app.include_router(tickets.router, prefix="/api/tickets")
app.include_router(audit.router, prefix="/api/audit")
app.include_router(ai.router, prefix="/api/ai")

@app.on_event("startup")
async def startup():
    logger.info("KALMAN API Starting")

@app.on_event("shutdown")
async def shutdown():
    logger.info("KALMAN API Shutting Down")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
