# models/match.py
from dataclasses import dataclass

@dataclass
class Match:
    match_id: int
    tournament_id: int
    team1: int
    team2: int
    date: str
    time: str
    venue: str
