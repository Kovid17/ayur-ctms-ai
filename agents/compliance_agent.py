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


def run_compliance_agent(protocol_text: str) -> dict:
    """Audits a clinical trial protocol against our AYUSH GCP rulebook."""
    with open("data/guidelines/ayush_gcp_rules.txt", "r", encoding="utf-8") as f:
        rules = f.read()

    prompt = f"""
You are an AYUSH Good Clinical Practice (GCP) Compliance Auditor.
Audit the trial protocol below ONLY using the Official Rules provided.

Official Rules:
{rules}

Trial Protocol to Audit:
{protocol_text}

Return STRICT JSON with these keys:
- "overall_status": "PASS" or "FAIL"
- "violations": list of objects with keys "clause_id", "issue", and "fix_required"
- "passed_clauses": list of clause_ids that were satisfied

Return ONLY valid JSON. No markdown fences or extra text.
"""
    response = llm.invoke(prompt)
    raw = extract_text(response.content).strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.DOTALL)
    return json.loads(cleaned)


if __name__ == "__main__":
    sample_protocol = (
        "Trial Title: Efficacy of Gudmar in Madhumeha (Type 2 Diabetes, ICD-11 5A11). "
        "Written informed consent is collected before enrollment. "
        "IEC approval and CTRI registration are complete. "
        "Note: Patients will be given generic Gudmar powder from a local market without batch testing."
    )
    print("📋 Running Compliance Audit...")
    result = run_compliance_agent(sample_protocol)
    print(json.dumps(result, indent=2))