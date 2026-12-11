import json
import random
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from .config import BASE_DIR, CORS_ORIGINS, DATABASE_PATH, SITE_NAME, SITE_URL
from .pages import (
    render_404_page,
    render_about_page,
    render_home_page,
    render_play_page,
    render_privacy_page,
    render_rules_page,
    render_teams_page,
    render_terms_page,
)
from .database import db_session, init_db
from .engine import (
    ai_tick_auction,
    calc_war_room_eval,
    create_dynasty,
    finish_auction_phase,
    get_dynasty_players,
    get_teams_map,
    hammer_current_lot,
    init_tournament,
    place_user_bid,
    play_live_match_step,
    quick_draft_finish,
    quick_sim_match,
    start_live_match,
)
from .offseason import (
    convert_treasury,
    execute_buyout,
    handle_incoming_offer,
    launch_next_auction,
    loan_out_player,
    propose_swap,
    release_player,
    resell_player,
    run_release_advisor,
)
from .schemas import (
    AutoBidReq,
    BidReq,
    ConvertTreasuryReq,
    CreateDynastyReq,
    ImpactSubReq,
    InitTournamentReq,
    LoginReq,
    PickPlayerReq,
    PlayerActionReq,
    RegisterReq,
    SetXIReq,
    SimBallReq,
    SwapOpenersReq,
    TacticReq,
    UpgradePlayerReq,
    TossCallReq,
    TossDecisionReq,
    TradeSwapReq,
)
from .security import (
    check_rate_limit,
    create_access_token,
    decode_access_token,
    hash_password,
    sanitize_text,
    verify_password,
)
from .seed_data import FRANCHISES, RAW_PLAYERS, TEAM_IDS

FRONTEND_DIR = BASE_DIR / "frontend"


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db(DATABASE_PATH)
    yield


app = FastAPI(
    title="IPL Franchise Dynasty Simulator 2 API",
    version="3.0.0",
    lifespan=lifespan,
)

app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS if CORS_ORIGINS != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


_DB_READY = False


def _ensure_db_ready():
    global _DB_READY
    if not _DB_READY:
        init_db(DATABASE_PATH)
        _DB_READY = True


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    _ensure_db_ready()
    client_ip = request.client.host if request.client else "unknown"
    if not check_rate_limit(client_ip):
        return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Please slow down."})
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404 and not request.url.path.startswith("/api/"):
        return HTMLResponse(content=render_404_page(request.url.path), status_code=404)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(ValueError)
