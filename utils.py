# utils.py
import streamlit as st
from database import get_user_by_email, add_user, init_db

def ensure_session():
    if "user" not in st.session_state:
        st.session_state.user = None

def login_user(email, password):
    user = get_user_by_email(email)
    if user and user["password"] == password:
        return user
    return None

def register_user(name, email, password, role):
    return add_user(name, email, password, role)
