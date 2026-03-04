"""Streamlit frontend for the Contract Playbook Enforcement Engine."""

import streamlit as st
import httpx

API_BASE = "http://localhost:8000/api/v1"

st.set_page_config(
    page_title="Contract Playbook Engine",
    page_icon="📋",
    layout="wide",
)

# --- Custom CSS ---
st.markdown("""
<style>
    .risk-green { color: #155724; background: #d4edda; padding: 4px 12px; border-radius: 12px; font-weight: 600; }
    .risk-yellow { color: #856404; background: #fff3cd; padding: 4px 12px; border-radius: 12px; font-weight: 600; }
    .risk-red { color: #721c24; background: #f8d7da; padding: 4px 12px; border-radius: 12px; font-weight: 600; }
    .tag-redline { color: #721c24; background: #f8d7da; padding: 2px 8px; border-radius: 4px; font-size: 12px; font-weight: 600; }
    .tag-escalate { color: #004085; background: #cce5ff; padding: 2px 8px; border-radius: 4px; font-size: 12px; font-weight: 600; }
</style>
""", unsafe_allow_html=True)


def risk_badge(tier: str) -> str:
    return f'<span class="risk-{tier}">{tier.upper()}</span>'


def _api_headers() -> dict:
    headers = {}
    if st.session_state.get("api_key"):
        headers["X-Api-Key"] = st.session_state["api_key"]
    return headers


# --- Sidebar ---
with st.sidebar:
    st.title("Settings")

    api_key = st.text_input(
        "Anthropic API Key",
        type="password",
        value=st.session_state.get("api_key", ""),
        help="Your API key is stored in session memory only and never saved to disk.",
    )
    st.session_state["api_key"] = api_key

    if api_key:
        st.success("API key set")
    else:
        st.warning("Enter your Anthropic API key to enable analysis")

    st.divider()
    st.markdown("**About**")
    st.markdown(
        "This tool reviews incoming contracts against your negotiation playbook, "
        "flags deviations, suggests fallback clauses, and generates risk-tiered reports."
    )
    st.markdown("---")
    st.caption("Contract Playbook Enforcement Engine v0.1.0")


# --- Main Content ---
st.title("Contract Playbook Enforcement Engine")

tab_analyze, tab_playbooks, tab_history = st.tabs(["Analyze Contract", "Playbooks", "History"])


