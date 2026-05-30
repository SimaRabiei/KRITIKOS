# =============================================================================
# KRITIKOS — Personalised AI Reflection Recommender  [API VERSION]
# =============================================================================
# This is the Groq API version of the app.
# Run it from your terminal inside VS Code with:
#   streamlit run kritikos_app_API.py
#
# This version uses the Groq API (llama3-8b-8192) to dynamically generate
# Socratic questions and personalised tips instead of the offline question pool.
#
# TECHNIQUES USED:
#   • Groq API (LLM)      — Dynamic question + tip generation
#   • Streamlit           — W6: Creating a Dashboard
#   • python-dotenv       — Secure API key loading from .env
# =============================================================================

# --- Imports ------------------------------------------------------------------

import streamlit as st
import os
from groq import Groq
from dotenv import load_dotenv

# Load the GROQ_API_KEY from the .env file in the same folder
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
groq_client = Groq(api_key=GROQ_API_KEY)

# --- Page configuration -------------------------------------------------------

st.set_page_config(
    page_title="KRITIKOS",                      # Browser tab title
    page_icon="Kritikos_Logo_3_Los_Scherp.png", # Browser tab icon — the actual KRITIKOS blue owl PNG
    layout="centered",       # Centre the content column on screen
    initial_sidebar_state="collapsed",  # Hide the sidebar — we don't need it
)

# --- CSS styling --------------------------------------------------------------
# We inject custom CSS to make the app look like the KRITIKOS Figma popup:
# white card on a teal background, teal buttons, rounded corners.

st.markdown("""
<style>
/* ── Page background ── */
.stApp {
    background-color: #e8f4f6;  /* very light teal, like the extension backdrop */
}

/* ── Main popup card ── */
section.main > div {
    background: #ffffff;
    border: 2px solid #1B7A8C;
    border-radius: 16px;
    padding: 2rem 2rem 1.5rem 2rem;
    max-width: 480px;
    margin: 2rem auto;
    box-shadow: 0 4px 24px rgba(27,122,140,0.12);
}

/* ── Slider: all elements in teal ── */
/* Filled track (the coloured portion to the left of the thumb) */
div[data-testid="stSlider"] [data-testid="stSliderTrackFill"] {
    background: #1B7A8C !important;
}
/* Thumb circle — black */
div[data-testid="stSlider"] [data-testid="stSliderThumb"] {
    background-color: #000000 !important;
    border-color: #000000 !important;
}
div[data-testid="stSlider"] [data-testid="stSliderThumb"] > div {
    background-color: #000000 !important;
}
/* Value label shown above the thumb */
div[data-testid="stSlider"] [data-testid="stSliderThumbValue"] {
    color: #1B7A8C !important;
}
/* Catch-all for any remaining red spans inside the slider */
div[data-testid="stSlider"] span {
    color: #1B7A8C !important;
}
div[data-testid="stSlider"] > div > div > div {
    background: #1B7A8C !important;
}

/* ── Teal primary buttons ── */
div.stButton > button {
    background-color: #1B7A8C;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 0.55rem 1.4rem;
    font-size: 0.95rem;
    font-weight: 600;
    width: 100%;
    white-space: nowrap;
    text-align: center;
    justify-content: center;
    display: flex;
    align-items: center;
    transition: background 0.2s;
}
div.stButton > button:hover {
    background-color: #155f6e;  /* slightly darker teal on hover */
    color: #ffffff;
}

/* ── Summary action buttons: Download + Start new session look identical ── */
.summary-action-btn div.stButton > button,
div.stDownloadButton > button {
    background: transparent !important;
    border: 2px solid #1B7A8C !important;
    color: #1B7A8C !important;
    border-radius: 10px !important;
    font-size: 1rem !important;
    padding: 0.55rem 1.2rem !important;
    font-weight: 500 !important;
    width: 100% !important;
    text-align: center !important;
    justify-content: center !important;
}
.summary-action-btn div.stButton > button:hover,
div.stDownloadButton > button:hover {
    background: #e8f4f6 !important;
}

/* ── Save button: full width so text centres inside the box ── */
.save-btn div.stButton > button {
    width: 100% !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    text-align: center !important;
    padding-left: 0 !important;
    padding-right: 0 !important;
}

/* ── Arrow-only nav buttons: no box, just the arrow symbol ── */
.arrow-btn div.stButton > button {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: #1B7A8C !important;
    font-size: 1.3rem !important;
    width: auto !important;
    padding: 0.2rem 0.4rem !important;
    font-weight: 400 !important;
}
.arrow-btn div.stButton > button:hover {
    background: transparent !important;
    color: #155f6e !important;
}

/* ── Secondary / ghost buttons (used for options and X) ── */
div.stButton > button[kind="secondary"] {
    background-color: #ffffff;
    color: #1B7A8C;
    border: 1.5px solid #1B7A8C;
}
div.stButton > button[kind="secondary"]:hover {
    background-color: #e8f4f6;
}

/* ── Step indicator text ── */
.step-indicator {
    font-size: 0.75rem;
    color: #888888;
    text-align: right;
    margin-bottom: 0.5rem;
}

/* ── Section headers ── */
h1, h2, h3 {
    color: #1B7A8C;
}

/* ── Small helper text ── */
.helper-text {
    font-size: 0.82rem;
    color: #666666;
    margin-top: -0.4rem;
}

/* ── Answer summary box ── */
.summary-box {
    background: #f0f9fb;
    border-left: 4px solid #1B7A8C;
    padding: 0.8rem 1rem;
    border-radius: 6px;
    margin-bottom: 0.6rem;
    font-size: 0.9rem;
}

/* ── Tip highlight box ── */
.tip-box {
    background: #1B7A8C;
    color: #ffffff;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-top: 1rem;
    font-size: 0.93rem;
}
</style>
""", unsafe_allow_html=True)
# `unsafe_allow_html=True` lets us inject raw HTML/CSS into the Streamlit page.

# =============================================================================
# GROQ API — QUESTION + TIP GENERATION
# =============================================================================

def ask_groq(prompt):
    """Send a prompt to Groq and return the response text."""
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=200,
    )
    return response.choices[0].message.content.strip()

def select_q1(role, workflow, style):
    """Generate Q1 via Groq based on user settings."""
    style_map = {"short": "quick and simple", "balanced": "moderately deep",
                 "indepth": "deep and thoughtful", "manual": "minimal"}
    style_desc = style_map.get(style, "balanced")
    prompt = (
        f"You are KRITIKOS, a Socratic reflection assistant. "
        f"Generate ONE single Socratic question to help a {role} reflect on their AI use "
        f"during a '{workflow.replace('_',' ')}' task. "
        f"The question should be {style_desc}. "
        f"Return ONE short, single question only — not two questions combined with 'and'. No explanation, no numbering, no quotes. Maximum 15 words."
    )
    question = ask_groq(prompt)
    return question, "q1"

