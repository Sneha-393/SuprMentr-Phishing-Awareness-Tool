import streamlit as st
import requests
from datetime import datetime
import streamlit.components.v1 as components

# ============================================================
# GLASSMORPHISM CSS THEME (Extracted from demo.html)
# ============================================================
GLASS_THEME = """
<style>
    /* Root Variables - Match demo.html exactly */
    :root {
        --accent: #31e312; --accent2: #0af; --accent3: #7b61ff;
        --bg: #040810; --bg2: #070d1a; --bg3: #0a1225;
        --text: #e8eaf0; --muted: #6b7a99;
        --card-bg: rgba(255,255,255,0.04); --glass: rgba(255,255,255,0.06);
        --glass-border: rgba(255,255,255,0.10); --glow: 0 0 40px rgba(0,245,196,0.15);
        --glow-strong: 0 0 80px rgba(0,245,196,0.3);
        --font-main: 'Inter', sans-serif; --font-display: 'Space Grotesk', sans-serif;
        --radius: 20px; --transition: all 0.6s cubic-bezier(0.23,1,0.32,1);
    }

    /* Page Background */
    .stApp { background: linear-gradient(135deg, var(--bg) 0%, var(--bg2 30%) !important; }
    
    /* Glass Cards */
    .glass-card {
        background: var(--glass) !important; 
        border: 1px solid var(--glass-border) !important;
        border-radius: var(--radius) !important;
        backdrop-filter: blur(20px) !important;
        box-shadow: var(--glow) !important;
        transition: var(--transition) !important;
        margin: 1rem 0 !important;
    }
    .glass-card:hover { border-color: rgba(0,245,196,0.3) !important; transform: translateY(-8px) !important; }

    /* Quiz specific styles */
    .quiz-option {
        background: rgba(255,255,255,0.03) !important;
        border: 1px solid var(--glass-border) !important;
        border-radius: 12px !important;
        color: var(--text) !important;
        transition: all 0.3s !important;
        margin: 0.5rem 0 !important;
        padding: 1rem !important;
    }
    .quiz-option:hover { border-color: rgba(0,245,196,0.3) !important; background: rgba(0,245,196,0.05) !important; }
    .quiz-correct { border-color: var(--accent) !important; background: rgba(0,245,196,0.1) !important; }
    .quiz-wrong { border-color: #ff4646 !important; background: rgba(255,70,70,0.1) !important; }

    /* Headers */
    h1, h2, h3 { font-family: var(--font-display) !important; color: var(--text) !important; }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, var(--accent), var(--accent2)) !important;
        color: #040810 !important; border: none !important;
        border-radius: 99px !important; padding: 12px 28px !important;
        font-weight: 600 !important; transition: var(--transition) !important;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px !important; background: rgba(255,255,255,0.04) !important;
        border-radius: 12px !important; padding: 4px !important;
    }
</style>
"""

API_URL = "http://localhost:5000"

# ============================================================
# CORE COMPONENTS (Existing)
# ============================================================
def init_phishguard_theme():
    st.markdown(GLASS_THEME, unsafe_allow_html=True)
st.markdown(r'''<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">''', unsafe_allow_html=True)

def glass_card(title, content, icon="🔒"):
    st.markdown(f"""
    <div class=\"glass-card\" style=\"padding: 2rem;\">
        <div style=\"font-size: 2rem; margin-bottom: 1rem;\">{icon}</div>
        <h3 style=\"color: #e8eaf0; margin-bottom: 1rem;\">{title}</h3>
        <div style=\"color: var(--text); line-height: 1.6;\">{content}</div>
    </div>
    """, unsafe_allow_html=True)

def risk_gauge(score, label="Risk Score"):
    color = '#00f5c4' if score < 30 else '#ffb400' if score < 65 else '#ff4646'
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, rgba(0,245,196,0.1), rgba(0,170,255,0.1)); border-radius: 20px; padding: 2rem; text-align: center; border: 2px solid rgba(0,245,196,0.3);'>
        <div style='font-size: 3rem; font-weight: 800; color: {color}; margin-bottom: 1rem;'>{score}</div>
        <div style='font-size: 1.2rem; color: rgba(255,255,255,0.8);'>{label}</div>
        <div style='width: 100%; height: 20px; background: rgba(255,255,255,0.1); border-radius: 10px; overflow: hidden; margin-top: 1rem;'>
            <div style='height: 100%; width: {score}%; background: linear-gradient(90deg, #00f5c4, #ffb400, #ff4646); border-radius: 10px;'></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ============================================================
