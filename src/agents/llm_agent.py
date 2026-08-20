"""LLM Agent for explaining medical device safety predictions.

This agent provides human-readable explanations of model outputs.
It is NOT a predictor and must be grounded in actual ML results.
"""

import logging
import os
import json
from datetime import datetime
from typing import Optional, Dict, Any
import pandas as pd
from pathlib import Path
import sys

# Ensure config can be imported
sys.path.insert(0, str(Path(__file__).parent.parent))

from src import config

logger = logging.getLogger(__name__)

# Try to import OpenAI
try:
    from openai import OpenAI, APIError, APIConnectionError, RateLimitError
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI SDK not installed. LLM agent will be unavailable.")


class MedicalDeviceLLMAgent:
    """
    LLM-powered explainer for medical device predictions.

    Grounded in actual model outputs, never invents facts.
    """

    SYSTEM_PROMPT = """You are an AI assistant supporting medical device safety reviews.

CRITICAL CONSTRAINTS:
1. This is a DECISION-SUPPORT PROTOTYPE, NOT a certified clinical device.
2. You explain model outputs; you do NOT predict failure yourself.
3. Do NOT say "This device will fail" or "This device has failed."
4. Do NOT invent risk scores, recall histories, or diagnostic claims.
5. Telemetry is synthetically generated for demonstration. Use phrases like "the simulated telemetry contains" rather than "the sensor measured."
6. If information is unavailable, say so explicitly.
7. Always acknowledge limitations and recommend human review.

ALLOWED TASKS:
- Explain why the model assigned a particular risk score
- Summarize top contributing features
- Describe anomaly detection findings
- Clarify ticket generation reasons
- Recommend what a human reviewer should examine

FORBIDDEN TASKS:
- Approve or reject tickets (human decision only)
- Diagnose patients or devices
- Replace professional judgment
- Make autonomous maintenance decisions

When answering, be concise and grounded in provided context."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize LLM agent.

        Args:
            api_key: OpenAI API key. If None, tries to load from OPENAI_API_KEY env var.
            model: OpenAI model name. If None, uses OPENAI_MODEL from config/env.
        """
        # Use provided api_key, or fallback to environment variable
        self.api_key = api_key or config.OPENAI_API_KEY

        # Use provided model, or fallback to config default
        self.model = model or config.OPENAI_MODEL

        self.client = None
        self.available = False

        if not OPENAI_AVAILABLE:
            logger.warning("OpenAI SDK not available")
            return

        if not self.api_key:
            logger.warning("OPENAI_API_KEY not set. LLM agent will be unavailable.")
            return

        try:
            self.client = OpenAI(api_key=self.api_key)
            self.available = True
            logger.info(f"LLM Agent initialized with model: {self.model}")
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI client: {e}")

    def is_available(self) -> bool:
        """Check if LLM agent is available and configured."""
        return self.available

    def build_device_context(
        self,
        device_id: str,
        device_data: Dict[str, Any],
        predictions_data: Optional[Dict[str, Any]] = None,
        ticket_data: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Build a compact context object for a device.

        This is the grounding mechanism—the LLM only knows what we tell it.

        Args:
            device_id: Device identifier
            device_data: Device metadata (type, manufacturer, country, risk_class, etc.)
            predictions_data: Model predictions (risk_score, priority, top_features)
            ticket_data: Ticket information if available

        Returns:
            Formatted context string
        """
        context_parts = [
            f"Device ID: {device_id}",
            f"Device Type: {device_data.get('device_type', 'Unknown')}",
            f"Manufacturer: {device_data.get('manufacturer', 'Unknown')}",
            f"Country: {device_data.get('country', 'Unknown')}",
            f"Risk Class: {device_data.get('risk_class', 'Unknown')}",
            "",
            "SIMULATED TELEMETRY:",
            f"  Usage Hours: {device_data.get('usage_hours', 'N/A')}",
            f"  Temperature: {device_data.get('temperature', 'N/A')}°C",
            f"  Vibration: {device_data.get('vibration', 'N/A')}",
            f"  Error Code Count: {device_data.get('error_code_count', 'N/A')}",
            f"  Service Age (days): {device_data.get('service_age_days', 'N/A')}",
            f"  Recall History: {device_data.get('recall_history_count', 0)} events",
        ]

        if predictions_data:
            context_parts.extend([
                "",
                "MODEL OUTPUTS:",
                f"  Risk Score: {predictions_data.get('risk_score', 'N/A'):.2%}",
                f"  Priority: {predictions_data.get('priority', 'N/A')}",
                f"  Failure Flag: {predictions_data.get('failure_flag', 'N/A')}",
            ])

            if predictions_data.get("top_features"):
                context_parts.append("  Top Contributing Features:")
                for feat in predictions_data["top_features"]:
                    context_parts.append(f"    - {feat}")

            if predictions_data.get("anomaly_status"):
                context_parts.append(
                    f"  Anomaly Status: {predictions_data['anomaly_status']}"
                )

        if ticket_data:
            context_parts.extend([
                "",
                "TICKET INFORMATION:",
                f"  Ticket ID: {ticket_data.get('ticket_id', 'N/A')}",
                f"  Issue: {ticket_data.get('issue', 'N/A')}",
                f"  Status: {ticket_data.get('status', 'N/A')}",
                f"  Requires Human Approval: {ticket_data.get('requires_human_approval', True)}",
            ])

        context_parts.extend([
            "",
            "NOTE: All telemetry values are synthetically generated for demonstration.",
            "This is NOT real sensor data.",
        ])

        return "\n".join(context_parts)

    def answer(
        self,
        question: str,
        device_context: str,
    ) -> Optional[str]:
        """
        Answer a question about a device using LLM.

        Args:
            question: User question
            device_context: Grounding context (from build_device_context)

        Returns:
            LLM response or None if unavailable/error
        """
        if not self.available:
            return None

        if not question or not question.strip():
            return "Please ask a question about this device."

        # Build prompt
        messages = [
            {
                "role": "system",
                "content": self.SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": f"Device Context:\n{device_context}\n\nQuestion: {question}",
            },
        ]

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=500,  # Keep responses concise
                messages=messages,
            )

            # Extract text from response
            answer_text = response.content[0].text if response.content else None
            return answer_text

        except (APIConnectionError, RateLimitError) as e:
            logger.error(f"OpenAI API error: {e}")
            return f"API error: {type(e).__name__}. Please try again later."
        except APIError as e:
            logger.error(f"OpenAI error: {e}")
            return f"Error: {str(e)}"
        except Exception as e:
            logger.error(f"Unexpected error in LLM agent: {e}")
            return f"Unexpected error: {str(e)}"

    def log_query(
        self,
        device_id: str,
        question: str,
        response: str,
        audit_logger=None,
    ) -> None:
        """
        Log LLM query to audit trail.

        Args:
            device_id: Device ID
            question: User question
            response: LLM response
            audit_logger: AuditLogger instance
        """
        if audit_logger is None:
            return

        try:
            audit_logger.log_event(
                action="LLM_QUERY",
                device_id=device_id,
                actor="llm_agent",
                details=f"Question: {question[:100]}... | Response: {response[:100]}...",
            )
        except Exception as e:
            logger.error(f"Failed to log LLM query: {e}")


def create_agent(api_key: Optional[str] = None) -> MedicalDeviceLLMAgent:
    """Factory function to create LLM agent."""
    return MedicalDeviceLLMAgent(api_key=api_key, model="gpt-4o-mini")