def select_q2(role, workflow, style, previous_q, previous_answer):
    """Generate Q2 via Groq, building on Q1 and the user's answer."""
    style_map = {"short": "quick and simple", "balanced": "moderately deep",
                 "indepth": "deep and thoughtful", "manual": "minimal"}
    style_desc = style_map.get(style, "balanced")
    context = f"The user answered: '{previous_answer}'" if previous_answer.strip() else "The user did not answer."
    prompt = (
        f"You are KRITIKOS, a Socratic reflection assistant. "
        f"A {role} is working on a '{workflow.replace('_',' ')}' task using AI. "
        f"You already asked them: '{previous_q}'. {context} "
        f"Generate ONE new Socratic follow-up question that goes deeper, exploring a DIFFERENT angle. "
        f"The question should be {style_desc}. "
        f"Return ONE short, single question only — not two questions combined with 'and'. No explanation, no numbering, no quotes. Maximum 15 words."
    )
    question = ask_groq(prompt)
    return question, "q2"

def select_q3(role, workflow, style, previous_questions, previous_answers):
    """Generate Q3 via Groq, building on Q1+Q2 and the user's answers."""
    style_map = {"short": "quick and simple", "balanced": "moderately deep",
                 "indepth": "deep and thoughtful", "manual": "minimal"}
    style_desc = style_map.get(style, "balanced")
    history = ""
    for i, (q, a) in enumerate(zip(previous_questions, previous_answers), 1):
        ans = a if a.strip() else "no answer"
        history += f"Q{i}: '{q}' → Answer: '{ans}'. "
    prompt = (
        f"You are KRITIKOS, a Socratic reflection assistant. "
        f"A {role} is working on a '{workflow.replace('_',' ')}' task using AI. "
        f"So far in this session: {history}"
        f"Generate ONE final Socratic question that encourages reflection on dependency, "
        f"authorship, or the role AI played in their thinking. "
        f"The question should be {style_desc} and cover a completely new angle. "
        f"Return ONE short, single question only — not two questions combined with 'and'. No explanation, no numbering, no quotes. Maximum 15 words."
    )
    question = ask_groq(prompt)
    return question, "q3"

def prefetch_q1():
    """Generate Q1 via Groq and store it in session state before navigating."""
    if not st.session_state.get("q1_question"):
        with st.spinner("Preparing your first question…"):
            q1_q, q1_theme = select_q1(
                role     = st.session_state.get("role")     or "student",
                workflow = st.session_state.get("workflow") or "other",
                style    = st.session_state.get("style")    or "balanced",
            )
            st.session_state.q1_question = q1_q
            st.session_state.q1_theme    = q1_theme

def generate_why(question, role, workflow, q_number):
    """Generate a fresh explanation via Groq for why this specific question is being asked."""
    prompt = (
        f"You are KRITIKOS, a Socratic reflection assistant. "
        f"You just asked a {role} working on '{workflow.replace('_', ' ')}' this question: '{question}'. "
        f"In 2 sentences max, explain WHY you are asking this specific question — "
        f"what reflective purpose it serves for this person. "
        f"Start with 'KRITIKOS asks this question'. Be concise and specific to the question above. "
        f"Return only the explanation — no intro, no quotes."
    )
    return ask_groq(prompt)

def generate_tip(role, workflow, q1_answer, q2_answer, q3_answer, **kwargs):
    """Generate a personalised tip via Groq based on all answers."""
    answers = " | ".join(
        a for a in [q1_answer, q2_answer, q3_answer] if a.strip()
    ) or "The user did not provide any answers."
    prompt = (
        f"You are KRITIKOS, a Socratic reflection assistant. "
        f"A {role} just completed a reflection session about their AI use during '{workflow.replace('_',' ')}'. "
        f"Their answers were: {answers}. "
        f"Write ONE short, practical, and encouraging tip (2-3 sentences max) to help them "
        f"use AI more reflectively in future. Be specific to what they shared. "
        f"Return only the tip — no intro, no label, no quotes."
    )
    return ask_groq(prompt)

# =============================================================================
# SESSION STATE INITIALISATION
# =============================================================================
# Streamlit re-runs the entire script from top to bottom every time the user
# interacts with anything. `st.session_state` is a dictionary that persists
# between those re-runs — it is how we remember where the user is in the flow.

def init_state():
    """Initialise every session-state variable if it does not exist yet."""

    if "screen" not in st.session_state:
        st.session_state.screen = "welcome"
        # `screen` controls which page is shown. Starts at the welcome screen.

    if "role" not in st.session_state:
        st.session_state.role = None
        # Will be "student" or "teacher" after Step 3 of settings.

    if "workflow" not in st.session_state:
        st.session_state.workflow = None
        # Will be the user's chosen workflow (e.g., "essay_writing").

    if "style" not in st.session_state:
        st.session_state.style = None
        # Will be "short", "balanced", or "indepth".

    if "frequency" not in st.session_state:
        st.session_state.frequency = None
        # Will be "every_session", "daily", or "weekly" (stored for future use).

    if "intent_tag" not in st.session_state:
        st.session_state.intent_tag = None
        # Will be one of the session_intent_tag values from the CSV:
        # "stuck", "explore", "write_for_me", "check_own_work"

    if "q1_answer" not in st.session_state:
        st.session_state.q1_answer = ""
        # Free-text answer the user types on the Q1 screen.

    if "q2_question" not in st.session_state:
        st.session_state.q2_question = None
        # The question text selected by TF-IDF + KNN for Q2.

    if "q2_theme" not in st.session_state:
        st.session_state.q2_theme = None
        # The theme of the Q2 question; used so Q3 picks a DIFFERENT theme.

    if "q2_answer" not in st.session_state:
        st.session_state.q2_answer = ""
        # Free-text answer the user types on the Q2 screen.

    if "q3_question" not in st.session_state:
        st.session_state.q3_question = None
        # The question text selected randomly (different theme) for Q3.

    if "q3_answer" not in st.session_state:
        st.session_state.q3_answer = ""
        # Free-text answer the user types on the Q3 screen.

    if "questions_asked" not in st.session_state:
        st.session_state.questions_asked = 0
        # Counter: how many reflective questions has the user actually answered?
        # Used in the summary to report engagement level.

    if "used_q_ids" not in st.session_state:
        st.session_state.used_q_ids = []
        # Tracks IDs of questions already shown so Q2 and Q3 never repeat Q1.

    if "q1_question" not in st.session_state:
        st.session_state.q1_question = None
    if "q1_theme" not in st.session_state:
        st.session_state.q1_theme = None

init_state()
# Run the initialisation function immediately when the script starts.

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def go_to(screen_name):
    """Navigate to a different screen by updating session state."""
    st.session_state.screen = screen_name
    # Changing `screen` causes Streamlit to re-run the script, and the new
    # screen's render function will be called instead of the current one.

