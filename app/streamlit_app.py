import sys
from pathlib import Path
import streamlit as st
import plotly.graph_objects as go
import pandas as pd

# Ensure repo root is on sys.path so `engine.simulator` imports cleanly
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from engine.simulator import make_student, PRESET_NAMES

st.set_page_config(page_title="Adaptive Quiz Engine", layout="wide")

# --- Sub-topics & Config Thresholds ---
SUB_TOPICS = [
    "Linear Equations",
    "Inequalities",
    "Exponents and Powers",
    "Polynomials and Factoring",
    "Quadratic Equations",
    "Functions and Graphs",
]

def get_mastery_status(mastery: float, attempts: int) -> tuple[str, str]:
    if attempts < 3:
        return "Not enough data", "gray"
    if mastery < 0.50:
        return "Weak", "red"
    if mastery < 0.80:
        return "Developing", "orange"
    return "Strong", "green"

def format_mastery_change(mastery_change: float) -> str:
    return f"{mastery_change * 100:+.0f}"

def get_difficulty_badge(rating: float) -> str:
    if rating < 925:
        return "Next difficulty: Easy ↓"
    if rating <= 1075:
        return "Next difficulty: Medium →"
    return "Next difficulty: Hard ↑"

# --- Session State ---
if "view_report" not in st.session_state:
    st.session_state.view_report = False
if "session_status" not in st.session_state:
    st.session_state.session_status = "in_progress"  # "completed" or "partial"
if "last_sim_result" not in st.session_state:
    st.session_state.last_sim_result = None

# --- Dummy Data (Exact Backend/Engine Keys) ---
TOPIC_STATES = {
    "Linear Equations": {"previous_mastery": 0.78, "updated_mastery": 0.85, "mastery_change": 0.07, "attempts": 5, "accuracy": 0.80, "median_time": 18, "rapid_guesses": 0},
    "Inequalities": {"previous_mastery": 0.56, "updated_mastery": 0.62, "mastery_change": 0.06, "attempts": 4, "accuracy": 0.50, "median_time": 26, "rapid_guesses": 0},
    "Exponents and Powers": {"previous_mastery": 0.68, "updated_mastery": 0.70, "mastery_change": 0.02, "attempts": 3, "accuracy": 0.67, "median_time": 21, "rapid_guesses": 0},
    "Polynomials and Factoring": {"previous_mastery": 0.45, "updated_mastery": 0.41, "mastery_change": -0.04, "attempts": 4, "accuracy": 0.25, "median_time": 34, "rapid_guesses": 1},
    "Quadratic Equations": {"previous_mastery": 0.30, "updated_mastery": 0.34, "mastery_change": 0.04, "attempts": 3, "accuracy": 0.33, "median_time": 29, "rapid_guesses": 1},
    "Functions and Graphs": {"previous_mastery": 0.20, "updated_mastery": 0.25, "mastery_change": 0.05, "attempts": 1, "accuracy": 0.00, "median_time": 12, "rapid_guesses": 1},
}

RATING_HISTORY = [
    {"q": 1, "learner_rating": 1000, "question_rating": 1000},
    {"q": 2, "learner_rating": 1024, "question_rating": 1020},
    {"q": 3, "learner_rating": 1008, "question_rating": 990},
    {"q": 4, "learner_rating": 1030, "question_rating": 1040},
    {"q": 5, "learner_rating": 1015, "question_rating": 1010},
    {"q": 6, "learner_rating": 1048, "question_rating": 1060},
    {"q": 7, "learner_rating": 1065, "question_rating": 1085},
]

SESSION_BEHAVIOUR = {
    "effort_score": 0.85,
    "effort_reliable": True,
    "rapid_streak_warning": True,
    "pattern_guessing_warning": False,
}

