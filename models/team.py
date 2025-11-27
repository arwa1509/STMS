# models/team.py
from dataclasses import dataclass

@dataclass
class Team:
    team_id: int
    team_name: str
