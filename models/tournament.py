# models/tournament.py
from dataclasses import dataclass

@dataclass
class Tournament:
    tournament_id: int
    name: str
    sport_type: str
    start_date: str
    end_date: str
