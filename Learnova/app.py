
"""
app.py – EduBot: AI-Powered Study Assistant
Professional Light Theme

Run:
    python -m streamlit run app.py
"""

import sys
import os
import html

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date


# =========================================================
# INTERNAL MODULES
# =========================================================

from database.db_manager import init_db, save_quiz_result
from modules.chatbot import get_response, get_api_mode
from modules.summarizer import summarize, format_download_text
from modules.mcq_generator import generate_mcqs, SUBJECT_LIST, DIFFICULTY_LIST

from modules.quiz_manager import (
    start_quiz,
    record_answer,
    next_question,
    prev_question,
    submit_quiz,
    get_grade,
    get_performance_message,
    get_unanswered_indices,
)

from modules.study_planner import (
    add_task,
    fetch_tasks,
    mark_complete,
    remove_task,
    get_stats as planner_stats,
    get_subject_progress,
    SUBJECTS as PLANNER_SUBJECTS,
)

from modules.analytics import (
    get_dashboard_summary,
    get_quiz_history_df,
    get_score_trend,
    get_subject_distribution,
    get_difficulty_breakdown,
    record_chat_question,
    record_quiz_start,
    record_summary_generated,
    record_mcq_generated,
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Learnova AI | AI Study Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()


# =========================================================
# PROFESSIONAL LIGHT THEME CSS
# =========================================================

st.markdown("""
<style>

/* GOOGLE FONT */

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');


/* GLOBAL */

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F4F7FC;
    color: #172554;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}


/* SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #172554 0%,
        #1E3A8A 55%,
        #312E81 100%
    );
    border-right: 1px solid #293E78;
}

[data-testid="stSidebar"] > div {
    background: transparent;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

[data-testid="stSidebar"] h2 {
    color: #FFFFFF !important;
    font-size: 27px;
    font-weight: 800;
}

[data-testid="stSidebar"] p {
    color: #CBD5E1 !important;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.15) !important;
}


/* SIDEBAR NAVIGATION */

[data-testid="stSidebar"] .stRadio > div {
    gap: 7px;
}

[data-testid="stSidebar"] .stRadio label {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    padding: 10px 12px;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(255,255,255,0.16);
    border-color: rgba(147,197,253,0.5);
}


/* SIDEBAR AI BADGE */

.badge-demo,
.badge-api {
    width: 100%;
    box-sizing: border-box;
    display: block;
    background: linear-gradient(
        135deg,
        #2563EB,
        #4F46E5,
        #7C3AED
    );
    border: 1px solid rgba(191,219,254,0.5);
    border-radius: 13px;
    padding: 17px 10px;
    color: #FFFFFF !important;
    font-size: 16px;
    font-weight: 800;
    text-align: center;
    box-shadow: 0 5px 18px rgba(0,0,0,0.18);
    margin: 12px 0;
}

.ai-sidebar-caption {
    width: 100%;
    box-sizing: border-box;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.16);
    border-radius: 12px;
    padding: 14px 10px;
    color: #DBEAFE !important;
    font-size: 13px;
    font-weight: 500;
    text-align: center;
    line-height: 1.7;
}


/* PAGE HEADER */

.page-header {
    background: linear-gradient(
        120deg,
        #172554 0%,
        #1D4ED8 55%,
        #6D28D9 100%
    );
    border-radius: 17px;
    padding: 30px 34px;
    margin-bottom: 25px;
    box-shadow: 0 7px 20px rgba(30,64,175,0.14);
}

.page-header h1 {
    color: #FFFFFF !important;
    font-size: 29px;
    font-weight: 800;
    margin: 0;
    letter-spacing: -0.5px;
}

.page-header p {
    color: #DBEAFE !important;
    font-size: 14px;
    margin-top: 9px;
    margin-bottom: 0;
}


/* KPI CARDS */

.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-top: 4px solid #2563EB;
    border-radius: 15px;
    padding: 22px 15px;
    text-align: center;
    box-shadow: 0 3px 12px rgba(15,23,42,0.05);
    margin-bottom: 12px;
    transition: all 0.25s ease;
}

.kpi-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 22px rgba(37,99,235,0.12);
}

.kpi-value {
    color: #1E40AF;
    font-size: 32px;
    font-weight: 800;
    line-height: 1.3;
}

.kpi-label {
    color: #64748B;
    font-size: 13px;
    font-weight: 600;
    margin-top: 7px;
}


/* FEATURE CARDS */

.feature-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 15px;
    padding: 23px 18px;
    text-align: center;
    min-height: 180px;
    box-shadow: 0 3px 12px rgba(15,23,42,0.04);
    transition: all 0.25s ease;
}

.feature-card:hover {
    transform: translateY(-5px);
    border-color: #93C5FD;
    box-shadow: 0 9px 22px rgba(37,99,235,0.12);
}

.fc-icon {
    font-size: 35px;
    margin-bottom: 12px;
}

.fc-title {
    color: #1E3A8A;
    font-size: 17px;
    font-weight: 800;
}

.fc-desc {
    color: #64748B;
    font-size: 13px;
    line-height: 1.6;
    margin-top: 8px;
}


/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button {
    background: #2563EB;
    color: #FFFFFF !important;
    border: 1px solid #2563EB;
    border-radius: 9px;
    padding: 10px 15px;
    font-weight: 700;
    font-size: 14px;
    transition: all 0.2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #1D4ED8;
    border-color: #1D4ED8;
    color: #FFFFFF !important;
    box-shadow: 0 4px 12px rgba(37,99,235,0.22);
    transform: translateY(-1px);
}


/* SECONDARY BUTTONS */

.stDownloadButton > button {
    background: #FFFFFF;
    color: #1D4ED8 !important;
    border: 1px solid #BFDBFE;
    border-radius: 9px;
    font-weight: 700;
}

.stDownloadButton > button:hover {
    background: #EFF6FF;
    border-color: #2563EB;
}


/* INPUT FIELDS */

.stTextInput input,
.stTextArea textarea,
.stDateInput input {
    background: #FFFFFF !important;
    color: #172554 !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 9px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus,
.stDateInput input:focus {
    border-color: #2563EB !important;
    box-shadow: 0 0 0 2px rgba(37,99,235,0.10) !important;
}

.stSelectbox div[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 9px !important;
}

.stSelectbox div[data-baseweb="select"] * {
    color: #172554 !important;
}


/* RADIO BUTTONS */

.stRadio label {
    color: #334155 !important;
}


/* SLIDER */

.stSlider [data-baseweb="slider"] div[role="progressbar"] {
    background: #2563EB !important;
}


/* PROGRESS BAR */

.stProgress > div > div {
    background: linear-gradient(
        90deg,
        #2563EB,
        #7C3AED
    );
    border-radius: 999px;
}


/* CHAT USER */

.chat-user {
    background: #2563EB;
    color: #FFFFFF !important;
    border-radius: 15px 15px 3px 15px;
    padding: 14px 18px;
    max-width: 80%;
    margin: 10px 0 10px auto;
    text-align: right;
    box-shadow: 0 3px 10px rgba(37,99,235,0.12);
    overflow-wrap: anywhere;
}

.chat-user .chat-label {
    color: #DBEAFE !important;
}


/* CHAT BOT */

.chat-bot {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    color: #1E293B !important;
    border-radius: 15px 15px 15px 3px;
    padding: 14px 18px;
    max-width: 85%;
    margin: 10px auto 10px 0;
    box-shadow: 0 3px 10px rgba(15,23,42,0.04);
    overflow-wrap: anywhere;
}

.chat-bot .chat-label {
    color: #2563EB !important;
}

.chat-label {
    font-size: 12px;
    font-weight: 800;
    margin-bottom: 6px;
}


/* EXPANDER */

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 11px;
}

[data-testid="stExpander"] summary {
    color: #1E3A8A;
    font-weight: 700;
}


/* DATAFRAME */

[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 11px;
    overflow: hidden;
}


/* CONTAINERS */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border-color: #E2E8F0 !important;
    border-radius: 12px;
}


/* ALERTS */

[data-testid="stAlert"] {
    border-radius: 10px;
}


/* HEADINGS */

h1, h2, h3, h4 {
    color: #172554;
    font-weight: 750;
}

h3 {
    font-size: 21px;
}


/* NORMAL TEXT */

.stMarkdown p,
.stMarkdown li {
    color: #334155;
    line-height: 1.7;
}


/* CAPTIONS */

.stCaption {
    color: #64748B !important;
}


/* DIVIDERS */

hr {
    border-color: #E2E8F0 !important;
}


/* FOOTER */

.footer {
    text-align: center;
    color: #64748B;
    font-size: 12px;
    padding: 22px 0 8px;
    border-top: 1px solid #E2E8F0;
    margin-top: 30px;
}


/* SCROLLBAR */

::-webkit-scrollbar {
    width: 7px;
}

::-webkit-scrollbar-thumb {
    background: #94A3B8;
    border-radius: 10px;
}

::-webkit-scrollbar-track {
    background: #F1F5F9;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# COMMON FUNCTIONS
# =========================================================

def render_header(title, subtitle):

    st.markdown(f"""
    <div class="page-header">
        <h1>{html.escape(title)}</h1>
        <p>{html.escape(subtitle)}</p>
    </div>
    """, unsafe_allow_html=True)


def render_kpi(value, label):

    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-value">{html.escape(str(value))}</div>
        <div class="kpi-label">{html.escape(str(label))}</div>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.markdown("## 🎓 Learnova AI")
    st.markdown("*AI-Powered Study Assistant*")
    st.markdown("---")

    page = st.radio(
        "Navigation",
        options=[
            "🏠 Home",
            "🤖 AI Chatbot",
            "📝 Notes Summarizer",
            "📋 MCQ Generator",
            "🎯 Quiz Practice",
            "📅 Study Planner",
            "📊 Dashboard",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")

    mode = get_api_mode()

    if mode == "demo":

        st.markdown("""
        <div class="badge-demo">
            🤖 AI Study Assistant
        </div>

        <div class="ai-sidebar-caption">
            ✨ Your Personal AI-Powered<br>
            Study Assistant
        </div>
        """, unsafe_allow_html=True)

    else:

        st.markdown(f"""
        <div class="badge-api">
            ✅ AI Mode ({html.escape(str(mode).upper())})
        </div>

        <div class="ai-sidebar-caption">
            🚀 Intelligent Learning<br>
            Powered by AI
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.caption(
        "© 2026 Learnova AI. Empowering Students Through Smart Learning."
    )


# =========================================================
# HOME PAGE
# =========================================================

def render_home():

    render_header(
        "🎓 Welcome to Learnova AI",
        "Your Personal AI-Powered Study Assistant for Computer Science Students"
    )

    col1, col2 = st.columns([2, 1])

    with col1:

        st.markdown("""
        ### 👋 What is Learnova AI?

        **Learnova AI** is an intelligent study companion designed for
        B.Tech / B.Sc Computer Science students.

        It helps you learn smarter, not harder, by combining AI-powered
        explanations, interactive quizzes and smart study planning tools.

        **Why Learnova AI?**

        - 📖 Clear, beginner-friendly explanations
        - 🧠 Interactive quizzes and MCQs
        - 📋 Summarize lengthy study notes
        - 📅 Plan your studies and track progress
        - 📊 Visualize your learning journey
        """)

    with col2:

        st.markdown("""
        <div style="
            background:#FFFFFF;
            border:1px solid #E2E8F0;
            border-radius:15px;
            padding:23px;
            box-shadow:0 3px 12px rgba(15,23,42,0.05);
        ">
            <h3 style="color:#1E40AF;">📌 Subjects</h3>
            <p>🐍 Python</p>
            <p>☕ Java</p>
            <p>⚙️ C Programming</p>
            <p>🌐 HTML & CSS</p>
            <p>📜 JavaScript</p>
            <p>🗄️ DBMS</p>
            <p>🔗 Computer Networks</p>
            <p>🤖 AI & ML</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### ✨ Explore Learnova AI Features")

    features = [
        (
            "🤖",
            "AI Chatbot",
            "Ask any CS question and get step-by-step explanations."
        ),
        (
            "❓",
            "Ask Questions",
            "Get subject-aware responses and code examples."
        ),
        (
            "📝",
            "Notes Summarizer",
            "Convert lengthy notes into concise summaries."
        ),
        (
            "📋",
            "MCQ Generator",
            "Generate multiple-choice questions on any topic."
        ),
        (
            "🎯",
            "Quiz Practice",
            "Practice quizzes with scoring and answer review."
        ),
        (
            "📅",
            "Study Planner",
            "Schedule tasks and track study progress."
        ),
    ]

    cols = st.columns(3)

    for i, (icon, title, desc) in enumerate(features):

        with cols[i % 3]:

            st.markdown(f"""
            <div class="feature-card">
                <div class="fc-icon">{icon}</div>
                <div class="fc-title">{title}</div>
                <div class="fc-desc">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("""
    <div class="footer">
        🎓 Learnova AI – AI-Powered Study Assistant<br>
        © 2026 Learnova AI. All rights reserved.
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# AI CHATBOT
# =========================================================

def render_chatbot():

    render_header(
        "🤖 AI Educational Chatbot",
        "Ask questions about any CS subject and get clear answers."
    )

    mode = get_api_mode()

    if mode == "demo":

        st.warning(
            "🤖 AI Study Assistant Active – Running with built-in "
            "educational responses. Add OPENAI_API_KEY or GROQ_API_KEY "
            "to your .env file for API-powered answers."
        )

    else:

        st.success(
            f"✅ AI Mode ({mode.upper()}) – Connected to AI API."
        )

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    _, clear_col = st.columns([6, 1])

    with clear_col:

        if st.button(
            "🗑️ Clear Chat",
            use_container_width=True
        ):

            st.session_state.chat_history = []
            st.rerun()

    st.markdown("### ⚡ Quick Topic Select")

    subject_cols = st.columns(5)

    quick_subjects = [
        "Python",
        "Java",
        "HTML/CSS",
        "Database",
        "AI & ML",
    ]

    quick_prompts = [
        "Explain Python lists with examples",
        "What is inheritance in Java?",
        "What is the CSS box model?",
        "Explain SQL JOINs",
        "What is a neural network?",
    ]

    for i, (subject, prompt) in enumerate(
        zip(quick_subjects, quick_prompts)
    ):

        with subject_cols[i]:

            if st.button(
                subject,
                use_container_width=True,
                key=f"quick_subject_{i}",
            ):

                st.session_state._quick_prompt = prompt

    with st.container():

        if not st.session_state.chat_history:

            st.markdown("""
            <div class="chat-bot">
                <div class="chat-label">🤖 Learnova AI</div>
                👋 Hello! I'm <b>Learnova AI</b>, your AI study assistant.<br>
                Ask me anything about Python, Java, HTML, CSS,
                JavaScript, DBMS, Computer Networks or AI & ML!<br><br>
                <i>Try: Explain Python functions.</i>
            </div>
            """, unsafe_allow_html=True)

        else:

            for msg in st.session_state.chat_history:

                content = html.escape(
                    str(msg["content"])
                ).replace("\n", "<br>")

                if msg["role"] == "user":

                    st.markdown(f"""
                    <div class="chat-user">
                        <div class="chat-label">👤 You</div>
                        {content}
                    </div>
                    """, unsafe_allow_html=True)

                else:

                    st.markdown(f"""
                    <div class="chat-bot">
                        <div class="chat-label">🤖 Learnova AI</div>
                        {content}
                    </div>
                    """, unsafe_allow_html=True)

    with st.form("chat_form", clear_on_submit=True):

        default_val = st.session_state.pop(
            "_quick_prompt",
            ""
        )

        user_input = st.text_area(
            "Your question:",
            value=default_val,
            placeholder="e.g. Explain Python functions with an example...",
            height=85,
            label_visibility="collapsed",
        )

        send = st.form_submit_button(
            "📨 Send Message",
            use_container_width=True,
        )

    if send and user_input.strip():

        question = user_input.strip()

        with st.spinner("🤖 Learnova AI is thinking..."):

            answer = get_response(
                question,
                st.session_state.chat_history,
            )

        st.session_state.chat_history.append({
            "role": "user",
            "content": question,
        })

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer,
        })

        record_chat_question(question[:100])

        st.rerun()


# =========================================================
# NOTES SUMMARIZER
# =========================================================

def render_summarizer():

    render_header(
        "📝 Notes Summarizer",
        "Paste your study notes and get concise summaries and keywords."
    )

    col_in, col_out = st.columns(2)

    with col_in:

        st.markdown("### 📄 Paste Your Notes")

        if "sample_notes" not in st.session_state:
            st.session_state.sample_notes = ""

        notes = st.text_area(
            "Study Notes",
            value=st.session_state.sample_notes,
            placeholder="Paste your lecture notes or study material here...",
            height=320,
            label_visibility="collapsed",
            key="summarizer_notes",
        )

        num_points = st.slider(
            "Number of key points to extract",
            3,
            10,
            5,
        )

        btn_summarize = st.button(
            "🔍 Generate Summary",
            use_container_width=True,
            type="primary",
        )

    with col_out:

        st.markdown("### 📌 Summary")

        if btn_summarize:

            if not notes.strip():

                st.error("Please paste some notes first!")

            elif len(notes.strip()) < 50:

                st.warning(
                    "Notes seem too short. Please add more content."
                )

            else:

                with st.spinner("Analysing your notes..."):

                    result = summarize(
                        notes,
                        num_sentences=num_points,
                    )

                mode_icon = (
                    "✅ AI-Generated"
                    if result["mode"] == "api"
                    else "🔶 Extractive (Demo)"
                )

                st.success(f"Mode: {mode_icon}")

                st.markdown("#### 📋 Summary")

                for point in result["key_points"]:
                    st.markdown(f"- {point}")

                if result["keywords"]:

                    st.markdown("#### 🏷️ Keywords")

                    st.write(
                        "  •  ".join(result["keywords"])
                    )

                download_text = format_download_text(
                    result,
                    notes,
                )

                st.download_button(
                    label="⬇️ Download Summary (.txt)",
                    data=download_text.encode("utf-8"),
                    file_name="edubot_summary.txt",
                    mime="text/plain",
                    use_container_width=True,
                )

                record_summary_generated()

        else:

            st.info(
                "👈 Paste your notes and click Generate Summary."
            )

    with st.expander("📌 Try a Sample Note"):

        sample = (
            "Object-Oriented Programming (OOP) is a programming paradigm "
            "that organizes software design around data and objects. "
            "An object has attributes and behaviour. The four main pillars "
            "of OOP are Encapsulation, Inheritance, Polymorphism and "
            "Abstraction. Encapsulation bundles data and methods into a "
            "single unit. Inheritance allows a class to inherit properties "
            "from another class. Polymorphism lets objects take many forms. "
            "Abstraction hides internal complexity and shows essential "
            "information. These principles make code modular, reusable "
            "and easier to maintain. Popular OOP languages include Java, "
            "Python, C++ and C#. Classes are blueprints for creating objects."
        )

        if st.button("Load Sample Notes"):

            st.session_state.sample_notes = sample
            st.rerun()


# =========================================================
# MCQ GENERATOR
# =========================================================

def render_mcq_generator():

    render_header(
        "📋 MCQ Generator",
        "Generate multiple-choice questions for any subject and difficulty."
    )

    with st.form("mcq_form"):

        c1, c2, c3 = st.columns(3)

        with c1:
            subject = st.selectbox(
                "📚 Subject",
                SUBJECT_LIST,
            )

        with c2:
            difficulty = st.selectbox(
                "⚡ Difficulty",
                DIFFICULTY_LIST,
            )

        with c3:
            num_q = st.slider(
                "Number of Questions",
                2,
                10,
                5,
            )

        generate_btn = st.form_submit_button(
            "🚀 Generate MCQs",
            use_container_width=True,
        )

    if generate_btn:

        with st.spinner(
            f"Generating {num_q} {difficulty} MCQs for {subject}..."
        ):

            result = generate_mcqs(
                subject,
                difficulty,
                num_q,
            )

        questions = result["questions"]

        if not questions:

            st.error(
                "No questions available for this combination. "
                "Try another subject or difficulty."
            )

            return

        mode_text = (
            "✅ AI-Generated"
            if result["mode"] == "api"
            else "🔶 Question Bank"
        )

        st.success(
            f"Generated {len(questions)} questions | Mode: {mode_text}"
        )

        record_mcq_generated(subject)

        for i, question in enumerate(questions, 1):

            with st.expander(
                f"Q{i}. {question['question']}",
                expanded=True,
            ):

                for j, option in enumerate(question["options"]):

                    label = ["A", "B", "C", "D"][j]

                    if option == question["answer"]:

                        st.markdown(
                            f"✅ **{label}. {option}** — Correct Answer"
                        )

                    else:

                        st.markdown(
                            f"○ {label}. {option}"
                        )

                st.info(
                    f"💡 Explanation: "
                    f"{question.get('explanation', 'N/A')}"
                )

    else:

        st.info(
            "👆 Select a subject, difficulty and number of questions, "
            "then click Generate MCQs."
        )


# =========================================================
# QUIZ PRACTICE
# =========================================================

def render_quiz():

    render_header(
        "🎯 Quiz Practice",
        "Test your knowledge with interactive quizzes and instant feedback."
    )

    if "quiz" not in st.session_state or st.session_state.quiz is None:

        render_quiz_setup()
        return

    quiz = st.session_state.quiz

    if quiz.get("submitted"):

        render_quiz_results(quiz)
        return

    render_quiz_question(quiz)


def render_quiz_setup():

    st.markdown("### ⚙️ Configure Your Quiz")

    with st.form("quiz_setup_form"):

        c1, c2, c3 = st.columns(3)

        with c1:

            subject = st.selectbox(
                "📚 Subject",
                SUBJECT_LIST,
            )

        with c2:

            difficulty = st.selectbox(
                "⚡ Difficulty",
                DIFFICULTY_LIST,
            )

        with c3:

            num_q = st.slider(
                "Questions",
                2,
                10,
                5,
            )

        start_btn = st.form_submit_button(
            "▶️ Start Quiz",
            use_container_width=True,
        )

    if start_btn:

        with st.spinner("Loading quiz questions..."):

            quiz = start_quiz(
                subject,
                difficulty,
                num_q,
            )

        if not quiz["questions"]:

            st.error(
                "No questions available. Try a different subject."
            )

            return

        st.session_state.quiz = quiz

        record_quiz_start(
            subject,
            difficulty,
        )

        st.rerun()


def render_quiz_question(quiz):

    idx = quiz["current_index"]
    total = quiz["total"]
    question = quiz["questions"][idx]

    progress = (idx + 1) / total

    st.progress(progress)

    st.markdown(
        f"**Question {idx + 1} of {total}** | "
        f"Subject: **{quiz['subject']}** | "
        f"Difficulty: **{quiz['difficulty']}**"
    )

    answered = len(quiz["answers"])

    st.caption(f"Answered: {answered}/{total}")

    st.markdown("---")

    st.markdown(f"### {question['question']}")

    current_answer = quiz["answers"].get(idx)

    selected = st.radio(
        "Choose your answer:",
        question["options"],
        index=(
            question["options"].index(current_answer)
            if current_answer in question["options"]
            else None
        ),
        key=f"quiz_question_{idx}",
        label_visibility="collapsed",
    )

    if selected:

        quiz = record_answer(
            quiz,
            idx,
            selected,
        )

        st.session_state.quiz = quiz

    st.markdown("---")

    nav_col1, nav_col2, nav_col3 = st.columns([1, 2, 1])

    with nav_col1:

        if idx > 0:

            if st.button(
                "⬅️ Previous",
                use_container_width=True,
            ):

                st.session_state.quiz = prev_question(quiz)
                st.rerun()

    with nav_col2:

        unanswered = get_unanswered_indices(quiz)

        if unanswered:

            st.warning(
                "Unanswered: " +
                ", ".join(
                    f"Q{i + 1}" for i in unanswered
                )
            )

        else:

            if st.button(
                "✅ Submit Quiz",
                use_container_width=True,
                type="primary",
            ):

                quiz = submit_quiz(quiz)

                save_quiz_result(
                    quiz["subject"],
                    quiz["difficulty"],
                    quiz["total"],
                    quiz["score"],
                )

                st.session_state.quiz = quiz

                st.rerun()

    with nav_col3:

        if idx < total - 1:

            if st.button(
                "Next ➡️",
                use_container_width=True,
            ):

                st.session_state.quiz = next_question(quiz)
                st.rerun()


def render_quiz_results(quiz):

    score = quiz["score"]
    total = quiz["total"]
    score_pct = quiz["score_pct"]

    grade = get_grade(score_pct)

    message = get_performance_message(score_pct)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        render_kpi(f"{score}/{total}", "Correct Answers")

    with c2:
        render_kpi(f"{score_pct}%", "Score")

    with c3:
        render_kpi(grade, "Grade")

    with c4:
        render_kpi(quiz["difficulty"], quiz["subject"])

    st.markdown(f"### 🎉 {message}")

    st.markdown("---")

    st.markdown("### 📋 Answer Review")

    for detail in quiz["result_detail"]:

        icon = "✅" if detail["is_correct"] else "❌"

        with st.expander(
            f"{icon} Q{detail['index']}. {detail['question']}"
        ):

            st.markdown(
                f"**Your answer:** "
                f"{detail['chosen'] or 'Not answered'}"
            )

            st.markdown(
                f"**Correct answer:** {detail['correct']}"
            )

            if detail["explanation"]:

                st.info(
                    f"💡 {detail['explanation']}"
                )

    st.markdown("---")

    if st.button(
        "🔄 Take New Quiz",
        use_container_width=True,
        type="primary",
    ):

        st.session_state.quiz = None
        st.rerun()


# =========================================================
# STUDY PLANNER
# =========================================================

def render_study_planner():

    render_header(
        "📅 Study Planner",
        "Schedule your study sessions, set goals and track progress."
    )

    stats = planner_stats()

    s1, s2, s3, s4 = st.columns(4)

    with s1:
        render_kpi(stats["total"], "Total Tasks")

    with s2:
        render_kpi(stats["done"], "Completed")

    with s3:
        render_kpi(stats["pending"], "Pending")

    with s4:
        render_kpi(f"{stats['pct']}%", "Completion")

    if stats["total"] > 0:

        st.progress(stats["pct"] / 100)

    st.markdown("---")

    with st.expander(
        "➕ Add New Study Task",
        expanded=False,
    ):

        with st.form(
            "add_task_form",
            clear_on_submit=True,
        ):

            tc1, tc2 = st.columns(2)

            with tc1:

                t_subject = st.selectbox(
                    "Subject",
                    PLANNER_SUBJECTS,
                )

                t_topic = st.text_input(
                    "Topic / Chapter",
                    placeholder="e.g. Chapter 3: Loops",
                )

            with tc2:

                t_date = st.date_input(
                    "Study Date",
                    value=date.today(),
                )

                t_goal = st.text_input(
                    "Daily Goal (optional)",
                    placeholder="e.g. Complete 2 exercises",
                )

            add_btn = st.form_submit_button(
                "✅ Add Task",
                use_container_width=True,
            )

        if add_btn:

            try:

                if not t_topic.strip():

                    st.error("Please enter a topic or chapter.")

                else:

                    add_task(
                        t_subject,
                        t_topic,
                        str(t_date),
                        t_goal,
                    )

                    st.success(
                        f"Task added: {t_topic} ({t_subject})"
                    )

                    st.rerun()

            except ValueError as error:

                st.error(str(error))

    tasks = fetch_tasks()

    if not tasks:

        st.info(
            "📌 No study tasks yet. Add your first task above!"
        )

        return

    fc1, fc2 = st.columns(2)

    with fc1:

        filter_subject = st.selectbox(
            "Filter by Subject",
            ["All"] + PLANNER_SUBJECTS,
            key="filter_subject",
        )

    with fc2:

        filter_status = st.selectbox(
            "Filter by Status",
            ["All", "Pending", "Completed"],
            key="filter_status",
        )

    filtered = tasks

    if filter_subject != "All":

        filtered = [
            task for task in filtered
            if task["subject"] == filter_subject
        ]

    if filter_status == "Pending":

        filtered = [
            task for task in filtered
            if not task["completed"]
        ]

    elif filter_status == "Completed":

        filtered = [
            task for task in filtered
            if task["completed"]
        ]

    st.markdown(
        f"### 📚 Your Study Tasks ({len(filtered)})"
    )

    for task in filtered:

        status_icon = "✅" if task["completed"] else "⏳"

        with st.container(border=True):

            tc1, tc2, tc3, tc4 = st.columns([3, 2, 1, 1])

            with tc1:

                st.markdown(
                    f"{status_icon} **{task['topic']}**"
                )

                st.caption(task["subject"])

                if task["daily_goal"]:

                    st.caption(
                        f"🎯 Goal: {task['daily_goal']}"
                    )

            with tc2:

                st.caption(
                    f"📅 {task['study_date']}"
                )

            with tc3:

                label = (
                    "Undo"
                    if task["completed"]
                    else "Mark Done"
                )

                if st.button(
                    label,
                    key=f"toggle_task_{task['id']}",
                    use_container_width=True,
                ):

                    mark_complete(
                        task["id"],
                        not bool(task["completed"]),
                    )

                    st.rerun()

            with tc4:

                if st.button(
                    "🗑️",
                    key=f"delete_task_{task['id']}",
                    use_container_width=True,
                ):

                    remove_task(task["id"])
                    st.rerun()

    st.markdown("---")

    progress_data = get_subject_progress(tasks)

    if progress_data:

        st.markdown("### 📊 Progress by Subject")

        df_progress = pd.DataFrame(progress_data)

        fig = px.bar(
            df_progress,
            x="subject",
            y="pct",
            color="pct",
            color_continuous_scale=[
                "#93C5FD",
                "#2563EB",
                "#1E3A8A",
            ],
            labels={
                "pct": "Completion (%)",
                "subject": "Subject",
            },
            range_y=[0, 100],
            title="Subject Completion %",
        )

        fig.update_layout(
            height=350,
            coloraxis_showscale=False,
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(
                family="Inter",
                color="#334155",
            ),
            title_font_color="#172554",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )


# =========================================================
# DASHBOARD
# =========================================================

def render_dashboard():

    render_header(
        "📊 Student Dashboard",
        "Track your learning analytics, quiz performance and study activity."
    )

    summary = get_dashboard_summary()

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        render_kpi(
            summary["total_questions_asked"],
            "💬 Questions Asked",
        )

    with k2:
        render_kpi(
            summary["quizzes_attempted"],
            "🎯 Quizzes Taken",
        )

    with k3:
        render_kpi(
            f"{summary['avg_quiz_score']}%",
            "📈 Average Score",
        )

    with k4:
        render_kpi(
            summary["completed_tasks"],
            "✅ Tasks Done",
        )

    st.markdown("---")

    df_quiz = get_quiz_history_df(50)

    if not df_quiz.empty:

        col_a, col_b = st.columns(2)

        # QUIZ SCORE TREND

        with col_a:

            st.markdown("### 📈 Quiz Score Trend")

            df_trend = get_score_trend(15)

            if not df_trend.empty:

                fig_trend = px.line(
                    df_trend,
                    x="Quiz",
                    y="Score (%)",
                    markers=True,
                    color_discrete_sequence=["#2563EB"],
                    title="Recent Quiz Scores",
                )

                fig_trend.add_hline(
                    y=60,
                    line_dash="dash",
                    line_color="#F59E0B",
                    annotation_text="Pass (60%)",
                )

                fig_trend.update_layout(
                    height=320,
                    plot_bgcolor="#FFFFFF",
                    paper_bgcolor="#FFFFFF",
                    font=dict(
                        family="Inter",
                        color="#334155",
                    ),
                    title_font_color="#172554",
                )

                st.plotly_chart(
                    fig_trend,
                    use_container_width=True,
                )

            else:

                st.info(
                    "Take a quiz to see your score trend."
                )

        # SUBJECT DISTRIBUTION

        with col_b:

            st.markdown("### 🍰 Quizzes by Subject")

            df_dist = get_subject_distribution()

            if not df_dist.empty:

                fig_pie = px.pie(
                    df_dist,
                    names="Subject",
                    values="Count",
                    color_discrete_sequence=[
                        "#2563EB",
                        "#7C3AED",
                        "#0D9488",
                        "#F59E0B",
                        "#DB2777",
                        "#64748B",
                    ],
                    title="Subject Distribution",
                    hole=0.4,
                )

                fig_pie.update_layout(
                    height=320,
                    paper_bgcolor="#FFFFFF",
                    font=dict(
                        family="Inter",
                        color="#334155",
                    ),
                    title_font_color="#172554",
                )

                st.plotly_chart(
                    fig_pie,
                    use_container_width=True,
                )

        st.markdown("---")

        st.markdown("### ⚡ Performance by Difficulty")

        df_diff = get_difficulty_breakdown()

        df_avg = (
            df_quiz.groupby("difficulty")["score_pct"]
            .mean()
            .reset_index()
        )

        df_avg.columns = [
            "Difficulty",
            "Avg Score (%)",
        ]

        col_c, col_d = st.columns(2)

        # DIFFICULTY COUNT

        with col_c:

            if not df_diff.empty:

                fig_diff = px.bar(
                    df_diff,
                    x="Difficulty",
                    y="Count",
                    color="Difficulty",
                    color_discrete_map={
                        "Easy": "#0D9488",
                        "Medium": "#2563EB",
                        "Hard": "#7C3AED",
                    },
                    title="Quizzes by Difficulty",
                )

                fig_diff.update_layout(
                    height=300,
                    plot_bgcolor="#FFFFFF",
                    paper_bgcolor="#FFFFFF",
                    showlegend=False,
                    font=dict(
                        family="Inter",
                        color="#334155",
                    ),
                    title_font_color="#172554",
                )

                st.plotly_chart(
                    fig_diff,
                    use_container_width=True,
                )

        # AVERAGE SCORE

        with col_d:

            if not df_avg.empty:

                fig_avg = px.bar(
                    df_avg,
                    x="Difficulty",
                    y="Avg Score (%)",
                    color="Difficulty",
                    color_discrete_map={
                        "Easy": "#0D9488",
                        "Medium": "#2563EB",
                        "Hard": "#7C3AED",
                    },
                    title="Average Score by Difficulty",
                    range_y=[0, 100],
                )

                fig_avg.add_hline(
                    y=60,
                    line_dash="dash",
                    line_color="#94A3B8",
                )

                fig_avg.update_layout(
                    height=300,
                    plot_bgcolor="#FFFFFF",
                    paper_bgcolor="#FFFFFF",
                    showlegend=False,
                    font=dict(
                        family="Inter",
                        color="#334155",
                    ),
                    title_font_color="#172554",
                )

                st.plotly_chart(
                    fig_avg,
                    use_container_width=True,
                )

        # QUIZ HISTORY

        st.markdown("---")

        st.markdown("### 🕒 Recent Quiz History")

        df_display = df_quiz[
            [
                "subject",
                "difficulty",
                "total_q",
                "correct_q",
                "score_pct",
                "date",
            ]
        ].copy()

        df_display.columns = [
            "Subject",
            "Difficulty",
            "Total Questions",
            "Correct",
            "Score (%)",
            "Date",
        ]

        st.dataframe(
            df_display.head(10),
            use_container_width=True,
            hide_index=True,
        )

    else:

        st.info(
            "📌 No quiz data yet. Complete some quizzes to see analytics!"
        )

    # STUDY PLANNER SUMMARY

    st.markdown("---")

    st.markdown("### 📅 Study Planner Summary")

    tasks = fetch_tasks()

    if tasks:

        progress_data = get_subject_progress(tasks)

        if progress_data:

            df_progress = pd.DataFrame(progress_data)

            fig_progress = px.bar(
                df_progress,
                x="pct",
                y="subject",
                orientation="h",
                color="pct",
                color_continuous_scale=[
                    "#93C5FD",
                    "#2563EB",
                    "#1E3A8A",
                ],
                range_x=[0, 100],
                title="Study Progress by Subject (%)",
                labels={
                    "pct": "Completion (%)",
                    "subject": "Subject",
                },
            )

            fig_progress.update_layout(
                height=max(220, len(progress_data) * 45),
                coloraxis_showscale=False,
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                font=dict(
                    family="Inter",
                    color="#334155",
                ),
                title_font_color="#172554",
            )

            st.plotly_chart(
                fig_progress,
                use_container_width=True,
            )

    else:

        st.info(
            "📌 No study tasks yet. Add tasks in the Study Planner!"
        )


# =========================================================
# PAGE ROUTER
# =========================================================

page_map = {
    "🏠 Home": render_home,
    "🤖 AI Chatbot": render_chatbot,
    "📝 Notes Summarizer": render_summarizer,
    "📋 MCQ Generator": render_mcq_generator,
    "🎯 Quiz Practice": render_quiz,
    "📅 Study Planner": render_study_planner,
    "📊 Dashboard": render_dashboard,
}

page_map[page]()
