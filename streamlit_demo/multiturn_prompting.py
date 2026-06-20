# ============================================================
# Multi-turn Banking Customer Service Agent Compatibility Layer
#
# The working agent implementation lives in app.py so the Streamlit app,
# optional Flask API, system prompt, and knowledge base all use one path.
# Keep this module for older imports and notebooks that referenced
# multiturn_prompting.py directly.
# ============================================================

from typing import Any, Dict, List, Optional

from app import (
    MULTI_TURN_EXTENSION,
    SESSION_STORE,
    add_session_message,
    askllm_customer_response,
    askllm_full,
    askllm_json,
    build_agent_context,
    build_grounded_system_prompt,
    build_multi_turn_retrieval_query,
    create_session,
    ensure_multiturn_fields,
    get_case_context,
    get_or_create_session,
    get_session_messages,
    reset_session,
    safe_fallback_response,
    update_case_context,
)


class MultiTurnBankingAgent:
    """Small wrapper around the app.py agent for compatibility."""

    def chat(
        self,
        user_query: str,
        session_id: Optional[str] = None,
        include_context: bool = False,
        chat_history: Optional[List[Dict[str, str]]] = None,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        response, kb_context, agent_context = askllm_json(
            user_prompt=user_query,
            chat_history=chat_history,
            model=model,
            session_id=session_id,
        )

        result = {
            "session_id": response.get("session_id"),
            "response": response,
            "customer_response": response.get("customer_response", ""),
        }

        if include_context:
            result["context_used"] = kb_context
            result["agent_context"] = agent_context
            result["case_context"] = get_case_context(response.get("session_id", ""))

        return result

    def reset_session(self, session_id: str) -> Dict[str, Any]:
        return reset_session(session_id)


def create_default_agent() -> MultiTurnBankingAgent:
    return MultiTurnBankingAgent()


__all__ = [
    "MULTI_TURN_EXTENSION",
    "SESSION_STORE",
    "MultiTurnBankingAgent",
    "add_session_message",
    "askllm_customer_response",
    "askllm_full",
    "askllm_json",
    "build_agent_context",
    "build_grounded_system_prompt",
    "build_multi_turn_retrieval_query",
    "create_default_agent",
    "create_session",
    "ensure_multiturn_fields",
    "get_case_context",
    "get_or_create_session",
    "get_session_messages",
    "reset_session",
    "safe_fallback_response",
    "update_case_context",
]
