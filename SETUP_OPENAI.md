# OpenAI Configuration Setup Guide

## Quick Start

### 1. Install Dependencies
```bash
pip install python-dotenv>=0.19.0 openai>=1.0.0
```

### 2. Configure OpenAI API Key

Edit the `.env` file in the project root:
```bash
nano .env
```

Set your values:
```
OPENAI_API_KEY=sk-your-actual-openai-api-key-here
OPENAI_MODEL=gpt-4o-mini
```

Save and exit (Ctrl+O, Enter, Ctrl+X)

### 3. Run the Dashboard
```bash
streamlit run dashboard/app.py
```

### 4. Test the AI Assistant
- Navigate to "🤖 AI Assistant" tab
- Select Device 13038
- Ask: "Why is this device high risk?"
- The AI should respond with actual predictions

---

## Configuration Files

### .env (Local - Not Committed)
Your local configuration with your actual API key.
```
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

### .env.example (Committed - Safe to Share)
Template showing what variables are needed.
Safe to commit to git.

### .gitignore
Ensures `.env` is never accidentally committed.
Tracks `.env.example` for team reference.

---

## Environment Variables

| Variable | Purpose | Default | Example |
|----------|---------|---------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | (required) | `sk-...` |
| `OPENAI_MODEL` | Which OpenAI model to use | `gpt-4o-mini` | `gpt-4o-mini` |

---

## Changing the Model

To use a different OpenAI model, edit `.env`:

```bash
# To use GPT-5-mini (when available)
OPENAI_MODEL=gpt-5-mini
```

Or set environment variable:
```bash
export OPENAI_MODEL=gpt-5-mini
streamlit run dashboard/app.py
```

---

## Security

✅ **Safe**:
- API key is in `.env` (not committed)
- Configuration is environment-based
- `.env.example` is tracked (no real secrets)
- API key never logged or displayed

❌ **Never**:
- Put real API key in code
- Commit `.env` to git
- Share your `.env` file
- Paste API key in chat/forum

---

## Troubleshooting

### "AI Assistant is not configured" message
- Ensure `.env` file exists
- Ensure `OPENAI_API_KEY=` is filled in
- Restart the dashboard
- Check for typos in the API key

### Empty API key
- Edit `.env` and add your actual key
- Make sure it starts with `sk-`
- No spaces around the value

### Model not changing
- Verify `OPENAI_MODEL=` is set in `.env`
- Restart the dashboard
- Check that model name is valid

### API errors
- Verify API key is correct
- Check OpenAI account has credits
- Review OpenAI dashboard for usage

---

## Files Changed

- ✅ `.env.example` (NEW)
- ✅ `.env` (NEW)
- ✅ `.gitignore` (UPDATED)
- ✅ `requirements.txt` (UPDATED)
- ✅ `src/config.py` (UPDATED)
- ✅ `src/agents/llm_agent.py` (UPDATED)
- ✅ `dashboard/app.py` (UPDATED)

---

## ML Pipeline Unchanged

The following are unchanged and working as before:
- Device master & dataset loading
- ML model training (Logistic Regression, Random Forest)
- Risk scoring & prioritization
- Alert generation
- Ticket creation
- Audit logging
- Dashboard tabs 1-4 (Risk Analysis, Device Details, Tickets, Audit Trail)

Only the **AI Assistant tab** (Tab 5) is new.

---

## Testing Device 13038

After enabling the API key, test with:
- Device ID: **13038**
- Risk Score: **75.53%** (HIGH)
- Manufacturer: **Navilyst Medical, Inc**

Questions to try:
1. "Why is this device high risk?"
2. "What are the top risk drivers?"
3. "Should I approve this ticket?"
4. "Summarize this device."

---

**Ready to go!** 🚀

Set your API key in `.env` and run the dashboard.