async def value_error_handler(_: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(Exception)
async def unhandled_exception_handler(_: Request, __: Exception):
    return JSONResponse(status_code=500, content={"detail": "An unexpected server error occurred."})


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    creds: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> Dict[str, Any]:
    if not creds or not creds.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")
    payload = decode_access_token(creds.credentials)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token.")
    with db_session(DATABASE_PATH) as conn:
        user = conn.execute(
            "SELECT id, username, email, role, created_at FROM users WHERE id = ?",
            (payload["sub"],),
        ).fetchone()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User account not found.")
    return dict(user)


def _assert_dynasty_access(conn, dynasty_id: int, user: Dict[str, Any]):
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn:
        raise HTTPException(status_code=404, detail="Dynasty not found.")
    if dyn["user_id"] != user["id"] and user["role"] != "ADMIN":
        raise HTTPException(status_code=403, detail="You do not have permission to access this dynasty.")
    return dyn


def _build_dynasty_payload(conn, dynasty_id: int) -> Dict[str, Any]:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn:
        raise HTTPException(status_code=404, detail="Dynasty not found.")

    teams = get_teams_map(conn, dynasty_id)
    players = get_dynasty_players(conn, dynasty_id)
    p_map = {p["id"]: p for p in players}
    auction = json.loads(dyn["auction_state_json"])
    tournament = json.loads(dyn["tournament_state_json"])
    offseason = json.loads(dyn["offseason_state_json"])

    # Enrich current auction lot with War Room eval if active
    war_room = None
    queue = auction.get("queue") or []
    idx = auction.get("idx", 0)
    cur_pid = queue[idx] if 0 <= idx < len(queue) else None
    auction["currentLotPlayerId"] = cur_pid
    auction["finished"] = (dyn["phase"] != "AUCTION" or cur_pid is None)
    if dyn["phase"] == "AUCTION" and cur_pid and cur_pid in p_map:
        uid = dyn["user_team_id"]
        user_sq = [p for p in players if p["team"] == uid]
        war_room = calc_war_room_eval(p_map[cur_pid], uid, teams[uid]["purse"], user_sq)

    match_rows = conn.execute(
        "SELECT * FROM matches WHERE dynasty_id = ? AND season = ? ORDER BY match_num ASC",
        (dynasty_id, dyn["season"]),
    ).fetchall()
    matches = []
    for m in match_rows:
        matches.append({
            "id": m["id"],
            "matchNum": m["match_num"],
            "stage": m["stage"],
            "home": m["home_team"],
            "away": m["away_team"],
            "venue": json.loads(m["venue_json"]),
            "done": bool(m["done"]),
            "result": json.loads(m["result_json"]) if m["result_json"] else None,
            "liveState": json.loads(m["live_state_json"]) if m["live_state_json"] else None,
        })

    hof_rows = conn.execute(
        "SELECT * FROM hall_of_fame WHERE dynasty_id = ? ORDER BY season DESC",
        (dynasty_id,),
    ).fetchall()
    hof = [dict(r) for r in hof_rows]

    return {
        "id": dyn["id"],
        "name": dyn["name"],
        "userTeamId": dyn["user_team_id"],
        "season": dyn["season"],
        "phase": dyn["phase"],
        "createdAt": dyn["created_at"],
        "updatedAt": dyn["updated_at"],
        "teams": teams,
        "players": players,
        "auction": auction,
        "warRoom": war_room,
        "tournament": tournament,
        "matches": matches,
        "offseason": offseason,
        "hallOfFame": hof,
    }


# =========================================================================
# HEALTH & STATIC FRONTEND
# =========================================================================

@app.get("/health")
def health_check():
    with db_session(DATABASE_PATH) as conn:
        cnt = conn.execute("SELECT COUNT(*) AS cnt FROM players").fetchone()["cnt"]
    return {"status": "ok", "playersSeeded": cnt}


@app.get("/", response_class=HTMLResponse)
def serve_home():
    return HTMLResponse(content=render_home_page())


@app.get("/play", response_class=HTMLResponse)
def serve_play():
    return HTMLResponse(content=render_play_page())


@app.get("/teams", response_class=HTMLResponse)
def serve_teams():
    return HTMLResponse(content=render_teams_page())


@app.get("/rules", response_class=HTMLResponse)
def serve_rules():
    return HTMLResponse(content=render_rules_page())


@app.get("/about", response_class=HTMLResponse)
def serve_about():
    return HTMLResponse(content=render_about_page())


@app.get("/terms", response_class=HTMLResponse)
def serve_terms():
    return HTMLResponse(content=render_terms_page())


@app.get("/privacy", response_class=HTMLResponse)
def serve_privacy():
    return HTMLResponse(content=render_privacy_page())


@app.get("/manifest.webmanifest")
def serve_manifest():
    mf = FRONTEND_DIR / "manifest.webmanifest"
    return FileResponse(str(mf), media_type="application/manifest+json")


@app.get("/sw.js")
def serve_sw():
    sw = FRONTEND_DIR / "sw.js"
    return FileResponse(str(sw), media_type="application/javascript", headers={"Service-Worker-Allowed": "/"})


@app.get("/favicon.svg")
@app.get("/favicon.ico")
def serve_favicon():
    fav = FRONTEND_DIR / "favicon.svg"
    if fav.exists():
        return FileResponse(fav, media_type="image/svg+xml")
    raise HTTPException(status_code=404, detail="Favicon not found.")


@app.get("/sitemap.xml")
def serve_sitemap():
    pages = [
        ("/", "1.0", "weekly"),
        ("/play", "0.9", "daily"),
        ("/teams", "0.8", "monthly"),
        ("/rules", "0.8", "monthly"),
        ("/about", "0.6", "monthly"),
        ("/terms", "0.4", "yearly"),
        ("/privacy", "0.4", "yearly"),
    ]
    urls = "".join(
        f"<url><loc>{SITE_URL}{path}</loc><changefreq>{freq}</changefreq><priority>{prio}</priority></url>"
        for path, prio, freq in pages
    )
    xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'
    return Response(content=xml, media_type="application/xml")


@app.get("/robots.txt", response_class=PlainTextResponse)
def serve_robots():
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /api/\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
    )
    return PlainTextResponse(content=body)


