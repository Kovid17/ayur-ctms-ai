import json
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from tools.database import fetch_logs

load_dotenv()
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")


def extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(part.get("text", "") for part in content if isinstance(part, dict))
    return str(content)


def load_trial_context(trial_id: str) -> str:
    """Loads AYUSH rules, terminology, herb interactions, and live DB logs for the LLM."""
    with open("data/guidelines/ayush_gcp_rules.txt", "r", encoding="utf-8") as f:
        rules = f.read()
    with open("data/terminology/herb_interactions.json", "r", encoding="utf-8") as f:
        interactions = f.read()
    terminology = pd.read_csv("data/terminology/namaste_icd11.csv").to_string(index=False)

    logs = fetch_logs()
    trial_logs = [row for row in logs if row[2] == trial_id]
    logs_text = "\n".join(
        f"- [{r[1]}] {r[3]} | Status: {r[4]} | Summary: {r[5]} | Sign-Off: {r[6]}"
        for r in trial_logs
    ) or "No trial events logged yet for this study."

    return f"""
ACTIVE TRIAL: {trial_id}

LIVE AUDIT LOGS FOR THIS TRIAL:
{logs_text}

AYUSH GCP RULES:
{rules}

NAMASTE / ICD-11 TERMINOLOGY:
{terminology}

HERB-DRUG INTERACTIONS:
{interactions}
"""


def chat_with_copilot(trial_id: str, user_question: str, chat_history: list) -> str:
    """Interactive LLM assistant grounded in the researcher's live trial data."""
    context = load_trial_context(trial_id)
    history_text = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in chat_history[-6:])

    prompt = f"""
You are the Ayur-CTMS AI Research Copilot assisting clinical trial investigators.
Answer the researcher's question accurately, concisely, and professionally using the context below.
If citing a rule, include the exact clause ID (e.g., AYUSH-GCP-2.1).

{context}

RECENT CONVERSATION:
{history_text}

RESEARCHER QUESTION:
{user_question}
"""
    response = llm.invoke(prompt)
    return extract_text(response.content).strip()


def generate_executive_report(trial_id: str) -> str:
    """Generates a formal Markdown Clinical Trial Status & Regulatory Report."""
    context = load_trial_context(trial_id)
    today = datetime.now().strftime("%B %d, %Y")

    prompt = f"""
You are a Senior Clinical Trial Medical Writer.
Generate a formal, publication-ready **Clinical Trial Status & Safety Report** in clean Markdown for the study below.

Include these exact sections:
# Clinical Trial Regulatory & Safety Report
- **Study ID:** {trial_id}
- **Report Date:** {today}
## 1. Executive Summary
## 2. AYUSH GCP Compliance Status
## 3. Data Standardization (HL7 FHIR R5 & CDISC SDTM)
## 4. Pharmacovigilance & Herb-Drug Safety Review
## 5. Investigator Sign-Offs & Next Steps

Use ONLY the facts from the context below. If a section has no logged runs yet, clearly state "Pending execution."

{context}
"""
    response = llm.invoke(prompt)
    return extract_text(response.content).strip()