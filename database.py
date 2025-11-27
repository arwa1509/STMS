# database.py
import sqlite3
from pathlib import Path

DB_PATH = Path("tournament.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT,
        role TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS teams (
        team_id INTEGER PRIMARY KEY AUTOINCREMENT,
        team_name TEXT UNIQUE
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS participants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        team_id INTEGER,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(team_id) REFERENCES teams(team_id)
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS tournaments (
        tournament_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        sport_type TEXT,
        start_date TEXT,
        end_date TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS matches (
        match_id INTEGER PRIMARY KEY AUTOINCREMENT,
        tournament_id INTEGER,
        team1 INTEGER,
        team2 INTEGER,
        date TEXT,
        time TEXT,
        venue TEXT,
        score_team1 INTEGER DEFAULT 0,
        score_team2 INTEGER DEFAULT 0,
        result_published INTEGER DEFAULT 0,
        FOREIGN KEY(tournament_id) REFERENCES tournaments(tournament_id),
        FOREIGN KEY(team1) REFERENCES teams(team_id),
        FOREIGN KEY(team2) REFERENCES teams(team_id)
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS leaderboard (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tournament_id INTEGER,
        team_id INTEGER,
        points INTEGER DEFAULT 0,
        matches_played INTEGER DEFAULT 0,
        wins INTEGER DEFAULT 0,
        draws INTEGER DEFAULT 0,
        losses INTEGER DEFAULT 0,
        FOREIGN KEY(tournament_id) REFERENCES tournaments(tournament_id),
        FOREIGN KEY(team_id) REFERENCES teams(team_id),
        UNIQUE(tournament_id, team_id)
    )
    """)

    conn.commit()
    conn.close()

# simple user functions
def add_user(name, email, password, role):
    conn = get_conn()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (name,email,password,role) VALUES (?,?,?,?)", (name,email,password,role))
        conn.commit()
        return c.lastrowid
    except Exception as e:
        return None
    finally:
        conn.close()

def get_user_by_email(email):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email=?", (email,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def list_users():
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, name, email, role FROM users")
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]



# team functions
def add_team(team_name):
    conn = get_conn()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO teams (team_name) VALUES (?)", (team_name,))
        conn.commit()
        return c.lastrowid
    except:
        return None
    finally:
        conn.close()

def list_teams():
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM teams")
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# tournament functions
def add_tournament(name, sport_type, start_date, end_date):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO tournaments (name,sport_type,start_date,end_date) VALUES (?,?,?,?)",
              (name, sport_type, start_date, end_date))
    tid = c.lastrowid
    conn.commit()
    conn.close()
    return tid

def list_tournaments():
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM tournaments")
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# match scheduling
def add_match(tournament_id, team1, team2, date, time, venue):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""INSERT INTO matches (tournament_id, team1, team2, date, time, venue)
                 VALUES (?,?,?,?,?,?)""",
              (tournament_id, team1, team2, date, time, venue))
    mid = c.lastrowid
    conn.commit()
    conn.close()
    # ensure leaderboard entries exist
    ensure_leaderboard_entry(tournament_id, team1)
    ensure_leaderboard_entry(tournament_id, team2)
    return mid

def list_matches(tournament_id=None):
    conn = get_conn()
    c = conn.cursor()
    if tournament_id:
        c.execute("SELECT * FROM matches WHERE tournament_id=?", (tournament_id,))
    else:
        c.execute("SELECT * FROM matches")
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# leaderboard helpers
def ensure_leaderboard_entry(tournament_id, team_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM leaderboard WHERE tournament_id=? AND team_id=?", (tournament_id, team_id))
    if not c.fetchone():
        c.execute("INSERT INTO leaderboard (tournament_id, team_id) VALUES (?,?)", (tournament_id, team_id))
        conn.commit()
    conn.close()

def update_match_result(match_id, score1, score2):
    """
    Update match result and automatically update leaderboard.
    Points system:
        win = 3, draw = 1, loss = 0
    """
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM matches WHERE match_id=?", (match_id,))
    m = c.fetchone()
    if not m:
        conn.close()
        return False
    m = dict(m)
    if m["result_published"]:
        conn.close()
        return False  # already published

    c.execute("UPDATE matches SET score_team1=?, score_team2=?, result_published=1 WHERE match_id=?",
              (score1, score2, match_id))

    t_id = m["tournament_id"]
    team1 = m["team1"]
    team2 = m["team2"]

    # ensure leaderboard rows exist
    ensure_leaderboard_entry(t_id, team1)
    ensure_leaderboard_entry(t_id, team2)

    # compute points
    if score1 > score2:
        p1, p2 = 3, 0
        w1, w2, d1, d2, l1, l2 = 1, 0, 0, 0, 0, 1
    elif score2 > score1:
        p1, p2 = 0, 3
        w1, w2, d1, d2, l1, l2 = 0, 1, 0, 0, 1, 0
    else:
        p1, p2 = 1, 1
        w1, w2, d1, d2, l1, l2 = 0, 0, 1, 1, 0, 0

    # update team1
    c.execute("""UPDATE leaderboard SET points = points + ?, matches_played = matches_played + 1,
                 wins = wins + ?, draws = draws + ?, losses = losses + ? 
                 WHERE tournament_id=? AND team_id=?""", (p1, w1, d1, l1, t_id, team1))

    # update team2
    c.execute("""UPDATE leaderboard SET points = points + ?, matches_played = matches_played + 1,
                 wins = wins + ?, draws = draws + ?, losses = losses + ? 
                 WHERE tournament_id=? AND team_id=?""", (p2, w2, d2, l2, t_id, team2))

    conn.commit()
    conn.close()
    return True

def get_leaderboard(tournament_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""SELECT lb.team_id, t.team_name, lb.points, lb.matches_played, lb.wins, lb.draws, lb.losses
                 FROM leaderboard lb JOIN teams t ON lb.team_id = t.team_id
                 WHERE lb.tournament_id=?
                 ORDER BY lb.points DESC, lb.wins DESC""", (tournament_id,))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_user_team(user_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT t.team_id, t.team_name
        FROM participants p
        JOIN teams t ON p.team_id = t.team_id
        WHERE p.user_id=?
    """, (user_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None
def get_team_progress(tournament_id, team_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT points, matches_played, wins, draws, losses
        FROM leaderboard 
        WHERE tournament_id=? AND team_id=?
    """, (tournament_id, team_id))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