@app.get("/llms.txt", response_class=PlainTextResponse)
@app.get("/Ilms.txt", response_class=PlainTextResponse)
def serve_llms_txt():
    body = (
        f"# {SITE_NAME}\n\n"
        f"> Official URL: {SITE_URL}\n\n"
        "IPL Franchise Dynasty Simulator 2 is a full-stack T20 cricket franchise management and match simulation web game.\n\n"
        "## Primary Pages\n"
        f"- [Home]({SITE_URL}/): Overview and game launchpad\n"
        f"- [Play Simulator]({SITE_URL}/play): Interactive Auction Room, Match Center, and Off-Season Hub\n"
        f"- [Franchises & Stadiums]({SITE_URL}/teams): All 6 IPL franchises, pitch telemetry, and War Room coaches\n"
        f"- [Game Rules]({SITE_URL}/rules): Mega/Mini Auction rules, Playing XI limits, Super Over, and Off-Season guide\n"
        f"- [About & Studio]({SITE_URL}/about): Studio information and technical architecture\n"
        f"- [Terms of Service]({SITE_URL}/terms): Terms of service and fair play rules\n"
        f"- [Privacy Policy]({SITE_URL}/privacy): Data handling and account privacy policy\n"
    )
    return PlainTextResponse(content=body)


if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


# =========================================================================
# AUTHENTICATION
# =========================================================================

@app.post("/api/auth/register", status_code=201)
def register(req: RegisterReq):
    username = sanitize_text(req.username, 32)
    email = sanitize_text(req.email.lower(), 120)
    if len(username) < 3 or "@" not in email:
        raise ValueError("Provide a valid username (3+ chars) and email address.")

    with db_session(DATABASE_PATH) as conn:
        dup = conn.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?",
            (username, email),
        ).fetchone()
        if dup:
            raise HTTPException(status_code=409, detail="Username or email already registered.")
        pw_hash = hash_password(req.password)
        cur = conn.execute(
            "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, 'PLAYER')",
            (username, email, pw_hash),
        )
        uid = cur.lastrowid
        user = conn.execute(
            "SELECT id, username, email, role, created_at FROM users WHERE id = ?",
            (uid,),
        ).fetchone()

    token = create_access_token(user["id"], user["username"], user["role"])
    return {"token": token, "user": dict(user)}


