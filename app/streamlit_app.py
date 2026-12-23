import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="Adaptive Quiz Engine", layout="wide")

# --- Dummy Data (Week 1 placeholder) ---
SUB_TOPICS = [
    "Linear Equations",
    "Inequalities",
    "Exponents and Powers",
    "Polynomials and Factoring",
    "Quadratic Equations",
    "Functions and Graphs",
]
CURRENT_MASTERY = [85, 62, 70, 41, 34, 25]
PREV_MASTERY = [75, 55, 65, 45, 30, 20]
ATTEMPTS = [5, 4, 3, 4, 3, 1]  # < 3 means "Not enough data"

def get_status(mastery, attempts):
    if attempts < 3:
        return "Not enough data", "gray"
    if mastery < 50:
        return "Weak", "red"
    if mastery < 80:
        return "Developing", "orange"
    return "Strong", "green"

# --- Sidebar (Simulation Mode Placeholder) ---
with st.sidebar:
    st.header("Quiz Controls")
    sim_mode = st.toggle("Simulation Mode")
    if sim_mode:
        st.selectbox("Virtual Student Preset", [
            "Strong in everything",
            "Weak in Quadratics and Factoring",
            "Fast guesser",
            "Slow but accurate",
        ])
        st.slider("Speed (sec/question)", 0.5, 5.0, 1.5)

# --- Main Layout ---
st.title("Adaptive Quiz & Weak-Topic Diagnostic Engine")
col_quiz, col_dash = st.columns([1.2, 1])

with col_quiz:
    st.subheader("Question 8 of up to 30")
    st.progress(8 / 30)

    with st.form("question_form"):
        st.markdown("**Solve for x:** $2x + 5 = 17$")
        choice = st.radio(
            "Select one option:",
            ["A. 4", "B. 6", "C. 8", "D. 11"],
            index=None,
        )
        submitted = st.form_submit_button("Submit Answer")

    if submitted:
        if choice is None:
            st.warning("Please select an option before submitting.")
        elif choice.startswith("B"):
            st.success("Correct! Behavior: Solid | Time: 14s")
        else:
            st.error("Incorrect. Correct answer: B. 6 | Behavior: Struggling")

    with st.expander("Why this question?"):
        st.write("Linear Equations is currently being checked to confirm your mastery level.")

with col_dash:
    st.subheader("Topic Mastery")
    for topic, score, att in zip(SUB_TOPICS, CURRENT_MASTERY, ATTEMPTS):
        label, color = get_status(score, att)
        st.markdown(f"**{topic}** — {score}% (:{color}[{label}])")
        st.progress(score / 100)

    st.subheader("Weak-Spot Radar Chart")
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=[80] * len(SUB_TOPICS) + [80],
        theta=SUB_TOPICS + [SUB_TOPICS[0]],
        mode="lines",
        name="Target (80%)",
        line=dict(color="green", dash="dot"),
    ))
    fig.add_trace(go.Scatterpolar(
        r=PREV_MASTERY + [PREV_MASTERY[0]],
        theta=SUB_TOPICS + [SUB_TOPICS[0]],
        mode="lines",
        name="Previous",
        line=dict(color="grey", dash="dash"),
    ))
    fig.add_trace(go.Scatterpolar(
        r=CURRENT_MASTERY + [CURRENT_MASTERY[0]],
        theta=SUB_TOPICS + [SUB_TOPICS[0]],
        fill="toself",
        name="Current Mastery",
    ))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])))
    st.plotly_chart(fig, use_container_width=True)