import json
import re
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")


def extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(part.get("text", "") for part in content if isinstance(part, dict))
    return str(content)


def check_herb_interactions(clinical_note: str) -> list[dict]:
    """Deterministic check against our herb-drug interaction database."""
    with open("data/terminology/herb_interactions.json", "r", encoding="utf-8") as f:
        interactions = json.load(f)

    note_lower = clinical_note.lower()
    alerts = []
    for item in interactions:
        if item["herb"].lower() in note_lower and item["modern_drug"].lower() in note_lower:
            alerts.append(item)
    return alerts


def run_safety_agent(clinical_note: str) -> dict:
    """Detects herb-drug interactions, extracts adverse events, and writes a safety summary."""
    alerts = check_herb_interactions(clinical_note)
    needs_human = any(a["severity"] == "HIGH" for a in alerts)

    prompt = f"""
You are a Clinical Trial Pharmacovigilance (Safety) Officer.
Analyze the clinical note and the detected herb-drug interaction alerts below.

Clinical Note:
{clinical_note}

Detected Herb-Drug Interaction Alerts:
{json.dumps(alerts, indent=2)}

Return STRICT JSON with these keys:
- "adverse_events": list of objects with keys "symptom", "severity" (MILD/MODERATE/SEVERE), "suspected_cause"
- "safety_summary": a concise 2-3 sentence clinical safety narrative for the Principal Investigator
- "recommended_action": immediate next step

Return ONLY valid JSON. No markdown fences or extra text.
"""
    response = llm.invoke(prompt)
    raw = extract_text(response.content).strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.DOTALL)
    parsed = json.loads(cleaned)

    return {
        "interaction_alerts": alerts,
        "requires_human_review": needs_human,
        **parsed,
    }


if __name__ == "__main__":
    sample_note = (
        "Patient AYUR-101 taking Gudmar 500mg alongside Metformin 500mg "
        "reported dizziness and sweating (possible hypoglycemia) after 3 days."
    )
    print("🚨 Running Safety Review...")
    result = run_safety_agent(sample_note)
    print(json.dumps(result, indent=2))