def quit_session():
    """Reset the entire session and return to the welcome screen."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]
        # Delete every key in session_state to wipe all progress.
    init_state()
    # Re-initialise with default values so the welcome screen renders cleanly.

def x_button():
    """Render the persistent ✕ close button in the top-right corner."""
    col_spacer, col_x = st.columns([8, 1])
    # Create two columns: a wide spacer and a narrow button column.
    # This pushes the ✕ to the right edge of the popup.
    with col_x:
        if st.button("✕", key="x_btn_" + st.session_state.screen):
            # Each screen must have a unique button key (Streamlit requirement),
            # so we append the screen name to "x_btn_".
            quit_session()
            # Call quit_session() which resets state and returns to welcome.
            st.rerun()
            # `st.rerun()` forces Streamlit to re-run the script immediately,
            # so the welcome screen appears without waiting for the next event.


def generate_tip(role, workflow, intent_tag, q1_answer, q2_answer, q3_answer):
    """
    Generate a personalised closing tip using a rule-based dictionary lookup.
    NO LLM is used here — this is purely deterministic logic.

    The tip is chosen based on role + workflow + intent_tag.
    This matches the 'rule-based system' concept from the course.
    """

    # Build a lookup dictionary: (role, workflow, intent_tag) → tip text.
    tip_library = {

        # ── STUDENT tips ──────────────────────────────────────────────────────

        ("student", "essay_writing", "stuck"):
            "Try writing a rough one-sentence version of your argument before asking AI again. "
            "Even a messy draft makes it easier to judge whether AI output actually fits your thinking.",

        ("student", "essay_writing", "explore"):
            "Before your next session, write three bullet points of your own position. "
            "Use AI to challenge those points — not to generate them.",

        ("student", "essay_writing", "write_for_me"):
            "Highlight every sentence in your draft that you could explain out loud without notes. "
            "Those are the sentences that are truly yours.",

        ("student", "essay_writing", "check_own_work"):
            "Read your essay aloud and pause at any claim that feels uncertain. "
            "Those pauses are the spots to verify independently — not just with AI.",

        ("student", "literature_review", "stuck"):
            "Search Google Scholar for one keyword from your topic and open the first result yourself. "
            "Reading one abstract without AI re-builds the skill faster than you think.",

        ("student", "literature_review", "explore"):
            "For each source AI suggests, add one source you found independently. "
            "That 50/50 habit keeps your review genuinely yours.",

        ("student", "literature_review", "write_for_me"):
            "Read the abstract and conclusion of each source before trusting AI's summary. "
            "Abstracts take two minutes and tell you if the source is really relevant.",

        ("student", "literature_review", "check_own_work"):
            "Pick the three most important claims in your review and trace each one back to the original source. "
            "If you cannot, those claims need re-checking.",

        ("student", "coding", "stuck"):
            "Before asking AI for a solution, write a comment explaining what the function should do. "
            "Often that comment is enough to get unstuck without AI.",

        ("student", "coding", "explore"):
            "After AI gives you code, delete it and try to write a version from memory. "
            "Even if it is wrong, the attempt builds understanding that copy-paste does not.",

        ("student", "coding", "write_for_me"):
            "Add a comment above every function explaining what it does in your own words. "
            "If you cannot write the comment, you do not yet understand the code.",

        ("student", "coding", "check_own_work"):
            "Run your code with one unexpected input (e.g., an empty list or a negative number). "
            "Edge cases reveal gaps that AI-generated code often misses.",

        ("student", "other", "stuck"):
            "Break the task into three smaller steps and try the first step alone before using AI.",

        ("student", "other", "explore"):
            "Write down what you already know about this topic before reading AI output. "
            "Comparing your prior knowledge to AI's answer is a learning exercise in itself.",

        ("student", "other", "write_for_me"):
            "Identify the one part of this task that is most specifically about your context — "
            "that part AI cannot know. Make sure that part is yours.",

        ("student", "other", "check_own_work"):
            "Put AI's output aside and re-do the task from scratch for five minutes. "
            "Even a partial attempt sharpens your ability to evaluate AI's version.",

        # ── TEACHER tips ──────────────────────────────────────────────────────

        ("teacher", "lesson_planning", "stuck"):
            "Think of one student in your class who would struggle with the AI-suggested structure. "
            "Adapting the plan for that student is something only you can do.",

        ("teacher", "lesson_planning", "explore"):
            "Draft the lesson objective in your own words before looking at AI's suggestion. "
            "Your professional knowledge of the class should lead — AI should refine, not replace.",

        ("teacher", "lesson_planning", "write_for_me"):
            "Review the plan and mark every element that you would not have included based on "
            "your knowledge of your students. Remove or adapt those elements.",

        ("teacher", "lesson_planning", "check_own_work"):
            "Ask yourself: could you teach this lesson without the AI plan in front of you? "
            "If not, spend ten minutes internalising the structure before class.",

        ("teacher", "feedback_generation", "stuck"):
            "Write one sentence of your own observation about the student before reading AI's feedback. "
            "That observation is the most valuable thing you can add.",

        ("teacher", "feedback_generation", "explore"):
            "Compare AI's feedback to what you would have written from memory. "
            "The gaps between the two are exactly where your professional judgment matters most.",

        ("teacher", "feedback_generation", "write_for_me"):
            "Add at least one specific example from your direct observation of this student. "
            "No AI has seen their body language, effort, or classroom behaviour — you have.",

        ("teacher", "feedback_generation", "check_own_work"):
            "Read the feedback as if you were the student receiving it. "
            "Does it sound like it knows them? If not, personalise it before sending.",

        ("teacher", "research_writing", "stuck"):
            "Write a one-paragraph summary of your argument in your own words. "
            "This keeps your scholarly voice present even when AI helps with structure.",

        ("teacher", "research_writing", "explore"):
            "Identify one claim in your draft that you believe but AI did not suggest. "
            "Build your argument around that claim — it is your unique contribution.",

        ("teacher", "research_writing", "write_for_me"):
            "Open each source yourself and read the relevant section. "
            "Citing a source you have not read is an intellectual risk — "
            "AI summaries are often accurate but occasionally wrong.",

        ("teacher", "research_writing", "check_own_work"):
            "Read your abstract and ask: does this reflect my actual argument, or AI's? "
            "If the abstract does not sound like you, rewrite it from scratch.",

        ("teacher", "other", "stuck"):
            "Name the professional skill this task requires, then ask yourself: "
            "how much of that skill am I exercising right now versus delegating?",

        ("teacher", "other", "explore"):
            "Write a two-sentence version of your professional instinct on this topic "
            "before reading AI's output. Use AI to pressure-test your instinct, not replace it.",

        ("teacher", "other", "write_for_me"):
            "Identify the decision in this task that only you can make given your context. "
            "Make sure you make that decision explicitly — do not let AI default it.",

        ("teacher", "other", "check_own_work"):
            "Describe your process to an imaginary colleague in one minute. "
            "The parts you stumble over are the parts most worth revisiting.",
    }

    # Build the lookup key from the user's personalisation settings.
    key = (role, workflow, intent_tag)

    tip = tip_library.get(key)
    # `.get(key)` returns the tip if the key exists, or None if it does not.

    if tip is None:
        # Fallback tip if no exact match (e.g., unexpected combination).
        tip = ("Next time, try to identify the one part of your AI-assisted task "
               "that only you — with your specific knowledge and context — could contribute. "
               "Protecting that contribution is what keeps the work genuinely yours.")

    return tip

def compute_reliance_score(q1_answer, q2_answer, q3_answer):
    """
    Compute a simple reliance score using descriptive statistics (W4).

    The score is based on how much the user wrote — a very short answer
    to a reflective question often signals they have not thought deeply.
    Longer answers suggest more active engagement.

    This is a heuristic, not a psychological measure.
    """
    answers = [q1_answer, q2_answer, q3_answer]
    # Collect all three answers in a list so we can summarise them.

    lengths = [len(a.strip().split()) for a in answers if a.strip()]
    # For each non-empty answer, count the number of words (split on whitespace).
    # `.strip()` removes leading/trailing spaces.
    # `.split()` splits on any whitespace and returns a list of words.

    if not lengths:
        return "low engagement"
        # If no answers were given at all, flag low engagement.

    mean_length = sum(lengths) / len(lengths)
    # Arithmetic mean (W4: Descriptive Statistics).
    # Average word count per answer.

    if mean_length >= 20:
        return "high reflection"
        # Detailed answers (≥20 words on average) suggest deep thinking.
    elif mean_length >= 8:
        return "moderate reflection"
        # Medium-length answers suggest some thought.
    else:
        return "surface reflection"
        # Very short answers suggest the user is rushing.

# =============================================================================
# SCREEN RENDER FUNCTIONS
# =============================================================================
# Each function below renders one full screen.
# The `if st.session_state.screen == "..."` block at the bottom calls the
# right function based on the current screen value.

# ── Screen 1: Welcome ─────────────────────────────────────────────────────────

def screen_welcome():
    """Render the Welcome screen."""

    x_button()
    # Always show the ✕ button at the top so the user can exit at any time.

    # Owl logo — base64-encoded and embedded in a centred HTML div.
    # This is the most reliable way to centre an image in Streamlit:
    # st.image() left-aligns inside its column, but an HTML <img> inside a
    # flex container centres perfectly with the title text below it.
    import base64
    with open("Kritikos_Logo_3_Los_Scherp.png", "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()
    # `base64.b64encode` converts the binary PNG file into a text string
    # that can be embedded directly inside an HTML src attribute.

    st.markdown(
        f"<div style='display:flex; justify-content:center; margin-bottom:0.5rem;'>"
        f"<img src='data:image/png;base64,{img_b64}' width='160'/>"
        f"</div>",
        unsafe_allow_html=True
    )
    # `display:flex; justify-content:center` centres the image horizontally
    # so it aligns exactly with the "Welcome to KRITIKOS" title below.

    # Title: centred, aligned with the owl above it.
    st.markdown(
        "<h2 style='text-align:center;'>Welcome to KRITIKOS</h2>",
        unsafe_allow_html=True
    )

    st.markdown("---")

    # Two paragraphs: left-aligned (no text-align → defaults to left).
    st.markdown("""
    <p style='color:#444; font-size:0.95rem; line-height:1.6;'>
        I support your reflective AI usage through optional guidance and critical questions.
        You control when and how reflection appears.
    </p>
    <p style='color:#444; font-size:0.95rem; line-height:1.6;'>
        <strong>How it works:</strong> I'll ask you up to 3 reflective questions about your AI use,
        tailored to your preferred setting, followed by a personalized summary and tip at the end!
    </p>
    """, unsafe_allow_html=True)

    st.markdown("")

    # Three buttons: left-aligned, stacked vertically.
    # No column trick — they sit naturally on the left edge of the content area.
    if st.button("▶  Start session", key="btn_start"):
        # Assign defaults if user skipped Settings.
        if st.session_state.role is None:
            st.session_state.role      = "student"
        if st.session_state.workflow is None:
            st.session_state.workflow  = "other"
        if st.session_state.style is None:
            st.session_state.style     = "balanced"
        if st.session_state.frequency is None:
            st.session_state.frequency = "every_session"
        prefetch_q1()
        go_to("question_1")
        st.rerun()

    if st.button("⚙️  Settings", key="btn_settings"):
        go_to("settings_style")
        st.rerun()

    if st.button("🔒  About privacy", key="btn_privacy"):
        go_to("privacy")
        st.rerun()

# ── Screen 2: Privacy ─────────────────────────────────────────────────────────

def screen_privacy():
    """Render the Privacy screen — matches the Figma layout."""

    # ── Header row: small owl + title + X ─────────────────────────────────────
    col_owl, col_title, col_x = st.columns([1, 6, 1])

    with col_owl:
        import base64
        with open("Kritikos_Logo_3_Los_Scherp.png", "rb") as f:
            img_b64 = base64.b64encode(f.read()).decode()
        st.markdown(
            f"<img src='data:image/png;base64,{img_b64}' width='52' style='margin-top:4px;'/>",
            unsafe_allow_html=True
        )
        # Small owl icon in the top-left, matching the Figma header.

    with col_title:
        st.markdown(
            "<h3 style='margin:0; padding-top:6px;'>How KRITIKOS handles privacy?</h3>",
            unsafe_allow_html=True
        )

    with col_x:
        if st.button("✕", key="x_btn_privacy"):
            quit_session()
            st.rerun()

    st.markdown("---")

    # ── Does / Don'ts two-column table ────────────────────────────────────────
    col_does, col_divider, col_donts = st.columns([5, 1, 5])

    with col_does:
        st.markdown("<p style='font-weight:700; color:#1B7A8C; margin-bottom:0.5rem;'>Does</p>", unsafe_allow_html=True)
        st.markdown("""