# NEW: LEARN_QUIZ_COMBINED - Awareness + Interactive Quiz
# ============================================================
def learn_quiz_combined():
    """Merged awareness + quiz component - Single guided experience"""

    def get_default_content():
        return {
            "title": "🛡️ Phishing Awareness Guide",
            "description": "Learn one simple safety tip, then test yourself right away.",
            "tips": [
                "Do not click links in unexpected emails or text messages. If it matters, open the site yourself.",
                "Check the sender name carefully. Tiny spelling changes can hide a fake address.",
                "Messages that create panic, urgency, or fear are trying to rush your decision.",
                "Two-step verification (2FA) adds a safety layer if a password is stolen.",
                "Hover over links before clicking so you can see the real web address.",
                "If something feels off, report it instead of replying or forwarding it.",
            ],
        }

    def get_default_quiz():
        return {
            "questions": [
                {
                    "id": 1,
                    "question": "A message asks you to click a link and sign in right away. What is the safest choice?",
                    "options": ["Click it now", "Open the website yourself or ignore the message", "Reply with your password"],
                    "correct": 1,
                    "explanation": "Safer choice: open the website yourself or ignore the message if you were not expecting it.",
                },
                {
                    "id": 2,
                    "question": "What is a common sign that an email address may be fake?",
                    "options": ["A tiny spelling change in the name", "A familiar logo", "A friendly greeting"],
                    "correct": 0,
                    "explanation": "Small spelling changes are a common trick used to imitate real companies.",
                },
                {
                    "id": 3,
                    "question": "Why do scam messages often say things like 'act now' or 'your account will be closed'?",
                    "options": ["To help you think clearly", "To rush you before you can check", "Because they are always true"],
                    "correct": 1,
                    "explanation": "Urgent language is meant to make you act before you verify the message.",
                },
                {
                    "id": 4,
                    "question": "What does 2FA do?",
                    "options": ["It replaces your password", "It adds an extra check to protect your account", "It makes phishing impossible"],
                    "correct": 1,
                    "explanation": "2FA adds an extra step, so stolen passwords are less useful to attackers.",
                },
                {
                    "id": 5,
                    "question": "What should you do before clicking a link?",
                    "options": ["Check where it really goes", "Trust the text shown", "Send it to everyone"],
                    "correct": 0,
                    "explanation": "Hover or preview the link so you can see the real destination first.",
                },
                {
                    "id": 6,
                    "question": "If a message feels suspicious, what is a good next step?",
                    "options": ["Report it or ask a trusted person", "Enter your details quickly", "Ignore all security advice"],
                    "correct": 0,
                    "explanation": "Reporting suspicious messages helps protect you and other people.",
                },
            ]
        }

    st.markdown(
        "<h1 style='font-size: 2.4rem; text-align: center; margin-bottom: 0.5rem;'>🎓 Learn and Test in One Place</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='text-align: center; color: rgba(255,255,255,0.75); margin-bottom: 1.5rem;'>Read a simple tip, try a question, then move to the next one. No technical background needed.</p>",
        unsafe_allow_html=True,
    )

    if 'quiz_session_started' not in st.session_state:
        st.session_state.quiz_session_started = False
        st.session_state.quiz_current = 0
        st.session_state.quiz_score = 0
        st.session_state.quiz_completed = False
        st.session_state.quiz_answers = {}
        st.session_state.quiz_feedback = None
        st.session_state.quiz_ready_for_next = False

    try:
        edu = requests.get(f'{API_URL}/education', timeout=5).json()
    except:
        edu = get_default_content()

    try:
        quiz_data = requests.get(f'{API_URL}/quiz', timeout=5).json()
        questions = quiz_data.get('questions', [])
    except:
        questions = get_default_quiz()['questions']

    if not questions:
        questions = get_default_quiz()['questions']

    tips = edu.get('tips', get_default_content()['tips'])
    lessons = list(zip(tips, questions))
    total_steps = max(1, len(lessons))

    intro_col1, intro_col2 = st.columns([2, 1])
    with intro_col1:
        glass_card(edu.get('title', 'Phishing Awareness Guide'), edu.get('description', ''), '📚')
    with intro_col2:
        st.markdown("### How this works")
        st.markdown("1. Read a short tip")
        st.markdown("2. Answer one question")
        st.markdown("3. See the correct answer immediately")

    progress_pct = ((st.session_state.quiz_current + (1 if st.session_state.quiz_session_started else 0)) / total_steps) * 100
    st.markdown(
        f'<div style="height: 10px; background: rgba(255,255,255,0.08); border-radius: 999px; overflow: hidden; margin: 1rem 0 1.5rem 0;"><div style="height: 100%; width: {min(progress_pct, 100):.0f}%; background: linear-gradient(90deg, #00f5c4, #0af); border-radius: 999px;"></div></div>',
        unsafe_allow_html=True,
    )

    control_col1, control_col2 = st.columns([1, 1])
    with control_col1:
        st.caption(f"Lesson {min(st.session_state.quiz_current + 1, total_steps)} of {total_steps}")
    with control_col2:
        if st.button('🔄 Start Over', key='reset_quiz'):
            st.session_state.quiz_session_started = False
            st.session_state.quiz_current = 0
            st.session_state.quiz_score = 0
            st.session_state.quiz_completed = False
            st.session_state.quiz_answers = {}
            st.session_state.quiz_feedback = None
            st.session_state.quiz_ready_for_next = False
            st.rerun()

    if not st.session_state.quiz_completed:
        lesson_index = min(st.session_state.quiz_current, len(lessons) - 1)
        tip, q = lessons[lesson_index]

        st.markdown("### Step 1: Learn")
        st.markdown(
            f"<div style='background: rgba(0,245,196,0.06); border: 1px solid rgba(0,245,196,0.18); border-radius: 16px; padding: 1rem 1.2rem; margin-bottom: 1rem;'>{tip}</div>",
            unsafe_allow_html=True,
        )
        st.caption("Plain English: if a message pushes you to act fast, pause and check it another way.")

        st.markdown("### Step 2: Try it")
        st.markdown(f"**Question {st.session_state.quiz_current + 1}:** {q['question']}")

        if not st.session_state.quiz_ready_for_next:
            for i, option in enumerate(q['options']):
                if st.button(option, key=f'q{q["id"]}_opt{i}', use_container_width=True):
                    st.session_state.quiz_answers[q['id']] = i
                    st.session_state.quiz_feedback = {
                        'question': q,
                        'chosen': i,
                    }
                    if i == q['correct']:
                        st.session_state.quiz_score += 1
                    st.session_state.quiz_session_started = True
                    st.session_state.quiz_ready_for_next = True
                    st.rerun()

        feedback = st.session_state.quiz_feedback
        if feedback and feedback['question']['id'] == q['id']:
            correct_idx = q['correct']
            if feedback['chosen'] == correct_idx:
                st.success(f"✅ Correct. {q['explanation']}")
            else:
                st.error(f"❌ Not quite. The safer answer is: {q['options'][correct_idx]}")
                st.info(q['explanation'])

            if st.button('➡️ Next lesson', key=f'next_{q["id"]}'):
                st.session_state.quiz_current += 1
                st.session_state.quiz_feedback = None
                st.session_state.quiz_ready_for_next = False
                if st.session_state.quiz_current >= total_steps:
                    st.session_state.quiz_completed = True
                st.rerun()

    if st.session_state.quiz_completed:
        total = len(lessons)
        pct = round((st.session_state.quiz_score / total) * 100)
        st.markdown("<h2 style='text-align: center; color: #00f5c4;'>🎉 You finished the lesson and quiz!</h2>", unsafe_allow_html=True)

        circle_color = '#00f5c4' if pct >= 80 else '#ffb400' if pct >= 60 else '#ff4646'
        circle_html = f'''
        <div style="display: flex; justify-content: center; margin: 2rem 0;">
            <div style="
                width: 200px; height: 200px; border-radius: 50%; 
                background: conic-gradient({circle_color} 0%, {circle_color} {pct}%, rgba(255,255,255,0.08) {pct}% 100%);
                display: flex; align-items: center; justify-content: center;
                box-shadow: 0 0 40px {circle_color}20;
            ">
                <div style="
                    width: 140px; height: 140px; border-radius: 50%; 
                    background: var(--bg2); font-size: 2.5rem; font-weight: 800; color: var(--text);
                    display: flex; align-items: center; justify-content: center; flex-direction: column;
                    text-align: center;
                ">
                    <div>{st.session_state.quiz_score}/{total}</div>
                    <div style="font-size: 1rem; opacity: 0.8;">{pct}%</div>
                </div>
            </div>
        </div>
        '''
        st.markdown(circle_html, unsafe_allow_html=True)

        if pct == 100:
            st.balloons()
            st.success("Great work. You answered everything correctly.")
        elif pct >= 80:
            st.success("Good job. You already know the key warning signs.")
        elif pct >= 60:
            st.warning("Nice progress. Review the tips once more and try again.")
        else:
            st.error("Take another pass through the tips. The short lessons will help.")

        st.markdown("### What to remember")
        st.markdown("- Pause before clicking links in messages you did not expect")
        st.markdown("- Check the web address and sender carefully")
        st.markdown("- Use 2FA and report suspicious messages")

        if st.button('🔄 Try Again', key='restart_full'):
            st.session_state.quiz_session_started = False
            st.session_state.quiz_current = 0
            st.session_state.quiz_score = 0
            st.session_state.quiz_completed = False
            st.session_state.quiz_answers = {}
            st.session_state.quiz_feedback = None
            st.session_state.quiz_ready_for_next = False
            st.rerun()

