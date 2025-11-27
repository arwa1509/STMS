# pages/participant.py
import streamlit as st
from database import list_tournaments, list_matches, list_teams, get_leaderboard, add_team
from database import get_conn
from frontend.components import section_title, stat_row, soft_divider
import pandas as pd
from utils import ensure_session



def show():
    section_title("Participant Dashboard", "🙋")

    user = st.session_state.user
    st.caption(f"Welcome, **{user['name']}** – track your team performance and schedule.")

    # Stats
    tournaments = list_tournaments()
    matches = list_matches()
    teams = list_teams()

    stat_row([
        {"label": "Active Tournaments", "value": len(tournaments), "hint": "You can join and follow"},
        {"label": "Total Matches", "value": len(matches), "hint": "Across all tournaments"},
        {"label": "Registered Teams", "value": len(teams), "hint": "Competing in the system"},
    ])
    soft_divider()

    # Tabs
    st.subheader("My Options")
    tabs = st.tabs(["Join Team", "View Schedule", "Leaderboard", "Track Progress"])

    # Tab 0: Join Team

    ensure_session()


    user = st.session_state.user

    # ===================== JOIN TEAM TAB =====================
    with tabs[0]:
        st.subheader("Join or select a team")

        teams = list_teams()

        if not teams:
            st.warning("No teams available yet. Please contact organizer.")
            return

        df = pd.DataFrame(teams)

        # Select existing team
        team_names = [t["team_name"] for t in teams]
        selected_team = st.selectbox("Select team to join", team_names)

        if st.button("Join Team"):
            conn = get_conn()
            c = conn.cursor()
            try:
                t_id = next(t["team_id"] for t in teams if t["team_name"] == selected_team)
                c.execute("INSERT INTO participants (user_id, team_id) VALUES (?,?)",
                          (user["id"], t_id))
                conn.commit()
                st.success(f"You have successfully joined: {selected_team}")
            except:
                st.error("You already belong to a team or could not join.")
            finally:
                conn.close()

        st.subheader("Available Teams")
        st.dataframe(df)

    # Tab 1: View Schedule
    with tabs[1]:
        st.write("Upcoming Matches")
        tournaments = list_tournaments()
        t_choice = st.selectbox("Choose Tournament", ["--All--"] + [t["name"] for t in tournaments])

        if t_choice == "--All--":
            matches = list_matches()
        else:
            tid = next(t["tournament_id"] for t in tournaments if t["name"] == t_choice)
            matches = list_matches(tid)

        if matches:
            st.dataframe(pd.DataFrame(matches))
        else:
            st.info("No matches scheduled yet.")

    # Tab 2: Leaderboard
    # Tab 2: Leaderboard



    with tabs[2]:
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

    
    # Tab 3: Track Progress
    # Tab 3: Track Progress
    with tabs[3]:
        st.subheader("Track Progress (team-level)")

        from database import get_user_team, get_team_progress

        team = get_user_team(user["id"])

        if not team:
            st.info("You have not joined any team yet. Join a team to track progress.")
        else:
            st.success(f"Tracking progress for **{team['team_name']}**")

            tournaments = list_tournaments()
            tmap = {t["name"]: t["tournament_id"] for t in tournaments}

            selected = st.selectbox("Select Tournament", ["--Select--"] + list(tmap.keys()))

            if selected != "--Select--":
                tid = tmap[selected]
                progress = get_team_progress(tid, team["team_id"])

                if progress:
                    st.write("Performance Summary")
                    st.dataframe(pd.DataFrame([progress]))

                    # chart example
                    st.write("Performance Chart")
                    st.bar_chart(pd.DataFrame([progress]).set_index(pd.Index(["Stats"])))
                else:
                    st.info("No match results published yet for this tournament.")


