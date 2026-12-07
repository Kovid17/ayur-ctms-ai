import json
import re
import sys
import os

# Lets Python find our 'tools' folder
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from tools.medical_tools import lookup_terminology, validate_fhir_bundle

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")


def extract_text(content) -> str:
    """Safely pulls plain text out of Gemini's response."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            part.get("text", "") for part in content if isinstance(part, dict)
        )
    return str(content)


def run_mapping_agent(clinical_note: str, max_retries: int = 3) -> dict:
    """Self-correcting agent that maps Ayurveda notes to FHIR R5 + CDISC SDTM."""
    matched_codes = lookup_terminology(clinical_note)
    errors = []

    for attempt in range(1, max_retries + 1):
        print(f"🤖 Mapping Agent — Attempt {attempt}/{max_retries}...")

        prompt = f"""
You are a clinical data standards expert. Convert the Ayurveda clinical note below into STRICT JSON with exactly two top-level keys:
1. "fhir_bundle": A valid HL7 FHIR R5 Bundle (resourceType: "Bundle", type: "collection") containing:
   - A "Patient" resource (with id, gender)
   - A "Condition" resource (with clinicalStatus, subject reference, and dual coding using the matched NAMASTE/ICD-11 codes below)
2. "sdtm_records": An object with keys "DM" (Demographics list), "CM" (Concomitant Medications/Herbs list), and "AE" (Adverse Events list).

Matched Terminology Codes:
{json.dumps(matched_codes, indent=2)}

Clinical Note:
{clinical_note}

Previous FHIR Validation Errors to Fix (if any):
{errors}

Return ONLY valid JSON. Do not include markdown fences or extra text.
"""
        response = llm.invoke(prompt)
        raw_text = extract_text(response.content).strip()

        # Clean markdown ```json ... ``` if the model includes it
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.DOTALL)

        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError as e:
            errors = [f"Invalid JSON syntax: {e}"]
            continue

        is_valid, fhir_errors = validate_fhir_bundle(parsed.get("fhir_bundle", {}))
        if is_valid:
            print("✅ FHIR R5 Validation PASSED!")
            return {
                "status": "VALID",
                "attempts": attempt,
                "matched_codes": matched_codes,
                "fhir_bundle": parsed["fhir_bundle"],
                "sdtm_records": parsed["sdtm_records"],
            }
        else:
            print(f"⚠️ FHIR Validation failed ({len(fhir_errors)} errors). Retrying...")
            errors = fhir_errors

    return {
        "status": "NEEDS_HUMAN_REVIEW",
        "attempts": max_retries,
        "errors": errors,
    }


# --- Quick test when you run this file directly ---
if __name__ == "__main__":
    sample_note = (
        "Patient AYUR-101, 52-year-old female, diagnosed with Madhumeha (Type 2 Diabetes). "
        "Prescribed Gudmar 500mg twice daily alongside Metformin 500mg. "
        "Patient reported mild dizziness after 3 days."
    )
    result = run_mapping_agent(sample_note)
    print("\n--- FINAL OUTPUT ---")
    print(json.dumps(result, indent=2))