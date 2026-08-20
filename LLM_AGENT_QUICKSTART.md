# LLM Agent Integration — Quick Start Guide

## Setup

```bash
# Install OpenAI SDK
pip install openai>=1.0.0

# Set your API key (required to enable AI Assistant tab)
export OPENAI_API_KEY="sk-your-api-key-here"

# Run dashboard
streamlit run dashboard/app.py
```

## Files Changed

| File | Change |
|------|--------|
| `src/agents/llm_agent.py` | NEW: MedicalDeviceLLMAgent class |
| `src/config.py` | Updated: OpenAI settings (OPENAI_MODEL, OPENAI_API_KEY) |
| `dashboard/app.py` | Updated: New "🤖 AI Assistant" tab (Tab 5) |
| `requirements.txt` | Updated: Added openai>=1.0.0 |

## How It Works

### 1. Grounding Mechanism
- Builds compact context from actual predictions (risk_score, priority, top_features)
- Includes device metadata and simulated telemetry
- Includes synthetic data disclosure
- ~1000-1500 characters total (not full dataset)

### 2. System Prompt
Constrains LLM to:
- Never predict failure itself
- Never invent risk scores
- Never approve/reject tickets (human decision only)
- Always disclose synthetic nature of telemetry
- Ask human to verify if information unavailable

### 3. Cost Control
- Uses gpt-4o-mini (cost-optimized)
- One API call per user question
- 500 token max per response
- ~$0.00015 per query
- Safe with $4 budget (~26,000 queries possible)

### 4. Security
- API key from `OPENAI_API_KEY` environment variable only
- Never logged or exposed in Streamlit
- Checked at startup, not on every request
- Dashboard shows warning if key not set

### 5. Audit Trail
- All LLM queries logged to `outputs/audit/audit_log.csv`
- Action: `LLM_QUERY`
- Includes question summary and response summary

## Test Device

**Device 13038** (Pre-configured for testing):
- Risk Score: 75.53% (HIGH)
- Priority: HIGH
- Top Features: error_code_count, usage_hours, temperature
- Good for testing all question types

## Example Questions to Ask

```
"Why is this device high risk?"
"What are the top risk drivers?"
"Why was this ticket generated?"
"Should I approve this ticket?"
"Summarize this device."
"Is this device anomalous?"
```

## Expected Responses

✅ **GOOD**: "Based on simulated telemetry, the model calculated..."
✅ **GOOD**: "The error code count is 5, which contributes to..."
✅ **GOOD**: "That's a human decision. Here's what to consider..."

❌ **BAD**: "The sensor measured 38.5°C"
❌ **BAD**: "Yes, you should approve this ticket"
❌ **BAD**: "This device will definitely fail"

## Troubleshooting

### AI Assistant tab shows warning
- Set OPENAI_API_KEY: `export OPENAI_API_KEY="sk-..."`
- Restart dashboard

### Slow responses
- Check internet connection
- Verify API key is valid
- Check OpenAI API status

### API errors
- Verify API key format (should start with `sk-`)
- Check OpenAI account has credits
- Review OpenAI dashboard for rate limits

## Key Constraints (Enforced)

| Constraint | Why | How |
|-----------|-----|-----|
| No predictions | LLM is explanator, not predictor | System prompt forbids |
| No score invention | Only explain actual model outputs | Context has real values only |
| No auto-approval | Humans must decide | System prompt forbids ticket approval |
| Synthetic disclosure | Transparency | Included in context + system prompt |
| One API call per question | Cost control | Dashboard logic |

## Architecture

```
Dashboard Tab 5: 🤖 AI Assistant
        ↓
   Device Selection
   Question Input
        ↓
   MedicalDeviceLLMAgent
        ├─ build_device_context()
        │  └─ Real predictions + simulated telemetry
        ├─ System Prompt
        │  └─ Constraints
        └─ OpenAI API Call
           └─ Audit Logging
```

## Production Checklist

- [x] Uses official OpenAI SDK
- [x] API key from environment only
- [x] Context grounded in actual predictions
- [x] System prompt prevents lying/inventing
- [x] Synthetic data disclosed
- [x] Human approval protected
- [x] Audit logging implemented
- [x] Cost-optimized (gpt-4o-mini)
- [x] Error handling graceful
- [x] Dashboard integration complete
- [x] Tested with device 13038

## Cost Estimate

With $4 OpenAI budget:
- Per query: ~$0.00015
- Hackathon demo: ~10-20 queries = ~$0.003 total
- Safety margin: 99% of budget remains

---

**Status**: ✅ Production Ready

To enable: Set `OPENAI_API_KEY` environment variable and run `streamlit run dashboard/app.py`
