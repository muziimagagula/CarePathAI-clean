# ==============================
# Part 1: Imports & Utilities
# ==============================
import streamlit as st
import spacy
from spacy.matcher import Matcher
import json
import os
from datetime import datetime
from hashlib import sha256

# -----------------------------
# User & History Utilities
# -----------------------------
USERS_FILE = "users.json"
HISTORY_FILE = "history.json"

def hash_password(password):
    return sha256(password.encode()).hexdigest()

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

def register_user(email, password):
    users = load_users()
    if email in users:
        return False
    users[email] = {"password": hash_password(password)}
    save_users(users)
    return True

def login_user(email, password):
    users = load_users()
    return email in users and users[email]["password"] == hash_password(password)

def update_user_email(old_email, new_email):
    users = load_users()
    if new_email in users:
        return False
    users[new_email] = users.pop(old_email)
    save_users(users)
    history = load_history()
    if old_email in history:
        history[new_email] = history.pop(old_email)
        save_history(history)
    return True

def update_user_password(email, new_password):
    users = load_users()
    if email not in users:
        return False
    users[email]["password"] = hash_password(new_password)
    save_users(users)
    return True

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return {}
    with open(HISTORY_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_history(history):
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)

def get_user_history(email):
    history = load_history()
    return history.get(email, [])

def add_history_record(email, input_text, diagnosis):
    history = load_history()
    if email not in history:
        history[email] = []
    history[email].append({
        "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "input": input_text,
        "diagnosis": diagnosis
    })
    save_history(history)

# -----------------------------
# Symptom Analysis
# -----------------------------
nlp = spacy.load("en_core_web_sm")

SYMPTOMS = [
    "headache", "fever", "cough", "nausea", "fatigue", "dizziness",
    "rash", "pain", "chest pain", "vomiting", "diarrhea", "sore throat",
    "shortness of breath", "itching", "runny nose", "loss of smell", "loss of taste"
]

def analyze_symptoms(text):
    doc = nlp(text.lower())
    matcher = Matcher(nlp.vocab)
    pattern = [{"LEMMA": {"IN": SYMPTOMS}}]
    matcher.add("SYMPTOM", [pattern])
    matches = matcher(doc)
    symptoms = []
    negations = []

    for _, start, end in matches:
        symptom = doc[start:end].text
        context_window = doc[max(0, start-3):start]
        negated = any(tok.dep_ == 'neg' or tok.lower_ in ['no', 'not', 'without'] for tok in context_window)
        if negated:
            negations.append(symptom)
        else:
            symptoms.append(symptom)

    severity = None
    for token in doc:
        if token.text in ["mild", "moderate", "severe"]:
            severity = token.text
            break

    return {
        "symptoms": symptoms,
        "negations": negations,
        "severity": severity
    }

# -----------------------------
# AI Diagnosis Generator
# -----------------------------
def generate_diagnosis(parsed):
    positive = parsed["symptoms"]
    likely_conditions = []
    recommendations = []
    risk_level = "Low"

    if "headache" in positive:
        likely_conditions.append("Tension Headache")
        likely_conditions.append("Migraine")
        recommendations.append("Rest in a quiet, dark room and stay hydrated.")
        risk_level = "Medium"

    if "fever" in positive:
        likely_conditions.append("Viral or Bacterial Infection")
        recommendations.append("Monitor temperature and consider consulting a doctor if persistent.")
        risk_level = "Medium"

    if "chest pain" in positive:
        likely_conditions.append("Possible Heart Condition")
        recommendations.append("Seek immediate medical attention.")
        risk_level = "High"

    if "cough" in positive:
        likely_conditions.append("Upper Respiratory Infection or Bronchitis")
        recommendations.append("Drink warm fluids, rest, and monitor symptoms.")

    if "rash" in positive:
        likely_conditions.append("Allergic Reaction or Skin Condition")
        recommendations.append("Avoid irritants and consult a dermatologist if it worsens.")

    if not likely_conditions:
        likely_conditions.append("No obvious match. Please consult a healthcare provider.")
        recommendations.append("Consider visiting a doctor for a thorough examination.")

    return {
        "conditions": likely_conditions,
        "risk": risk_level,
        "recommendations": recommendations
    }


# ==============================
# Part 2: UI Pages & Navigation
# ==============================
st.set_page_config(page_title="CarePath AI", layout="wide")

if "page" not in st.session_state:
    st.session_state.page = "login"
if "user_email" not in st.session_state:
    st.session_state.user_email = ""


# -----------------------------
# Page Navigation Helpers
# -----------------------------
def go_to(page):
    st.session_state.page = page


