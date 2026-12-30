
import os
import traceback
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from core.ai_engine import stream as ai_stream
from core.auth_ui import require_authentication, render_user_sidebar

from core import (
    study_notes,
    quiz_engine,
    vision_ai,
    study_planner,
    career_ai,
    analytics,
    rag_engine
)

# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(
    dotenv_path=BASE_DIR / ".env",
    override=True
)

key = os.getenv("GEMINI_API_KEY", "").strip()

model = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
).strip()

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Campus Copilot V2",
    page_icon="🎓",
    layout="wide"
)

# Require a verified user before rendering the dashboard
user = require_authentication()


# Load existing dashboard CSS

css_path = BASE_DIR / "assets" / "style.css"

if css_path.exists():
    st.markdown(
        "<style>"
        + css_path.read_text(encoding="utf-8")
        + "</style>",
        unsafe_allow_html=True
    )

# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "history": [],
    "count": 0,
    "quiz": None,
    "index": None,
    "signature": None,
    "scores": [],
    "graded": None,
    "notes_result": "",
    "nav": "Dashboard"
}

for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("◈ CAMPUS AI")

    st.caption("COMMAND CENTER / V2.0")

    page = st.radio(
        "Workspace",
        [
            "Dashboard",
            "Academic AI",
            "PDF Knowledge Base",
            "Study Notes",
            "Quiz Arena",
            "Image AI",
            "Study Planner",
            "Career Assistant",
            "Analytics",
            "History",
            "About"
        ],
        key="nav"
    )

    st.markdown("""
    <style>
    [data-testid="stSidebar"] .st-key-campus_language_card,
    [data-testid="stSidebar"] .st-key-campus_engine_card {
        background: linear-gradient(135deg, #151e30, #101827);
        border: 1px solid rgba(56, 189, 248, 0.25) !important;
        border-radius: 16px !important;
        padding: 14px !important;
        box-sizing: border-box;
    }
    [data-testid="stSidebar"] .st-key-campus_language_card [data-baseweb="select"] > div {
        background: #0b1220;
        border: 1px solid rgba(96, 165, 250, 0.35);
        border-radius: 9px;
    }
    .campus-side-label {
        color: #94a3b8;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.5px;
        margin-bottom: 4px;
    }
    [data-testid="stSidebar"] .st-key-campus_engine_card {
        height: auto !important;
        min-height: 112px !important;
        overflow: visible !important;
    }
    .campus-engine-content {
        padding: 4px 0 16px;
        box-sizing: border-box;
    }
    .campus-engine-row {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .campus-engine-icon {
        flex: 0 0 38px;
        height: 38px;
        display: grid;
        place-items: center;
        border-radius: 11px;
        background: linear-gradient(135deg, #0891b2, #2563eb);
        color: white;
        font-size: 23px;
    }
    .campus-engine-row > div:last-child { min-width: 0; overflow-wrap: anywhere; }
    .campus-engine-name { color: #f1f5f9; font-size: 14px; font-weight: 700; }
    .campus-engine-desc { color: #94a3b8; font-size: 12px; line-height: 1.5; }
    </style>
    """, unsafe_allow_html=True)

    with st.container(border=True, key="campus_language_card"):
        st.markdown('<div class="campus-side-label">PREFERENCES</div>', unsafe_allow_html=True)
        lang = st.selectbox("Language", ["English", "Telugu"])

    with st.container(border=True, key="campus_engine_card"):
        st.markdown(
            '<div class="campus-engine-content"><div class="campus-side-label">AI ENGINE</div>'
            '<div class="campus-engine-row"><div class="campus-engine-icon">✦</div>'
            '<div><div class="campus-engine-name">Powered by Gemini AI</div>'
            '<div class="campus-engine-desc">AI-powered academic workspace</div></div></div></div>',
            unsafe_allow_html=True
        )

# Display the authenticated user and sign-out control
render_user_sidebar(user)

# ==========================================
# AI STREAMING ENGINE
# ==========================================

def stream(prompt, image=None):

    history = []

    if page == "Academic AI":

        history = [
            item
            for item in st.session_state.history
            if item[0] == page
        ]

    return ai_stream(
        key,
        model,
        prompt,
        history,
        image
    )

