import pandas as pd
from fhir.resources.bundle import Bundle
from pydantic import ValidationError

def lookup_terminology(clinical_note: str) -> list[dict]:
    """Finds matching Ayurveda -> ICD-11 codes from our CSV cheat-sheet."""
    df = pd.read_csv("data/terminology/namaste_icd11.csv")
    matches = []
    note_lower = clinical_note.lower()

    for _, row in df.iterrows():
        if row["ayurveda_term"].lower() in note_lower or row["modern_equivalent"].lower() in note_lower:
            matches.append(row.to_dict())
    return matches


def validate_fhir_bundle(bundle_data: dict) -> tuple[bool, list[str]]:
    """Checks if the AI's JSON is 100% valid HL7 FHIR R5."""
    try:
        Bundle.model_validate(bundle_data)
        return True, []
    except ValidationError as e:
        errors = [f"{err['loc']}: {err['msg']}" for err in e.errors()]
        return False, errors