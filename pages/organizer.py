# pages/organizer.py
import streamlit as st
from database import add_tournament, list_tournaments, add_team, list_teams, add_match, list_matches, update_match_result
from database import get_leaderboard
from frontend.components import section_title, stat_row, soft_divider
import pandas as pd


def show():
    section_title("Organizer Dashboard", "🧑‍💼")
    st.caption(f"Signed in as **{st.session_state.user['name']}** (Organizer)")

    tabs = st.tabs(["Create Tournament", "Register Team", "Schedule Match", "Publish Results", "View Leaderboard"])

    # Quick stats row
    tournaments = list_tournaments()
    teams = list_teams()
    matches = list_matches()
    stat_row([
        {"label": "Tournaments", "value": len(tournaments), "hint": "Total created"},
        {"label": "Teams", "value": len(teams), "hint": "Registered in system"},
        {"label": "Matches", "value": len(matches), "hint": "Scheduled across tournaments"},
    ])
    soft_divider()

    # Tab 0: Create Tournament
    with tabs[0]:
        st.subheader("Create Tournament")
        name = st.text_input("Tournament name")
        sport = st.text_input("Sport type")
        start = st.date_input("Start date")
        end = st.date_input("End date")
        if st.button("Create Tournament"):
            tid = add_tournament(name, sport, start.isoformat(), end.isoformat())
            st.success(f"Tournament created (id={tid})")

    # Tab 1: Register Team
    with tabs[1]:
        st.subheader("Register Team")
        team_name = st.text_input("Team name for registration", key="org_team")
        if st.button("Add Team"):
            tid = add_team(team_name)
            if tid:
                st.success("Team registered")
            else:
                st.warning("Team may already exist")

        team_list = list_teams()
        if team_list:
            st.dataframe(pd.DataFrame(team_list))

    # Tab 2: Schedule Match
    with tabs[2]:
        st.subheader("Schedule Match")
        tournaments = list_tournaments()

        if not tournaments:
            st.info("No tournaments available.")
        else:
            t = st.selectbox("Tournament", [t["name"] for t in tournaments], key="schedule_match_tournament")
            teams = list_teams()
            tmap = {team["team_id"]: team["team_name"] for team in teams}
            team_ids = [team["team_id"] for team in teams]

            if len(team_ids) >= 2:
                team1 = st.selectbox("Team 1", team_ids, format_func=lambda x: tmap[x])
                team2 = st.selectbox("Team 2", team_ids, format_func=lambda x: tmap[x])
                date = st.date_input("Date", key="match_date")
                time = st.text_input("Time (e.g. 15:30)")
                venue = st.text_input("Venue")

                if st.button("Schedule Match"):
                    tid = next(tu["tournament_id"] for tu in tournaments if tu["name"] == t)
                    mid = add_match(tid, team1, team2, date.isoformat(), time, venue)
                    st.success(f"Match scheduled (id={mid})")
            else:
                st.warning("Need at least 2 teams to schedule matches.")

    # Tab 3: Publish Results
    with tabs[3]:
        st.subheader("Publish Results")
        all_matches = list_matches()
        match_map = {
            m["match_id"]: f"{m['match_id']}: {m['team1']} vs {m['team2']} ({m['date']})"
            for m in all_matches if not m['result_published']
        }

        if match_map:
            mid = st.selectbox("Select match to publish", list(match_map.keys()),
                               format_func=lambda x: match_map[x],
                               key="publish_results_match")
            s1 = st.number_input("Score Team1", min_value=0, step=1)
            s2 = st.number_input("Score Team2", min_value=0, step=1)

            if st.button("Publish Result"):
                ok = update_match_result(mid, int(s1), int(s2))
                if ok:
                    st.success("Result published and leaderboard updated.")
                else:
                    st.error("Failed to publish (maybe already published).")
        else:
            st.info("No unpublished matches available.")

    # Tab 4: View Leaderboard
    with tabs[4]:
        st.subheader("View Leaderboard")

        tournaments = list_tournaments()

        if tournaments:
            tsel = st.selectbox(
                "Select Tournament",
                [t["name"] for t in tournaments],
                key="leaderboard_tournament"
            )

            tid = next(t["tournament_id"] for t in tournaments if t["name"] == tsel)

            lb = get_leaderboard(tid)
            st.table(lb)
        else:
            st.info("No tournaments yet.")
