# models/leaderboard.py
from dataclasses import dataclass

@dataclass
class LeaderboardRow:
    team_id: int
    points: int
    matches_played: int
    wins: int
    draws: int
    losses: int