# ==========================================
# AI RESPONSE HANDLER
# ==========================================

def run(prompt, image=None):

    if not key:

        st.error(
            "AI service is not configured. "
            "Please contact the administrator."
        )

        return None

    try:

        full_prompt = (
            f"Language: {lang}\n"
            f"{prompt}"
        )

        answer = st.write_stream(
            stream(full_prompt, image)
        )

        if not answer:

            raise ValueError(
                "No response returned by the AI."
            )

        if not isinstance(answer, str):

            answer = "\n".join(
                str(item) for item in answer
            )

        st.session_state.history.append(
            (page, prompt, answer)
        )

        st.session_state.count += 1

        return answer

    except Exception as e:

        # Detailed debugging in VS Code terminal
        # Redact the configured key if present.

        error_details = traceback.format_exc()

        if key:
            error_details = error_details.replace(
                key,
                "[REDACTED]"
            )

        print("\nAI CAMPUS COPILOT ERROR")
        print("Model:", model)
        print("Error type:", type(e).__name__)
        print(error_details)

        # Safe message for application users

        st.error(
            f"AI response failed ({type(e).__name__}). "
            "Please try again. Check the server terminal "
            "for technical details."
        )

        return None


# ==========================================
# HERO SECTION
# ==========================================

st.markdown(
    """
<div class="hero">
<small>GENERATIVE AI • STUDENT WORKSPACE</small>
<h1>AI Campus Copilot 2.0</h1>
<p>Learn smarter. Explore knowledge. Build your future.</p>
</div>
""",
    unsafe_allow_html=True
)


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    a, b, c = st.columns(3)

    a.metric(
        "Workspace modules",
        8
    )

    b.metric(
        "Session responses",
        st.session_state.count
    )

    c.metric(
        "Quizzes completed",
        len(st.session_state.scores)
    )

    st.subheader("Your AI toolkit")

    modules = [
        (
            "Academic AI",
            "Academic AI",
            "Intelligent conversations"
        ),
        (
            "PDF Knowledge Base",
            "Document Intelligence",
            "Semantic RAG • FAISS / NumPy"
        ),
        (
            "Study Notes",
            "Smart Study Studio",
            "Exam answers and PDF notes"
        ),
        (
            "Quiz Arena",
            "AI Quiz Center",
            "Test your knowledge"
        ),
        (
            "Image AI",
            "Vision AI",
            "Understand diagrams"
        ),
        (
            "Study Planner",
            "Smart Study Planner",
            "Organize your preparation"
        ),
        (
            "Career Assistant",
            "Career Assistant",
            "Placement preparation"
        ),
        (
            "Analytics",
            "Learning Analytics",
            "Monitor your progress"
        )
    ]

    def navigate(target):

        st.session_state.nav = target

    st.button(
        "Launch AI Assistant",
        on_click=navigate,
        args=("Academic AI",),
        type="primary"
    )

    for i in range(0, len(modules), 2):

        columns = st.columns(2)

        for col, (target, title, desc) in zip(
            columns,
            modules[i:i + 2]
        ):

            with col:

                with st.container(border=True):

                    st.subheader(title)

                    st.caption(desc)

                    st.button(
                        "Explore module →",
                        key="go_" + target,
                        on_click=navigate,
                        args=(target,),
                        use_container_width=True
                    )

# ==========================================
# ACADEMIC AI
# ==========================================

elif page == "Academic AI":

    for role, p, a in st.session_state.history:

        if role == page:

            with st.chat_message("user"):
                st.write(p)

            with st.chat_message("assistant"):
                st.markdown(a)

    q = st.chat_input(
        "Ask an academic question"
    )

    if q:

        with st.chat_message("user"):
            st.write(q)

        with st.chat_message("assistant"):
            run(q)

# ==========================================
# PDF KNOWLEDGE BASE
# ==========================================

elif page == "PDF Knowledge Base":

    rag_engine.render(
        run,
        key,
        model,
        lang
    )

# ==========================================
# SMART STUDY STUDIO
# ==========================================

elif page == "Study Notes":

    study_notes.render(
        run,
        key,
        model,
        lang
    )

# ==========================================
# AI QUIZ CENTER
# ==========================================

