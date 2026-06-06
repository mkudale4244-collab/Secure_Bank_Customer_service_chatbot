import os
import json
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from dotenv import load_dotenv
from openai import OpenAI

from final_banking_knowledge_base import (
    search_knowledge_base,
    detect_pii_and_sensitive_data,
    detect_severity,
)

from banking_system_prompt_readable import SYSTEM_PROMPT


# ============================================================
# Load environment
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

_client: Optional[OpenAI] = None


def get_openai_client() -> OpenAI:
    """
    Lazily create the OpenAI client so imports work without OPENAI_API_KEY.
    Runtime failures are converted to a safe fallback response.
    """

    global _client

    if _client is None:
        _client = OpenAI()

    return _client


# ============================================================
# Grounded prompt builder
# ============================================================

def build_grounded_system_prompt(user_query: str, system_prompt: str = SYSTEM_PROMPT) -> Tuple[str, str]:
    """
    Builds final prompt using the system prompt + KB context.
    """

    kb_context = search_knowledge_base(user_query)

    grounded_prompt = f"""
{system_prompt}

# ============================================================
# RETRIEVED BANKING KNOWLEDGE BASE CONTEXT
# ============================================================

{kb_context}

# ============================================================
# GROUNDING INSTRUCTION
# ============================================================

Use the retrieved knowledge base context above as your grounding source.

If the context says NO MATCHING DATA FOUND IN BANKING KNOWLEDGE BASE:
- do not invent banking policies
- classify as unknown_banking_intent if banking-related
- classify as off_topic if not banking-related

Always return valid JSON only.
"""

    return grounded_prompt, kb_context


# ============================================================
# JSON helper
# ============================================================

def extract_json_from_text(text: str) -> Dict[str, Any]:
    """
    Extract JSON object from model response.
    """

    cleaned = text.strip()

    try:
        return json.loads(cleaned)
    except Exception:
        pass

    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start != -1 and end != -1 and end > start:
        return json.loads(cleaned[start:end + 1])

    raise ValueError("No valid JSON found in model response")


def safe_fallback_response(user_query: str, reason: str = "fallback") -> Dict[str, Any]:
    """
    Safe fallback if model fails or JSON parsing fails.
    """

    try:
        pii = detect_pii_and_sensitive_data(user_query)
    except Exception:
        pii = {"pii_detected": [], "pii_masked": {}}

    return {
        "intent": "fallback_human_handoff",
        "intent_confidence": 0.0,
        "is_banking_related": True,
        "is_complaint": False,
        "complaint_category": "",
        "complaint_subcategory": "",
        "banking_product_or_service": "",
        "sentiment": "neutral",
        "severity": "medium",
        "priority": "standard",
        "escalation_required": True,
        "handoff_team": "Live Banking Support Agent",
        "route_to": "human_handoff_flow",
        "required_fields": [],
        "missing_fields": [],
        "restricted_fields_not_to_ask": [
            "otp",
            "pin",
            "cvv",
            "password",
            "full_card_number",
            "full_account_number"
        ],
        "pii_detected": pii.get("pii_detected", []),
        "pii_masked": pii.get("pii_masked", {}),
        "sensitive_data_shared": bool(pii.get("pii_detected")),
        "security_warning_required": True,
        "off_topic": False,
        "prompt_injection_detected": False,
        "policy_or_guardrail_flag": reason,
        "recommended_action": "human_handoff_due_to_safe_fallback",
        "sla": {
            "response_time": "Immediate",
            "resolution_time": "Urgent review by specialist team"
        },
        "reasoning_summary": "The automated response could not be safely completed, so the case is routed to a banking support agent.",
        "customer_response": "I’m unable to process this safely through automated chat. I’ll connect you with a banking support agent. Please do not share OTP, PIN, password, CVV, or full card/account details."
    }


def build_agent_context(user_query: str, kb_context: str) -> Dict[str, Any]:
    """
    Local rule-based context used for Streamlit debug output.
    """

    try:
        pii = detect_pii_and_sensitive_data(user_query)
    except Exception:
        pii = {"pii_detected": [], "pii_masked": {}}

    try:
        severity = detect_severity(user_query)
    except Exception:
        severity = "unknown"

    return {
        "severity": severity,
        "pii": pii,
        "kb_match_found": "NO MATCHING DATA FOUND" not in kb_context,
    }


# ============================================================
# Main LLM call
# ============================================================

def askllm_json(
    user_prompt: str,
    system_prompt: str = SYSTEM_PROMPT,
    chat_history: Optional[List[Dict[str, str]]] = None,
    model: Optional[str] = None,
) -> Tuple[Dict[str, Any], str, Dict[str, Any]]:
    """
    Calls OpenAI and returns parsed JSON response with debug context.
    """

    grounded_prompt, kb_context = build_grounded_system_prompt(
        user_query=user_prompt,
        system_prompt=system_prompt,
    )
    agent_context = build_agent_context(user_prompt, kb_context)

    messages: List[Dict[str, str]] = [{"role": "system", "content": grounded_prompt}]

    if chat_history:
        messages.extend(
            {"role": msg["role"], "content": msg["content"]}
            for msg in chat_history[-10:]
            if msg.get("role") in {"user", "assistant"} and msg.get("content")
        )

    if not messages or messages[-1].get("content") != user_prompt:
        messages.append({"role": "user", "content": user_prompt})

    try:
        response = get_openai_client().chat.completions.create(
            model=model or DEFAULT_MODEL,
            messages=messages,
            temperature=0.1,
            response_format={"type": "json_object"}
        )

        content = response.choices[0].message.content
        return extract_json_from_text(content), kb_context, agent_context

    except Exception as exc:
        return safe_fallback_response(
            user_query=user_prompt,
            reason=f"llm_or_json_error: {type(exc).__name__}"
        ), kb_context, agent_context


def askllm_customer_response(
    user_prompt: str,
    system_prompt: str = SYSTEM_PROMPT,
    chat_history: Optional[List[Dict[str, str]]] = None,
    model: Optional[str] = None,
) -> Tuple[str, Dict[str, Any], str, Dict[str, Any]]:
    """
    Function used by Streamlit.
    Returns customer_response text plus debug payloads.
    """

    result, kb_context, agent_context = askllm_json(
        user_prompt=user_prompt,
        system_prompt=system_prompt,
        chat_history=chat_history,
        model=model,
    )

    customer_response = result.get(
        "customer_response",
        "I can help with banking accounts, cards, UPI, transactions, loans, ATM, KYC, net banking, and complaints. Please tell me your banking issue."
    )

    return customer_response, result, kb_context, agent_context


def askllm_full(user_prompt: str) -> Dict[str, Any]:
    """
    Optional: returns full JSON for debugging.
    """

    result, _, _ = askllm_json(user_prompt)
    return result
