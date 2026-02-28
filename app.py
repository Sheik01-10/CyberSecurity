import streamlit as st
from modules.scanner import scan_host, quick_host_summary
from modules.password import check_password_strength
from modules.ai_mentor import answer_question
from modules.phishing import get_phishing_template
import plotly.graph_objects as go
import concurrent.futures

# ---------------------------
# Streamlit Config
# ---------------------------
st.set_page_config(page_title="CyberShield", layout="centered")
st.title("🛡 CyberShield — Security Training & Vulnerability Scanner")

menu = st.sidebar.selectbox(
    "Module",
    ["Dashboard", "Vulnerability Scanner", "Password Check", "Phishing Simulator", "AI Mentor"]
)

# keep a persistent executor so it survives reruns
if "mentor_executor" not in st.session_state:
    st.session_state["mentor_executor"] = concurrent.futures.ThreadPoolExecutor(max_workers=2)

# ---------------------------
# Helper: Score computation
# ---------------------------
def compute_score(pwd_score, risky_count):
    pwd_component = (pwd_score or 0) * 6  # score 0-4 scaled to 0-24
    vuln_component = max(0, 70 - risky_count * 10)  # risky ports reduce score
    return min(100, pwd_component + vuln_component)

# ---------------------------
# Dashboard
# ---------------------------
if menu == "Dashboard":
    st.header("Your CyberShield Score")

    pwd_score = st.session_state.get("pwd_score", None)
    risky_count = st.session_state.get("risky_count", None)

    if pwd_score is None or risky_count is None:
        st.info("⚠️ Run the Vulnerability Scanner and Password Check to generate your personalized score.")
    else:
        score = compute_score(pwd_score, risky_count)
        st.metric("CyberShield Score", f"{score}/100")

        if score < 50:
            st.warning("⚠️ Your security posture is weak. Improve your password & close risky services.")
        elif score < 80:
            st.info("🟡 Moderate security. Some improvements needed.")
        else:
            st.success("✅ Strong security posture. Keep it up!")

# ---------------------------
# Vulnerability Scanner
# ---------------------------
elif menu == "Vulnerability Scanner":
    st.header("Vulnerability Scanner")
    target = st.text_input("Enter IP or hostname to scan", value="127.0.0.1")

    if st.button("Scan"):
        with st.spinner("🔍 Scanning (requires nmap installed)..."):
            results = scan_host(target)

        if results and isinstance(results, list) and len(results) > 0 and "error" in results[0]:
            st.error(results[0]["error"])
        else:
            st.success(f"Found {len(results)} port entries")
            summary = quick_host_summary(results)
            st.write("Summary:", summary)

            # Store risky count for dashboard
            st.session_state["risky_count"] = summary.get("risky_services_count", 0)

            if summary.get("risky_services_count", 0) > 0:
                st.warning(f"⚠️ Risky services detected: {summary['risky_services_count']}")

            st.table(results)

# ---------------------------
# Password Check
# ---------------------------
elif menu == "Password Check":
    st.header("Password Strength Checker")
    pwd = st.text_input("Enter password to check", type="password")

    if st.button("Check"):
        res = check_password_strength(pwd)
        if res.get("error"):
            st.error(res["error"])
        else:
            score = res.get("score")
            crack_times = res.get("crack_times")

            st.write("Strength Score (0-4):", score)
            st.write("Estimated crack times:", crack_times)

            # Store password score for dashboard
            st.session_state["pwd_score"] = score

            # Donut chart visualization
            fig = go.Figure(go.Pie(
                labels=["Strength", "Remaining"],
                values=[score, 4 - (score or 0)],
                hole=0.6
            ))
            fig.update_layout(showlegend=False, margin=dict(t=0, b=0, l=0, r=0), height=250)
            st.plotly_chart(fig)

# ---------------------------
# Phishing Simulator
# ---------------------------
elif menu == "Phishing Simulator":
    st.header("Phishing Awareness Simulation")
    st.markdown(get_phishing_template(), unsafe_allow_html=True)

    if st.button("I clicked the phishing link"):
        st.error("⚠️ This was a phishing simulation! Never enter credentials or click suspicious links.")
        st.write("- Check the domain carefully.")
        st.write("- Look for HTTPS and legit domain names.")
        st.write("- Never share OTP/Passwords via email.")

# ---------------------------
# AI Mentor (non-blocking)
# ---------------------------
elif menu == "AI Mentor":
    st.header("AI Security Mentor")
    q = st.text_input("Ask a security question (e.g. 'How to secure my Wi-Fi?')", key="mentor_q")
    lang = st.radio("Language", ["en", "ta"], horizontal=True, key="mentor_lang")

    if st.button("Ask"):
        if not q.strip():
            st.warning("❌ Please enter a question.")
        else:
            # Submit background task
            future = st.session_state["mentor_executor"].submit(answer_question, q, lang)
            st.session_state["mentor_future"] = future
            st.session_state["mentor_question"] = q

    future = st.session_state.get("mentor_future")
    if future:
        if future.done():
            try:
                ans = future.result(timeout=1)  # quick get; if it raises, except below
            except Exception:
                # if result retrieval fails, try without timeout
                try:
                    ans = future.result()
                except Exception as e:
                    ans = f"⚠️ Mentor error: {e}"
            st.write("### Mentor's Answer")
            st.success(ans)
            # clear future so next ask can be used
            del st.session_state["mentor_future"]
        else:
            st.info("🤖 Asking AI Mentor... (working in background)")