NEXT_QUESTION = {
    "item_id": "QUAD-006",
    "sub_topic": "Quadratic Equations",
    "difficulty_label": "medium",
    "question_text": "What are the roots of x^2 - 5x + 6 = 0?",
    "options": ["A. 1 and 6", "B. 2 and 3", "C. -2 and -3", "D. -1 and 6"],
    "correct_option": "B",
    "explanation": "Factoring gives (x - 2)(x - 3) = 0, so the roots are x = 2 and x = 3.",
    "reason": "Selected Quadratic Equations because it has low mastery (34%) and only 3 attempts. Question rating (1000) is close to your target level.",
}

# --- Sidebar: Simulation Mode & Session Controls ---
with st.sidebar:
    st.header("Quiz Controls")
    sim_mode = st.toggle("Simulation Mode")
    if sim_mode:
        selected_preset = st.selectbox("Virtual Student Preset", PRESET_NAMES)
        st.slider("Speed (sec/question)", 0.5, 5.0, 1.5)
        if st.button("Simulate Answer"):
            student = make_student(selected_preset)
            correct, seconds, selected_option = student.answer(
                NEXT_QUESTION["sub_topic"],
                NEXT_QUESTION["correct_option"],
            )
            st.session_state.last_sim_result = {
                "preset": selected_preset,
                "correct": correct,
                "seconds": seconds,
                "selected_option": selected_option,
            }
            st.session_state.view_report = False
            st.rerun()

    st.divider()
    if st.button("End Quiz Early (Partial Report)"):
        st.session_state.session_status = "partial"
        st.session_state.view_report = True
        st.rerun()
    if st.button("Preview Completed Report"):
        st.session_state.session_status = "completed"
        st.session_state.view_report = True
        st.rerun()
    if st.session_state.view_report and st.button("Back to Live Quiz"):
        st.session_state.view_report = False
        st.rerun()

# --- Helper: Radar Chart ---
def render_radar_chart():
    current_vals = [TOPIC_STATES[t]["updated_mastery"] * 100 for t in SUB_TOPICS]
    prev_vals = [TOPIC_STATES[t]["previous_mastery"] * 100 for t in SUB_TOPICS]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=[80] * len(SUB_TOPICS) + [80],
        theta=SUB_TOPICS + [SUB_TOPICS[0]],
        mode="lines",
        name="Target (80%)",
        line=dict(color="green", dash="dot"),
    ))
    fig.add_trace(go.Scatterpolar(
        r=prev_vals + [prev_vals[0]],
        theta=SUB_TOPICS + [SUB_TOPICS[0]],
        mode="lines",
        name="Previous",
        line=dict(color="grey", dash="dash"),
    ))
    fig.add_trace(go.Scatterpolar(
        r=current_vals + [current_vals[0]],
        theta=SUB_TOPICS + [SUB_TOPICS[0]],
        fill="toself",
        name="Current Mastery",
    ))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])))
    st.plotly_chart(fig, use_container_width=True)

# --- Main View ---
st.title("Adaptive Quiz & Weak-Topic Diagnostic Engine")

