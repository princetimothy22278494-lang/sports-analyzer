"""
Local Sports Performance Analyzer
Group 7 - University Assignment (Python App Development)

Built with Streamlit so it runs entirely in the browser - no desktop
install needed. Deploy it on Streamlit Community Cloud (share.streamlit.io)
and it works from a phone.

Data comes from three CSV files in the /data folder:
    data/teams.csv
    data/matches.csv
    data/players.csv
"""

import os
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Local Sports Performance Analyzer",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------
@st.cache_data
def load_data():
    teams = pd.read_csv(os.path.join(DATA_DIR, "teams.csv"))
    matches = pd.read_csv(os.path.join(DATA_DIR, "matches.csv"))
    players = pd.read_csv(os.path.join(DATA_DIR, "players.csv"))
    return teams, matches, players


def compute_standings(matches: pd.DataFrame) -> pd.DataFrame:
    """Build a Played/Win/Draw/Loss/GF/GA/Win% table from match results."""
    records = {}

    def get(team):
        if team not in records:
            records[team] = {"Played": 0, "Wins": 0, "Draws": 0, "Losses": 0,
                              "GF": 0, "GA": 0}
        return records[team]

    for _, row in matches.iterrows():
        home, away = row["home_team"], row["away_team"]
        hs, aws = row["home_score"], row["away_score"]

        h, a = get(home), get(away)
        h["Played"] += 1
        a["Played"] += 1
        h["GF"] += hs
        h["GA"] += aws
        a["GF"] += aws
        a["GA"] += hs

        if hs > aws:
            h["Wins"] += 1
            a["Losses"] += 1
        elif hs < aws:
            a["Wins"] += 1
            h["Losses"] += 1
        else:
            h["Draws"] += 1
            a["Draws"] += 1

    table = pd.DataFrame.from_dict(records, orient="index")
    table.index.name = "Team"
    table["Win %"] = (table["Wins"] / table["Played"] * 100).round(1)
    table["GD"] = table["GF"] - table["GA"]
    table = table.sort_values(by=["Wins", "GD"], ascending=False)
    return table.reset_index()


# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
try:
    teams, matches, players = load_data()
except FileNotFoundError as e:
    st.error(
        f"Could not find a required CSV file: {e}\n\n"
        f"Make sure the 'data' folder (with teams.csv, matches.csv, "
        f"players.csv) is uploaded alongside this script."
    )
    st.stop()

standings = compute_standings(matches)

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("📊 Local Sports Performance Analyzer")
st.caption("Group 7 · Track and analyze performance of local sports teams")

# Quick summary metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Matches Played", len(matches))
col2.metric("Total Goals", int(matches["home_score"].sum() + matches["away_score"].sum()))
col3.metric("Avg. Attendance", int(matches["attendance"].mean()))
top_scorer = players.sort_values("goals", ascending=False).iloc[0]
col4.metric("Top Scorer", f"{top_scorer['player_name']} ({top_scorer['goals']})")

st.divider()

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_matches, tab_standings, tab_players, tab_attendance = st.tabs(
    ["🏟️ Matches", "🏆 Standings", "👤 Players", "🎟️ Attendance"]
)

# --- Matches tab -----------------------------------------------------------
with tab_matches:
    st.subheader("All Match Results")
    st.dataframe(
        matches.sort_values("date"),
        use_container_width=True,
        hide_index=True
    )

# --- Standings tab -----------------------------------------------------------
with tab_standings:
    st.subheader("League Standings")
    st.dataframe(standings, use_container_width=True, hide_index=True)

    st.subheader("Win / Draw / Loss by Team")
    chart_data = standings.set_index("Team")[["Wins", "Draws", "Losses"]]
    st.bar_chart(chart_data, color=["#3DDC84", "#FFB000", "#FF5C5C"])

# --- Players tab -----------------------------------------------------------
with tab_players:
    st.subheader("Player Stats")
    sort_by = st.selectbox(
        "Sort by",
        options=["goals", "assists", "matches_played"],
        format_func=lambda x: x.replace("_", " ").title()
    )
    sorted_players = players.sort_values(sort_by, ascending=False)
    st.dataframe(sorted_players, use_container_width=True, hide_index=True)

# --- Attendance tab -----------------------------------------------------------
with tab_attendance:
    st.subheader("Attendance Trend Over the Season")
    attendance_data = matches.sort_values("date").set_index("date")[["attendance"]]
    st.line_chart(attendance_data, color=["#FFB000"])

st.divider()
st.caption("Data shown is sample data for demonstration. Replace the CSV files in the /data folder with real collected data.")
