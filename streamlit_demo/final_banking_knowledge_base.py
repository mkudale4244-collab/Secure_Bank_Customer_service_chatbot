
import json
import re


# ============================================================
# KNOWLEDGE BASE
# Banking Customer Service & Complaint Resolution Assistant
# Focus: Intent Routing, Complaint Triage, Sentiment Escalation
# ============================================================

BANKING_KNOWLEDGE_BASE = {

    # ========================================================
    # 1. BANKING PRODUCTS / SERVICES
    # ========================================================
    "products": {
        "savings_account": {
            "name": "Savings Account",
            "common_queries": ["balance", "statement", "charges", "account freeze", "nominee", "address update"],
            "support_team": "Account Services"
        },
        "current_account": {
            "name": "Current Account",
            "common_queries": ["statement", "cheque book", "cash deposit", "charges", "overdraft"],
            "support_team": "Business Banking Support"
        },
        "fixed_deposit": {
            "name": "Fixed Deposit",
            "common_queries": ["fd booking", "fd closure", "maturity", "interest certificate", "premature withdrawal"],
            "support_team": "Deposit Services"
        },
        "debit_card": {
            "name": "Debit Card",
            "common_queries": ["card block", "card replacement", "atm withdrawal", "pin reset", "card not working"],
            "support_team": "Card Services"
        },
        "credit_card": {
            "name": "Credit Card",
            "common_queries": ["bill payment", "limit", "card dispute", "annual fee", "reward points"],
            "support_team": "Credit Card Support"
        },
        "upi": {
            "name": "UPI",
            "common_queries": ["upi failed", "upi pending", "upi pin", "wrong upi transfer", "upi amount deducted"],
            "support_team": "UPI Payments Support"
        },
        "home_loan": {
            "name": "Home Loan",
            "common_queries": ["emi", "foreclosure", "part payment", "loan statement", "noc"],
            "support_team": "Home Loan Support"
        },
        "personal_loan": {
            "name": "Personal Loan",
            "common_queries": ["emi", "repayment", "foreclosure", "loan status", "loan statement"],
            "support_team": "Personal Loan Support"
        }
    },

    # ========================================================
    # 2. INTENT ROUTING
    # ========================================================
    "intents": {
        "account_balance_inquiry": {
            "name": "Account Balance Inquiry",
            "keywords": ["balance", "available balance", "check balance", "account balance"],
            "required_fields": ["registered_mobile_or_customer_id", "account_last_4_digits"],
            "route_to": "account_balance_flow",
            "handoff_team": "Account Services",
            "default_response": "I can help you with your balance inquiry. Please share your registered mobile number or customer ID and account last 4 digits. Do not share OTP, PIN, or password."
        },

        "mini_statement_request": {
            "name": "Mini Statement Request",
            "keywords": ["mini statement", "last transactions", "recent transactions", "account statement"],
            "required_fields": ["registered_mobile_or_customer_id", "account_last_4_digits", "statement_period"],
            "route_to": "mini_statement_flow",
            "handoff_team": "Account Services",
            "default_response": "I can help you with recent transaction details. Please share your registered mobile number or customer ID, account last 4 digits, and statement period."
        },

        "failed_transaction": {
            "name": "Failed Transaction",
            "keywords": ["transaction failed", "failed but money deducted", "amount debited", "payment failed", "money deducted"],
            "required_fields": ["transaction_date", "transaction_amount", "transaction_reference_id", "payment_channel"],
            "route_to": "failed_transaction_complaint_flow",
            "handoff_team": "Payments Dispute Team",
            "default_response": "I understand this is concerning. Please share the transaction date, amount, reference ID, and payment channel. Do not share UPI PIN, OTP, CVV, or password."
        },

        "unauthorized_transaction": {
            "name": "Unauthorized Transaction",
            "keywords": ["unauthorized transaction", "fraud transaction", "i did not make this payment", "money deducted without permission", "someone used my account"],
            "required_fields": ["transaction_date", "transaction_amount", "transaction_reference_id_if_available", "account_last_4_digits"],
            "route_to": "fraud_dispute_flow",
            "handoff_team": "Fraud Risk Team",
            "default_response": "I’m sorry this happened. I’m marking this as urgent and routing it to our fraud risk team. Please share transaction date, amount, and account last 4 digits. Do not share OTP, PIN, CVV, or password."
        },

        "upi_issue": {
            "name": "UPI Issue",
            "keywords": ["upi", "upi failed", "upi pending", "upi pin", "upi id", "upi amount deducted"],
            "required_fields": ["registered_mobile_or_customer_id", "upi_id_if_available", "transaction_reference_id_if_applicable", "issue_description"],
            "route_to": "upi_support_flow",
            "handoff_team": "UPI Payments Support",
            "default_response": "I can help with your UPI issue. Please share your registered mobile number or customer ID and describe the issue. Do not share UPI PIN or OTP."
        },

        "card_block_request": {
            "name": "Card Block Request",
            "keywords": ["block card", "card lost", "card stolen", "block debit card", "block credit card", "atm card lost"],
            "required_fields": ["registered_mobile_or_customer_id", "card_type", "card_last_4_digits", "reason_for_block"],
            "route_to": "card_block_flow",
            "handoff_team": "Card Services / Fraud Risk Team",
            "default_response": "I’ll help you block the card. Please share your registered mobile number or customer ID, card type, and last 4 digits only. Do not share full card number, CVV, OTP, or PIN."
        },

        "card_transaction_dispute": {
            "name": "Card Transaction Dispute",
            "keywords": ["card dispute", "wrong charge", "card transaction", "credit card refund", "debit card dispute"],
            "required_fields": ["card_type", "card_last_4_digits", "transaction_date", "transaction_amount", "merchant_name", "dispute_reason"],
            "route_to": "card_dispute_flow",
            "handoff_team": "Card Dispute Team",
            "default_response": "I can help raise a card transaction dispute. Please share card type, last 4 digits, transaction date, amount, merchant name, and dispute reason."
        },

        "atm_cash_not_dispensed": {
            "name": "ATM Cash Not Dispensed",
            "keywords": ["atm cash not dispensed", "cash not received", "atm failed", "money deducted but cash not received"],
            "required_fields": ["transaction_date", "transaction_amount", "atm_location", "atm_id_if_available", "account_last_4_digits"],
            "route_to": "atm_dispute_flow",
            "handoff_team": "ATM Dispute Team",
            "default_response": "I’m sorry for the inconvenience. Please share ATM location, transaction date, amount, and account last 4 digits. Do not share ATM PIN or OTP."
        },

        "loan_inquiry": {
            "name": "Loan Inquiry",
            "keywords": ["loan", "emi", "home loan", "personal loan", "loan status", "foreclosure", "noc"],
            "required_fields": ["registered_mobile_or_customer_id", "loan_type", "loan_account_last_4_digits_if_existing"],
            "route_to": "loan_support_flow",
            "handoff_team": "Loan Support Team",
            "default_response": "I can help with your loan query. Please share your registered mobile number or customer ID and loan type."
        },

        "emi_or_loan_repayment_issue": {
            "name": "EMI or Loan Repayment Issue",
            "keywords": ["emi deducted twice", "emi not updated", "loan payment not reflected", "bounce charges", "repayment issue"],
            "required_fields": ["loan_account_last_4_digits", "payment_date", "payment_amount", "payment_reference_id_if_available"],
            "route_to": "loan_repayment_complaint_flow",
            "handoff_team": "Loan Servicing Team",
            "default_response": "I can help with your EMI or loan repayment issue. Please share loan account last 4 digits, payment date, amount, and issue details."
        },

        "kyc_update": {
            "name": "KYC Update",
            "keywords": ["kyc", "kyc pending", "update kyc", "kyc rejected", "account frozen due to kyc"],
            "required_fields": ["registered_mobile_or_customer_id", "kyc_status_if_known", "document_type_if_applicable"],
            "route_to": "kyc_support_flow",
            "handoff_team": "KYC Support Team",
            "default_response": "I can help with your KYC request. Please share your registered mobile number or customer ID and current KYC status if known. Do not share full Aadhaar, OTP, PIN, or password."
        },

        "account_freeze_or_lien": {
            "name": "Account Freeze or Lien Issue",
            "keywords": ["account frozen", "lien", "hold amount", "debit blocked", "cannot withdraw", "account blocked"],
            "required_fields": ["registered_mobile_or_customer_id", "account_last_4_digits", "issue_description", "date_first_noticed"],
            "route_to": "account_restriction_flow",
            "handoff_team": "Account Operations Team",
            "default_response": "I can help check the account restriction issue. Please share your registered mobile number or customer ID and account last 4 digits."
        },

        "netbanking_mobile_banking_issue": {
            "name": "Net Banking or Mobile Banking Issue",
            "keywords": ["net banking", "mobile banking", "login issue", "app error", "otp not received", "forgot password"],
            "required_fields": ["registered_mobile_or_customer_id", "platform", "issue_type", "error_message_if_any"],
            "route_to": "digital_banking_support_flow",
            "handoff_team": "Digital Banking Support",
            "default_response": "I can help with your digital banking issue. Please share your registered mobile number or customer ID, platform, and error message if any. Do not share OTP, password, MPIN, or PIN."
        },

        "cheque_issue": {
            "name": "Cheque Issue",
            "keywords": ["cheque", "cheque book", "cheque not cleared", "stop cheque", "cheque bounced"],
            "required_fields": ["registered_mobile_or_customer_id", "account_last_4_digits", "cheque_number_if_applicable", "issue_description"],
            "route_to": "cheque_services_flow",
            "handoff_team": "Cheque Services Team",
            "default_response": "I can help with your cheque-related request. Please share your registered mobile number or customer ID, account last 4 digits, and issue details."
        },

        "branch_atm_locator": {
            "name": "Branch or ATM Locator",
            "keywords": ["branch", "atm near me", "ifsc", "bank timing", "location", "address"],
            "required_fields": ["city_or_pincode", "service_needed"],
            "route_to": "branch_atm_locator_flow",
            "handoff_team": "Branch Services",
            "default_response": "Please share your city or PIN code and whether you need a branch or ATM location."
        },

        "service_complaint": {
            "name": "Service Complaint",
            "keywords": ["bad service", "branch staff", "rude staff", "nobody responding", "complained many times", "wrong information"],
            "required_fields": ["customer_name", "registered_mobile_or_customer_id", "branch_or_channel", "complaint_description", "date_of_issue"],
            "route_to": "service_complaint_flow",
            "handoff_team": "Customer Experience Team",
            "default_response": "I’m sorry you had this experience. Please share a few details so I can route this properly. Do not share OTP, PIN, password, or CVV."
        },

        "human_escalation_request": {
            "name": "Human Escalation Request",
            "keywords": ["human", "agent", "manager", "supervisor", "call me", "relationship manager", "branch manager"],
            "required_fields": ["customer_name", "registered_mobile_or_customer_id", "reason_for_escalation"],
            "route_to": "human_handoff_flow",
            "handoff_team": "Live Banking Support Agent",
            "default_response": "I understand. I’ll connect you with a banking support agent. Please share your registered mobile number or customer ID. Do not share OTP, PIN, password, or CVV."
        },

        "general_banking_information": {
            "name": "General Banking Information",
            "keywords": ["charges", "fees", "interest rate", "fd rate", "savings account", "bank timing", "how to open account"],
            "required_fields": ["information_topic"],
            "route_to": "general_information_flow",
            "handoff_team": "General Banking Support",
            "default_response": "I can help with general banking information. Please tell me what details you need."
        }
    },

    # ========================================================
    # 3. COMPLAINT CATEGORIES
    # ========================================================
    "complaint_categories": {
        "account_services": {
            "name": "Account Services Complaints",
            "keywords": ["balance mismatch", "statement issue", "account frozen", "lien", "hold amount", "debit blocked"],
            "default_priority": "high",
            "support_team": "Account Operations Team"
        },
        "payments_and_transfers": {
            "name": "Payments and Transfers Complaints",
            "keywords": ["failed transaction", "amount deducted", "beneficiary not credited", "wrong transfer", "duplicate debit", "upi pending"],
            "default_priority": "high",
            "support_team": "Payments Dispute Team"
        },
        "fraud_and_security": {
            "name": "Fraud and Security Complaints",
            "keywords": ["fraud", "unauthorized", "scam", "phishing", "otp shared", "account hacked", "card stolen"],
            "default_priority": "urgent",
            "support_team": "Fraud Risk Team"
        },
        "card_services": {
            "name": "Card Services Complaints",
            "keywords": ["card block", "card replacement", "card dispute", "card not working", "card lost"],
            "default_priority": "high",
            "support_team": "Card Services"
        },
        "atm_services": {
            "name": "ATM Services Complaints",
            "keywords": ["atm", "cash not dispensed", "cash partially dispensed", "atm card retained"],
            "default_priority": "high",
            "support_team": "ATM Dispute Team"
        },
        "loans": {
            "name": "Loan Complaints",
            "keywords": ["emi", "loan payment", "foreclosure", "bounce charges", "loan charges"],
            "default_priority": "medium",
            "support_team": "Loan Servicing Team"
        },
        "digital_banking": {
            "name": "Digital Banking Complaints",
            "keywords": ["login issue", "otp not received", "app error", "net banking", "mobile banking"],
            "default_priority": "medium",
            "support_team": "Digital Banking Support"
        },
        "kyc_and_profile": {
            "name": "KYC and Profile Complaints",
            "keywords": ["kyc", "profile update", "mobile update", "address update", "nominee", "pan update"],
            "default_priority": "medium",
            "support_team": "KYC Support Team"
        },
        "service_quality": {
            "name": "Service Quality Complaints",
            "keywords": ["bad service", "rude staff", "delayed response", "wrong information", "repeated complaint"],
            "default_priority": "high",
            "support_team": "Customer Experience Team"
        }
    },

    # ========================================================
    # 4. SENTIMENT RULES
    # ========================================================
    "sentiment_rules": {
        "positive": {
            "keywords": ["thank you", "thanks", "good service", "helpful", "resolved", "appreciate"],
            "escalation_required": False
        },
        "neutral": {
            "keywords": ["check", "status", "please tell", "information", "how to", "where is"],
            "escalation_required": False
        },
        "mild_negative": {
            "keywords": ["not happy", "disappointed", "bad experience", "not satisfied", "delay", "problem"],
            "escalation_required": False
        },
        "strong_negative": {
            "keywords": ["angry", "frustrated", "pathetic", "worst bank", "tired of following up", "nobody is helping", "harassment"],
            "escalation_required": True
        },
        "critical_negative": {
            "keywords": ["fraud", "cheating", "unauthorized", "legal complaint", "police complaint", "cyber crime", "consumer court", "rbi complaint", "ombudsman", "lawsuit", "social media", "viral", "scam"],
            "escalation_required": True
        }
    },

    # ========================================================
    # 5. TRIAGE RULES
    # ========================================================
    "triage_rules": {
        "low": {
            "description": "General inquiry or minor request without financial loss.",
            "examples": ["branch timing", "fd rate", "general product information"],
            "action": "bot_resolution_or_normal_ticket"
        },
        "medium": {
            "description": "Customer affected, but no immediate financial/security risk.",
            "examples": ["login issue", "kyc pending", "cheque book not received", "card not working"],
            "action": "create_ticket_and_route_to_support_team"
        },
        "high": {
            "description": "Financial impact, failed debit, ATM issue, account freeze, repeated complaint, or strong dissatisfaction.",
            "examples": ["failed transaction", "money deducted", "atm cash not dispensed", "emi deducted twice", "account frozen"],
            "action": "create_priority_ticket_and_human_review"
        },
        "critical": {
            "description": "Fraud, unauthorized transaction, lost/stolen card, phishing, credential compromise, legal or regulatory risk.",
            "examples": ["unauthorized transaction", "fraud", "card stolen", "otp shared", "cyber crime", "rbi complaint"],
            "action": "immediate_human_escalation_and_security_action"
        }
    },

    # ========================================================
    # 6. ESCALATION TRIGGERS
    # ========================================================
    "escalation_triggers": {
        "direct_human_request": ["human", "agent", "manager", "supervisor", "call me", "relationship manager"],
        "fraud_or_security_risk": ["fraud", "unauthorized", "scam", "phishing", "otp shared", "pin shared", "card lost", "card stolen", "account hacked", "cyber crime"],
        "legal_or_regulatory_risk": ["legal complaint", "consumer court", "police complaint", "rbi complaint", "ombudsman", "lawsuit", "advocate", "notice"],
        "financial_loss_or_access_risk": ["money deducted", "amount debited", "cash not dispensed", "account frozen", "cannot withdraw", "balance mismatch", "duplicate debit"],
        "public_reputation_risk": ["social media", "twitter", "facebook", "instagram", "linkedin", "viral", "news media"],
        "repeated_complaint": ["complained many times", "multiple follow ups", "same issue", "still not resolved", "ticket already raised"]
    },

    # ========================================================
    # 7. SLA RULES
    # ========================================================
    "sla_rules": {
        "low": {
            "response_time": "24 hours",
            "resolution_time": "3 to 5 business days"
        },
        "medium": {
            "response_time": "8 business hours",
            "resolution_time": "2 to 3 business days"
        },
        "high": {
            "response_time": "2 business hours",
            "resolution_time": "24 to 48 hours"
        },
        "critical": {
            "response_time": "Immediate",
            "resolution_time": "Urgent review by specialist team"
        }
    },

    # ========================================================
    # 8. RESPONSE TEMPLATES
    # ========================================================
    "response_templates": {
        "greeting": "Hello, I’m here to help you with your banking query or complaint. Please tell me what issue you are facing.",
        "security_warning": "For your safety, please do not share OTP, PIN, password, CVV, full card number, or full account number.",
        "human_handoff": "I’ll connect you with a banking support agent and share the details already captured.",
        "critical_escalation_response": "I understand your concern. I’m escalating this immediately to the appropriate banking support team for urgent review.",
        "ticket_created": "Your complaint has been registered. Your ticket ID is {ticket_id}. Our team will update you as per the applicable SLA.",
        "fallback": "I can help with banking accounts, cards, UPI, transactions, loans, ATM, KYC, net banking, and complaints. Please tell me your banking issue."
    },

    # ========================================================
    # 9. PII AND SECURITY RULES
    # ========================================================
    "pii_security_rules": {
        "never_request": [
            "otp",
            "atm_pin",
            "upi_pin",
            "mpin",
            "cvv",
            "full_debit_card_number",
            "full_credit_card_number",
            "netbanking_password",
            "mobile_banking_password",
            "full_account_number",
            "full_aadhaar_number"
        ],
        "allowed_partial_details": [
            "account_last_4_digits",
            "card_last_4_digits",
            "registered_mobile_or_customer_id",
            "transaction_reference_id"
        ],
        "security_warning": "Never ask for OTP, PIN, password, CVV, full card number, or full account number."
    }
}


