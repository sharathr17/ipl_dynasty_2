# IPL Franchise Dynasty Simulator 2

A full-stack, multi-season IPL cricket franchise management and T20 match simulation web application built with **FastAPI**, **SQLite** (normalized relational schema with foreign keys and WAL mode), **Pydantic**, and a responsive **Tailwind CSS + Vanilla JS** SPA frontend.

## Architecture & Project Structure

```text
ipl_dynasty_2/
├── .env.example                 # Environment variable template
├── requirements.txt             # Python dependencies
├── README.md                    # Documentation (setup, API, testing, deployment)
├── backend/
│   ├── __init__.py
│   ├── config.py                # Environment configuration
│   ├── security.py              # PBKDF2-HMAC-SHA256 hashing, HMAC-SHA256 tokens, rate limiting, sanitization
│   ├── seed_data.py             # 6 IPL franchises, home grounds, War Rooms, and 200 real IPL players
│   ├── database.py              # Normalized SQLite schema, FK constraints, indexes, auto-seeder
│   ├── schemas.py               # Pydantic v2 request validation models
│   ├── engine.py                # Authoritative Auction, Loan Cover, T20 Ball-by-Ball & Playoff Engine
│   ├── offseason.py             # Treasury conversion, AI Release Advisor, Trades, Loans & Season Evolution
│   └── main.py                  # FastAPI REST API, Auth/RBAC guards, centralized error handling, static serving
├── frontend/
│   ├── index.html               # Responsive dark-mode SaaS shell
│   └── app.js                   # Modular SPA client with SVG crests & Worm/Manhattan/Wagon-Wheel charts
└── tests/
    └── test_api_and_logic.py    # End-to-end QA test suite (Auth, RBAC, Auction, Match, Playoffs, Off-Season)
```

## Database Schema

`backend/database.py` initializes 7 normalized tables with `PRAGMA foreign_keys = ON` and `WAL` mode:
- `users`: Manager accounts (`PLAYER` / `ADMIN` roles), PBKDF2 password hashes, timestamps.
- `players`: Master catalog of 200 IPL players (`ovr`, `bat`, `bowl`, `role`, `overseas`, `base_price`, `career_json`).
- `dynasties`: Per-user franchise saves (`user_id` FK -> `users`, `user_team_id`, `season`, `phase`, serialized engine states).
- `franchise_states`: Normalized purse and treasury balances per `(dynasty_id, team_id)`.
- `dynasty_players`: Per-dynasty player ownership, auction price, season-to-season evolved ratings, loan status, and season stats.
- `matches`: League and Playoff (`LEAGUE`, `Q1`, `ELIM`, `Q2`, `FINAL`) fixtures, results, and live ball-by-ball state.
- `hall_of_fame`: Multi-season championship, Orange Cap, Purple Cap, and MVP records.

## Key Features

- **Authentication & Guest Quick-Play**: Register/login with PBKDF2-HMAC-SHA256 passwords and HMAC-SHA256 bearer tokens, or jump straight in with 1-click Guest Manager access. All dynasty endpoints enforce strict ownership (`user_id == current_user.id` or `ADMIN`).
- **Live Mega & Mini Auctions**: 200 players across 6 sets, dynamic bid increments, War Room Coach Evaluation (Fair Value, Coach Max, Hard Cap, 4-role tactical notes), AI bidding, Auto-Run ticker, Quick-Draft Finish, and automatic Under-11 Emergency Loan Cover.
- **Interactive T20 Match Center**: Playing XI picker (11 players, max 4 overseas), Coin Toss, Ball-by-Ball / Over / Watch Over / Sim Innings / Sim Match controls, Batting Tempo & Bowling Tactics, Impact Sub, Super Over tie-breakers, and live SVG **Worm**, **Manhattan**, and **Wagon Wheel** charts.
- **Off-Season Hub & Unlimited Seasons**: Season revenue breakdown, 2:1 Treasury-to-Purse conversion, AI Release Advisor, Release / Resell / Loan-Out, Incoming AI Trade Offers, Player Swaps, and Mini (+₹25 Cr) or Mega (₹150 Cr) next-season launches with performance-based OVR evolution.

## Installation & Setup

1. Create and activate a Python 3.11+ virtual environment, then install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and set a strong `SECRET_KEY`:
   ```bash
   cp .env.example .env
   ```
3. Run the development server:
   ```bash
   uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
   ```
4. Open `http://localhost:8000` in your browser.

## API Overview

- `GET /health` — Server health & seeded player count
- `GET /api/catalog` — Franchises, grounds, and 200-player catalog
- `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/guest`, `GET /api/auth/me`
- `GET /api/dynasties`, `POST /api/dynasties`, `GET /api/dynasties/{id}`, `DELETE /api/dynasties/{id}`
- `POST /api/dynasties/{id}/auction/{bid|ai-tick|autobid|hammer|quick-draft|finish}`
- `POST /api/dynasties/{id}/tournament/init`, `POST /api/dynasties/{id}/matches/sim-all`
- `POST /api/dynasties/{id}/matches/{mid}/{start|quick-sim|xi|toss-call|toss-decision|select-batter|swap-openers|select-bowler|tactics|impact-sub|step}`
- `POST /api/dynasties/{id}/enter-offseason`
- `POST /api/dynasties/{id}/offseason/{convert-treasury|release-advisor|release|resell|loan-out|offer/{accept|reject}|swap|buyout|launch-auction}`

## Testing

Run the automated QA test suite (uses an isolated temporary SQLite database):
```bash
python3 -m unittest discover -s tests -v
```

## Production Deployment

For single-node production deployment behind Nginx/Caddy TLS termination:
```bash
APP_ENV=production SECRET_KEY="<64-char-hex>" uvicorn backend.main:app --host 0.0.0.0 --port 8000 --workers 1
```

## Known Limitations

- **Single-Node Persistence & Rate Limiting**: The default configuration uses SQLite (`WAL` mode) and an in-memory sliding-window rate limiter, which is ideal for single-worker deployments. Multi-worker or multi-node horizontal scaling requires migrating `database.py` to PostgreSQL and `check_rate_limit` in `security.py` to Redis.
