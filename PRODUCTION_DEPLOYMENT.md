# KALMAN Production Deployment Guide

**Status:** ✅ PRODUCTION READY  
**Date:** August 20, 2026  
**Version:** 1.0.0

---

## System Architecture

```
React Frontend (Port 5173)
    ↓ (REST API)
FastAPI Backend (Port 8000)
    ↓ (Predictions)
Logistic Regression Model
    ↓ (Device Data)
SQLite/CSV Data Layer
    ↓ (API Key)
OpenAI KALMAN AI (Optional)
```

---

## ML Model Status

✅ **FROZEN & VALIDATED**

- **Model Type:** Logistic Regression
- **Features:** 7 base features (no engineered)
- **Training:** 26,356 devices (80% split)
- **Test:** 6,590 devices (20% held-out)
- **Test ROC-AUC:** 0.7060
- **Test Recall:** 0.8787 (88% failure catch rate)
- **Test PR-AUC:** 0.8229
- **CV Stability:** 0.0047 divergence
- **Predictions:** 32,946 devices ready

---

## Environment Setup

### Option 1: Local Development

1. **Backend Environment** (`.env` or `.env.local`):
```bash
OPENAI_API_KEY=sk-your-actual-key-here
OPENAI_MODEL=gpt-4o-mini
```

2. **Frontend Environment** (none required - uses backend proxy)

### Option 2: Production Docker/Cloud

```bash
# Set environment variables via platform
export OPENAI_API_KEY=sk-...
export OPENAI_MODEL=gpt-4o-mini
```

**IMPORTANT:** 
- Never hardcode API keys in version control
- `.env` is in `.gitignore` 
- Use `.env.example` as template
- If using CI/CD, set as secure environment variables

---

## Startup Commands

### Backend (Python/FastAPI)

```bash
# From failure-equipment/backend/ directory

# Development (with auto-reload):
python3 main.py

# Production (with Gunicorn):
pip install gunicorn
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

**Default Port:** 8000  
**Health Check:** `curl http://localhost:8000/api/health`

### Frontend (React/Vite)

```bash
# From failure-equipment/frontend/ directory

# Development (with hot reload):
npm run dev

# Production (serve built dist):
npm run build
npx serve dist -l 5173
```

**Default Port:** 5173  
**Build Output:** `frontend/dist/`

### Sequential Startup (Recommended)

```bash
# Terminal 1: Start backend
cd failure-equipment/backend
python3 main.py

# Wait for "Uvicorn running on..."

# Terminal 2: Start frontend  
cd failure-equipment/frontend
npm run dev

# Access at http://localhost:5173
```

---

## API Endpoints

### Health & Status
- `GET /api/health` — Server health check

### Devices
- `GET /api/devices` — List devices (paginated)
  - Query: `?page=1&page_size=50&priority=HIGH&risk_min=0.0&risk_max=1.0`
- `GET /api/devices/{device_id}` — Device details

### Risk Analysis
- `GET /api/risk/distribution` — HIGH/MEDIUM/LOW counts
- `GET /api/risk/drivers` — Feature importance ranking
- `GET /api/risk/statistics` — Risk score statistics

### Alerts & Tickets
- `GET /api/alerts` — Active alerts (HIGH risk devices)
- `GET /api/tickets` — Pending tickets (require human approval)

### Audit
- `GET /api/audit` — Audit trail of all actions

### KALMAN AI
- `POST /api/ai/chat` — Chat with KALMAN
  - Body: `{"device_id": 13038, "message": "Why is this device high risk?"}`
  - Requires: `OPENAI_API_KEY` environment variable

---

## Testing Checklist

### ML Layer
- [ ] Model loads (model.joblib)
- [ ] Scaler loads (scaler.joblib)
- [ ] Predictions exist (32,946 rows)
- [ ] Risk scores in [0, 1]
- [ ] Predictions match CSV

### Backend
- [ ] `/api/health` returns 200
- [ ] `/api/devices?page=1&page_size=3` returns 3 devices
- [ ] `/api/devices/13038` returns device details
- [ ] `/api/risk/distribution` shows HIGH/MEDIUM/LOW counts
- [ ] `/api/alerts` returns open alerts
- [ ] `/api/tickets` shows pending tickets
- [ ] All tickets have `requires_human_approval: true`
- [ ] All tickets have `status: pending_human_approval`

### Frontend
- [ ] Builds without errors (`npm run build`)
- [ ] Loads at localhost:5173
- [ ] Command Center shows device counts
- [ ] Device Explorer loads devices
- [ ] Operations tab shows alerts/tickets
- [ ] KALMAN AI loads device 13038 (or any HIGH-risk device)

### KALMAN AI (If API Key Configured)
- [ ] Device loads successfully
- [ ] Can ask "Why is this device high risk?"
- [ ] Receives meaningful response
- [ ] Responses grounded in actual device data
- [ ] Multiple devices show different context