# ============================================================
# EXISTING COMPONENTS (Preserved)
# ============================================================
def phishing_scanner(url=None, email=None, message=None):
    """Interactive phishing scanner"""
    st.subheader("🔍 Advanced Phishing Scanner")
    
    tab1, tab2, tab3 = st.tabs(["🌐 URL", "📧 Email", "💬 Message"])
    
    with tab1:
        url_input = st.text_input("Enter URL to scan:", value=url or "")
        if st.button("🔍 Scan URL", key="scan_url"):
            result = analyze_url(url_input)
            show_scan_result(result)
    
    with tab2:
        col1, col2 = st.columns(2)
        with col1: email_input = st.text_input("Sender Email:", value=email or "")
        with col2: subject_input = st.text_input("Subject:", value="")
        if st.button("🔍 Scan Email", key="scan_email"):
            result = analyze_email(email_input, subject_input)
            show_scan_result(result)
    
    with tab3:
        msg_input = st.text_area("Paste message:", height=150)
        if st.button("🔍 Scan Message", key="scan_message"):
            result = analyze_message(msg_input)
            show_scan_result(result)

def analyze_url(url):
    score = 0
    threats = []
    if not url.startswith('https://'):
        score += 25
        threats.append("🚨 No HTTPS")
    shorteners = ['bit.ly', 'tinyurl', 't.co']
    for s in shorteners:
        if s in url.lower():
            score += 30
            threats.append(f"🚨 URL shortener ({s})")
    return {"score": min(score, 100), "threats": threats, "safe": score < 30}