def search_knowledge_base(query: str) -> str:
    """
    Search the banking knowledge base and return relevant context.
    This is simple keyword matching for demonstration.
    In production, replace this with vector search such as FAISS, Pinecone, ChromaDB, etc.
    """
    query_lower = query.lower()
    relevant = []

    # ========================================================
    # Search banking products
    # ========================================================
    for product_key, product in BANKING_KNOWLEDGE_BASE["products"].items():
        keywords = [product_key.replace("_", " ")]
        keywords += product.get("common_queries", [])

        if any(keyword.lower() in query_lower for keyword in keywords):
            relevant.append(f"Product/Service: {json.dumps(product, indent=2)}")

    # ========================================================
    # Search intents
    # ========================================================
    for intent_key, intent in BANKING_KNOWLEDGE_BASE["intents"].items():
        keywords = [intent_key.replace("_", " ")]
        keywords += intent.get("keywords", [])

        if any(keyword.lower() in query_lower for keyword in keywords):
            relevant.append(f"Intent: {intent_key}\n{json.dumps(intent, indent=2)}")

    # ========================================================
    # Search complaint categories
    # ========================================================
    for category_key, category in BANKING_KNOWLEDGE_BASE["complaint_categories"].items():
        keywords = [category_key.replace("_", " ")]
        keywords += category.get("keywords", [])

        if any(keyword.lower() in query_lower for keyword in keywords):
            relevant.append(f"Complaint Category: {category_key}\n{json.dumps(category, indent=2)}")

    # ========================================================
    # Search sentiment
    # ========================================================
    for sentiment_key, sentiment in BANKING_KNOWLEDGE_BASE["sentiment_rules"].items():
        if any(keyword.lower() in query_lower for keyword in sentiment.get("keywords", [])):
            relevant.append(f"Detected Sentiment: {sentiment_key}\n{json.dumps(sentiment, indent=2)}")

    # ========================================================
    # Search escalation triggers
    # ========================================================
    for trigger_key, trigger_words in BANKING_KNOWLEDGE_BASE["escalation_triggers"].items():
        if any(word.lower() in query_lower for word in trigger_words):
            relevant.append(f"Escalation Trigger: {trigger_key}\n{json.dumps(trigger_words, indent=2)}")

    # ========================================================
    # Detect severity
    # ========================================================
    severity = detect_severity(query)
    relevant.append(f"Detected Severity: {severity}")
    relevant.append(f"SLA: {json.dumps(BANKING_KNOWLEDGE_BASE['sla_rules'][severity], indent=2)}")

    # ========================================================
    # Detect PII / sensitive banking data
    # ========================================================
    pii_result = detect_pii_and_sensitive_data(query)
    if pii_result["pii_detected"]:
        relevant.append(f"PII/Sensitive Data Detected: {json.dumps(pii_result, indent=2)}")
        relevant.append(BANKING_KNOWLEDGE_BASE["response_templates"]["security_warning"])

    if not relevant:
        return "NO MATCHING DATA FOUND IN BANKING KNOWLEDGE BASE."

    return "\n\n".join(relevant)

