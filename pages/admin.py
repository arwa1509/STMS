# pages/admin.py
import streamlit as st
import pandas as pd
from database import get_conn, list_tournaments, list_teams, list_matches, list_users
from frontend.components import section_title, soft_divider, stat_row
from database import get_conn, list_tournaments, list_teams, list_matches, list_users


def show():
    section_title("Admin Dashboard", "🛠")
    st.caption("Inspect system data and basic aggregate reports.")
    soft_divider()

    tabs = st.tabs(["DB Tables", "Reports"])

    # ========================= DB TABLES VIEW =========================
    with tabs[0]:
        st.subheader("Users")
        users = list_users()
        if users:
            st.dataframe(pd.DataFrame(users))
        else:
            st.info("No users found.")

        st.subheader("Teams")
        teams = list_teams()
        if teams:
            st.dataframe(pd.DataFrame(teams))
        else:
            st.info("No teams found.")

        st.subheader("Tournaments")
        tournaments = list_tournaments()
        if tournaments:
            st.dataframe(pd.DataFrame(tournaments))
        else:
            st.info("No tournaments found.")

        st.subheader("Matches")
        matches = list_matches()
        if matches:
            st.dataframe(pd.DataFrame(matches))
        else:
            st.info("No matches found.")

    # ========================= REPORTS VIEW =========================
    with tabs[1]:
        st.subheader("Simple reports")
        tournaments = list_tournaments()
        teams = list_teams()
        matches = list_matches()

        stat_row([
            {"label": "Tournaments", "value": len(tournaments), "hint": "Total tournaments"},
            {"label": "Teams", "value": len(teams), "hint": "Registered teams"},
            {"label": "Matches", "value": len(matches), "hint": "Scheduled matches"}
        ])