elif page == "Quiz Arena":

    quiz_engine.render(
        run,
        key,
        model,
        lang
    )

# ==========================================
# VISION AI
# ==========================================

elif page == "Image AI":

    vision_ai.render(
        run,
        key,
        model,
        lang
    )

# ==========================================
# SMART STUDY PLANNER
# ==========================================

elif page == "Study Planner":

    study_planner.render(
        run,
        key,
        model,
        lang
    )

# ==========================================
# CAREER ASSISTANT
# ==========================================

elif page == "Career Assistant":

    career_ai.render(
        run,
        key,
        model,
        lang
    )

# ==========================================
# LEARNING ANALYTICS
# ==========================================

elif page == "Analytics":

    analytics.render(
        run,
        key,
        model,
        lang
    )

# ==========================================
# CONVERSATION HISTORY
# ==========================================

elif page == "History":

    st.subheader("Conversation History")

    if st.button("Clear history"):

        st.session_state.history = []
        st.session_state.count = 0

        st.success("History cleared successfully.")

    for i, (p, q, a) in enumerate(
        reversed(st.session_state.history)
    ):

        with st.expander(
            f"{p} — {q[:70]}"
        ):

            st.markdown(a)

    if st.session_state.history:

        history_text = "\n\n".join(
            f"## {p}\n{q}\n\n{a}"
            for p, q, a
            in st.session_state.history
        )

        st.download_button(
            "Export history",
            data=history_text,
            file_name="history.md",
            mime="text/markdown"
        )


# ==========================================
# ABOUT & MEET THE DEVELOPER
# ==========================================

