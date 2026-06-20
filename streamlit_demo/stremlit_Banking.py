# ============================================================
# stream_banking.py
# Streamlit UI for Secure Banking Chat Bot
# ============================================================

import json
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

from app import askllm_customer_response, get_or_create_session, SYSTEM_PROMPT, DEFAULT_MODEL, BOT_NAME


# ============================================================
# Page Setup
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
load_dotenv(BASE_DIR / ".env")

st.set_page_config(
    page_title="Secure Bank Chat Bot",
    page_icon=":bank:",
    layout="centered",
)

st.image(str(ASSETS_DIR / "vaultassist-bot.png"), width=140)
st.title(f"{BOT_NAME} Banking Customer Service Support")
st.caption("Your secure banking support assistant for accounts, cards, UPI, transactions, loans, ATM, KYC, net banking, and complaints.")
#st.caption("Banking customer service assistant with intent routing, complaint triage, sentiment escalation, PII safety, and prompt-injection defense.")


# ============================================================
# Sidebar Settings
# ============================================================

with st.sidebar:
    st.header("Settings")

    model = st.text_input("OpenAI model", value=st.session_state.get("openai_model", DEFAULT_MODEL))
    st.session_state["openai_model"] = model

    show_debug = st.toggle("Show JSON / KB debug", value=False)

    if st.button("Clear chat"):
        st.session_state.messages = []
        st.session_state.banking_session_id = get_or_create_session()
        st.rerun()

    st.markdown("---")
    st.info("Do not enter OTP, PIN, CVV, password, full card number, or full account number.")


# ============================================================
# Session State
# ============================================================

if "banking_session_id" not in st.session_state:
    st.session_state.banking_session_id = get_or_create_session()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": f"Hello, I'm {BOT_NAME}, your secure banking support assistant. How can I help you today with your banking query or complaint?\n\nFor your safety, please do not share OTP, PIN, password, CVV, full card number, or full account number."
        }
    ]


# ============================================================
# Display Chat History
# ============================================================

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if show_debug and message.get("json_response"):
            with st.expander("Structured JSON response"):
                st.json(message["json_response"])

        if show_debug and message.get("kb_context"):
            with st.expander("Knowledge base context used"):
                st.code(message["kb_context"])

        if show_debug and message.get("agent_context"):
            with st.expander("Rule-based agent context"):
                st.json(message["agent_context"])


# ============================================================
# Chat Input
# ============================================================

user_prompt = st.chat_input("Type your banking query or complaint...")

if user_prompt:
    # Store/display user message
    st.session_state.messages.append({"role": "user", "content": user_prompt})

    with st.chat_message("user"):
        st.markdown(user_prompt)

    # Build chat history for model, excluding debug fields
    chat_history = [
        {"role": msg["role"], "content": msg["content"]}
        for msg in st.session_state.messages
        if msg.get("role") in ["user", "assistant"] and msg.get("content")
    ]

    # Generate assistant response
    with st.chat_message("assistant"):
        with st.spinner("Checking banking knowledge base and routing rules..."):
            customer_response, json_response, kb_context, agent_context = askllm_customer_response(
                user_prompt=user_prompt,
                system_prompt=SYSTEM_PROMPT,
                chat_history=chat_history,
                model=st.session_state["openai_model"],
                session_id=st.session_state["banking_session_id"],
            )

        st.markdown(customer_response)

        if show_debug:
            with st.expander("Structured JSON response"):
                st.json(json_response)

            with st.expander("Knowledge base context used"):
                st.code(kb_context)

            with st.expander("Rule-based agent context"):
                st.json(agent_context)

    # Store assistant message
    st.session_state.messages.append({
        "role": "assistant",
        "content": customer_response,
        "json_response": json_response,
        "kb_context": kb_context,
        "agent_context": agent_context,
    })
