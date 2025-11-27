import streamlit as st
import requests, os, json
from dotenv import load_dotenv
from components.navbar import show_navbar
from components.sidebar import show_sidebar
from components.charts import bar_severity, line_daily, pie_categories, heatmap_matrix

load_dotenv()

API_BASE = os.getenv("API_BASE", "http://localhost:8000")

st.set_page_config(layout="wide", page_title="CTI Dashboard")
show_navbar("CTI Platform")
page = show_sidebar()

# ===========================
# SESSION TOKEN
# ===========================
if "token" not in st.session_state:
    st.session_state.token = None


# ===========================
# 1. HOME PAGE
# ===========================
if page == "Home":
    st.header("Welcome to CTI Platform")
    st.write("Platform untuk mengumpulkan, menganalisis, dan melaporkan ancaman siber dari OSINT.")


# ===========================
# 2. DASHBOARD PAGE
# ===========================
if page == "Dashboard":
    st.header("Threat Analysis Dashboard")

    if st.session_state.token is None:
        st.warning("Please login under Settings first.")

    else:
        col1, col2 = st.columns([2,1])

        with col1:
            ip = st.text_input("Analyze IP address", placeholder="e.g. 8.8.8.8")

            if st.button("Analyze"):
                headers = {"Authorization": f"Bearer {st.session_state.token}"}

                r = requests.get(
                    f"{API_BASE}/analyze/ip/{ip}",
                    headers=headers,
                    timeout=30
                )

                if r.status_code == 200:
                    data = r.json()
                    st.subheader("Raw Results")
                    st.json(data)

                    # Extract metrics
                    abuse_score = data.get("abuse", {}).get("data", {}).get("abuseConfidenceScore", 0)
                    vt_rep = data.get("virustotal", {}).get("data", {}).get("attributes", {}).get("reputation", 0)
                    pulses = len(data.get("otx", {}).get("pulse_info", {}).get("pulses", []))

                    st.metric("Abuse Confidence", abuse_score)
                    st.metric("VT Reputation", vt_rep)
                    st.metric("OTX Pulses", pulses)

                    # Charts
                    scores = {
                        "AbuseIPDB": abuse_score,
                        "VirusTotal": vt_rep,
                        "AlienVault": pulses
                    }
                    st.plotly_chart(bar_severity(scores), use_container_width=True)

                    daily = {"2025-11-20":5, "2025-11-21":8, "2025-11-22":3}
                    st.plotly_chart(line_daily(daily), use_container_width=True)

                    categories = {"malware":5, "phishing":3, "c2":2}
                    st.plotly_chart(pie_categories(categories), use_container_width=True)

                    import pandas as pd
                    pivot = pd.DataFrame([[1,2,3],[4,5,6]], columns=["malware","phishing","c2"])
                    st.plotly_chart(heatmap_matrix(pivot), use_container_width=True)

                else:
                    st.error("Analysis failed: " + r.text)


# ===========================
# 3. REPORT GENERATOR
# ===========================
if page == "Reports":
    st.header("Generate Report")

    if st.session_state.token is None:
        st.warning("Please login under Settings first.")

    else:
        title = st.text_input("Report Title", "CTI Report")
        raw = st.text_area("Paste analysis JSON here", height=200)

        if st.button("Generate"):
            try:
                body = json.loads(raw)
            except:
                st.error("Invalid JSON")
                body = None

            if body:
                headers = {"Authorization": f"Bearer {st.session_state.token}"}

                r = requests.post(
                    f"{API_BASE}/generate-report",
                    headers=headers,
                    params={"title": title},
                    json=body
                )

                if r.status_code == 200:
                    resp = r.json()
                    st.success("Report generated")

                    st.download_button(
                        "Download DOCX",
                        data=open(resp["docx"], "rb"),
                        file_name=os.path.basename(resp["docx"])
                    )

                    st.download_button(
                        "Download PDF",
                        data=open(resp["pdf"], "rb"),
                        file_name=os.path.basename(resp["pdf"])
                    )

                else:
                    st.error("Generate failed: " + r.text)


# ===========================
# 4. SETTINGS PAGE (LOGIN)
# ===========================
if page == "Settings":
    st.header("Settings & Authentication")

    if st.session_state.token is None:
        st.subheader("Simulate Google Login (development)")

        google_id = st.text_input("Google ID (test)")
        email = st.text_input("Email")
        name = st.text_input("Name")
        picture = st.text_input("Picture URL")

        if st.button("Login (simulate)"):

            payload = {
                "google_id": google_id,
                "email": email,
                "name": name,
                "picture": picture
            }

            r = requests.post(f"{API_BASE}/auth/google", json=payload)

            if r.status_code == 200:
                # GUNAKAN ACCESS TOKEN UNTUK AUTHENTICATED REQUEST
                st.session_state.token = r.json()["access_token"]

                st.success("Logged in")

            else:
                st.error("Login failed")

    else:
        st.write("Logged in")

        if st.button("Logout"):
            st.session_state.token = None
            st.experimental_rerun()