- Asks reflective questions during AI-supported work.
- Uses your selected preferences to time reflections.
- Runs as an optional browser extension.
""")

    with col_divider:
        # Vertical line rendered as a narrow right-bordered div.
        st.markdown(
            "<div style='border-left:1.5px solid #1B7A8C; height:200px; margin:0 auto;'></div>",
            unsafe_allow_html=True
        )

    with col_donts:
        st.markdown("<p style='font-weight:700; color:#1B7A8C; margin-bottom:0.5rem;'>Don'ts</p>", unsafe_allow_html=True)
        st.markdown("""
- Monitor browsing activity continuously.
- Store prompts automatically.
- Send personal academic data to external servers.
- Force interruptions.
""")

    st.markdown("---")

    # ── User control box (dashed teal border) ─────────────────────────────────
    st.markdown("""
<div style='padding: 0.2rem 0;'>
    <p style='font-weight:700; margin-bottom:0.5rem; color:#1B7A8C;'>User control</p>
    <ul style='margin:0; padding-left:1.2rem; color:#444; font-size:0.93rem; line-height:1.8;'>
        <li>Reflection can be paused anytime.</li>
        <li>Preferences can be changed anytime.</li>
        <li>Reflection timing is user-controlled.</li>
    </ul>
</div>
""", unsafe_allow_html=True)
    # Dashed teal box matches the Figma "User control" section.

    st.markdown("")

    # ── Bottom buttons: Back (left) | spacer | Start session (right) ──────────
    col_back, col_spacer, col_start = st.columns([1, 2, 1])

    with col_back:
        st.markdown("<div class='arrow-btn'>", unsafe_allow_html=True)
        if st.button("←", key="btn_back_privacy"):
            go_to("welcome")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with col_start:
        if st.button("▶  Start session", key="btn_start_from_privacy"):
            # Apply defaults if the user skipped Settings.
            if st.session_state.role is None:
                st.session_state.role      = "student"
            if st.session_state.workflow is None:
                st.session_state.workflow  = "other"
            if st.session_state.style is None:
                st.session_state.style     = "balanced"
            if st.session_state.frequency is None:
                st.session_state.frequency = "every_session"
            prefetch_q1()
            go_to("question_1")
            st.rerun()

# ── Settings screens (Steps 1–4) ───────────────────────────────────────────────

def screen_settings_style():
    """Step 1 of 4: Choose reflection style."""

    # ── Header row: owl (left) + X (right), same alignment ───────────────────
    import base64
    with open("Kritikos_Logo_3_Los_Scherp.png", "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()

    col_owl, col_spacer, col_x = st.columns([1, 8, 1])
    with col_owl:
        st.markdown(
            f"<img src='data:image/png;base64,{img_b64}' width='52' style='margin-top:4px;'/>",
            unsafe_allow_html=True
        )
    with col_x:
        if st.button("✕", key="x_btn_settings_style"):
            quit_session()
            st.rerun()

    st.markdown("## How deep should my questions go?")
    st.markdown(
        "<div class='helper-text'>Choose the style that fits how much deep you'd like to interact with me in this session:</div>",
        unsafe_allow_html=True
    )
    st.markdown("")

    options = {
        "🌱  Quick check-in":
            ("short",
             "Short, direct questions. Takes about 2 minutes."),
        "🌿  Balanced reflection":
            ("balanced",
             "A mix of quick and deeper questions. Takes about 4 minutes."),
        "🌳  In-depth exploration":
            ("indepth",
             "Longer, more challenging questions. Takes about 7 minutes."),
        "🎛️  Manual only":
            ("manual",
             "KRITIKOS only appears when you activate it. Maximum user control."),
    }

    for label, (value, description) in options.items():
        if st.button(label, key=f"style_{value}"):
            st.session_state.style = value
            go_to("settings_frequency")
            st.rerun()
        st.markdown(
            f"<div class='helper-text'>{description}</div><br>",
            unsafe_allow_html=True
        )

    # Back (left) | Step 1 of 4 (centre) | spacer (right)
    col_back, col_step, col_right = st.columns([1, 8, 1])

    with col_back:
        st.markdown("<div class='arrow-btn'>", unsafe_allow_html=True)
        if st.button("←", key="btn_back_settings_style"):
            go_to("welcome")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with col_step:
        st.markdown(
            "<div style='text-align:center; color:#888; font-size:0.78rem; padding-top:1rem;'>Step 1 of 4</div>",
            unsafe_allow_html=True
        )

def screen_settings_frequency():
    """Step 2 of 4: Choose reflection frequency."""

    import base64
    with open("Kritikos_Logo_3_Los_Scherp.png", "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()

    col_owl, col_spacer, col_x = st.columns([1, 8, 1])
    with col_owl:
        st.markdown(
            f"<img src='data:image/png;base64,{img_b64}' width='52' style='margin-top:4px;'/>",
            unsafe_allow_html=True
        )
    with col_x:
        if st.button("✕", key="x_btn_settings_frequency"):
            quit_session()
            st.rerun()

    st.markdown("## How often should KRITIKOS check in?")
    st.markdown(
        "<div class='helper-text'>Set how many minutes you'd like between reflections during AI-supported work.</div>",
        unsafe_allow_html=True
    )
    st.markdown("")

    # Slider + "minutes" label on the same row.
    col_slider, col_label = st.columns([6, 1])

    with col_slider:
        frequency_minutes = st.slider(
            label="Reflection interval",
            min_value=5,
            max_value=30,
            step=5,
            value=st.session_state.frequency if isinstance(st.session_state.frequency, int) else 15,
            label_visibility="collapsed",
            # Hide the label — the heading above already explains the purpose.
        )
        # st.slider renders a draggable range slider (W6).
        # min=5, max=30, step=5 gives exactly: 5, 10, 15, 20, 25, 30.

    with col_label:
        st.markdown(
            "<div style='margin-top:0.5rem; color:#444; font-size:0.95rem;'>minutes</div>",
            unsafe_allow_html=True
        )
        # "minutes" sits directly to the right of the slider so the unit is always visible.

    st.markdown("")

    # Bottom row: Back | Step 2 of 4 (centre) | Next →
    # [1, 8, 1] matches the header row so X and Next align vertically.
    col_back, col_step, col_next = st.columns([1, 8, 1])

    with col_back:
        st.markdown("<div class='arrow-btn'>", unsafe_allow_html=True)
        if st.button("←", key="btn_back_settings_frequency"):
            go_to("settings_style")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with col_step:
        st.markdown(
            "<div style='text-align:center; color:#888; font-size:0.78rem; padding-top:1rem;'>Step 2 of 4</div>",
            unsafe_allow_html=True
        )

    with col_next:
        st.markdown("<div class='arrow-btn'>", unsafe_allow_html=True)
        if st.button("→", key="btn_freq_next"):
            st.session_state.frequency = frequency_minutes
            go_to("settings_role")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

def screen_settings_role():
    """Step 3 of 4: Choose role."""

    import base64
    with open("Kritikos_Logo_3_Los_Scherp.png", "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()

    col_owl, col_spacer, col_x = st.columns([1, 8, 1])
    with col_owl:
        st.markdown(
            f"<img src='data:image/png;base64,{img_b64}' width='52' style='margin-top:4px;'/>",
            unsafe_allow_html=True
        )
    with col_x:
        if st.button("✕", key="x_btn_settings_role"):
            quit_session()
            st.rerun()

    st.markdown("## Are you a student or a teacher?")
    st.markdown(
        "<div class='helper-text'>This helps me ask questions that are relevant to your role.</div>",
        unsafe_allow_html=True
    )
    st.markdown("")

    # Student and Teacher buttons, each followed by a description — same spacing as Step 1.
    if st.button("🎓  Student", key="role_student"):
        st.session_state.role = "student"
        go_to("settings_workflow")
        st.rerun()

    if st.button("🏫  Teacher", key="role_teacher"):
        st.session_state.role = "teacher"
        go_to("settings_workflow")
        st.rerun()

    # Bottom row: ← (left) | Step 3 of 4 (centre) | → (right), same as Step 2.
    col_back3, col_step3, col_next3 = st.columns([1, 8, 1])

    with col_back3:
        st.markdown("<div class='arrow-btn'>", unsafe_allow_html=True)
        if st.button("←", key="btn_back_settings_role"):
            go_to("settings_frequency")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with col_step3:
        st.markdown(
            "<div style='text-align:center; color:#888; font-size:0.78rem; padding-top:1rem;'>Step 3 of 4</div>",
            unsafe_allow_html=True
        )

    # No Next button on this screen — selecting Student or Teacher advances automatically.

def screen_settings_workflow():
    """Step 4 of 4: Choose workflow context."""

    import base64
    with open("Kritikos_Logo_3_Los_Scherp.png", "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()

    col_owl, col_spacer, col_x = st.columns([1, 8, 1])
    with col_owl:
        st.markdown(
            f"<img src='data:image/png;base64,{img_b64}' width='52' style='margin-top:4px;'/>",
            unsafe_allow_html=True
        )
    with col_x:
        if st.button("✕", key="x_btn_settings_workflow"):
            quit_session()
            st.rerun()

    st.markdown("## What kind of work are you doing?")
    st.markdown(
        "<div class='helper-text'>Choose the type of task you are using AI for in this session:</div>",
        unsafe_allow_html=True
    )
    st.markdown("")

    role = st.session_state.role or "student"

    if role == "student":
        options = {
            "✍️  Writing an essay":        "essay_writing",
            "📚  Literature review":        "literature_review",
            "💻  Coding / programming":     "coding",
            "🔲  Something else":           "other",
        }
    else:
        options = {
            "📝  Planning a lesson":        "lesson_planning",
            "💬  Writing student feedback": "feedback_generation",
            "🔬  Research writing":         "research_writing",
            "🔲  Something else":           "other",
        }

    # Workflow buttons select the option and highlight it — they do NOT navigate.
    # The user clicks Save to confirm and proceed.
    # Reset selection each time this screen is entered so Save stays hidden
    # until the user explicitly picks an option in this visit.
    if st.session_state.get("_workflow_screen_visited") != st.session_state.get("screen"):
        st.session_state.workflow_temp = None
        st.session_state["_workflow_screen_visited"] = st.session_state.get("screen")

    for label, value in options.items():
        selected = st.session_state.workflow_temp == value
        # Show a ✓ prefix on the currently selected option.
        display_label = ("✅  " + label.strip()) if selected else label
        if st.button(display_label, key=f"wf_{value}"):
            st.session_state.workflow_temp = value
            st.rerun()

    st.markdown("")

    # Bottom row: ← | Step 4 of 4 (centre) | Save (right, under X)
    col_back4, col_step4, col_save4 = st.columns([1, 8, 1])

    with col_back4:
        st.markdown("<div class='arrow-btn'>", unsafe_allow_html=True)
        if st.button("←", key="btn_back_settings_workflow"):
            go_to("settings_role")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with col_step4:
        st.markdown(
            "<div style='text-align:center; color:#888; font-size:0.78rem; padding-top:1rem;'>Step 4 of 4</div>",
            unsafe_allow_html=True
        )

    with col_save4:
        if st.session_state.get("workflow_temp"):
            st.markdown("<div class='save-btn'>", unsafe_allow_html=True)
            if st.button("Save", key="btn_save_workflow"):
                st.session_state.workflow = st.session_state.workflow_temp
                st.session_state.settings_configured = True
                go_to("ready")
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

# ── Ready screen ──────────────────────────────────────────────────────────────

def screen_ready():
    """KRITIKOS is ready! — shown after Settings are saved."""

    import base64
    with open("Kritikos_Logo_3_Los_Scherp.png", "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()

    # Header: owl left, X right.
    col_owl, col_spacer, col_x = st.columns([1, 8, 1])
    with col_owl:
        st.markdown(
            f"<img src='data:image/png;base64,{img_b64}' width='52' style='margin-top:4px;'/>",
            unsafe_allow_html=True
        )
    with col_x:
        if st.button("✕", key="x_btn_ready"):
            quit_session()
            st.rerun()

    # Title: centred, same as Welcome screen
    st.markdown(
        "<h2 style='text-align:center;'>KRITIKOS is ready!</h2>",
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.markdown("""
    <p style='color:#444; font-size:0.95rem; line-height:1.7;'>
        Your reflective preferences have been configured for this session.<br>
        You can adjust or pause reflection support <strong>anytime</strong> during your workflow.<br>
        KRITIKOS adapts reflective prompts based on your selected workflow preferences without monitoring your content automatically.
    </p>
    """, unsafe_allow_html=True)

    st.markdown("")

    # Three action buttons stacked, same style as the welcome screen.
    if st.button("▶  Start session", key="btn_ready_start"):
        prefetch_q1()
        go_to("question_1")
        st.rerun()

    if st.button("⚙️  Update settings", key="btn_ready_settings"):
        go_to("settings_style")
        st.rerun()

    if st.button("🔒  About privacy", key="btn_ready_privacy"):
        go_to("privacy")
        st.rerun()

# ── Question screens ───────────────────────────────────────────────────────────

def screen_question_1():
    """Q1: First Socratic question selected by TF-IDF + KNN based on user settings."""

    import base64
    with open("Kritikos_Logo_3_Los_Scherp.png", "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()

    # Header: owl left, X right
    col_owl, col_spacer, col_x = st.columns([1, 8, 1])
    with col_owl:
        st.markdown(
            f"<img src='data:image/png;base64,{img_b64}' width='52' style='margin-top:4px;'/>",
            unsafe_allow_html=True
        )
    with col_x:
        if st.button("✕", key="x_btn_q1"):
            quit_session()
            st.rerun()

    # Select Q1 randomly from the pool (no user text available yet)
    if not st.session_state.get("q1_question"):
        q1_q, q1_theme = select_q1(
            role     = st.session_state.get("role")     or "student",
            workflow = st.session_state.get("workflow") or "other",
            style    = st.session_state.get("style")    or "balanced",
        )
        st.session_state.q1_question = q1_q
        st.session_state.q1_theme    = q1_theme

    question_text = st.session_state.q1_question

    # Question heading
    st.markdown(f"## {question_text}")
    st.markdown("")

    # Text box — single open answer
    q1_text = st.text_area(
        label="Your answer",
        placeholder="Type your answer here — or just click →",
        height=120,
        key="q1_text_area",
        label_visibility="collapsed",
    )

    st.markdown("")

    # "Why am I seeing this?" toggle
    if st.button("💬  Why am I seeing this?", key="btn_q1_why"):
        st.session_state["q1_show_why"] = not st.session_state.get("q1_show_why", False)
        if st.session_state["q1_show_why"] and not st.session_state.get("q1_why_text"):
            st.session_state["q1_why_text"] = generate_why(
                question  = st.session_state.get("q1_question") or "",
                role      = st.session_state.get("role")     or "student",
                workflow  = st.session_state.get("workflow") or "other",
                q_number  = 1,
            )

    if st.session_state.get("q1_show_why", False):
        why_text = st.session_state.get("q1_why_text", "Generating…")
        st.markdown(
            f"""
            <div style='background:white; border:2px solid #1B7A8C; border-radius:12px;
                        padding:1.2rem 1.4rem; margin-top:0.5rem;'>
                <div style='text-align:center; margin-bottom:0.8rem;'>
                    <img src='data:image/png;base64,{img_b64}' width='52'/>
                </div>
                <p style='color:#333; font-size:0.95rem; line-height:1.6;'>
                    {why_text}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.markdown("")

    st.markdown("")

    # Bottom row: Step 1/3 centre, → right
    col_step, col_next = st.columns([9, 1])
    with col_step:
        st.markdown(
            "<div style='text-align:center; color:#888; font-size:0.78rem; padding-top:1rem;'>Step 1 / 3</div>",
            unsafe_allow_html=True
        )
    with col_next:
        st.markdown("<div class='arrow-btn'>", unsafe_allow_html=True)
        if st.button("→", key="btn_q1_next"):
            st.session_state.intent_tag = "explore"
            st.session_state.q1_answer  = q1_text
            st.session_state.questions_asked += 1

            # Generate Q2 via Groq, building on Q1 and the user's answer
            q2_q, q2_theme = select_q2(
                role           = st.session_state.get("role")     or "student",
                workflow       = st.session_state.get("workflow") or "other",
                style          = st.session_state.get("style")    or "balanced",
                previous_q     = st.session_state.get("q1_question") or "",
                previous_answer= q1_text,
            )
            st.session_state.q2_question = q2_q
            st.session_state.q2_theme    = q2_theme
            go_to("question_2")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