def analyze_email(email, subject):
    score = 0
    threats = []
    if 'paypa' in email.lower() or 'go0gle' in email.lower():
        score += 40
        threats.append("🚨 Typosquatted domain")
    return {"score": min(score, 100), "threats": threats, "safe": score < 30}

def analyze_message(msg):
    score = 0
    threats = []
    urgent_words = ['urgent', 'suspended', 'verify now']
    for word in urgent_words:
        if word in msg.lower():
            score += 20
            threats.append(f"⚠️ Urgency: {word}")
    return {"score": min(score, 100), "threats": threats, "safe": score < 30}

def show_scan_result(result):
    col1, col2 = st.columns([1, 2])
    with col1:
        risk_gauge(result["score"])
    with col2:
        status = "🟢 SAFE" if result["safe"] else "🟡 SUSPICIOUS" if result["score"] < 65 else "🔴 DANGEROUS"
        st.metric("Status", status)
        for threat in result["threats"]:
            st.warning(threat)

def password_analyzer():
    st.subheader("🔐 Password Strength Analyzer")
    pwd = st.text_input("Enter password:", type="password")
    if pwd:
        strength = calculate_password_strength(pwd)
        risk_gauge(100 - strength["score"], "Strength Score")
        col1, col2 = st.columns(2)
        with col1:
            for crit, met in strength["criteria"].items():
                st.caption(f"{'✅' if met else '❌'} {crit}")
        with col2:
            st.info("💡 " + strength["suggestion"])

def calculate_password_strength(pwd):
    score = 0
    criteria = {
        "Length ≥12": len(pwd) >= 12,
        "Uppercase": bool(pwd != pwd.lower()),
        "Numbers": any(c.isdigit() for c in pwd),
        "Symbols": any(not c.isalnum() for c in pwd)
    }
    for met in criteria.values():
        score += 25 if met else 0
    suggestion = "Use 12+ chars, uppercase, numbers, symbols" if score < 75 else "Excellent!"
    return {"score": score, "criteria": criteria, "suggestion": suggestion}

# Auto-init theme when imported
init_phishguard_theme()