# ===================== TAB 1: Analyze Contract =====================
with tab_analyze:
    st.header("Analyze a Contract")

    # Step 1: Select playbook
    st.subheader("Step 1: Select Playbook")
    try:
        playbooks_resp = httpx.get(f"{API_BASE}/playbooks/", timeout=10)
        playbooks_resp.raise_for_status()
        playbooks = playbooks_resp.json()
    except Exception:
        playbooks = []
        st.error("Could not connect to the API. Make sure the backend is running on port 8000.")

    if playbooks:
        playbook_options = {f"{p['name']} ({p['contract_type']})": p["id"] for p in playbooks}
        selected_playbook_name = st.selectbox("Choose a playbook:", list(playbook_options.keys()))
        selected_playbook_id = playbook_options[selected_playbook_name]
    else:
        selected_playbook_id = None
        if not st.session_state.get("_api_error_shown"):
            st.info("No playbooks found. Create one in the Playbooks tab or start the API to load sample playbooks.")

    # Step 2: Upload contract
    st.subheader("Step 2: Upload Contract")
    uploaded_file = st.file_uploader(
        "Upload a .docx contract",
        type=["docx"],
        help="Only Word documents (.docx) are supported.",
    )

    # Step 3: Analyze
    st.subheader("Step 3: Run Analysis")

    can_analyze = bool(api_key and selected_playbook_id and uploaded_file)

    if not api_key:
        st.info("Enter your Anthropic API key in the sidebar to enable analysis.")

    if st.button("Analyze Contract", disabled=not can_analyze, type="primary"):
        with st.spinner("Uploading contract..."):
            try:
                upload_resp = httpx.post(
                    f"{API_BASE}/contracts/upload",
                    files={"file": (uploaded_file.name, uploaded_file.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
                    timeout=30,
                )
                upload_resp.raise_for_status()
                contract_id = upload_resp.json()["id"]
                st.success(f"Contract uploaded (ID: {contract_id})")
            except httpx.HTTPStatusError as e:
                st.error(f"Upload failed: {e.response.json().get('detail', str(e))}")
                st.stop()
            except Exception as e:
                st.error(f"Upload failed: {e}")
                st.stop()

        with st.spinner("Extracting clauses from contract (this may take a minute)..."):
            try:
                extract_resp = httpx.post(
                    f"{API_BASE}/contracts/{contract_id}/extract",
                    headers=_api_headers(),
                    timeout=180,
                )
                extract_resp.raise_for_status()
                extract_data = extract_resp.json()
                st.success(f"Extracted {extract_data['clauses_extracted']} clauses")
            except httpx.HTTPStatusError as e:
                st.error(f"Clause extraction failed: {e.response.json().get('detail', str(e))}")
                st.stop()
            except Exception as e:
                st.error(f"Clause extraction failed: {e}")
                st.stop()

        with st.spinner("Analyzing clauses against playbook (this may take a few minutes)..."):
            try:
                analysis_resp = httpx.post(
                    f"{API_BASE}/analyses/",
                    json={"contract_id": contract_id, "playbook_id": selected_playbook_id},
                    headers=_api_headers(),
                    timeout=600,
                )
                analysis_resp.raise_for_status()
                analysis_data = analysis_resp.json()
                st.session_state["latest_analysis"] = analysis_data
                st.success("Analysis complete!")
            except httpx.HTTPStatusError as e:
                st.error(f"Analysis failed: {e.response.json().get('detail', str(e))}")
                st.stop()
            except Exception as e:
                st.error(f"Analysis failed: {e}")
                st.stop()

    # Display results
    if "latest_analysis" in st.session_state:
        analysis = st.session_state["latest_analysis"]
        st.divider()
        st.subheader("Results")

        # Overall risk
        tier = analysis["overall_risk_tier"]
        st.markdown(f"**Overall Risk:** {risk_badge(tier)}", unsafe_allow_html=True)
        st.markdown(f"**Summary:** {analysis['summary']}")

        # Deviation table
        st.subheader("Deviation Overview")
        for d in analysis["deviations"]:
            clause_name = d["clause_type"].replace("_", " ").title()
            col1, col2, col3 = st.columns([2, 1, 4])
            with col1:
                st.markdown(f"**{clause_name}**")
            with col2:
                st.markdown(risk_badge(d["risk_tier"]), unsafe_allow_html=True)
            with col3:
                flags = ""
                if d["is_red_line_violation"]:
                    flags += ' <span class="tag-redline">RED LINE</span>'
                if d["requires_escalation"]:
                    flags += ' <span class="tag-escalate">ESCALATE</span>'
                st.markdown(d["deviation_summary"] + flags, unsafe_allow_html=True)

        # Expandable details
        st.subheader("Detailed Analysis")
        for d in analysis["deviations"]:
            clause_name = d["clause_type"].replace("_", " ").title()
            tier_emoji = {"green": "🟢", "yellow": "🟡", "red": "🔴"}.get(d["risk_tier"], "⚪")

            with st.expander(f"{tier_emoji} {clause_name} — {d['risk_tier'].upper()}"):
                st.markdown(f"**Contract Says:** {d['contract_position']}")
                st.markdown(f"**Playbook Requires:** {d['playbook_position']}")
                if d["suggested_fallback"]:
                    st.success(f"**Suggested Fallback:** {d['suggested_fallback']}")
                st.info(f"**Analysis:** {d['reasoning']}")
                if d["is_red_line_violation"]:
                    st.error("RED LINE VIOLATION")
                if d["requires_escalation"]:
                    st.warning("ESCALATION REQUIRED")

        # Download buttons
        st.subheader("Download Report")
        col1, col2 = st.columns(2)
        analysis_id = analysis["id"]

        with col1:
            try:
                html_resp = httpx.get(f"{API_BASE}/reports/{analysis_id}/html", timeout=30)
                html_resp.raise_for_status()
                st.download_button(
                    "Download HTML Report",
                    data=html_resp.text,
                    file_name=f"deviation_report_{analysis_id}.html",
                    mime="text/html",
                )
            except Exception:
                st.error("Could not generate HTML report")

        with col2:
            try:
                docx_resp = httpx.get(f"{API_BASE}/reports/{analysis_id}/docx", timeout=30)
                docx_resp.raise_for_status()
                st.download_button(
                    "Download Word Report",
                    data=docx_resp.content,
                    file_name=f"deviation_report_{analysis_id}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            except Exception:
                st.error("Could not generate Word report")


# ===================== TAB 2: Playbooks =====================
with tab_playbooks:
    st.header("Playbook Management")

    try:
        playbooks_resp = httpx.get(f"{API_BASE}/playbooks/", timeout=10)
        playbooks_resp.raise_for_status()
        playbooks_list = playbooks_resp.json()
    except Exception:
        playbooks_list = []
        st.error("Could not connect to the API.")

    if playbooks_list:
        for pb in playbooks_list:
            with st.expander(f"{pb['name']} ({pb['contract_type']})"):
                st.markdown(f"**Description:** {pb['description']}")
                st.markdown(f"**Created:** {pb['created_at']}")

                # Fetch full playbook with entries
                try:
                    detail_resp = httpx.get(f"{API_BASE}/playbooks/{pb['id']}", timeout=10)
                    detail_resp.raise_for_status()
                    detail = detail_resp.json()

                    if detail.get("entries"):
                        st.markdown(f"**Clause Types:** {len(detail['entries'])}")
                        for entry in detail["entries"]:
                            st.markdown(f"- **{entry['clause_display_name']}** (`{entry['clause_type']}`)")
                except Exception:
                    st.warning("Could not load playbook details")
    else:
        st.info("No playbooks found. Start the API to auto-load sample playbooks.")

    # Upload new playbook
    st.subheader("Upload New Playbook")
    st.markdown("Upload a playbook JSON file to add a new playbook profile.")

    playbook_file = st.file_uploader(
        "Upload playbook JSON",
        type=["json"],
        help="JSON file with playbook data (name, description, contract_type, entries).",
    )

    if playbook_file and st.button("Upload Playbook"):
        import json
        try:
            data = json.loads(playbook_file.read())
            resp = httpx.post(f"{API_BASE}/playbooks/", json=data, timeout=30)
            resp.raise_for_status()
            st.success(f"Playbook '{data.get('name', 'Unknown')}' created successfully!")
            st.rerun()
        except json.JSONDecodeError:
            st.error("Invalid JSON file")
        except httpx.HTTPStatusError as e:
            st.error(f"Upload failed: {e.response.json().get('detail', str(e))}")
        except Exception as e:
            st.error(f"Upload failed: {e}")


# ===================== TAB 3: History =====================
with tab_history:
    st.header("Analysis History")

    try:
        analyses_resp = httpx.get(f"{API_BASE}/analyses/", timeout=10)
        analyses_resp.raise_for_status()
        analyses_list = analyses_resp.json()
    except Exception:
        analyses_list = []
        st.error("Could not connect to the API.")

    if analyses_list:
        for a in analyses_list:
            tier = a.get("overall_risk_tier", "")
            tier_emoji = {"green": "🟢", "yellow": "🟡", "red": "🔴"}.get(tier, "⚪")
            status = a.get("status", "unknown")
            created = a.get("created_at", "")[:16]

            col1, col2, col3, col4 = st.columns([1, 2, 2, 2])
            with col1:
                st.markdown(f"{tier_emoji} **{tier.upper()}**" if tier else f"**{status}**")
            with col2:
                st.markdown(f"Analysis #{a['id']}")
            with col3:
                st.markdown(f"Contract #{a['contract_id']}")
            with col4:
                st.markdown(f"{created}")

            if status == "complete":
                with st.expander(f"View Analysis #{a['id']}"):
                    try:
                        detail_resp = httpx.get(f"{API_BASE}/analyses/{a['id']}", timeout=10)
                        detail_resp.raise_for_status()
                        detail = detail_resp.json()

                        st.markdown(f"**Summary:** {detail.get('summary', '')}")

                        for d in detail.get("deviations", []):
                            clause_name = d["clause_type"].replace("_", " ").title()
                            risk = d["risk_tier"]
                            st.markdown(
                                f"- {risk_badge(risk)} **{clause_name}**: {d['deviation_summary']}",
                                unsafe_allow_html=True,
                            )

                        # Download buttons
                        c1, c2 = st.columns(2)
                        with c1:
                            html_resp = httpx.get(f"{API_BASE}/reports/{a['id']}/html", timeout=30)
                            if html_resp.status_code == 200:
                                st.download_button(
                                    "HTML Report",
                                    data=html_resp.text,
                                    file_name=f"deviation_report_{a['id']}.html",
                                    mime="text/html",
                                    key=f"html_{a['id']}",
                                )
                        with c2:
                            docx_resp = httpx.get(f"{API_BASE}/reports/{a['id']}/docx", timeout=30)
                            if docx_resp.status_code == 200:
                                st.download_button(
                                    "Word Report",
                                    data=docx_resp.content,
                                    file_name=f"deviation_report_{a['id']}.docx",
                                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                    key=f"docx_{a['id']}",
                                )
                    except Exception:
                        st.warning("Could not load analysis details")
    else:
        st.info("No analyses yet. Upload and analyze a contract to see results here.")