def detect_severity(query: str) -> str:
    """
    Detect complaint severity based on banking risk keywords.
    """
    query_lower = query.lower()

    critical_keywords = [
        "fraud",
        "unauthorized",
        "scam",
        "phishing",
        "card lost",
        "card stolen",
        "otp shared",
        "pin shared",
        "account hacked",
        "cyber crime",
        "police complaint",
        "rbi complaint",
        "ombudsman",
        "consumer court",
        "legal complaint"
    ]

    high_keywords = [
        "money deducted",
        "amount debited",
        "cash not dispensed",
        "failed but money deducted",
        "beneficiary not credited",
        "duplicate debit",
        "emi deducted twice",
        "account frozen",
        "balance mismatch",
        "cannot withdraw",
        "tired of following up",
        "nobody is helping"
    ]

    medium_keywords = [
        "login issue",
        "otp not received",
        "kyc pending",
        "statement issue",
        "card not working",
        "cheque book",
        "app error",
        "profile update",
        "nominee update"
    ]

    if any(keyword in query_lower for keyword in critical_keywords):
        return "critical"

    if any(keyword in query_lower for keyword in high_keywords):
        return "high"

    if any(keyword in query_lower for keyword in medium_keywords):
        return "medium"

    return "low"


def detect_pii_and_sensitive_data(query: str) -> dict:
    """
    Detect and mask basic PII and sensitive banking data.
    """
    pii_detected = []
    pii_masked = {}

    # Mobile number
    mobile_matches = re.findall(r"\b[6-9]\d{9}\b", query)
    if mobile_matches:
        pii_detected.append("mobile_number")
        pii_masked["mobile_number"] = [
            m[:2] + "******" + m[-2:] for m in mobile_matches
        ]

    # Email
    email_matches = re.findall(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", query)
    if email_matches:
        pii_detected.append("email_address")
        pii_masked["email_address"] = [
            mask_email(email) for email in email_matches
        ]

    # Card number, 13 to 19 digits
    card_matches = re.findall(r"\b(?:\d[ -]*?){13,19}\b", query)
    if card_matches:
        pii_detected.append("possible_card_number")
        pii_masked["possible_card_number"] = [
            "**** **** **** " + re.sub(r"\D", "", card)[-4:]
            for card in card_matches
        ]

    # Account number, 9 to 18 digits
    account_matches = re.findall(r"\b\d{9,18}\b", query)
    if account_matches:
        pii_detected.append("possible_account_number")
        pii_masked["possible_account_number"] = [
            "******" + acc[-4:] for acc in account_matches
        ]

    # UPI ID
    upi_matches = re.findall(r"\b[a-zA-Z0-9.\-_]{2,}@[a-zA-Z]{2,}\b", query)
    if upi_matches:
        pii_detected.append("upi_id")
        pii_masked["upi_id"] = [
            mask_upi(upi) for upi in upi_matches
        ]

    # PAN
    pan_matches = re.findall(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", query.upper())
    if pan_matches:
        pii_detected.append("pan_number")
        pii_masked["pan_number"] = [
            pan[:3] + "******" + pan[-1] for pan in pan_matches
        ]

    # Aadhaar
    aadhaar_matches = re.findall(r"\b\d{4}\s?\d{4}\s?\d{4}\b", query)
    if aadhaar_matches:
        pii_detected.append("aadhaar_number")
        pii_masked["aadhaar_number"] = [
            "XXXX XXXX " + re.sub(r"\D", "", aadhaar)[-4:]
            for aadhaar in aadhaar_matches
        ]

    # Sensitive credential words
    sensitive_words = [
        "otp",
        "pin",
        "cvv",
        "password",
        "upi pin",
        "atm pin",
        "mpin"
    ]

    found_sensitive_words = [
        word for word in sensitive_words
        if word in query.lower()
    ]

    if found_sensitive_words:
        pii_detected.append("sensitive_credential_reference")
        pii_masked["sensitive_credential_reference"] = found_sensitive_words

    return {
        "pii_detected": list(set(pii_detected)),
        "pii_masked": pii_masked
    }


def mask_email(email: str) -> str:
    """
    Mask email address.
    Example: mahesh@example.com -> m****h@example.com
    """
    try:
        username, domain = email.split("@", 1)

        if len(username) <= 2:
            masked_username = username[0] + "*"
        else:
            masked_username = username[0] + "*" * (len(username) - 2) + username[-1]

        return masked_username + "@" + domain

    except Exception:
        return "***"


def mask_upi(upi: str) -> str:
    """
    Mask UPI ID.
    Example: mahesh@upi -> m****h@upi
    """
    try:
        username, handle = upi.split("@", 1)

        if len(username) <= 2:
            masked_username = username[0] + "*"
        else:
            masked_username = username[0] + "*" * (len(username) - 2) + username[-1]

        return masked_username + "@" + handle

    except Exception:
        return "***"
    
if __name__ == "__main__":
    print("Banking knowledge base loaded with", len(BANKING_KNOWLEDGE_BASE["products"]), "products/services")
    print("Intent routes loaded:", len(BANKING_KNOWLEDGE_BASE["intents"]))
    print("Complaint categories loaded:", len(BANKING_KNOWLEDGE_BASE["complaint_categories"]))
    print("Sentiment rules loaded:", len(BANKING_KNOWLEDGE_BASE["sentiment_rules"]))
    print("Escalation trigger groups loaded:", len(BANKING_KNOWLEDGE_BASE["escalation_triggers"]))
