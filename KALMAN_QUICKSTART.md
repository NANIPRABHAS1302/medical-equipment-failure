# KALMAN Dashboard - Quick Start Guide

## What is KALMAN?

**KALMAN** is the completely redesigned frontend for your Medical Device Safety Intelligence Agent. It's now a professional engineering workstation interface with:

- Dark engineering theme
- Sidebar navigation
- 7 specialized views
- Professional typography
- Status indicators
- Complete backend compatibility

## Start the Dashboard

```bash
cd /Users/sreeyukthshankar/failure-equipment
streamlit run dashboard/app.py
```

**Browser:** http://localhost:8501

---

## Application Pages

### 📊 OVERVIEW (Page 1)
System dashboard with KPIs, risk distribution, and top-risk devices.
- Total devices: 32,946
- High-risk devices: 12,136
- Average risk score
- Risk distribution chart

### 🔍 DEVICES (Page 2)
Professional device browser with search and filtering.
- Search by device ID
- Filter by risk class, priority, risk score range
- Device detail view
- Telemetry display

**Test Device:** 13038 (Risk: 75.53%, HIGH priority)

### 📈 RISK ANALYSIS (Page 3)
Analytical view of fleet risk factors.
- Failure rate by risk class
- Feature correlation analysis
- Priority distribution
- Risk score statistics

### ⚠️ ALERTS (Page 4)
Alert console showing active safety alerts.
- Total alerts
- High-priority alerts
- Alert detail view
- Risk metrics

### 🎫 TICKETS (Page 5)
Maintenance and safety tickets.
- **CRITICAL:** All tickets require human approval
- Pending ticket count
- Ticket detail view
- Recommended actions

### 📋 AUDIT TRAIL (Page 6)
Complete system event log.
- Event statistics
- Action breakdown
- Full audit trail
- Event detail view

### 🤖 AI ASSISTANT (Page 7)
LLM-powered interpretation assistant.
- Device context display
- Suggested questions
- Question input
- Analysis response

**Note:** Requires `OPENAI_API_KEY` environment variable to be set.

---

## Enable AI Assistant

```bash
export OPENAI_API_KEY="sk-your-key-here"
streamlit run dashboard/app.py
```

Then navigate to the "AI ASSISTANT" tab.

---

## Design Features

### Dark Engineering Theme
- Background: #0A0D10 (near-black)
- Panels: #11161B (dark blue-grey)
- Text: #E8EAED (off-white)
- Accent: #00D4FF (cyan)
- Warning: #FFAB00 (amber)
- Critical: #F28482 (red)
- Healthy: #31A24C (green)

### Professional Typography
- Sans-serif (Inter, IBM Plex Sans) for text
- Monospace (IBM Plex Mono) for IDs, values, timestamps
- Uppercase labels for sections
- Technical letter-spacing

### Status Indicators
- **● ONLINE** - System is online
- **● READY** - Components are ready
- **○ NOT CONFIGURED** - LLM not configured

---

## Safety Emphasis

- ✅ Human approval guardrails visible
- ✅ "HUMAN APPROVAL REQUIRED" warning on tickets
- ✅ Synthetic data disclosed where needed
- ✅ System limitations stated
- ✅ Audit trail fully accessible
- ✅ LLM positioned as explanatory tool only

---

## Test Checklist

### Navigation
- [ ] Sidebar visible on left
- [ ] All 7 buttons clickable
- [ ] Page transitions smooth

### OVERVIEW
- [ ] 5 KPI cards display
- [ ] Risk distribution chart shows
- [ ] Top devices list shows

### DEVICES
- [ ] Filters work (search, risk class, priority)
- [ ] Device table loads
- [ ] Device 13038 shows 75.53% risk
- [ ] Detail view displays

### RISK ANALYSIS
- [ ] All charts render
- [ ] Statistics display correctly

### ALERTS
- [ ] Alert count displays
- [ ] Alert table shows
- [ ] Detail view works

### TICKETS
- [ ] "HUMAN APPROVAL REQUIRED" warning visible
- [ ] All tickets show "pending_human_approval"
- [ ] Detail view works

### AUDIT TRAIL
- [ ] Event log displays
- [ ] Statistics show
- [ ] Detail view works

### AI ASSISTANT
- [ ] If API key set: Full interface shows
- [ ] If API key not set: Error message shows
- [ ] Questions can be asked

### General
- [ ] Dark theme throughout
- [ ] Professional appearance
- [ ] No glitches or errors
- [ ] Charts render smoothly

---

## Backend Status

✅ **NOTHING CHANGED IN BACKEND:**
- ML models: Same
- Risk scoring: Same
- Predictions: Same
- Alerts: Same
- Tickets: Same
- Audit logging: Same
- OpenAI integration: Same
- Human approval: Same

**ONLY changed:**
- Frontend presentation
- Navigation structure
- Visual styling

---

## Files Created/Modified

**New Files:**
- `dashboard/app.py` (Complete redesign)
- `dashboard/pages/overview.py`
- `dashboard/pages/devices.py`
- `dashboard/pages/risk_analysis.py`
- `dashboard/pages/alerts_page.py`
- `dashboard/pages/tickets_page.py`
- `dashboard/pages/audit_trail.py`
- `dashboard/pages/ai_assistant.py`
- `FRONTEND_REDESIGN_SUMMARY.md` (Detailed documentation)
- `KALMAN_QUICKSTART.md` (This file)

---

## Troubleshooting

### Dashboard won't start
```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

### Data not loading
- Check `data/processed/` directory exists
- Ensure `outputs/` directory has predictions, alerts, tickets, audit files

### AI Assistant not working
- Set `OPENAI_API_KEY` environment variable
- Verify API key is valid
- Check OpenAI account has credits

### Styling looks off
- Refresh browser (Ctrl+R or Cmd+R)
- Clear Streamlit cache: `streamlit cache clear`

---

## Commands Reference

```bash
# Navigate to project
cd /Users/sreeyukthshankar/failure-equipment

# Start dashboard
streamlit run dashboard/app.py

# With AI Assistant
export OPENAI_API_KEY="sk-..."
streamlit run dashboard/app.py

# Clear cache if needed
streamlit cache clear
```

---

## Keyboard Shortcuts

- **Browse pages:** Click sidebar buttons
- **Search devices:** Type in Device ID field
- **Filter:** Use dropdown filters
- **Ask AI:** Type question and click "ASK AI"

---

## System Requirements

- Python 3.8+
- Streamlit 1.28.0+
- All dependencies from `requirements.txt`
- OpenAI API key (optional, for AI Assistant)

---

## Contact & Support

For issues or questions:
1. Check `FRONTEND_REDESIGN_SUMMARY.md` for detailed documentation
2. Verify backend data files exist
3. Check `streamlit run` output for errors
4. Ensure all dependencies are installed

---

## Summary

**KALMAN** transforms your Medical Device Safety Intelligence Agent into a professional engineering workstation.

**Status:** ✅ Complete and ready to test

**To start:** `streamlit run dashboard/app.py`

**Next step:** Navigate through all pages and verify everything works!

---

*Redesigned: 2026-08-20*  
*Backend: Unchanged ✅*  
*Frontend: Complete Redesign ✅*
