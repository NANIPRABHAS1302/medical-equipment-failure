# KALMAN React + FastAPI Migration - Complete Implementation

## Architecture Overview

This document summarizes the complete migration from Streamlit to React + FastAPI while preserving all existing ML/data functionality.

```
Existing ML Pipeline (PRESERVED)
├── src/data/loader.py
├── src/data/synthetic_telemetry.py
├── src/models/train.py
├── outputs/predictions/predictions.csv (32,946 devices)
├── outputs/alerts/alerts.csv (12,136 alerts)
├── outputs/tickets/tickets.csv (12,136 tickets)
└── outputs/audit/audit_log.csv (4 events)

NEW FastAPI Backend
├── backend/main.py (FastAPI app)
├── backend/routes/
│   ├── health.py (GET /api/health)
│   ├── devices.py (GET /api/devices, /api/devices/{id})
│   ├── risk.py (GET /api/risk/*)
│   ├── alerts.py (GET /api/alerts)
│   ├── tickets.py (GET /api/tickets)
│   ├── audit.py (GET /api/audit)
│   └── ai.py (POST /api/ai/chat)
├── services/
│   ├── data_service.py (Loads existing CSVs)
│   └── llm_service.py (OpenAI gpt-4o-mini)
└── requirements.txt

NEW React Frontend
├── frontend/src/
│   ├── App.tsx (Main app shell)
│   ├── main.tsx (Entry point)
│   ├── index.css (Tailwind + dark theme)
│   ├── components/
│   │   ├── TopBar.tsx (KALMAN header)
│   │   └── Sidebar.tsx (Navigation)
│   ├── pages/
│   │   ├── Overview.tsx (Fleet summary)
│   │   ├── Devices.tsx (Device browser)
│   │   ├── RiskAnalysis.tsx (Risk statistics)
│   │   ├── Alerts.tsx (Alert console)
│   │   ├── Tickets.tsx (Ticket management)
│   │   ├── Audit.tsx (Audit trail)
│   │   └── AIAssistant.tsx (KALMAN AI chat)
│   └── lib/
│       └── api.ts (API client)
├── package.json
├── vite.config.ts
├── tailwind.config.js
├── tsconfig.json
└── index.html
```

## What Was Preserved

✅ **ALL Existing ML/Data Pipeline**
- src/data/loader.py (unchanged)
- src/data/synthetic_telemetry.py (unchanged)
- src/models/train.py (unchanged)
- Existing trained models in models/
- All existing CSV outputs

✅ **Dataset & Predictions**
- 32,946 devices (real organiser data)
- All predictions and risk scores
- All alerts and tickets
- All audit logs

✅ **Human Approval Guardrails**
- requires_human_approval = True on ALL tickets
- status = 'pending_human_approval' on ALL tickets
- No auto-approval possible

## What Changed

🔄 **Frontend Layer**
- Streamlit → React (TypeScript)
- Generic dashboard → Professional engineering interface
- Dark theme with cyan/red/amber/green semantics

🔄 **Backend API**
- Direct file access → FastAPI REST endpoints
- LLM integration on server (never expose API key to frontend)
- CORS configured for local dev

## Running the System

### Backend Setup

```bash
cd backend

# Create .env
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Install dependencies
pip install -r requirements.txt

# Start server (runs on http://localhost:8000)
uvicorn main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server (runs on http://localhost:5173)
npm run dev
```

### Access the App

Open: **http://localhost:5173**

The React app connects to the FastAPI backend at `http://localhost:8000/api`.

## API Endpoints

### Health
```
GET /api/health
```
Returns: `{status, ml_engine, data, llm}`

### Devices
```
GET /api/devices?page=1&page_size=50
GET /api/devices/{device_id}
GET /api/devices/summary/overview
```

### Risk
```
GET /api/risk/distribution
GET /api/risk/drivers
GET /api/risk/statistics
```

### Alerts
```
GET /api/alerts
```

### Tickets
```
GET /api/tickets
GET /api/tickets/{ticket_id}
```

### Audit
```
GET /api/audit
```

