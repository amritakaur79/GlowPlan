# app.py
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, date

# ---------- THEME ----------
st.set_page_config(page_title="Glow Plan", page_icon="🌸", layout="centered")

# ---------- COLOURS ----------
bg     = "#F5F1E8"  # beige
card   = "#FFF8F0"
brown  = "#6B4F4B"
cream  = "#F9F5F0"
accent = "#A67B5B"

st.markdown(
    f"""
    <style>
    .stApp {{background-color: {bg};}}
    .css-18e3th9 {{background-color: {cream};}}
    h1,h2,h3 {{color:{brown}; font-family:'Helvetica Neue';}}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- SESSION STATE ----------
if "weights" not in st.session_state:
    st.session_state.weights = []  # list of dicts {week, wt, date}
if "workouts_done" not in st.session_state:
    st.session_state.workouts_done = []
if "goals" not in st.session_state:
    st.session_state.goals = [
        "Hit protein 130 g daily",
        "10 k steps",
        "2 kiwi night routine",
        "78 oz water",
        "Sleep 7 h",
        "Zero alcohol",
    ]
if "goals_checked" not in st.session_state:
    st.session_state.goals_checked = []

# ---------- SIDEBAR NAV ----------
st.sidebar.title("Glow Plan 🌷")
pages = ["Home", "Workouts", "Weekly Weigh-In", "Goals", "Info"]
choice = st.sidebar.radio("Navigate", pages)

# ---------- 0. SMALL UTILS ----------
GYM_PLAN = {
    "Mon": ["Goblet squat 4×6-8", "Romanian DL 4×6-8", "Hip thrust 4×8-10", "Walking lunges 2×12", "Wall-sit 2×60 s"],
    "Tue": ["HIIT 25 min (10×30 s on / 60 s off)"],
    "Wed": ["DB bench 4×6-8", "One-arm row 4×6-8", "Lat pull 3×10", "OHP 3×8-10", "Bi+Tri 2×12", "Core tri-set 2 rnds"],
    "Thu": ["Steady cardio 40 min (HR 70-75 %)"],
    "Fri": ["Metabolic circuit 5 rounds"],
    "Sat": ["Long walk 60 min"],
    "Sun": ["Mobility flow 15 min"],
}

# ---------- 1. HOME ----------
if choice == "Home":
    st.title("Homepage ✨")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Start Weight", "156 lb")
        st.metric("Goal 1 (1 Mar 2025)", "140 lb")
        st.metric("Ultimate Goal (4 Jul 2025)", "125 lb")
    with col2:
        if st.session_state.weights:
            curr = st.session_state.weights[-1]["wt"]
            st.metric("Current Weight", f"{curr} lb")
            left = curr - 125
            st.metric("Left to lose", f"{left:.1f} lb")
        else:
            st.metric("Current Weight", "--")
            st.metric("Left to lose", "--")

    st.info("Use the sidebar to log workouts, weight, goals & view info.")

# ---------- 2. WORKOUTS ----------
elif choice == "Workouts":
    st.title("Workouts 💪")
    dow = datetime.today().strftime("%a")
    st.subheader(f"Today ({dow}) – check off when done")
    for ex in GYM_PLAN.get(dow, ["Rest day – enjoy!"]):
        checked = st.checkbox(ex, key=f"w_{ex}")
        if checked and ex not in st.session_state.workouts_done:
            st.session_state.workouts_done.append(ex)
        elif not checked and ex in st.session_state.workouts_done:
            st.session_state.workouts_done.remove(ex)
    st.text_area("Notes (weights, RPE...)", key="wnotes")

# ---------- 3. WEIGH-IN + GRAPH ----------
elif choice == "Weekly Weigh-In":
    st.title("Weekly Weigh-In 📊")
    c1, c2 = st.columns([1, 3])
    with c1:
        week = st.number_input("Week #", min_value=1, max_value=30, step=1)
        wt   = st.number_input("Weight (lb)", min_value=80.0, max_value=300.0, step=0.1)
        if st.button("Save"):
            st.session_state.weights.append({"week": week, "wt": wt, "date": str(date.today())})
            st.success("Saved!")
    with c2:
        if st.session_state.weights:
            df = pd.DataFrame(st.session_state.weights).sort_values("week")
            fig = px.line(df, x="week", y="wt", markers=True,
                          title="Weight Trend", height=300)
            fig.update_layout(plot_bgcolor=card, paper_bgcolor=bg, font_color=brown)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No weights yet – add above.")

# ---------- 4. GOALS ----------
elif choice == "Goals":
    st.title("Goals Checklist 🎯")
    new = st.text_input("Add new goal + press Enter")
    if new:
        st.session_state.goals.append(new)
        st.experimental_rerun()
    for i, g in enumerate(st.session_state.goals):
        checked = st.checkbox(g, key=f"g_{i}")
        if checked and g not in st.session_state.goals_checked:
            st.session_state.goals_checked.append(g)
        elif not checked and g in st.session_state.goals_checked:
            st.session_state.goals_checked.remove(g)

# ---------- 5. INFO ----------
elif choice == "Info":
    st.title("All Info 📖")
    st.markdown(
        """
        **Calories:** 1 250-1 300 (Phase A) → 1 350-1 400 (Phase B)  
        **Macros:** P 130-135 g | C 90-110 g | F 45-55 g  
        **Water:** 78 oz daily | **Steps:** 10 k | **Sleep:** 7 h  
        **Fibre / gut:** chia+lemon AM, 2 kiwis PM, magnesium 300 mg  
        **Red flags:** no period > 60 d, dizzy, hair loss → stop & see doctor  
        """
    )
    st.subheader("Gym Plan Summary")
    for d, lst in GYM_PLAN.items():
        st.write(f"**{d}:** {', '.join(lst)}")

