# app.py
import streamlit as st
from database import init_db
from utils import ensure_session, login_user, register_user
from pages import participant, organizer, spectator, admin
from frontend.components import apply_custom_css, page_header


apply_custom_css()

st.set_page_config(page_title="Tournament Manager", layout="wide")
init_db()
ensure_session()
apply_custom_css()

page_header(
    "Sports Tournament Management System",
    "Centralized dashboard for tournaments, teams, matches and live standings.",
    icon="🏆",
)

if st.session_state.user:
    user = st.session_state.user
    st.sidebar.write(f"Logged in as: **{user['name']}** ({user['role']})")
    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.rerun()
else:
    st.sidebar.header("Login / Register")
    choice = st.sidebar.selectbox("Choose", ["Login", "Register"])
    if choice == "Login":
        email = st.sidebar.text_input("Email")
        password = st.sidebar.text_input("Password", type="password")
        if st.sidebar.button("Login"):
            user = login_user(email, password)
            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.sidebar.error("Invalid credentials")
    else:
        name = st.sidebar.text_input("Name")
        email = st.sidebar.text_input("Email (unique)")
        password = st.sidebar.text_input("Password", type="password")
        role = st.sidebar.selectbox("Role", ["Participant", "Organizer", "Spectator", "Admin"])
        if st.sidebar.button("Register"):
            new_id = register_user(name, email, password, role)
            if new_id:
                st.sidebar.success("Registered! Please login.")
            else:
                st.sidebar.error("Registration failed (email may already exist).")

# main navigation
if st.session_state.user:
    role = st.session_state.user["role"]
    if role == "Participant":
        participant.show()
    elif role == "Organizer":
        organizer.show()
    elif role == "Spectator":
        spectator.show()
    elif role == "Admin":
        admin.show()
    else:
        st.info("Unknown role. Contact Admin.")
else:
    st.markdown("""
    ### Welcome!
    Use the sidebar to register or login.
    """)