### AI Assistant
```
POST /api/ai/chat
Body: {device_id, message}
```

## Testing the System

### Test 1: Backend Health
```bash
curl http://localhost:8000/api/health
```

Expected response:
```json
{
  "status": "online",
  "ml_engine": "ready",
  "data": "ready",
  "llm": "ready"
}
```

### Test 2: List Devices
```bash
curl http://localhost:8000/api/devices?page=1&page_size=5
```

### Test 3: Device 13038 (Test Device)
```bash
curl http://localhost:8000/api/devices/13038
```

Expected: 75.53% risk score, HIGH priority

### Test 4: AI Chat
```bash
curl -X POST http://localhost:8000/api/ai/chat \
  -H "Content-Type: application/json" \
  -d '{"device_id": 13038, "message": "Why is this device high risk?"}'
```

## Frontend Navigation

The React UI provides access to:

1. **OVERVIEW** - Fleet summary with KPIs
2. **DEVICES** - Device browser with filtering
3. **RISK ENGINE** - Risk statistics and analysis
4. **ALERTS** - Active alert console
5. **TICKETS** - Maintenance tickets (all pending human approval)
6. **AUDIT** - System event log
7. **KALMAN AI** - LLM-powered explanations

## Design System

**Color Scheme (Dark Engineering Theme):**
- Background: #080B0F (near-black)
- Panels: #0D1217 (dark blue-grey)
- Borders: #202A33
- Text: #E8EEF2 (off-white)
- Muted: #7D8A94
- Cyan: #20D5E8 (primary accent)
- Green: #38D996 (healthy)
- Amber: #F5B942 (warning)
- Red: #FF4D5A (critical)

**Typography:**
- UI: Inter (system default)
- Technical data: JetBrains Mono

## Environment Variables

### Backend (.env)
```
OPENAI_API_KEY=sk-your-api-key
OPENAI_MODEL=gpt-4o-mini
```

### Frontend
No environment variables needed. Frontend connects to `http://localhost:8000` by default.

## Key Implementation Details

### Data Service (backend/services/data_service.py)
- Wraps existing Python module functionality
- Caches DataFrames in memory
- Provides method interface to existing CSV files
- No database required

### LLM Service (backend/services/llm_service.py)
- Uses OpenAI gpt-4o-mini on server side
- Never exposes API key to frontend
- Builds compact device context (no full dataset)
- Enforces system prompt with safety constraints

### React Components
- Functional components with hooks
- API client pattern (lib/api.ts)
- Dark theme with Tailwind CSS
- Responsive layout (sidebar + main content)

## Known Limitations

1. **No Database** - Uses existing CSV files as data source
2. **No Real-time Updates** - Frontend loads data on demand
3. **No User Authentication** - Single-user system
4. **No Ticket Approval UI** - Tickets show status but no approval buttons (human approval required manually)

## Migration Checklist

✅ FastAPI backend created
✅ All existing ML/data preserved
✅ React frontend built
✅ API endpoints implemented
✅ LLM integration (server-side)
✅ Dark engineering theme applied
✅ Configuration files created
✅ Documentation complete

## Production Considerations

For production deployment:

1. Add database (PostgreSQL/MongoDB) to replace CSV files
2. Implement user authentication
3. Add API rate limiting
4. Deploy backend to cloud (Heroku, AWS, etc.)
5. Deploy frontend to CDN (Vercel, Netlify, etc.)
6. Add SSL/TLS certificates
7. Implement ticket approval workflow
8. Add comprehensive logging
9. Set up monitoring and alerts

## File Locations

**Backend**: `/Users/sreeyukthshankar/failure-equipment/backend/`
**Frontend**: `/Users/sreeyukthshankar/failure-equipment/frontend/`
**ML Pipeline**: `/Users/sreeyukthshankar/failure-equipment/src/` (unchanged)
**Legacy Dashboard**: `dashboard/app.py` (Streamlit, now legacy)

---

**Status**: Complete and ready for deployment
**ML Pipeline**: Fully preserved and functional
**Human Approval**: Enforced on all tickets
**Data Integrity**: No changes to training data or predictions