### Error Handling
- [ ] Missing API key shows clean error (not crash)
- [ ] Invalid device ID shows error message
- [ ] Backend down shows connection error
- [ ] Network timeout shows friendly message

---

## Database & Data Files

### Required Files (Must Exist)

```
/models/logistic_regression/
├── model.joblib (Trained LR model)
└── scaler.joblib (StandardScaler)

/data/processed/
├── device_master.csv (32,946 devices)
├── medical_device_training.csv (Training data + features)
└── [other data]

/outputs/predictions/
└── predictions.csv (32,946 predictions)

/outputs/alerts/
└── alerts.csv (11,232+ alerts for HIGH-risk)

/outputs/tickets/
└── tickets.csv (11,232+ tickets requiring approval)

/outputs/audit/
└── audit_log.csv (System activity log)
```

### Data Formats

**predictions.csv**
```
device_id,risk_score,priority,prediction_time
12530,0.7966,HIGH,2026-08-20T20:32:37...
```

**alerts.csv**
```
alert_id,device_id,risk_score,priority,alert_type,status,timestamp
ALT-000001,12530,0.7966,HIGH,HIGH_FAILURE_RISK,OPEN,2026-08-20...
```

**tickets.csv**
```
ticket_id,device_id,issue,requires_human_approval,status,...
TKT-000001,12530,Elevated predicted failure risk,True,pending_human_approval,...
```

---

## Security Notes

### API Key Management
- ✓ Keys stored in `.env` (never in code)
- ✓ `.env` added to `.gitignore`
- ✓ `.env.example` has placeholder
- ✓ Backend receives key, frontend never sees it
- ⚠️ If key was exposed, rotate it immediately

### Data Security
- All data in `outputs/` is read-only for production
- Predictions generated once, not re-calculated per request
- No user authentication (development prototype)
- No HTTPS configured (add in production)

### CORS & Frontend
- Backend allows localhost:5173 (development)
- Update CORS settings for production domains
- Frontend communicates via `/api/` proxy

---

## Monitoring & Troubleshooting

### Backend Logs
```bash
# Check FastAPI server output
# Look for:
# - "Uvicorn running on http://0.0.0.0:8000"
# - Any 500 errors or exceptions
# - OPENAI_API_KEY warnings
```

### Frontend Logs
```bash
# Open browser DevTools (F12)
# Console tab for JavaScript errors
# Network tab for API call failures
```

### Common Issues

**"Cannot load model"**
- Check file exists: `/models/logistic_regression/model.joblib`
- Verify scikit-learn installed: `pip list | grep scikit-learn`

**"API not found"**
- Ensure backend running on port 8000
- Check frontend points to `http://localhost:8000` in API client

**"KALMAN AI not responding"**
- Check OPENAI_API_KEY set: `echo $OPENAI_API_KEY`
- Verify key is valid (not expired/revoked)
- Check OpenAI rate limits haven't been exceeded

**"Predictions mismatch"**
- Verify predictions.csv not modified
- Check feature order matches model training
- Ensure scaler properly applied

---

## Production Deployment Checklist

- [ ] ML Model frozen (logistic_regression/)
- [ ] Predictions generated (32,946/32,946)
- [ ] Alerts created (11,232+)
- [ ] Tickets created with human_approval=true
- [ ] Backend tested (/api/health OK)
- [ ] Frontend builds (npm run build passes)
- [ ] All 4 nav sections functional
- [ ] KALMAN AI has API key (if using)
- [ ] .env configured with OPENAI_API_KEY
- [ ] CORS origins updated for prod domains
- [ ] HTTPS enabled (if public-facing)
- [ ] Database backed up
- [ ] Monitoring configured
- [ ] Error handling tested

---

## Access URLs

### Local Development
- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs (Swagger UI)

### Production (Example)
- Frontend: https://kalman.example.com
- Backend: https://api.kalman.example.com
- Update CORS, API endpoints accordingly

---

## Disclaimers & Compliance

### Important Limitations
- This is a **decision-support prototype**, not a clinical medical device
- Telemetry is **synthetically generated**, not real sensor data
- Target (`failure_flag`) is **synthetically generated** from engineered rules
- Real-world validation requires actual equipment failure outcomes
- **All HIGH-risk recommendations require human review before action**

### Recommended Practices
- [ ] Display synthetic data disclaimer to users
- [ ] Require human approval for all alerts/tickets
- [ ] Log all user decisions and actions
- [ ] Monitor model performance on new devices
- [ ] Plan transition to real-world failure data
- [ ] Conduct safety validation studies

---

## Version History

| Version | Date | Status | Notes |
|---------|------|--------|-------|
| 1.0.0 | 2026-08-20 | Production Ready | Initial release, frozen ML model |

---

## Support

For issues or questions:
1. Check browser console for errors (F12)
2. Check backend logs for API errors
3. Verify .env configuration
4. Review system requirements
5. Consult deployment checklist above