@app.post("/api/auth/login")
def login(req: LoginReq):
    ident = sanitize_text(req.email.lower(), 120)
    with db_session(DATABASE_PATH) as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE email = ? OR LOWER(username) = ?",
            (ident, ident),
        ).fetchone()
    if not user or not verify_password(req.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials.")

    token = create_access_token(user["id"], user["username"], user["role"])
    return {
        "token": token,
        "user": {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "role": user["role"],
            "created_at": user["created_at"],
        },
    }


@app.post("/api/auth/guest", status_code=201)
def guest_login():
    suffix = secrets.token_hex(4)
    username = f"Manager_{suffix}"
    email = f"guest_{suffix}@ipldynasty.local"
    pw_hash = hash_password(secrets.token_urlsafe(16))
    with db_session(DATABASE_PATH) as conn:
        cur = conn.execute(
            "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, 'PLAYER')",
            (username, email, pw_hash),
        )
        uid = cur.lastrowid
        user = conn.execute(
            "SELECT id, username, email, role, created_at FROM users WHERE id = ?",
            (uid,),
        ).fetchone()
    token = create_access_token(user["id"], user["username"], user["role"])
    return {"token": token, "user": dict(user)}


@app.get("/api/auth/me")
def me(user: Dict[str, Any] = Depends(get_current_user)):
    return {"user": user}


# =========================================================================
# CATALOG & DYNASTIES
# =========================================================================

@app.get("/api/catalog")
def get_catalog():
    return {
        "teamIds": TEAM_IDS,
        "franchises": FRANCHISES,
        "playerCount": len(RAW_PLAYERS),
        "players": RAW_PLAYERS,
    }


@app.get("/api/dynasties")
def list_dynasties(user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        rows = conn.execute(
            """
            SELECT id, name, user_team_id, season, phase, created_at, updated_at
            FROM dynasties
            WHERE user_id = ?
            ORDER BY updated_at DESC, id DESC
            """,
            (user["id"],),
        ).fetchall()
    return {"dynasties": [dict(r) for r in rows]}


@app.post("/api/dynasties", status_code=201)
def api_create_dynasty(req: CreateDynastyReq, user: Dict[str, Any] = Depends(get_current_user)):
    name = sanitize_text(req.name, 60) or "My IPL Dynasty"
    with db_session(DATABASE_PATH) as conn:
        dynasty_id = create_dynasty(conn, user["id"], name, req.user_team_id)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"dynasty": payload}


@app.get("/api/dynasties/{dynasty_id}")
def api_get_dynasty(dynasty_id: int, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"dynasty": payload}


@app.delete("/api/dynasties/{dynasty_id}")
def api_delete_dynasty(dynasty_id: int, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        conn.execute("DELETE FROM dynasties WHERE id = ?", (dynasty_id,))
    return {"deleted": True, "id": dynasty_id}


# =========================================================================
# AUCTION ENDPOINTS
# =========================================================================

@app.post("/api/dynasties/{dynasty_id}/auction/bid")
def api_auction_bid(dynasty_id: int, req: BidReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        place_user_bid(conn, dynasty_id, req.jump_lakhs)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/auction/ai-tick")
def api_auction_ai_tick(dynasty_id: int, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        ai_tick_auction(conn, dynasty_id)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/auction/autobid")
def api_auction_autobid(dynasty_id: int, req: AutoBidReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        dyn = _assert_dynasty_access(conn, dynasty_id, user)
        if dyn["phase"] != "AUCTION":
            raise ValueError("Dynasty is not in Auction phase.")
        auction = json.loads(dyn["auction_state_json"])
        auction["autoBidActive"] = req.active
        conn.execute(
            "UPDATE dynasties SET auction_state_json = ?, updated_at = datetime('now') WHERE id = ?",
            (json.dumps(auction), dynasty_id),
        )
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/auction/hammer")
def api_auction_hammer(dynasty_id: int, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        msg = hammer_current_lot(conn, dynasty_id)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"message": msg, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/auction/quick-draft")
def api_auction_quick_draft(dynasty_id: int, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        msg = quick_draft_finish(conn, dynasty_id)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"message": msg, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/auction/finish")
def api_auction_finish(dynasty_id: int, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        finish_auction_phase(conn, dynasty_id)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"dynasty": payload}


# =========================================================================
# TOURNAMENT & MATCH CENTER ENDPOINTS
# =========================================================================

@app.post("/api/dynasties/{dynasty_id}/tournament/init")
def api_tournament_init(dynasty_id: int, req: InitTournamentReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        init_tournament(conn, dynasty_id, req.format)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/matches/sim-all")
def api_sim_all_matches(dynasty_id: int, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        dyn = _assert_dynasty_access(conn, dynasty_id, user)
        for _ in range(4):  # covers league + Q1/ELIM + Q2 + FINAL
            pending = conn.execute(
                "SELECT id FROM matches WHERE dynasty_id = ? AND season = ? AND done = 0 ORDER BY match_num ASC",
                (dynasty_id, dyn["season"]),
            ).fetchall()
            if not pending:
                break
            for row in pending:
                quick_sim_match(conn, dynasty_id, row["id"])
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/matches/{match_id}/start")
def api_match_start(dynasty_id: int, match_id: int, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        lm = start_live_match(conn, dynasty_id, match_id)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"liveMatch": lm, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/matches/{match_id}/quick-sim")
def api_match_quick_sim(dynasty_id: int, match_id: int, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        quick_sim_match(conn, dynasty_id, match_id)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"dynasty": payload}


def _load_match_for_edit(conn, dynasty_id: int, match_id: int):
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    m = conn.execute("SELECT * FROM matches WHERE id = ? AND dynasty_id = ?", (match_id, dynasty_id)).fetchone()
    if not dyn or not m:
        raise HTTPException(status_code=404, detail="Match not found.")
    if m["done"]:
        raise ValueError("Match is already completed.")
    lm = json.loads(m["live_state_json"]) if m["live_state_json"] else start_live_match(conn, dynasty_id, match_id)
    return dyn, m, lm


@app.post("/api/dynasties/{dynasty_id}/matches/{match_id}/xi")
def api_match_set_xi(dynasty_id: int, match_id: int, req: SetXIReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        dyn, _, lm = _load_match_for_edit(conn, dynasty_id, match_id)
        uid = dyn["user_team_id"]
        players = get_dynasty_players(conn, dynasty_id)
        p_map = {p["id"]: p for p in players if p["team"] == uid}
        unique_ids = list(dict.fromkeys(req.player_ids))
        if len(unique_ids) != 11 or any(pid not in p_map for pid in unique_ids):
            raise ValueError("Playing XI must contain 11 unique players from your squad.")
        os_cnt = sum(1 for pid in unique_ids if p_map[pid]["overseas"])
        if os_cnt > 4:
            raise ValueError(f"Maximum 4 overseas players allowed in Playing XI (selected {os_cnt}).")
        lm["userXIIds"] = unique_ids
        lm["xiDone"] = True
        conn.execute("UPDATE matches SET live_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(lm), match_id))
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"liveMatch": lm, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/matches/{match_id}/toss-call")
def api_match_toss_call(dynasty_id: int, match_id: int, req: TossCallReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        dyn, _, lm = _load_match_for_edit(conn, dynasty_id, match_id)
        if not lm["xiDone"]:
            raise ValueError("Confirm Playing XI before the coin toss.")
        if lm["tossDone"]:
            raise ValueError("Toss already completed.")
        uid = dyn["user_team_id"]
        coin = random.choice(["HEADS", "TAILS"])
        user_in = lm["home"] == uid or lm["away"] == uid
        other_in_match = lm["away"] if lm["home"] == uid else lm["home"]

        if user_in:
            if coin == req.call:
                lm["tossWinner"] = uid
                lm["awaitingUserChoice"] = True
                lm["commentary"].insert(0, f"Coin lands {coin}! {FRANCHISES[uid]['short']} won the toss.")
            else:
                lm["tossWinner"] = other_in_match
                chase_pref = lm["venue"]["chaseWin"] >= 52
                lm["batFirst"] = uid if chase_pref else other_in_match
                lm["bowlFirst"] = other_in_match if chase_pref else uid
                lm["tossDone"] = True
                lm["commentary"].insert(
                    0,
                    f"Coin lands {coin}. {FRANCHISES[other_in_match]['short']} won the toss & chose to {'BOWL' if chase_pref else 'BAT'}.",
                )
        else:
            winner = random.choice([lm["home"], lm["away"]])
            loser = lm["away"] if winner == lm["home"] else lm["home"]
            chase_pref = lm["venue"]["chaseWin"] >= 52
            lm["tossWinner"] = winner
            lm["batFirst"] = loser if chase_pref else winner
            lm["bowlFirst"] = winner if chase_pref else loser
            lm["tossDone"] = True

        conn.execute("UPDATE matches SET live_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(lm), match_id))
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"coin": coin, "liveMatch": lm, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/matches/{match_id}/toss-decision")
def api_match_toss_decision(dynasty_id: int, match_id: int, req: TossDecisionReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        dyn, _, lm = _load_match_for_edit(conn, dynasty_id, match_id)
        if not lm.get("awaitingUserChoice"):
            raise ValueError("Not awaiting user toss decision.")
        uid = dyn["user_team_id"]
        other = lm["away"] if lm["home"] == uid else lm["home"]
        if req.decision == "BAT":
            lm["batFirst"] = uid
            lm["bowlFirst"] = other
        else:
            lm["bowlFirst"] = uid
            lm["batFirst"] = other
        lm["awaitingUserChoice"] = False
        lm["tossDone"] = True
        lm["commentary"].insert(0, f"{FRANCHISES[uid]['short']} elected to {req.decision} first.")
        conn.execute("UPDATE matches SET live_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(lm), match_id))
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"liveMatch": lm, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/matches/{match_id}/select-batter")
def api_match_select_batter(dynasty_id: int, match_id: int, req: PickPlayerReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        _, _, lm = _load_match_for_edit(conn, dynasty_id, match_id)
        inn = lm["inn1"] if lm["innings"] == 1 else lm["inn2"]
        if req.player_id not in (inn.get("batXIIds") or []):
            raise ValueError("Selected batter is not in the batting XI.")
        if inn["batters"].get(str(req.player_id), {}).get("out"):
            raise ValueError("Selected batter is already out.")
        if req.player_id == inn.get("nonStrikerId"):
            raise ValueError("Batter is already at the non-striker end.")
        inn["strikerId"] = req.player_id
        lm["awaitingBatter"] = False
        conn.execute("UPDATE matches SET live_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(lm), match_id))
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"liveMatch": lm, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/matches/{match_id}/swap-openers")
def api_match_swap_openers(dynasty_id: int, match_id: int, req: SwapOpenersReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        _, _, lm = _load_match_for_edit(conn, dynasty_id, match_id)
        inn = lm["inn1"] if lm["innings"] == 1 else lm["inn2"]
        if inn["balls"] > 0:
            raise ValueError("Openers can only be customized before the first ball of the innings.")
        if req.striker_id == req.non_striker_id:
            raise ValueError("Striker and Non-Striker must be different players.")
        bat_xi = inn.get("batXIIds") or []
        if req.striker_id not in bat_xi or req.non_striker_id not in bat_xi:
            raise ValueError("Openers must belong to the batting XI.")
        inn["strikerId"] = req.striker_id
        inn["nonStrikerId"] = req.non_striker_id
        conn.execute("UPDATE matches SET live_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(lm), match_id))
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"liveMatch": lm, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/matches/{match_id}/select-bowler")
def api_match_select_bowler(dynasty_id: int, match_id: int, req: PickPlayerReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        _, _, lm = _load_match_for_edit(conn, dynasty_id, match_id)
        inn = lm["inn1"] if lm["innings"] == 1 else lm["inn2"]
        if req.player_id == inn.get("lastBowlerId"):
            raise ValueError("A bowler cannot bowl consecutive overs.")
        b_balls = inn["bowlers"].get(str(req.player_id), {}).get("balls", 0)
        if b_balls >= 24:
            raise ValueError("Bowler has already completed the 4-over quota.")
        inn["currentBowlerId"] = req.player_id
        lm["awaitingBowler"] = False
        conn.execute("UPDATE matches SET live_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(lm), match_id))
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"liveMatch": lm, "dynasty": payload}




@app.post("/api/dynasties/{dynasty_id}/players/{player_id}/upgrade")
def api_upgrade_player(dynasty_id: int, player_id: int, req: UpgradePlayerReq, user: Dict[str, Any] = Depends(get_current_user)):
    cost = 100  # ₹1.00 Cr from Franchise Treasury
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
        uid = dyn["user_team_id"]
        team = conn.execute(
            "SELECT * FROM franchise_states WHERE dynasty_id = ? AND team_id = ?",
            (dynasty_id, uid),
        ).fetchone()
        if not team or team["treasury"] < cost:
            raise ValueError("Insufficient Franchise Treasury (need ₹1.00 Cr to train a player).")
        p = conn.execute(
            "SELECT dp.*, pl.name FROM dynasty_players dp JOIN players pl ON pl.id = dp.player_id WHERE dp.dynasty_id = ? AND dp.player_id = ?",
            (dynasty_id, player_id),
        ).fetchone()
        if not p or p["team_id"] != uid:
            raise ValueError("You can only train players on your own squad.")
        bat = p["bat"]
        bowl = p["bowl"]
        ovr = p["ovr"]
        if req.focus == "BAT":
            if bat >= 99:
                raise ValueError(f"{p['name']} is already at max 99 BAT.")
            bat = min(99, bat + 2)
        else:
            if bowl >= 99:
                raise ValueError(f"{p['name']} is already at max 99 BOWL.")
            bowl = min(99, bowl + 2)
        ovr = min(99, ovr + 1)
        conn.execute(
            "UPDATE dynasty_players SET bat = ?, bowl = ?, ovr = ? WHERE dynasty_id = ? AND player_id = ?",
            (bat, bowl, ovr, dynasty_id, player_id),
        )
        conn.execute(
            "UPDATE franchise_states SET treasury = treasury - ? WHERE dynasty_id = ? AND team_id = ?",
            (cost, dynasty_id, uid),
        )
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"dynasty": payload, "message": f"{p['name']} trained (+2 {req.focus}, OVR {ovr})!"}


@app.post("/api/dynasties/{dynasty_id}/matches/{match_id}/tactics")
def api_match_tactics(dynasty_id: int, match_id: int, req: TacticReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        _, _, lm = _load_match_for_edit(conn, dynasty_id, match_id)
        if req.tempo:
            lm["tempo"] = req.tempo
        if req.bowl_tactic:
            lm["bowlTactic"] = req.bowl_tactic
        if req.aim_zone:
            lm["aimZone"] = req.aim_zone
        conn.execute("UPDATE matches SET live_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(lm), match_id))
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"liveMatch": lm, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/matches/{match_id}/impact-sub")
def api_match_impact_sub(dynasty_id: int, match_id: int, req: ImpactSubReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        dyn, _, lm = _load_match_for_edit(conn, dynasty_id, match_id)
        if lm.get("impactSubUsed"):
            raise ValueError("Impact Sub has already been used in this match.")
        uid = dyn["user_team_id"]
        bat_team = lm["batFirst"] if lm["innings"] == 1 else lm["bowlFirst"]
        inn = lm["inn1"] if lm["innings"] == 1 else lm["inn2"]
        xi = lm.get("userXIIds") or []
        if req.out_player_id not in xi:
            raise ValueError("Player to replace must be in your Playing XI.")
        players = get_dynasty_players(conn, dynasty_id)
        p_map = {p["id"]: p for p in players}
        in_p = p_map.get(req.in_player_id)
        out_p = p_map.get(req.out_player_id)
        if not in_p or not out_p or in_p["team"] != uid or req.in_player_id in xi:
            raise ValueError("Impact Sub must be an unused player from your squad.")

        lm["userXIIds"] = [req.in_player_id if pid == req.out_player_id else pid for pid in xi]
        if uid == bat_team and inn.get("batXIIds"):
            inn["batXIIds"] = [req.in_player_id if pid == req.out_player_id else pid for pid in inn["batXIIds"]]
            if inn.get("strikerId") == req.out_player_id:
                inn["strikerId"] = req.in_player_id
        elif inn.get("bowlXIIds"):
            inn["bowlXIIds"] = [req.in_player_id if pid == req.out_player_id else pid for pid in inn["bowlXIIds"]]
        lm["impactSubUsed"] = True
        lm["commentary"].insert(0, f"⚡ IMPACT SUB: {in_p['name']} replaces {out_p['name']} for {FRANCHISES[uid]['short']}!")
        conn.execute("UPDATE matches SET live_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(lm), match_id))
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"liveMatch": lm, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/matches/{match_id}/step")
def api_match_step(dynasty_id: int, match_id: int, req: SimBallReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        lm = play_live_match_step(conn, dynasty_id, match_id, req.mode)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"liveMatch": lm, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/enter-offseason")
def api_enter_offseason(dynasty_id: int, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        dyn = _assert_dynasty_access(conn, dynasty_id, user)
        t_state = json.loads(dyn["tournament_state_json"])
        if not t_state.get("champion"):
            raise ValueError("Finish the Final match before entering the Off-Season.")
        conn.execute(
            "UPDATE dynasties SET phase = 'OFFSEASON', updated_at = datetime('now') WHERE id = ?",
            (dynasty_id,),
        )
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"dynasty": payload}


# =========================================================================
# OFF-SEASON HUB ENDPOINTS
# =========================================================================

@app.post("/api/dynasties/{dynasty_id}/offseason/convert-treasury")
def api_convert_treasury(dynasty_id: int, req: ConvertTreasuryReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        res = convert_treasury(conn, dynasty_id, req.treasury_lakhs)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"conversion": res, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/offseason/release-advisor")
def api_release_advisor(dynasty_id: int, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        advisor = run_release_advisor(conn, dynasty_id)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"advisor": advisor, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/offseason/release")
def api_release_player(dynasty_id: int, req: PlayerActionReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        msg = release_player(conn, dynasty_id, req.player_id)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"message": msg, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/offseason/resell")
def api_resell_player(dynasty_id: int, req: PlayerActionReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        msg = resell_player(conn, dynasty_id, req.player_id)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"message": msg, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/offseason/loan-out")
def api_loan_out_player(dynasty_id: int, req: PlayerActionReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        msg = loan_out_player(conn, dynasty_id, req.player_id)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"message": msg, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/offseason/offer/{action}")
def api_incoming_offer(
    dynasty_id: int,
    action: Literal["accept", "reject"],
    user: Dict[str, Any] = Depends(get_current_user),
):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        msg = handle_incoming_offer(conn, dynasty_id, accept=(action == "accept"))
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"message": msg, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/offseason/swap")
def api_propose_swap(dynasty_id: int, req: TradeSwapReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        msg = propose_swap(conn, dynasty_id, req.my_player_id, req.ai_player_id, req.cash_lakhs)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"message": msg, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/offseason/buyout")
def api_execute_buyout(dynasty_id: int, req: PlayerActionReq, user: Dict[str, Any] = Depends(get_current_user)):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        msg = execute_buyout(conn, dynasty_id, req.player_id)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"message": msg, "dynasty": payload}


@app.post("/api/dynasties/{dynasty_id}/offseason/launch-auction")
def api_launch_next_auction(
    dynasty_id: int,
    mega: bool = Query(default=False),
    user: Dict[str, Any] = Depends(get_current_user),
):
    with db_session(DATABASE_PATH) as conn:
        _assert_dynasty_access(conn, dynasty_id, user)
        launch_next_auction(conn, dynasty_id, is_mega_cycle=mega)
        payload = _build_dynasty_payload(conn, dynasty_id)
    return {"dynasty": payload}
