import streamlit as st
import pandas as pd
import os
import random
import re

# -----------------------------
# Initialize session state
# -----------------------------
if 'current_index' not in st.session_state:
    st.session_state.current_index = 0
if 'correct_count' not in st.session_state:
    st.session_state.correct_count = 0
if 'total_attempts' not in st.session_state:
    st.session_state.total_attempts = 0
if 'last_answer' not in st.session_state:
    st.session_state.last_answer = ""

# -----------------------------
# Progress CSV
# -----------------------------
progress_file = "student_progress.csv"
if os.path.exists(progress_file):
    df_progress = pd.read_csv(progress_file)
else:
    df_progress = pd.DataFrame(columns=["Question", "Topic", "Difficulty", "Student Response", "Correct Answer"])
    df_progress.to_csv(progress_file, index=False)

# -----------------------------
# Question bank (5 per subtopic sample)
# -----------------------------
question_bank = [
    # Structure 1.4.1 — Mole
    {"topic":"Moles & Avogadro","difficulty":"Easy","question":"How many particles are in 2 mol of CO2?","answer":"1.204e24 particles"},
    {"topic":"Moles & Avogadro","difficulty":"Easy","question":"Convert 0.5 mol of H2O to number of molecules.","answer":"3.01e23 molecules"},
    {"topic":"Moles & Avogadro","difficulty":"Medium","question":"How many atoms are in 3 mol of O2?","answer":"3.61e24 atoms"},
    {"topic":"Moles & Avogadro","difficulty":"Medium","question":"Number of entities in 1.25 mol of NaCl?","answer":"7.53e23 entities"},
    {"topic":"Moles & Avogadro","difficulty":"Hard","question":"Convert 4.5 mol of electrons to number of electrons.","answer":"2.71e24 electrons"},

    # Structure 1.4.2 — Relative mass
    {"topic":"Relative Mass","difficulty":"Easy","question":"Calculate Mr of H2O.","answer":"18.0 g/mol"},
    {"topic":"Relative Mass","difficulty":"Easy","question":"Calculate Mr of CO2.","answer":"44.0 g/mol"},
    {"topic":"Relative Mass","difficulty":"Medium","question":"Calculate Mr of Na2SO4.","answer":"142.0 g/mol"},
    {"topic":"Relative Mass","difficulty":"Medium","question":"Calculate Mr of C6H12O6.","answer":"180.0 g/mol"},
    {"topic":"Relative Mass","difficulty":"Hard","question":"Mr of Al2(SO4)3?","answer":"342.0 g/mol"},

    # Add other subtopics similarly...
]

# -----------------------------
# Sidebar filters
# -----------------------------
selected_topic = st.sidebar.selectbox("Select topic", ["All"] + sorted(set(q["topic"] for q in question_bank)))
selected_difficulty = st.sidebar.selectbox("Select difficulty", ["All","Easy","Medium","Hard"])

# -----------------------------
# Filter questions once
# -----------------------------
if 'filtered_questions_initialized' not in st.session_state:
    st.session_state.filtered_questions = [
        q for q in question_bank
        if (selected_topic=="All" or q["topic"]==selected_topic)
        and (selected_difficulty=="All" or q["difficulty"]==selected_difficulty)
    ]
    random.shuffle(st.session_state.filtered_questions)
    st.session_state.filtered_questions_initialized = True

# -----------------------------
# Utility: Check answer
# -----------------------------
def check_answer(student_input, correct_answer):
    student_input = student_input.strip()
    correct_answer = correct_answer.strip()
    
    num_unit_pattern = r"([+-]?\d*\.?\d+(?:[eE][+-]?\d+)?)\s*(.*)"
    correct_match = re.match(num_unit_pattern, correct_answer)
    student_match = re.match(num_unit_pattern, student_input)
    
    if correct_match and student_match:
        try:
            correct_value = float(correct_match.group(1))
            student_value = float(student_match.group(1))
        except:
            return False, None
        
        correct_unit = correct_match.group(2).strip().lower()
        student_unit = student_match.group(2).strip().lower()
        
        # Check numeric tolerance ±0.5%
        if abs(student_value - correct_value)/correct_value <= 0.005:
            if correct_unit == student_unit:
                return True, None
            else:
                return None, correct_unit
        else:
            return False, correct_unit
    else:
        # Non-numeric answers
        if student_input.lower() == correct_answer.lower():
            return True, None
        else:
            return False, None

# -----------------------------
# Main Question Display
# -----------------------------
if len(st.session_state.filtered_questions) == 0:
    st.warning("No questions available for this selection!")
else:
    idx = st.session_state.current_index % len(st.session_state.filtered_questions)
    q = st.session_state.filtered_questions[idx]

    st.markdown(f"**Topic:** {q['topic']}")
    st.markdown(f"**Question:** {q['question']}")

    st.session_state.last_answer = st.text_input("Type your answer here:", value=st.session_state.last_answer, key=f"input_{idx}")

    if st.button("Submit Answer"):
        st.session_state.total_attempts += 1
        result, expected_unit = check_answer(st.session_state.last_answer, q["answer"])

        if result is True:
            st.session_state.correct_count += 1
            st.success("Correct!")
            student_response = "Correct"
        elif result is None:
            st.warning(f"Almost correct! Correct units: '{expected_unit}'")
            student_response = "Almost correct"
        else:
            st.error(f"Incorrect! Correct answer: {q['answer']}")
            student_response = "Incorrect"

        # Save progress
        new_entry = pd.DataFrame([{
            "Question": q["question"],
            "Topic": q["topic"],
            "Difficulty": q["difficulty"],
            "Student Response": student_response,
            "Correct Answer": q["answer"]
        }])
        df_progress = pd.concat([df_progress, new_entry], ignore_index=True)
        df_progress.to_csv(progress_file, index=False)

    if st.button("Next Question"):
        st.session_state.current_index += 1
        st.session_state.last_answer = ""
        st.experimental_rerun()

# -----------------------------
# Display progress
# -----------------------------
st.sidebar.markdown(f"**Correct:** {st.session_state.correct_count}")
st.sidebar.markdown(f"**Total Attempts:** {st.session_state.total_attempts}")

# -----------------------------
# Reset progress
# -----------------------------
if st.sidebar.button("Reset Progress"):
    if os.path.exists(progress_file):
        os.remove(progress_file)
    st.session_state.correct_count = 0
    st.session_state.total_attempts = 0
    st.session_state.current_index = 0
    st.session_state.last_answer = ""
    st.session_state.filtered_questions_initialized = False
    st.success("Progress has been reset. Start a new session now.")