def screen_question_2():
    """Q2: Question selected by TF-IDF + KNN based on Q1 answer + settings."""

    import base64
    with open("Kritikos_Logo_3_Los_Scherp.png", "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()

    # Header: owl left, X right
    col_owl, col_spacer, col_x = st.columns([1, 8, 1])
    with col_owl:
        st.markdown(
            f"<img src='data:image/png;base64,{img_b64}' width='52' style='margin-top:4px;'/>",
            unsafe_allow_html=True
        )
    with col_x:
        if st.button("✕", key="x_btn_q2"):
            quit_session()
            st.rerun()

    question_text = st.session_state.q2_question or "How did AI help you today?"

    st.markdown(f"## {question_text}")
    st.markdown("")

    q2_text = st.text_area(
        label="Your answer",
        placeholder="Type your answer here — or just click →",
        height=120,
        key="q2_text_area",
        label_visibility="collapsed",
    )

    st.markdown("")

    if st.button("💬  Why am I seeing this?", key="btn_q2_why"):
        st.session_state["q2_show_why"] = not st.session_state.get("q2_show_why", False)
        if st.session_state["q2_show_why"] and not st.session_state.get("q2_why_text"):
            st.session_state["q2_why_text"] = generate_why(
                question  = st.session_state.get("q2_question") or "",
                role      = st.session_state.get("role")     or "student",
                workflow  = st.session_state.get("workflow") or "other",
                q_number  = 2,
            )

    if st.session_state.get("q2_show_why", False):
        why_text = st.session_state.get("q2_why_text", "Generating…")
        st.markdown(
            f"""
            <div style='background:white; border:2px solid #1B7A8C; border-radius:12px;
                        padding:1.2rem 1.4rem; margin-top:0.5rem;'>
                <div style='text-align:center; margin-bottom:0.8rem;'>
                    <img src='data:image/png;base64,{img_b64}' width='52'/>
                </div>
                <p style='color:#333; font-size:0.95rem; line-height:1.6;'>
                    {why_text}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.markdown("")

    st.markdown("")

    # Bottom row: ← | Step 2/3 centre | →
    col_back, col_step, col_next = st.columns([1, 8, 1])
    with col_back:
        st.markdown("<div class='arrow-btn'>", unsafe_allow_html=True)
        if st.button("←", key="btn_q2_back"):
            go_to("question_1")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    with col_step:
        st.markdown(
            "<div style='text-align:center; color:#888; font-size:0.78rem; padding-top:1rem;'>Step 2 / 3</div>",
            unsafe_allow_html=True
        )
    with col_next:
        st.markdown("<div class='arrow-btn'>", unsafe_allow_html=True)
        if st.button("→", key="btn_q2_next"):
            st.session_state.q2_answer = q2_text
            st.session_state.questions_asked += 1

            # Generate Q3 via Groq, building on both Q1 and Q2
            q3_q, q3_theme = select_q3(
                role               = st.session_state.role     or "student",
                workflow           = st.session_state.workflow or "other",
                style              = st.session_state.style    or "balanced",
                previous_questions = [
                    st.session_state.get("q1_question") or "",
                    st.session_state.get("q2_question") or "",
                ],
                previous_answers   = [
                    st.session_state.get("q1_answer") or "",
                    q2_text,
                ],
            )
            st.session_state.q3_question = q3_q
            st.session_state.q3_theme    = q3_theme
            go_to("question_3")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

def screen_question_3():
    """Q3: Final reflective question — different theme from Q2."""

    import base64
    with open("Kritikos_Logo_3_Los_Scherp.png", "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()

    # Header: owl left, X right
    col_owl, col_spacer, col_x = st.columns([1, 8, 1])
    with col_owl:
        st.markdown(
            f"<img src='data:image/png;base64,{img_b64}' width='52' style='margin-top:4px;'/>",
            unsafe_allow_html=True
        )
    with col_x:
        if st.button("✕", key="x_btn_q3"):
            quit_session()
            st.rerun()

    question_text = st.session_state.q3_question or "What did you learn from using AI today?"

    st.markdown(f"## {question_text}")
    st.markdown("")

    q3_text = st.text_area(
        label="Your answer",
        placeholder="Type your answer here — or just click →",
        height=120,
        key="q3_text_area",
        label_visibility="collapsed",
    )

    st.markdown("")

    if st.button("💬  Why am I seeing this?", key="btn_q3_why"):
        st.session_state["q3_show_why"] = not st.session_state.get("q3_show_why", False)
        if st.session_state["q3_show_why"] and not st.session_state.get("q3_why_text"):
            st.session_state["q3_why_text"] = generate_why(
                question  = st.session_state.get("q3_question") or "",
                role      = st.session_state.get("role")     or "student",
                workflow  = st.session_state.get("workflow") or "other",
                q_number  = 3,
            )

    if st.session_state.get("q3_show_why", False):
        why_text = st.session_state.get("q3_why_text", "Generating…")
        st.markdown(
            f"""
            <div style='background:white; border:2px solid #1B7A8C; border-radius:12px;
                        padding:1.2rem 1.4rem; margin-top:0.5rem;'>
                <div style='text-align:center; margin-bottom:0.8rem;'>
                    <img src='data:image/png;base64,{img_b64}' width='52'/>
                </div>
                <p style='color:#333; font-size:0.95rem; line-height:1.6;'>
                    {why_text}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.markdown("")

    st.markdown("")

    # Bottom row: ← | Step 3/3 centre | →
    col_back, col_step, col_next = st.columns([1, 8, 1])
    with col_back:
        st.markdown("<div class='arrow-btn'>", unsafe_allow_html=True)
        if st.button("←", key="btn_q3_back"):
            go_to("question_2")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    with col_step:
        st.markdown(
            "<div style='text-align:center; color:#888; font-size:0.78rem; padding-top:1rem;'>Step 3 / 3</div>",
            unsafe_allow_html=True
        )
    with col_next:
        st.markdown("<div class='arrow-btn'>", unsafe_allow_html=True)
        if st.button("→", key="btn_q3_next"):
            st.session_state.q3_answer = q3_text
            st.session_state.questions_asked += 1
            go_to("summary")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

# ── Summary screen ─────────────────────────────────────────────────────────────

def screen_summary():
    """Final screen: Q&A table, settings table, tip, and download."""

    import base64, datetime
    with open("Kritikos_Logo_3_Los_Scherp.png", "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()

    # ── Header: owl + X ──
    col_owl, col_spacer, col_x = st.columns([1, 8, 1])
    with col_owl:
        st.markdown(
            f"<img src='data:image/png;base64,{img_b64}' width='52' style='margin-top:4px;'/>",
            unsafe_allow_html=True
        )
    with col_x:
        if st.button("✕", key="x_btn_summary"):
            quit_session()
            st.rerun()

    st.markdown(
        f"<h2 style='text-align:center;'>Your Reflection Summary</h2>",
        unsafe_allow_html=True
    )
    st.markdown("---")

    # ── Table 1: Questions & Answers ──
    q1_text    = st.session_state.get("q1_question") or "—"
    q1_answer  = st.session_state.get("q1_answer",  "").strip() or "No answer provided."
    q2_text    = st.session_state.get("q2_question") or "—"
    q2_answer  = st.session_state.get("q2_answer",  "").strip() or "No answer provided."
    q3_text    = st.session_state.get("q3_question") or "—"
    q3_answer  = st.session_state.get("q3_answer",  "").strip() or "No answer provided."

    st.markdown("### 📋 Your Answers")
    st.markdown(
        f"""
        <table style='width:100%; border-collapse:collapse; font-size:0.92rem;'>
          <thead>
            <tr style='background:#1B7A8C; color:white;'>
              <th style='padding:10px 14px; text-align:left; width:50%;'>Question</th>
              <th style='padding:10px 14px; text-align:left; width:50%;'>Your Answer</th>
            </tr>
          </thead>
          <tbody>
            <tr style='background:white;'>
              <td style='padding:10px 14px; border-bottom:1px solid #dce8ea; vertical-align:top;'><strong>Q1.</strong> {q1_text}</td>
              <td style='padding:10px 14px; border-bottom:1px solid #dce8ea; vertical-align:top;'>{q1_answer}</td>
            </tr>
            <tr style='background:#f4fafb;'>
              <td style='padding:10px 14px; border-bottom:1px solid #dce8ea; vertical-align:top;'><strong>Q2.</strong> {q2_text}</td>
              <td style='padding:10px 14px; border-bottom:1px solid #dce8ea; vertical-align:top;'>{q2_answer}</td>
            </tr>
            <tr style='background:white;'>
              <td style='padding:10px 14px; vertical-align:top;'><strong>Q3.</strong> {q3_text}</td>
              <td style='padding:10px 14px; vertical-align:top;'>{q3_answer}</td>
            </tr>
          </tbody>
        </table>
        """,
        unsafe_allow_html=True
    )

    st.markdown("")

    # ── Table 2: Session Settings ──
    configured = st.session_state.get("settings_configured", False)
    default_label = "Default — No setting"

    if configured:
        role      = (st.session_state.get("role")     or default_label).title()
        workflow  = (st.session_state.get("workflow") or default_label).replace("_", " ").title()
        style_raw = st.session_state.get("style") or ""
        style_map = {"short": "Quick check-in", "balanced": "Balanced reflection",
                     "indepth": "In-depth exploration", "manual": "Manual only"}
        style     = style_map.get(style_raw, default_label)
        freq_val  = st.session_state.get("frequency")
        frequency = f"{freq_val} minutes" if isinstance(freq_val, int) else default_label
    else:
        role = workflow = style = frequency = default_label

    st.markdown("### ⚙️ Session Settings")
    st.markdown(
        f"""
        <table style='width:100%; border-collapse:collapse; font-size:0.92rem;'>
          <thead>
            <tr style='background:#1B7A8C; color:white;'>
              <th style='padding:10px 14px; text-align:left; width:50%;'>Setting</th>
              <th style='padding:10px 14px; text-align:left; width:50%;'>Value</th>
            </tr>
          </thead>
          <tbody>
            <tr style='background:white;'>
              <td style='padding:10px 14px; border-bottom:1px solid #dce8ea;'>Role</td>
              <td style='padding:10px 14px; border-bottom:1px solid #dce8ea;'>{role}</td>
            </tr>
            <tr style='background:#f4fafb;'>
              <td style='padding:10px 14px; border-bottom:1px solid #dce8ea;'>Workflow</td>
              <td style='padding:10px 14px; border-bottom:1px solid #dce8ea;'>{workflow}</td>
            </tr>
            <tr style='background:white;'>
              <td style='padding:10px 14px; border-bottom:1px solid #dce8ea;'>Reflection style</td>
              <td style='padding:10px 14px; border-bottom:1px solid #dce8ea;'>{style}</td>
            </tr>
            <tr style='background:#f4fafb;'>
              <td style='padding:10px 14px;'>Check-in frequency</td>
              <td style='padding:10px 14px;'>{frequency}</td>
            </tr>
          </tbody>
        </table>
        """,
        unsafe_allow_html=True
    )

    st.markdown("")
    st.markdown("---")

    # ── Personalised tip ──
    tip = generate_tip(
        role       = st.session_state.role       or "student",
        workflow   = st.session_state.workflow   or "other",
        intent_tag = st.session_state.intent_tag or "stuck",
        q1_answer  = st.session_state.q1_answer,
        q2_answer  = st.session_state.q2_answer,
        q3_answer  = st.session_state.q3_answer,
    )

    st.markdown("### 💡 One tip to try")
    st.markdown(
        f"<div class='tip-box'>{tip}</div>",
        unsafe_allow_html=True
    )

    st.markdown("")
    st.markdown("---")

    # ── Download button ──
    date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    download_text = f"""KRITIKOS — Reflection Summary
Generated: {date_str}

════════════════════════════════
YOUR ANSWERS
════════════════════════════════

Q1. {q1_text}
→  {q1_answer}

Q2. {q2_text}
→  {q2_answer}

Q3. {q3_text}
→  {q3_answer}

════════════════════════════════
SESSION SETTINGS
════════════════════════════════

Role:               {role}
Workflow:           {workflow}
Reflection style:   {style}
Check-in frequency: {frequency}

════════════════════════════════
YOUR PERSONALISED TIP
════════════════════════════════

{tip}
"""

    st.download_button(
        label="⬇️  Download my reflection",
        data=download_text,
        file_name=f"KRITIKOS_reflection_{datetime.datetime.now().strftime('%Y%m%d')}.txt",
        mime="text/plain",
        key="btn_download"
    )

    st.markdown("")

    st.markdown("<div class='summary-action-btn'>", unsafe_allow_html=True)
    if st.button("↺  Start a new session", key="btn_restart"):
        quit_session()
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# =============================================================================
# ROUTER
# =============================================================================
# This is the main if/elif chain that decides which screen to render.
# Streamlit re-runs this entire file every time the user interacts,
# so the right function is called based on the current `st.session_state.screen`.

screen = st.session_state.screen
# Read the current screen name once so we can compare it cleanly.

if screen == "welcome":
    screen_welcome()

elif screen == "privacy":
    screen_privacy()

elif screen == "settings_style":
    screen_settings_style()

elif screen == "settings_frequency":
    screen_settings_frequency()

elif screen == "settings_role":
    screen_settings_role()

elif screen == "settings_workflow":
    screen_settings_workflow()

elif screen == "ready":
    screen_ready()

elif screen == "question_1":
    screen_question_1()

elif screen == "question_2":
    screen_question_2()

elif screen == "question_3":
    screen_question_3()

elif screen == "summary":
    screen_summary()

else:
    # Catch-all: if the screen value is somehow unknown, reset to welcome.
    st.session_state.screen = "welcome"
    st.rerun()