# -----------------------------
# Login Page
# -----------------------------
def login_page():
    st.markdown("## 🩺 CarePath AI")
    st.markdown("**Login to CarePath AI**")
    email = st.text_input("Email", key="login_email")
    password = st.text_input("Password", type="password", key="login_password")
    if st.button("Login"):
        if login_user(email, password):
            st.success("Login successful! Redirecting...")
            st.session_state.user_email = email
            go_to("chat")
        else:
            st.error("Invalid email or password.")

    st.markdown("---")
    if st.button("Register an Account"):
        go_to("register")


# -----------------------------
# Register Page
# -----------------------------
def register_page():
    st.markdown("## 🩺 CarePath AI")
    st.markdown("**Create an Account**")
    email = st.text_input("Email", key="register_email")
    password = st.text_input("Password", type="password", key="register_password")
    if st.button("Register"):
        if register_user(email, password):
            st.success("Account created! You can now login.")
            go_to("login")
        else:
            st.error("Email already exists.")
    st.markdown("---")
    if st.button("Back to Login"):
        go_to("login")


# -----------------------------
# Chat / Diagnosis Page
# -----------------------------
def chat_page():
    st.markdown("## Diagnosis / Guidance")
    symptoms_input = st.text_area("Describe symptoms", key="symptoms_input", placeholder="e.g., headache, fever")
    uploaded_file = st.file_uploader("Upload images (optional)", type=["jpg", "jpeg", "png"], key="symptoms_file")

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Analyze Symptoms"):
            if symptoms_input.strip() == "":
                st.warning("Please enter your symptoms.")
                return
            parsed = analyze_symptoms(symptoms_input)
            diagnosis = generate_diagnosis(parsed)
            add_history_record(st.session_state.user_email, symptoms_input, diagnosis)

            st.markdown(f"### Risk Level: **{diagnosis['risk']}**")
            st.markdown("### Likely Conditions:")
            for cond in diagnosis["conditions"]:
                st.markdown(f"- {cond}")
            st.markdown("### Recommendations:")
            for rec in diagnosis["recommendations"]:
                st.markdown(f"- {rec}")

    with col2:
        st.markdown("### Download App")
        st.markdown("[Download for Android](https://yourwebsite.com/android_app.apk)")
        st.markdown("[Download for iOS](https://yourwebsite.com/ios_app.ipa)")

    if st.button("View History"):
        go_to("history")
    if st.button("Settings"):
        go_to("settings")
    if st.button("Logout"):
        st.session_state.user_email = ""
        go_to("login")


# -----------------------------
# History Page
# -----------------------------
def history_page():
    st.markdown("## Your Diagnosis History")
    history = get_user_history(st.session_state.user_email)
    if not history:
        st.info("No history yet.")
    else:
        for record in history:
            st.markdown(f"**{record['datetime']}**")
            st.markdown(f"- Input: {record['input']}")
            st.markdown(f"- Risk Level: {record['diagnosis']['risk']}")
            st.markdown(f"- Conditions: {', '.join(record['diagnosis']['conditions'])}")
            st.markdown(f"- Recommendations: {', '.join(record['diagnosis']['recommendations'])}")
            st.markdown("---")
    if st.button("Back to Diagnosis"):
        go_to("chat")


# -----------------------------
# Settings Page
# -----------------------------
def settings_page():
    st.markdown("## Account Settings")
    st.markdown("### Update Email")
    new_email = st.text_input("New Email", key="new_email")
    if st.button("Update Email"):
        if update_user_email(st.session_state.user_email, new_email):
            st.success("Email updated successfully!")
            st.session_state.user_email = new_email
        else:
            st.error("Email already exists or invalid.")

    st.markdown("### Update Password")
    new_pass = st.text_input("New Password", type="password", key="new_pass")
    if st.button("Update Password"):
        if update_user_password(st.session_state.user_email, new_pass):
            st.success("Password updated successfully!")
        else:
            st.error("Error updating password.")

    if st.button("Back to Diagnosis"):
        go_to("chat")
# ==============================
# Part 3: Main App Loop
# ==============================
def main():
    if "page" not in st.session_state:
        st.session_state.page = "login"

    if st.session_state.page == "login":
        login_page()
    elif st.session_state.page == "register":
        register_page()
    elif st.session_state.page == "chat":
        if st.session_state.user_email == "":
            st.warning("Please login first.")
            go_to("login")
        else:
            chat_page()
    elif st.session_state.page == "history":
        history_page()
    elif st.session_state.page == "settings":
        settings_page()
    else:
        st.error("Page not found.")

if __name__ == "__main__":
    main()
