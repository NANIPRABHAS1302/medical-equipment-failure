# KALMAN Quick Start

**Status:** ✅ Production Ready  
**Date:** August 20, 2026

---

## Start the System (2 Terminals)

### Terminal 1: Backend
```bash
cd /Users/sreeyukthshankar/failure-equipment/backend
python3 main.py
# Runs on http://localhost:8000
```

### Terminal 2: Frontend
```bash
cd /Users/sreeyukthshankar/failure-equipment/frontend
npm run dev
# Runs on http://localhost:5173
```

### Open Browser
- http://localhost:5173

---

## Enable KALMAN AI (Optional)

Set environment variable BEFORE starting backend:
```bash
export OPENAI_API_KEY=sk-your-key-here
export OPENAI_MODEL=gpt-4o-mini
```

Then test: Go to KALMAN AI tab → Select device 13038 → Ask "Why is this device high risk?"

---

## What You Get

### 4 Main Sections

**COMMAND CENTER**
- Fleet overview (32,946 devices)
- 11,232 HIGH-risk devices
- Risk distribution graph
- Recent system activity

**DEVICE EXPLORER**
- Search by device ID or name
- Filter by priority/risk class
- View device telemetry
- See risk score breakdown

**OPERATIONS**
- Active alerts (11,232)
- Pending tickets (require human approval)
- System audit trail
- Clear status: "PENDING REVIEW"

**KALMAN AI** (if API key configured)
- Select a HIGH-risk device
- Ask questions like:
  - "Why is this device high risk?"
  - "What should be inspected?"
  - "What caused this ticket?"

---

## Key Numbers

| Metric | Value |
|--------|-------|
| Total Devices | 32,946 |
| HIGH Risk | 11,232 (34%) |
| MEDIUM Risk | 17,718 (54%) |
| LOW Risk | 3,996 (12%) |
| Model ROC-AUC | 0.7060 |
| Failure Catch Rate | 88% (recall) |
| Tickets (need approval) | 11,232 |
| Alerts (active) | 11,232 |

---

## Test Device

**Device 13038** (HIGH risk)
- Risk Score: 75.5%
- Manufacturer: Navilyst Medical
- Usage: 922 hours
- Service Age: 963 days
- Alert: Open
- Ticket: Pending Review

---

## Important

⚠️ **All tickets require human review** — System is decision-support only

⚠️ **Synthetic data** — Not real equipment failure predictions

⚠️ **API Key** — Set OPENAI_API_KEY to use KALMAN AI

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Backend won't start | Check Python 3 installed: `python3 --version` |
| Frontend won't start | Check npm: `npm --version` then `npm install` |
| API errors (503) | Ensure backend running on port 8000 |
| KALMAN AI no response | Set OPENAI_API_KEY environment variable |
| Device not found | Try device 13038 (verified test device) |

---

## Production Deployment

See: `PRODUCTION_DEPLOYMENT.md`

---

## Full Documentation

- **PRODUCTION_DEPLOYMENT.md** — Complete deployment guide
- **ML_IMPROVEMENT_COMPLETE.md** — Model evaluation
- **AUDIT_CERTIFICATE.md** — System audit report
- **INDEX.md** — Documentation index

---

**System: KALMAN Medical Equipment Safety Intelligence**  
**Version: 1.0.0**  
**Ready: August 20, 2026**
