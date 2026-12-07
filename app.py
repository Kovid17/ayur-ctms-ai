import json
import pandas as pd
import streamlit as st
from pypdf import PdfReader
from agents.graph import trial_graph
from tools.database import init_db, log_event, fetch_logs
from agents.assistant_agent import chat_with_copilot, generate_executive_report

# Initialize database on startup
init_db()

st.set_page_config(
    page_title="Ayur-CTMS AI | Clinical Research Platform",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- SIDEBAR: RESEARCHER NAVIGATION ---
with st.sidebar:
    st.title("🌿 Ayur-CTMS AI")
    st.caption("Cloud-Ready Ayurveda Trial Management")
    st.divider()

    trial_id = st.selectbox(
        "Active Clinical Trial",
        [
            "CTRI-2026-AYU-01 (Madhumeha / Gudmar)",
            "CTRI-2026-AYU-02 (Amavata / Guggulu)",
            "CTRI-2026-AYU-03 (Anidra / Ashwagandha)",
        ],
    )

    page = st.radio(
        "Research Workflow",
        [
            "📊 Overview Dashboard",
            "📋 1. Protocol Compliance",
            "🏥 2. FHIR & CDISC Mapping",
            "🚨 3. Safety & Pharmacovigilance",
            "📜 4. GxP Audit Trail",
            "📑 5. Executive Reports",
            "💬 6. Researcher AI Copilot",
        ],
    )

    st.divider()
    st.success("🟢 Multi-Agent Graph: Online")
    st.caption("Engine: LangGraph + Gemini + HL7 FHIR R5")


# --- PAGE 1: OVERVIEW DASHBOARD ---
if page == "📊 Overview Dashboard":
    st.title("📊 Clinical Trial Command Center")
    st.markdown(f"**Active Study:** `{trial_id}`")

    logs = fetch_logs()
    df_logs = pd.DataFrame(
        logs, columns=["ID", "Timestamp", "Trial ID", "Module", "Status", "Summary", "Human Sign-Off"]
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Agent Runs", len(df_logs))
    c2.metric("Compliance Audits", len(df_logs[df_logs["Module"] == "Compliance"]) if not df_logs.empty else 0)
    c3.metric("Validated FHIR Exports", len(df_logs[df_logs["Status"] == "VALID"]) if not df_logs.empty else 0)
    c4.metric(
        "High-Severity Safety Alerts",
        len(df_logs[df_logs["Status"] == "HIGH_ALERT"]) if not df_logs.empty else 0,
    )

    st.divider()
    st.subheader("Systematic Trial Workflow")
    w1, w2, w3, w4 = st.columns(4)
    w1.info("**Step 1: Compliance**\n\nAudit protocols against AYUSH GCP & ICMR rules.")
    w2.info("**Step 2: Standardization**\n\nDual-code Ayurveda terms to FHIR R5 & CDISC SDTM.")
    w3.info("**Step 3: Safety**\n\nDetect herb-drug interactions & require clinician sign-off.")
    w4.info("**Step 4: Reports & Copilot**\n\nExport regulatory reports & query live trial data.")

    st.subheader("Recent Trial Activity")
    if df_logs.empty:
        st.caption("No trial activity recorded yet. Start with Step 1 in the left sidebar!")
    else:
        st.dataframe(df_logs.head(8), use_container_width=True, hide_index=True)


# --- PAGE 2: PROTOCOL COMPLIANCE ---
elif page == "📋 1. Protocol Compliance":
    st.title("📋 Step 1: AYUSH GCP Protocol Compliance Auditor")
    st.caption("Upload a protocol PDF/TXT or paste text below to audit against AYUSH GCP clauses.")

    uploaded_file = st.file_uploader("Upload Trial Protocol (PDF or TXT)", type=["pdf", "txt"])
    default_protocol = (
        "Trial Title: Efficacy of Gudmar in Madhumeha (Type 2 Diabetes, ICD-11 5A11). "
        "Written informed consent is collected before enrollment. "
        "IEC approval and CTRI registration are complete. "
        "Note: Patients will be given generic Gudmar powder from a local market without batch testing."
    )

    if uploaded_file is not None:
        if uploaded_file.name.endswith(".pdf"):
            reader = PdfReader(uploaded_file)
            default_protocol = "\n".join(p.extract_text() or "" for p in reader.pages)
        else:
            default_protocol = uploaded_file.read().decode("utf-8")

    protocol_text = st.text_area("Protocol Text", value=default_protocol, height=180)

    if st.button("Run Compliance Audit", type="primary"):
        with st.spinner("Compliance Agent is auditing against AYUSH GCP rules..."):
            res = trial_graph.invoke({"task_type": "compliance", "input_text": protocol_text})["result"]

        status = res.get("overall_status", "FAIL")
        violations = res.get("violations", [])
        log_event(
            trial_id=trial_id,
            module="Compliance",
            status=status,
            summary=f"{len(violations)} violation(s) found",
            raw_data=res,
        )

        if status == "PASS":
            st.success("✅ PROTOCOL PASSED ALL AYUSH GCP CHECKS")
        else:
            st.error(f"❌ PROTOCOL FAILED — {len(violations)} Violation(s) Detected")

        if violations:
            st.subheader("Required Remediations")
            st.dataframe(pd.DataFrame(violations), use_container_width=True, hide_index=True)

        if res.get("passed_clauses"):
            st.subheader("Satisfied Clauses")
            st.write(", ".join(f"`{c}`" for c in res["passed_clauses"]))


# --- PAGE 3: FHIR & CDISC MAPPING ---
elif page == "🏥 2. FHIR & CDISC Mapping":
    st.title("🏥 Step 2: Dual-Coded HL7 FHIR R5 & CDISC SDTM Mapper")
    st.caption("Translates unstructured Ayurveda clinical notes into validated global clinical standards.")

    note_map = st.text_area(
        "Clinician Visit Note",
        value=(
            "Patient AYUR-101, 52-year-old female, diagnosed with Madhumeha (Type 2 Diabetes). "
            "Prescribed Gudmar 500mg twice daily alongside Metformin 500mg. "
            "Patient reported mild dizziness after 3 days."
        ),
        height=150,
    )

    if st.button("Map & Validate Record", type="primary"):
        with st.spinner("Mapping Agent is running dual coding & FHIR R5 validation..."):
            res = trial_graph.invoke({"task_type": "mapping", "input_text": note_map})["result"]

        status = res.get("status", "NEEDS_HUMAN_REVIEW")
        log_event(
            trial_id=trial_id,
            module="FHIR/CDISC Mapping",
            status=status,
            summary=f"FHIR R5 {status} in {res.get('attempts', 1)} attempt(s)",
            raw_data=res,
        )

        if status == "VALID":
            st.success(f"✅ Valid HL7 FHIR R5 Bundle generated in {res['attempts']} attempt(s)!")

            if res.get("matched_codes"):
                st.subheader("Matched NAMASTE & WHO ICD-11 Codes")
                st.dataframe(pd.DataFrame(res["matched_codes"]), use_container_width=True, hide_index=True)

            st.subheader("CDISC SDTM Domain Exports")
            sdtm = res.get("sdtm_records", {})
            t1, t2, t3 = st.tabs(["DM (Demographics)", "CM (Concomitant Herbs/Drugs)", "AE (Adverse Events)"])
            with t1:
                st.dataframe(pd.DataFrame(sdtm.get("DM", [])), use_container_width=True, hide_index=True)
            with t2:
                st.dataframe(pd.DataFrame(sdtm.get("CM", [])), use_container_width=True, hide_index=True)
            with t3:
                st.dataframe(pd.DataFrame(sdtm.get("AE", [])), use_container_width=True, hide_index=True)

            with st.expander("View Validated HL7 FHIR R5 JSON"):
                st.json(res["fhir_bundle"])

            st.download_button(
                "⬇️ Download Validated FHIR R5 JSON",
                data=json.dumps(res["fhir_bundle"], indent=2),
                file_name="ayurveda_fhir_r5_bundle.json",
                mime="application/json",
            )
        else:
            st.warning("⚠️ Schema validation failed after 3 retries — Escalated to Human Review.")
            st.json(res)


# --- PAGE 4: SAFETY & PHARMACOVIGILANCE ---
elif page == "🚨 3. Safety & Pharmacovigilance":
    st.title("🚨 Step 3: Safety Monitor & Herb-Drug Interaction Gate")
    st.caption("Extracts adverse events, checks herb-drug interactions, and enforces Human-in-the-Loop sign-off.")

    note_safety = st.text_area(
        "Patient Adverse Event / Visit Note",
        value=(
            "Patient AYUR-101 taking Gudmar 500mg alongside Metformin 500mg "
            "reported dizziness and sweating (possible hypoglycemia) after 3 days."
        ),
        height=150,
    )

    if st.button("Run Safety Analysis", type="primary"):
        with st.spinner("Safety Agent is analyzing interactions and drafting narrative..."):
            st.session_state["safety_res"] = trial_graph.invoke(
                {"task_type": "safety", "input_text": note_safety}
            )["result"]

    if "safety_res" in st.session_state:
        res = st.session_state["safety_res"]
        needs_human = res.get("requires_human_review", False)

        if needs_human:
            st.error("🚨 HIGH-SEVERITY HERB-DRUG INTERACTION DETECTED — Clinician Sign-Off Required")
        else:
            st.success("✅ No High-Severity Interactions Detected")

        st.subheader("Regulatory Safety Summary")
        st.info(res.get("safety_summary", ""))
        st.markdown(f"**Recommended Action:** {res.get('recommended_action', '')}")

        if res.get("interaction_alerts"):
            st.subheader("Detected Herb-Drug Interactions")
            st.dataframe(pd.DataFrame(res["interaction_alerts"]), use_container_width=True, hide_index=True)

        if res.get("adverse_events"):
            st.subheader("Extracted Adverse Events")
            st.dataframe(pd.DataFrame(res["adverse_events"]), use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("👩‍⚕️ Human-in-the-Loop (HITL) Investigator Sign-Off")
        with st.form("hitl_form"):
            investigator = st.text_input("Principal Investigator Name", value="Dr. A. Sharma")
            decision = st.selectbox(
                "Clinical Decision",
                [
                    "APPROVED — Continue with Monitoring",
                    "HOLD — Pause Intervention",
                    "ESCALATE — Report SAE to Ethics Committee",
                ],
            )
            submitted = st.form_submit_button("Commit Sign-Off to Audit Trail")
            if submitted:
                log_event(
                    trial_id=trial_id,
                    module="Safety & HITL",
                    status="HIGH_ALERT" if needs_human else "CLEARED",
                    summary=res.get("safety_summary", "")[:120],
                    raw_data=res,
                    human_signoff=f"{investigator}: {decision}",
                )
                st.success("✅ Clinician sign-off permanently recorded in the GxP Audit Trail!")


# --- PAGE 5: GxP AUDIT TRAIL ---
elif page == "📜 4. GxP Audit Trail":
    st.title("📜 Step 4: Regulatory GxP Audit Trail")
    st.caption("Immutable log of all AI agent decisions, schema validations, and clinician sign-offs.")

    logs = fetch_logs()
    if not logs:
        st.info("No audit records yet. Run any agent in Steps 1–3 to populate the trail.")
    else:
        df_logs = pd.DataFrame(
            logs, columns=["ID", "Timestamp", "Trial ID", "Module", "Status", "Summary", "Human Sign-Off"]
        )
        st.dataframe(df_logs, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Export Full Audit Trail (CSV)",
            data=df_logs.to_csv(index=False),
            file_name="ayur_ctms_audit_trail.csv",
            mime="text/csv",
        )


# --- PAGE 6: EXECUTIVE REPORTS ---
elif page == "📑 5. Executive Reports":
    st.title("📑 Step 5: Automated Regulatory & Safety Reports")
    st.caption(f"Compiles all Compliance, FHIR/CDISC, and Safety logs for `{trial_id}` into a formal report.")

    if st.button("✨ Generate Executive Trial Report", type="primary"):
        with st.spinner("AI Medical Writer is compiling your clinical trial report..."):
            st.session_state["exec_report"] = generate_executive_report(trial_id)

    if "exec_report" in st.session_state:
        report_md = st.session_state["exec_report"]
        st.markdown(report_md)
        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                "⬇️ Download Report (Markdown .md)",
                data=report_md,
                file_name=f"trial_report_{trial_id.split()[0]}.md",
                mime="text/markdown",
            )
        with col2:
            html_report = f"""
            <html><head><style>
            body {{ font-family: Arial, sans-serif; max-width: 850px; margin: 40px auto; line-height: 1.6; }}
            h1, h2 {{ color: #1b4332; }}
            </style></head><body><pre style="white-space: pre-wrap; font-family: Arial;">{report_md}</pre></body></html>
            """
            st.download_button(
                "⬇️ Download Printable Report (HTML / Print to PDF)",
                data=html_report,
                file_name=f"trial_report_{trial_id.split()[0]}.html",
                mime="text/html",
            )


# --- PAGE 7: RESEARCHER AI COPILOT ---
elif page == "💬 6. Researcher AI Copilot":
    st.title("💬 Researcher AI Copilot")
    st.caption(f"Ask anything about `{trial_id}`, AYUSH GCP clauses, NAMASTE/ICD-11 codes, or herb-drug safety.")

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": "Namaste! I am your Ayur-CTMS Research Copilot. Ask me about your active trial's compliance status, ICD-11 TM2 codes, or herb-drug interactions.",
            }
        ]

    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if user_prompt := st.chat_input("Ask a research question (e.g., 'What is the ICD-11 code for Madhumeha?' or 'Summarize our open safety alerts')"):
        st.session_state.chat_messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                reply = chat_with_copilot(trial_id, user_prompt, st.session_state.chat_messages)
            st.markdown(reply)

        st.session_state.chat_messages.append({"role": "assistant", "content": reply})