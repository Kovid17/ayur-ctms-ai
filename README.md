# 🌿 Ayur-CTMS AI: Cloud-Ready Ayurveda Trial Management System

A multi-agent AI platform for Ayurveda clinical research featuring **AYUSH GCP Compliance Reasoning**, **Self-Correcting HL7 FHIR R5 & CDISC SDTM Mapping**, **Pharmacovigilance Safety Summaries**, **Human-in-the-Loop (HITL) Governance**, and an interactive **Researcher AI Copilot**.

---

## 🧠 Multi-Agent Architecture (LangGraph)

- **Orchestrator (`agents/graph.py`):** Stateful LangGraph supervisor that routes clinical trial tasks across specialized agents.
- **Compliance Reasoning Agent (`agents/compliance_agent.py`):** Audits uploaded PDF/TXT protocols against Ministry of AYUSH GCP guidelines with exact clause citations.
- **CDISC / FHIR Mapping Agent (`agents/mapping_agent.py`):** Dual-codes Ayurvedic conditions using **NAMASTE** and **WHO ICD-11 TM2/MMS**, generates **CDISC SDTM** tables (`DM`, `CM`, `AE`), and runs a deterministic `fhir.resources` validation loop (up to 3 self-correction retries).
- **Safety & Pharmacovigilance Agent (`agents/safety_agent.py`):** Detects herb-drug interactions, extracts adverse events, drafts regulatory safety narratives, and triggers HITL clinician sign-off for high-severity alerts.
- **Assistant & Reporting Agent (`agents/assistant_agent.py`):** Compiles downloadable executive trial reports and powers a live Researcher AI Copilot grounded in the study's audit database.

---

## 🛠️ Tech Stack

- **Agentic AI:** LangGraph, LangChain, Google Gemini (`gemini-3.5-flash-lite`)
- **Clinical Standards:** HL7 FHIR R5 (`fhir.resources`), CDISC SDTM, NAMASTE & WHO ICD-11
- **Database & Audit Trail:** SQLite (`ayur_ctms.db`) for persistent GxP logging
- **Frontend:** Streamlit Researcher Dashboard
- **Cloud & Deployment:** Docker (`Dockerfile` ready for Google Cloud Run / AWS ECS / Streamlit Cloud)

---

## 🚀 How to Run Locally

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows:
   .\.venv\Scripts\Activate.ps1
   # Mac/Linux:
   source .venv/bin/activate