if st.session_state.view_report:
    status_label = st.session_state.session_status.upper()
    st.subheader(f"Final Diagnostic Report ({status_label})")

    overall_mastery = sum(v["updated_mastery"] for v in TOPIC_STATES.values()) / len(SUB_TOPICS)
    m1, m2, m3 = st.columns(3)
    m1.metric("Overall Mastery", f"{overall_mastery * 100:.0f}%")
    m2.metric("Session Effort Score", f"{SESSION_BEHAVIOUR['effort_score']:.2f}")
    m3.metric("Result Reliability", "Reliable" if SESSION_BEHAVIOUR["effort_reliable"] else "Less reliable")

    if not SESSION_BEHAVIOUR["effort_reliable"]:
        st.warning("Results are less reliable because many answers were very fast.")

    rows = []
    for topic in SUB_TOPICS:
        s = TOPIC_STATES[topic]
        label, _ = get_mastery_status(s["updated_mastery"], s["attempts"])
        rows.append({
            "Sub-topic": topic,
            "Mastery %": f"{s['updated_mastery'] * 100:.0f}%",
            "Status": label,
            "Attempts": s["attempts"],
            "Accuracy": f"{s['accuracy'] * 100:.0f}%",
            "Median Time (s)": s["median_time"],
            "Rapid Guesses": s["rapid_guesses"],
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    col_r1, col_r2 = st.columns(2)
    with col_r1:
        st.markdown("### Final Weak-Spot Radar")
        render_radar_chart()
    with col_r2:
        st.markdown("### Top 3 Weak Sub-topics to Practise")
        weakest = sorted(SUB_TOPICS, key=lambda t: TOPIC_STATES[t]["updated_mastery"])[:3]
        for idx, t in enumerate(weakest, 1):
            st.write(f"{idx}. **{t}** — {TOPIC_STATES[t]['updated_mastery'] * 100:.0f}% mastery")
else:
    if SESSION_BEHAVIOUR["rapid_streak_warning"]:
        st.info("Take your time, we want to understand what you really know.")

    col_quiz, col_dash = st.columns([1.2, 1])

    with col_quiz:
        st.subheader("Question 8 of up to 30")
        st.progress(8 / 30)

        with st.form("question_form"):
            st.caption(f"Topic: {NEXT_QUESTION['sub_topic']} | Difficulty: {NEXT_QUESTION['difficulty_label'].title()}")
            st.markdown(f"**{NEXT_QUESTION['question_text']}**")
            choice = st.radio("Select one option:", NEXT_QUESTION["options"], index=None)
            submitted = st.form_submit_button("Submit Answer")

        if submitted:
            if choice is None:
                st.warning("Please select an option before submitting.")
            elif choice.startswith(NEXT_QUESTION["correct_option"]):
                st.success(f"Correct! | Time: 14s | Behaviour: Solid\n\n**Explanation:** {NEXT_QUESTION['explanation']}")
            else:
                st.error(f"Incorrect. Correct answer: {NEXT_QUESTION['correct_option']} | Time: 14s | Behaviour: Struggling\n\n**Explanation:** {NEXT_QUESTION['explanation']}")

        if sim_mode and st.session_state.last_sim_result:
            res = st.session_state.last_sim_result
            verdict = "Correct" if res["correct"] else "Incorrect"
            st.info(
                f"**Simulated ({res['preset']}):** Selected **{res['selected_option']}** "
                f"({verdict}) in **{res['seconds']:.1f}s**"
            )

        with st.expander("Why this question?", expanded=True):
            st.write(NEXT_QUESTION["reason"])

        st.subheader("Adaptive Difficulty Trend")
        last_q_rating = RATING_HISTORY[-1]["question_rating"]
        st.caption(f"**{get_difficulty_badge(last_q_rating)}**")

        df_hist = pd.DataFrame(RATING_HISTORY)
        fig_diff = go.Figure()
        fig_diff.add_trace(go.Scatter(x=df_hist["q"], y=df_hist["learner_rating"], mode="lines+markers", name="Learner Rating"))
        fig_diff.add_trace(go.Scatter(x=df_hist["q"], y=df_hist["question_rating"], mode="lines+markers", name="Question Difficulty"))
        fig_diff.update_layout(xaxis_title="Question Number", yaxis_title="Elo Rating")
        st.plotly_chart(fig_diff, use_container_width=True)

    with col_dash:
        st.subheader("Topic Mastery")
        for topic in SUB_TOPICS:
            state = TOPIC_STATES[topic]
            score = state["updated_mastery"]
            delta_str = format_mastery_change(state["mastery_change"])
            label, color = get_mastery_status(score, state["attempts"])
            st.markdown(f"**{topic}** — {score * 100:.0f}% (`{delta_str}`) (:{color}[{label}])")
            st.progress(min(1.0, max(0.0, float(score))))

        st.subheader("Weak-Spot Radar Chart")
        render_radar_chart()