else:

    st.markdown(
        """
<style>

.developer-section {
    text-align: center;
    padding: 25px 0;
}

.developer-label {
    color: #a78bfa;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 4px;
    text-transform: uppercase;
}

.developer-heading {
    font-size: 38px;
    font-weight: 800;
    color: #f8fafc;
    margin: 15px 0 30px;
}

.developer-card {
    position: relative;
    overflow: hidden;
    text-align: center;
    padding: 45px 30px;
    background: linear-gradient(
        135deg,
        rgba(30, 41, 59, 0.85),
        rgba(46, 16, 101, 0.25)
    );
    border: 1px solid rgba(139, 92, 246, 0.35);
    border-radius: 18px;
    backdrop-filter: blur(15px);
    box-shadow: 0 15px 50px rgba(0, 0, 0, 0.25);
    transition: border-color 0.3s ease;
}

.developer-card:hover {
    border-color: #8b5cf6;
}

.developer-avatar {
    width: 110px;
    height: 110px;
    margin: 0 auto 25px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: linear-gradient(
        135deg,
        #2563eb,
        #9333ea
    );
    border: 3px solid #a78bfa;
    color: white;
    font-size: 38px;
    font-weight: 800;
    box-shadow: 0 0 35px rgba(139, 92, 246, 0.4);
}

.developer-name {
    font-size: 32px;
    font-weight: 800;
    color: #f8fafc;
    margin-bottom: 10px;
}

.developer-role {
    color: #a5b4fc;
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 22px;
}

.developer-bio {
    max-width: 750px;
    margin: 0 auto;
    color: #b8c7dd;
    font-size: 15px;
    line-height: 1.9;
    text-align: justify;
    text-align-last: left;
}

.developer-skills {
    display: flex;
    justify-content: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 25px;
}

.developer-skill {
    background: rgba(139, 92, 246, 0.12);
    border: 1px solid rgba(139, 92, 246, 0.35);
    color: #c4b5fd;
    padding: 8px 15px;
    border-radius: 30px;
    font-size: 13px;
    font-weight: 500;
}

.developer-socials {
    display: flex;
    justify-content: center;
    flex-wrap: wrap;
    gap: 15px;
    margin-top: 30px;
}

.developer-socials a {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    width: 220px;
    min-height: 50px;
    max-width: 100%;
    box-sizing: border-box;
    padding: 12px 20px;
    border-radius: 8px;
    text-decoration: none !important;
    font-size: 14px;
    font-weight: 600;
    transition: all 0.3s ease;
}

.developer-github {
    background: rgba(56, 189, 248, 0.08);
    border: 1px solid rgba(56, 189, 248, 0.5);
    color: #7dd3fc !important;
}

.developer-github:hover {
    background: rgba(56, 189, 248, 0.18);
    box-shadow: 0 0 25px rgba(56, 189, 248, 0.2);
    transform: translateY(-3px);
}

.developer-contact {
    background: linear-gradient(
        110deg,
        #2563eb,
        #7c3aed
    );
    color: white !important;
    border: 1px solid transparent;
}

.developer-contact:hover {
    box-shadow: 0 0 25px rgba(139, 92, 246, 0.4);
    transform: translateY(-3px);
}

.campus-about-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 20px;
    margin-top: 30px;
}

.campus-about-card {
    background: rgba(17, 24, 39, 0.75);
    border: 1px solid rgba(139, 92, 246, 0.25);
    border-radius: 14px;
    padding: 28px;
}

.campus-about-card h3 {
    color: #e2e8f0;
    font-size: 21px;
    margin-bottom: 15px;
}

.campus-about-card p {
    color: #94a3b8;
    font-size: 14px;
    line-height: 1.8;
}

.campus-about-icon {
    font-size: 30px;
    margin-bottom: 10px;
}

.developer-footer {
    margin-top: 40px;
    padding: 25px 10px;
    border-top: 1px solid rgba(139, 92, 246, 0.2);
    text-align: center;
    color: #94a3b8;
    font-size: 13px;
    line-height: 2;
}

.developer-footer strong {
    color: #c4b5fd;
}

@media (max-width: 768px) {

    .developer-card {
        padding: 30px 18px;
    }

    .developer-heading {
        font-size: 28px;
    }

    .developer-name {
        font-size: 25px;
    }

    .developer-role {
        font-size: 14px;
    }

    .campus-about-grid {
        grid-template-columns: 1fr;
    }

    .developer-socials a {
        width: 100%;
        box-sizing: border-box;
    }
}

@media (prefers-reduced-motion: reduce) {
    .developer-card,
    .developer-socials a {
        transition: none;
    }

    .developer-socials a:hover {
        transform: none;
    }
}

</style>

<div class="developer-section"><div class="developer-label">Behind the Innovation</div><div class="developer-heading">Meet the Developer</div></div><div class="developer-card"><div class="developer-avatar">MM</div><div class="developer-name">Mahendra Mamillapalli</div><div class="developer-role">AI&amp;DS Student | Aspiring AI Engineer</div><div class="developer-bio">I am pursuing a B.Tech in Artificial Intelligence and Data Science at Geethanjali Institute of Science and Technology, Nellore, Andhra Pradesh, with a passion for developing intelligent applications using artificial intelligence, machine learning, generative AI and modern web technologies.</div><div class="developer-skills"><span class="developer-skill">Python</span><span class="developer-skill">Machine Learning</span><span class="developer-skill">Generative AI</span><span class="developer-skill">Data Science</span><span class="developer-skill">Web Development</span></div><div class="developer-socials"><a class="developer-github" href="https://github.com/mahii242606-blip" target="_blank" rel="noopener noreferrer">View GitHub Profile</a><a class="developer-contact" href="https://mail.google.com/mail/?view=cm&amp;fs=1&amp;to=mahii242606%40gmail.com" target="_blank" rel="noopener noreferrer">Contact Me</a></div></div><div class="campus-about-grid"><div class="campus-about-card"><div class="campus-about-icon">🎓</div><h3>About AI Campus Copilot</h3><p>AI Campus Copilot is an intelligent academic workspacedesigned to support students through Generative AI,semantic document retrieval, interactive quizzes,study planning and career preparation.</p></div><div class="campus-about-card"><div class="campus-about-icon">🛡️</div><h3>Responsible AI &amp; Safety</h3><p>This application is an educational prototype and notan official college service. AI-generated responsesmay contain errors. Students should verify importantacademic information independently.Document excerpts and images are sent to Geminiwhen requested. Avoid uploading sensitive materials.</p></div></div><div class="developer-footer">AI Campus Copilot 2.0 | Powered by Gemini AI<br>Designed &amp; Developed by<strong>Mahendra Mamillapalli</strong></div>
""",
        unsafe_allow_html=True
    )
