# pages/spectator.py
import streamlit as st
from database import list_matches, list_tournaments, get_leaderboard
from frontend.components import section_title, soft_divider
import pandas as pd


def show():
    section_title("Spectator Dashboard", "📺")
    st.caption("View live fixtures, results and standings in a clean overview.")
    soft_divider()

    st.write("Browse matches, live scores and leaderboards")

    tournaments = list_tournaments()
    t_choice = st.selectbox("Tournament", ["--All--"] + [t["name"] for t in tournaments])

    if t_choice == "--All--":
        matches = list_matches()
    else:
        tid = next(t["tournament_id"] for t in tournaments if t["name"] == t_choice)
        matches = list_matches(tid)

    st.subheader("Matches & Scores")
    st.dataframe(pd.DataFrame(matches))
    st.subheader("Leaderboards")
    if tournaments:
        selected = st.selectbox("Select tournament for leaderboard", [t["name"] for t in tournaments])
        tid = next(t["tournament_id"] for t in tournaments if t["name"]==selected)
        lb = get_leaderboard(tid)
        st.table(lb)
    else:
        st.info("No tournaments.")
