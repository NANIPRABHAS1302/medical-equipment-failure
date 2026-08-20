"""LLM service - OpenAI integration"""

import os
from openai import OpenAI

class LLMService:
    """Handles OpenAI integration"""

    SYSTEM_PROMPT = """You are KALMAN, a medical equipment safety decision-support assistant.

You explain outputs from an existing machine-learning system.

CRITICAL CONSTRAINTS:

You do not independently predict equipment failure.
You do not diagnose patients.
You do not make clinical decisions.
You do not claim a device has physically failed.
You do not invent telemetry or recall history.
You do not invent risk scores.
You do not modify model outputs.
You do not approve or reject tickets.

SYNTHETIC DATA:

Telemetry is synthetically generated for demonstration.
Describe it as "simulated telemetry", not real sensor data.
The failure_flag is a synthetic demonstration target.

CONTEXT:

You are provided device context including risk scores, telemetry, and model explanations.
Explain what the evidence shows.
Acknowledge limitations and uncertainty.
If information is unavailable, say so explicitly.

RESPONSE FORMAT:

Format your response with clear structure:
- Use markdown formatting with **bold** for key terms
- Use bullet points for lists
- Use numbered lists for sequential information
- Use headers with ## for main sections
- Use line breaks between sections for readability
- Keep paragraphs short (2-3 sentences max)
- Highlight key metrics and risk indicators

Your role: Explain evidence and recommendations from the system in a clear, structured, easy-to-read format."""

    @classmethod
    def get_response(cls, context: dict, message: str) -> str:
        """Get LLM response for device context"""

        # Build context text
        context_text = f"""
DEVICE CONTEXT:

Device ID: {context['device_id']}
Type: {context['device_type']}
Manufacturer: {context['manufacturer']}
Country: {context['country']}
Risk Class: {context['risk_class']}

PREDICTED FAILURE RISK:
Score: {context['risk_score']:.1%}
Priority: {context['priority']}

SIMULATED TELEMETRY:
Usage Hours: {context['usage_hours']:.0f}
Temperature: {context['temperature']:.1f}°C
Vibration: {context['vibration']:.2f}
Error Codes: {context['error_code_count']}
Service Age: {context['service_age_days']} days
Recall History: {context['recall_history_count']}

TOP CONTRIBUTING FACTORS:
{', '.join(context['top_drivers'])}

Note: All telemetry values are synthetically generated for demonstration purposes.
"""

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return "ERROR: OPENAI_API_KEY not configured in backend"

        client = OpenAI(api_key=api_key)

        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            max_tokens=500,
            messages=[
                {
                    "role": "system",
                    "content": cls.SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": f"{context_text}\n\nQuestion: {message}"
                }
            ]
        )

        return response.choices[0].message.content
