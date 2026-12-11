import json
import sqlite3
from pathlib import Path
from contextlib import contextmanager
from typing import Generator

from .config import DATABASE_PATH
from .seed_data import RAW_PLAYERS


def get_connection(db_path: str = DATABASE_PATH) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


@contextmanager
def db_session(db_path: str = DATABASE_PATH) -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'PLAYER' CHECK(role IN ('PLAYER', 'ADMIN')),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS players (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    set_name TEXT NOT NULL,
    ovr INTEGER NOT NULL CHECK(ovr BETWEEN 40 AND 99),
    bat INTEGER NOT NULL CHECK(bat BETWEEN 1 AND 99),
    bowl INTEGER NOT NULL CHECK(bowl BETWEEN 1 AND 99),
    role TEXT NOT NULL CHECK(role IN ('BAT', 'WK', 'AR', 'BOWL')),
    overseas INTEGER NOT NULL CHECK(overseas IN (0, 1)),
    country TEXT NOT NULL,
    base_price INTEGER NOT NULL CHECK(base_price >= 20),
    career_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dynasties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    user_team_id TEXT NOT NULL CHECK(user_team_id IN ('MI', 'CSK', 'RCB', 'KKR', 'SRH', 'GT')),
    season INTEGER NOT NULL DEFAULT 1 CHECK(season >= 1),
    phase TEXT NOT NULL DEFAULT 'AUCTION' CHECK(phase IN ('AUCTION', 'TOURNAMENT', 'OFFSEASON')),
    auction_state_json TEXT NOT NULL,
    tournament_state_json TEXT NOT NULL,
    offseason_state_json TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS franchise_states (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dynasty_id INTEGER NOT NULL,
    team_id TEXT NOT NULL CHECK(team_id IN ('MI', 'CSK', 'RCB', 'KKR', 'SRH', 'GT')),
    purse INTEGER NOT NULL CHECK(purse >= 0),
    treasury INTEGER NOT NULL CHECK(treasury >= 0),
    UNIQUE(dynasty_id, team_id),
    FOREIGN KEY (dynasty_id) REFERENCES dynasties(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS dynasty_players (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dynasty_id INTEGER NOT NULL,
    player_id INTEGER NOT NULL,
    team_id TEXT CHECK(team_id IN ('MI', 'CSK', 'RCB', 'KKR', 'SRH', 'GT') OR team_id IS NULL),
    status TEXT NOT NULL DEFAULT 'AVAILABLE' CHECK(status IN ('AVAILABLE', 'SOLD', 'UNSOLD')),
    sold_price INTEGER NOT NULL DEFAULT 0 CHECK(sold_price >= 0),
    ovr INTEGER NOT NULL,
    bat INTEGER NOT NULL,
    bowl INTEGER NOT NULL,
    loaned_to TEXT,
    is_loan_cover INTEGER NOT NULL DEFAULT 0,
    loaned_from TEXT,
    season_stats_json TEXT NOT NULL,
    UNIQUE(dynasty_id, player_id),
    FOREIGN KEY (dynasty_id) REFERENCES dynasties(id) ON DELETE CASCADE,
    FOREIGN KEY (player_id) REFERENCES players(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dynasty_id INTEGER NOT NULL,
    season INTEGER NOT NULL,
    match_num INTEGER NOT NULL,
    stage TEXT NOT NULL CHECK(stage IN ('LEAGUE', 'Q1', 'ELIM', 'Q2', 'FINAL')),
    home_team TEXT NOT NULL,
    away_team TEXT NOT NULL,
    venue_json TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0,
    result_json TEXT,
    live_state_json TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (dynasty_id) REFERENCES dynasties(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS hall_of_fame (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dynasty_id INTEGER NOT NULL,
    season INTEGER NOT NULL,
    champion TEXT NOT NULL,
    runner_up TEXT NOT NULL,
    user_team TEXT NOT NULL,
    user_rank TEXT NOT NULL,
    orange_cap TEXT NOT NULL,
    purple_cap TEXT NOT NULL,
    mvp TEXT NOT NULL,
    treasury INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (dynasty_id) REFERENCES dynasties(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_dynasties_user ON dynasties(user_id);
CREATE INDEX IF NOT EXISTS idx_dynasty_players_lookup ON dynasty_players(dynasty_id, team_id, status);
CREATE INDEX IF NOT EXISTS idx_matches_dynasty ON matches(dynasty_id, season);
CREATE INDEX IF NOT EXISTS idx_hof_dynasty ON hall_of_fame(dynasty_id, season);
"""


def init_db(db_path: str = DATABASE_PATH) -> None:
    with db_session(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        existing = conn.execute("SELECT COUNT(*) AS cnt FROM players").fetchone()["cnt"]
        if existing < len(RAW_PLAYERS):
            for p in RAW_PLAYERS:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO players
                    (id, name, set_name, ovr, bat, bowl, role, overseas, country, base_price, career_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        p["id"], p["name"], p["set"], p["ovr"], p["bat"], p["bowl"],
                        p["role"], 1 if p["overseas"] else 0, p["country"], p["basePrice"],
                        json.dumps(p["career"]),
                    ),
                )
