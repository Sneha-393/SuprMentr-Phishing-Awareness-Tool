import streamlit as st
import joblib
import requests
import pandas as pd
from custom_components import *

# =====================================================
# PHISHGUARD ULTIMATE - Detection + Awareness Dashboard
# =====================================================

# Load ML Models
@st.cache_resource
def load_models():
    model = joblib.load('phishing_model.pkl')
    vectorizer = joblib.load('tfidf_vectorizer.pkl')
    return model, vectorizer

model, vectorizer = load_models()

# Flask API Base URL
API_URL = "http://localhost:5000"

# Page Config + Theme
st.set_page_config(
    page_title="PhishGuard Ultimate", 
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Theme
init_phishguard_theme()

# =====================================================
# SIDEBAR - Navigation & Stats
# =====================================================
with st.sidebar:
    st.markdown("# 🛡️ **PhishGuard**")
    st.markdown("### Ultimate Phishing Protection")
    
    # API Stats
    try:
        stats = requests.get(f"{API_URL}/stats").json()
        col1, col2, col3 = st.columns(3)
        with col1: st.metric("Scans", stats.get("total", 0))
        with col2: st.metric("🟢 Safe", stats.get("safe", 0))
        with col3: st.metric("🔴 Phishing", stats.get("phishing", 0))
    except:
        st.info("🔌 Start Flask API: `python flask_api.py`")
    
    st.markdown("---")
    api_status = "🟢 Online" if requests.get(f"{API_URL}/stats", timeout=2).status_code == 200 else "🔴 Offline"
    st.caption(f"**API:** {api_status}")

# =====================================================
# MAIN DASHBOARD - 4 Tabs
# =====================================================
tab1, tab2, tab3 = st.tabs(["🛡️ Detector", "🎓 Learn & Test", "🔧 Tools"])

with tab1:
    st.header("🔍 Real-time Phishing Detector")
    
    # Enhanced Input
    col1, col2 = st.columns([3, 1])
    with col1:
        user_input = st.text_area(
            "📝 Enter message/email to analyze:", 
            height=120,
            help="Paste suspicious emails, SMS, or chat messages"
        )
    with col2:
        example_btn = st.button("💡 Example Phishing")
        if example_btn:
            st.text_area("", value="URGENT: Your account will be SUSPENDED in 24hrs! Verify now: http://bit.ly/verify-acct", key="example")
    
    if st.button("🚀 **ANALYZE**", type="primary", use_container_width=True):
        if user_input.strip():
            with st.spinner("🔬 Analyzing with AI model..."):
                # ML Prediction
                input_vectorized = vectorizer.transform([user_input])
                prediction = model.predict(input_vectorized)[0]
                probability = model.predict_proba(input_vectorized)[0].max()
                
                # Record to API
                try:
                    requests.post(f"{API_URL}/detection", json={"is_phishing": bool(prediction)})
                except:
                    pass
                
                # Results Layout
                col1, col2 = st.columns([1, 3])
                with col1:
                    risk_gauge(int(probability * 100), "Risk Score")
                    st.caption("0–30 Safe  •  31–60 Suspicious  •  61–100 High Risk")
                
                with col2:
                    risk_level = "🟢 Safe" if prediction == 0 else "🟡 Suspicious" if probability < 0.7 else "🔴 **DANGEROUS**"
                    st.markdown(f"### **{risk_level}**")
                    st.caption(f"**Confidence:** {probability:.1%}")
                    
                    if prediction == 1:
                        st.error("⚠️ **PHISHING DETECTED** - Do NOT click links!")
                        glass_card("🛡️ Action Required", """
                        - ❌ Don't click **ANY** links
                        - ❌ Don't share personal info  
                        - ✅ Report to authorities
                        - ✅ Verify through official app/website
                        """)
                    else:
                        st.success("✅ Message appears legitimate")
            
            # Keywords Analysis  
            st.subheader("📊 Key Indicators")
            suspicious_words = ["urgent", "verify", "account", "suspended", "click"]
            found = [w for w in suspicious_words if w in user_input.lower()]
            if found:
                st.warning(f"Found suspicious keywords: **{', '.join(found)}**")
            else:
                st.success("No common phishing keywords detected")
        
        else:
            st.warning("📝 Please enter a message to analyze")

with tab2:
    st.header("🎓 Learn & Test - Interactive Awareness")
    from custom_components import learn_quiz_combined
    learn_quiz_combined()

with tab3:
    st.header("🔧 Interactive Security Tools")
    
    # Tool Tabs
    tool1, tool2 = st.tabs(["🔐 Password", "✅ Checklist"])
    
    with tool1:
        from custom_components import password_analyzer  
        password_analyzer()
    
    with tool2:
        st.subheader("📋 Security Checklist")
        checklist_items = [
            "2FA enabled on email/banking",
            "Password manager in use", 
            "Software auto-updates enabled",
            "Never click unsolicited links"
        ]
        
        score = 0
        for item in checklist_items:
            col1, col2 = st.columns([4, 1])
            with col1: st.write(item)
            with col2:
                if st.checkbox("", key=item):
                    score += 1
        
        st.metric("Your Score", f"{score}/{len(checklist_items)}")
        pct = (score/len(checklist_items))*100
        st.caption(f"**Safety Level:** {'🟢 Excellent' if pct >= 75 else '🟡 Good' if pct >= 50 else '🔴 Needs Work'}")



# =====================================================
# FOOTER
# =====================================================
st.markdown("---")
st.subheader("💬 Feedback")
st.caption("Share quick feedback about the app. The stats button below counts the submissions stored in the Flask API memory.")
feedback_col1, feedback_col2 = st.columns([1, 2])
with feedback_col1:
    helpful_value = st.radio("Was this app helpful?", ["yes", "no"], horizontal=True, key="feedback_helpful")
with feedback_col2:
    feedback_note = st.text_area("Optional note", placeholder="What worked well? What should improve?", key="feedback_note")
if st.button("📨 Submit Feedback", use_container_width=True):
    try:
        response = requests.post(
            f"{API_URL}/feedback",
            json={"helpful": helpful_value, "note": feedback_note.strip()},
            timeout=5,
        )
        if response.ok:
            st.success("✅ Feedback submitted successfully")
        else:
            st.error("Could not save feedback right now")
    except:
        st.error("API offline")

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("[🐛 Report Bug](https://github.com)")
with col2:
    if st.button("📊 View Feedback Stats"):
        try:
            fb_stats = requests.get(f"{API_URL}/feedback_stats").json()
            st.metric("Feedback", fb_stats["total"])
            st.caption(f"Helpful: {fb_stats['helpful_rate']}%")
        except:
            st.error("API offline")
with col3:
    st.caption("🛡️ PhishGuard")

st.markdown("**Made to contribute in cybersecurity**")

