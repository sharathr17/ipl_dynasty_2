import json
import math
import random
from typing import Any, Dict, List, Optional, Tuple
import sqlite3

from .seed_data import FRANCHISES, TEAM_IDS

SPIN_KEYWORDS = (
    "rashid", "narine", "chahal", "kuldeep", "jadeja", "ashwin", "axar",
    "bishnoi", "varun", "chakravarthy", "noor", "zampa", "hasaranga",
    "santner", "washington", "sundar", "kishore", "chahar", "theekshana",
    "maharaj", "livingstone", "maxwell", "moeen", "harpreet", "shabaz",
    "suyash", "krunal", "tiwari", "chawla", "mishra", "gopal", "rathi", "suthar"
)


def empty_season_stats() -> Dict[str, Any]:
    return {
        "m": 0, "r": 0, "bf": 0, "hs": 0, "hsNotOut": False,
        "w": 0, "ballsBowled": 0, "runsConceded": 0,
        "bestW": 0, "bestR": 999, "mvp": 0
    }


def fmt_money(lakhs: int) -> str:
    if lakhs >= 100:
        return f"₹{lakhs / 100:.2f} Cr"
    return f"₹{lakhs} L"


def get_next_increment(bid_lakhs: int) -> int:
    if bid_lakhs < 50:
        return 5
    if bid_lakhs < 200:
        return 10
    if bid_lakhs < 500:
        return 25
    if bid_lakhs < 1000:
        return 50
    return 100


def get_bowler_style(name: str) -> str:
    nm = name.lower()
    return "SPIN" if any(k in nm for k in SPIN_KEYWORDS) else "PACE"


def get_dynasty_players(conn: sqlite3.Connection, dynasty_id: int) -> List[Dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT dp.player_id AS id, p.name, p.set_name AS setName, dp.ovr, dp.bat, dp.bowl,
               p.role, p.overseas, p.country, p.base_price AS basePrice, p.career_json,
               dp.team_id AS team, dp.status, dp.sold_price AS soldPrice,
               dp.loaned_to AS loanedTo, dp.is_loan_cover AS isLoanCover,
               dp.loaned_from AS loanedFrom, dp.season_stats_json
        FROM dynasty_players dp
        JOIN players p ON p.id = dp.player_id
        WHERE dp.dynasty_id = ?
        ORDER BY dp.player_id ASC
        """,
        (dynasty_id,),
    ).fetchall()
    out = []
    for r in rows:
        out.append({
            "id": r["id"],
            "name": r["name"],
            "set": r["setName"],
            "ovr": r["ovr"],
            "bat": r["bat"],
            "bowl": r["bowl"],
            "role": r["role"],
            "overseas": bool(r["overseas"]),
            "country": r["country"],
            "basePrice": r["basePrice"],
            "career": json.loads(r["career_json"]),
            "team": r["team"],
            "status": r["status"],
            "soldPrice": r["soldPrice"],
            "loanedTo": r["loanedTo"],
            "isLoanCover": bool(r["isLoanCover"]),
            "loanedFrom": r["loanedFrom"],
            "seasonStats": json.loads(r["season_stats_json"]),
        })
    return out


def get_teams_map(conn: sqlite3.Connection, dynasty_id: int) -> Dict[str, Dict[str, Any]]:
    rows = conn.execute(
        "SELECT team_id, purse, treasury FROM franchise_states WHERE dynasty_id = ?",
        (dynasty_id,),
    ).fetchall()
    return {r["team_id"]: {"id": r["team_id"], "purse": r["purse"], "treasury": r["treasury"]} for r in rows}


def calc_fair_value(player: Dict[str, Any]) -> int:
    base = max(30, math.pow(max(1, player["ovr"] - 73), 1.55) * 13)
    role_mult = 1.10 if player["role"] == "AR" else 1.05 if player["role"] == "WK" else 1.0
    os_mult = 0.95 if player["overseas"] else 1.05
    return max(player["basePrice"], round((base * role_mult * os_mult) / 5) * 5)


def calc_hard_limit(purse: int, squad: List[Dict[str, Any]]) -> int:
    slots_left = max(0, 15 - len(squad) - 1)
    return max(0, purse - slots_left * 30)


def can_team_bid(purse: int, squad: List[Dict[str, Any]], amount: int, player: Dict[str, Any]) -> bool:
    if len(squad) >= 22:
        return False
    os_cnt = sum(1 for p in squad if p["overseas"])
    if player["overseas"] and os_cnt >= 8:
        return False
    if amount > calc_hard_limit(purse, squad):
        return False
    return purse >= amount


def calc_war_room_eval(player: Dict[str, Any], team_id: str, purse: int, squad: List[Dict[str, Any]]) -> Dict[str, Any]:
    f = FRANCHISES[team_id]
    fair = calc_fair_value(player)
    role_counts = {"BAT": 0, "WK": 0, "AR": 0, "BOWL": 0}
    for p in squad:
        role_counts[p["role"]] += 1

    need_bonus = 0
    if player["role"] == "WK" and role_counts["WK"] < 2:
        need_bonus += 14
    if player["role"] == "AR" and role_counts["AR"] < 3:
        need_bonus += 10
    if player["role"] == "BOWL" and role_counts["BOWL"] < 5:
        need_bonus += 10
    if player["role"] == "BAT" and role_counts["BAT"] < 5:
        need_bonus += 8
    if len(squad) < 15 and role_counts[player["role"]] >= 6:
        need_bonus -= 18

    ground_fit = 0
    if player["bowl"] >= 75:
        ground_fit = 6 if (f["ground"]["pace"] >= 76 or f["ground"]["spin"] >= 76) else 2
    if player["bat"] >= 82 and f["ground"]["avg1st"] >= 185:
        ground_fit += 6

    importance = max(25, min(99, round((player["ovr"] - 68) * 2.7 + need_bonus + ground_fit)))
    raw_coach_max = round((fair * (0.95 + importance / 260)) / 10) * 10
    hard_limit = calc_hard_limit(purse, squad)
    coach_max = max(player["basePrice"], min(hard_limit, raw_coach_max))
    expected_price = max(player["basePrice"], min(coach_max, round((fair * 0.92 + coach_max * 0.28) / 10) * 10))
    need_label = f"Need {player['role']} ({role_counts[player['role']]} in squad)" if need_bonus > 0 else f"{player['role']} depth ({role_counts[player['role']]})"

    return {
        "importance": importance,
        "fair": fair,
        "expectedPrice": expected_price,
        "coachMax": coach_max,
        "hardLimit": hard_limit,
        "reasons": {
            "head": f"{need_label}; fits {f['short']} XI.",
            "bowl": f"Bowl {player['bowl']} fits {f['ground']['name']} (Pace {f['ground']['pace']}/Spin {f['ground']['spin']})." if player["bowl"] >= 65 else f"Pure batter; {f['ground']['avg1st']} avg 1st inn.",
            "scout": f"OVR {player['ovr']} • SR {player['career']['sr']} • {player['career']['w']} wkts.",
            "mgr": f"Expected ~{fmt_money(expected_price)} (Fair {fmt_money(fair)}). Coach Max {fmt_money(coach_max)}."
        },
    }


def get_ai_max_for_player(team_id: str, player: Dict[str, Any], purse: int, squad: List[Dict[str, Any]]) -> int:
    fair = calc_fair_value(player)
    f = FRANCHISES[team_id]
    mult = 0.95 + f["aiBias"]["aggro"] * 0.35
    if len(squad) < 15:
        mult += 0.10
    if player["role"] == "WK" and sum(1 for p in squad if p["role"] == "WK") < 2:
        mult += 0.16
    if player["role"] == "BOWL" and sum(1 for p in squad if p["role"] == "BOWL") < 5:
        mult += 0.12
    if player["role"] == "AR" and sum(1 for p in squad if p["role"] == "AR") < 3:
        mult += 0.10
    if player["overseas"] and sum(1 for p in squad if p["overseas"]) >= 7:
        mult -= 0.20
    raw = round((fair * mult) / 10) * 10
    return max(player["basePrice"], min(calc_hard_limit(purse, squad), raw))


def build_auction_queue(players: List[Dict[str, Any]]) -> List[int]:
    avail = [p for p in players if p["status"] != "SOLD"]
    def sort_key(p):
        try:
            s = int(p["set"].split(" ")[1].rstrip(":"))
        except Exception:
            s = 6
        return (s, -p["ovr"])
    avail.sort(key=sort_key)
    return [p["id"] for p in avail]


def create_dynasty(conn: sqlite3.Connection, user_id: int, name: str, user_team_id: str) -> int:
    auction_state = {
        "isMini": False,
        "queue": [],
        "idx": 0,
        "currentBid": 0,
        "highBidder": None,
        "passedTeams": [],
        "autoBidActive": False,
        "log": [],
    }
    tournament_state = {
        "format": "SINGLE",
        "started": False,
        "standings": {},
        "champion": None,
        "runnerUp": None,
        "orangeCap": None,
        "purpleCap": None,
        "mvp": None,
    }
    offseason_state = {
        "releasesThisSeason": 0,
        "incomingOffer": None,
        "advisorList": None,
        "earnings": None,
    }
    cur = conn.execute(
        """
        INSERT INTO dynasties (user_id, name, user_team_id, season, phase, auction_state_json, tournament_state_json, offseason_state_json)
        VALUES (?, ?, ?, 1, 'AUCTION', ?, ?, ?)
        """,
        (user_id, name, user_team_id, json.dumps(auction_state), json.dumps(tournament_state), json.dumps(offseason_state)),
    )
    dynasty_id = cur.lastrowid

    for tid in TEAM_IDS:
        conn.execute(
            "INSERT INTO franchise_states (dynasty_id, team_id, purse, treasury) VALUES (?, ?, 15000, 1500)",
            (dynasty_id, tid),
        )

    base_players = conn.execute("SELECT id, ovr, bat, bowl FROM players ORDER BY id ASC").fetchall()
    empty_stats = json.dumps(empty_season_stats())
    for bp in base_players:
        conn.execute(
            """
            INSERT INTO dynasty_players (dynasty_id, player_id, team_id, status, sold_price, ovr, bat, bowl, season_stats_json)
            VALUES (?, ?, NULL, 'AVAILABLE', 0, ?, ?, ?, ?)
            """,
            (dynasty_id, bp["id"], bp["ovr"], bp["bat"], bp["bowl"], empty_stats),
        )

    players = get_dynasty_players(conn, dynasty_id)
    queue = build_auction_queue(players)
    auction_state["queue"] = queue
    first_p = next((p for p in players if p["id"] == queue[0]), None) if queue else None
    if first_p:
        auction_state["currentBid"] = first_p["basePrice"]
        auction_state["log"] = [f"🔨 On the block: {first_p['name']} (Base {fmt_money(first_p['basePrice'])})"]
    conn.execute(
        "UPDATE dynasties SET auction_state_json = ?, updated_at = datetime('now') WHERE id = ?",
        (json.dumps(auction_state), dynasty_id),
    )
    return dynasty_id


def _prepare_lot(auction_state: Dict[str, Any], players_by_id: Dict[int, Dict[str, Any]]) -> bool:
    while auction_state["idx"] < len(auction_state["queue"]):
        pid = auction_state["queue"][auction_state["idx"]]
        p = players_by_id.get(pid)
        if p and p["status"] == "AVAILABLE":
            auction_state["currentBid"] = p["basePrice"]
            auction_state["highBidder"] = None
            auction_state["passedTeams"] = []
            auction_state["autoBidActive"] = False
            auction_state["log"].insert(0, f"🔨 On the block: {p['name']} (Base {fmt_money(p['basePrice'])})")
            auction_state["log"] = auction_state["log"][:25]
            return True
        auction_state["idx"] += 1
    return False


def _run_ai_bidding_step(auction_state: Dict[str, Any], player: Dict[str, Any], teams_map: Dict[str, Dict[str, Any]], squads: Dict[str, List[Dict[str, Any]]], user_team_id: str) -> bool:
    next_needed = auction_state["currentBid"] + get_next_increment(auction_state["currentBid"]) if auction_state["highBidder"] else player["basePrice"]
    candidates = []
    for tid in TEAM_IDS:
        if tid == user_team_id or tid == auction_state["highBidder"] or tid in auction_state["passedTeams"]:
            continue
        purse = teams_map[tid]["purse"]
        sq = squads[tid]
        if can_team_bid(purse, sq, next_needed, player) and get_ai_max_for_player(tid, player, purse, sq) >= next_needed:
            candidates.append((get_ai_max_for_player(tid, player, purse, sq), tid))
        else:
            auction_state["passedTeams"].append(tid)

    if not candidates:
        return False

    candidates.sort(reverse=True)
    winner = candidates[0][1]
    auction_state["currentBid"] = next_needed
    auction_state["highBidder"] = winner
    auction_state["log"].insert(0, f"{winner} bids {fmt_money(next_needed)} for {player['name']}")
    auction_state["log"] = auction_state["log"][:25]
    return True


def place_user_bid(conn: sqlite3.Connection, dynasty_id: int, jump_lakhs: int = 0) -> Dict[str, Any]:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn or dyn["phase"] != "AUCTION":
        raise ValueError("Dynasty is not currently in the Auction phase.")
    auc = json.loads(dyn["auction_state_json"])
    if auc["idx"] >= len(auc["queue"]):
        raise ValueError("Auction queue is already complete.")

    players = get_dynasty_players(conn, dynasty_id)
    p_map = {p["id"]: p for p in players}
    player = p_map[auc["queue"][auc["idx"]]]
    teams_map = get_teams_map(conn, dynasty_id)
    squads = {tid: [p for p in players if p["team"] == tid] for tid in TEAM_IDS}
    uid = dyn["user_team_id"]

    if auc["highBidder"] == uid and jump_lakhs == 0:
        raise ValueError("You already hold the highest bid.")

    base_next = (auc["currentBid"] + get_next_increment(auc["currentBid"])) if auc["highBidder"] else player["basePrice"]
    target_bid = ((auc["currentBid"] + jump_lakhs) if auc["highBidder"] else (player["basePrice"] + jump_lakhs)) if jump_lakhs > 0 else base_next

    if not can_team_bid(teams_map[uid]["purse"], squads[uid], target_bid, player):
        raise ValueError("Cannot bid: insufficient purse (after reserve), 8 Overseas max, or 22-player squad cap reached.")

    auc["currentBid"] = target_bid
    auc["highBidder"] = uid
    auc["log"].insert(0, f"🔥 {uid} bids {fmt_money(target_bid)} for {player['name']}")

    # AI immediate counter check
    _run_ai_bidding_step(auc, player, teams_map, squads, uid)

    # Auto-bid counter if active
    if auc.get("autoBidActive"):
        ev = calc_war_room_eval(player, uid, teams_map[uid]["purse"], squads[uid])
        user_next = auc["currentBid"] + get_next_increment(auc["currentBid"])
        if auc["highBidder"] != uid and user_next <= ev["coachMax"] and can_team_bid(teams_map[uid]["purse"], squads[uid], user_next, player):
            auc["currentBid"] = user_next
            auc["highBidder"] = uid
            auc["log"].insert(0, f"🤖 Auto-Bid: {uid} counters at {fmt_money(user_next)}")
            _run_ai_bidding_step(auc, player, teams_map, squads, uid)
        elif auc["highBidder"] != uid:
            auc["autoBidActive"] = False

    auc["log"] = auc["log"][:25]
    conn.execute("UPDATE dynasties SET auction_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(auc), dynasty_id))
    return auc


def ai_tick_auction(conn: sqlite3.Connection, dynasty_id: int) -> Dict[str, Any]:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn or dyn["phase"] != "AUCTION":
        raise ValueError("Not in Auction phase.")
    auc = json.loads(dyn["auction_state_json"])
    if auc["idx"] >= len(auc["queue"]):
        return auc
    players = get_dynasty_players(conn, dynasty_id)
    p_map = {p["id"]: p for p in players}
    player = p_map[auc["queue"][auc["idx"]]]
    teams_map = get_teams_map(conn, dynasty_id)
    squads = {tid: [p for p in players if p["team"] == tid] for tid in TEAM_IDS}
    uid = dyn["user_team_id"]

    bid_placed = _run_ai_bidding_step(auc, player, teams_map, squads, uid)
    if bid_placed and auc.get("autoBidActive") and auc["highBidder"] != uid:
        ev = calc_war_room_eval(player, uid, teams_map[uid]["purse"], squads[uid])
        user_next = auc["currentBid"] + get_next_increment(auc["currentBid"])
        if user_next <= ev["coachMax"] and can_team_bid(teams_map[uid]["purse"], squads[uid], user_next, player):
            auc["currentBid"] = user_next
            auc["highBidder"] = uid
            auc["log"].insert(0, f"🤖 Auto-Bid: {uid} counters at {fmt_money(user_next)}")
        else:
            auc["autoBidActive"] = False
    conn.execute("UPDATE dynasties SET auction_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(auc), dynasty_id))
    return {"bidPlaced": bid_placed, "auction": auc}


def hammer_current_lot(conn: sqlite3.Connection, dynasty_id: int) -> str:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn or dyn["phase"] != "AUCTION":
        raise ValueError("Not in Auction phase.")
    auc = json.loads(dyn["auction_state_json"])
    players = get_dynasty_players(conn, dynasty_id)
    p_map = {p["id"]: p for p in players}
    if auc["idx"] >= len(auc["queue"]):
        finish_auction_phase(conn, dynasty_id)
        return "Auction finished"

    player = p_map[auc["queue"][auc["idx"]]]
    teams_map = get_teams_map(conn, dynasty_id)
    squads = {tid: [p for p in players if p["team"] == tid] for tid in TEAM_IDS}
    uid = dyn["user_team_id"]

    # Let AI resolve if no one bid yet and user isn't high bidder
    if not auc["highBidder"]:
        for _ in range(15):
            if not _run_ai_bidding_step(auc, player, teams_map, squads, uid):
                break

    if auc["highBidder"]:
        winner = auc["highBidder"]
        price = auc["currentBid"]
        conn.execute(
            "UPDATE dynasty_players SET status = 'SOLD', team_id = ?, sold_price = ? WHERE dynasty_id = ? AND player_id = ?",
            (winner, price, dynasty_id, player["id"]),
        )
        conn.execute(
            "UPDATE franchise_states SET purse = MAX(0, purse - ?) WHERE dynasty_id = ? AND team_id = ?",
            (price, dynasty_id, winner),
        )
        player["status"] = "SOLD"
        player["team"] = winner
        msg = f"✅ SOLD: {player['name']} to {winner} for {fmt_money(price)}"
    else:
        conn.execute(
            "UPDATE dynasty_players SET status = 'UNSOLD', team_id = NULL, sold_price = 0 WHERE dynasty_id = ? AND player_id = ?",
            (dynasty_id, player["id"]),
        )
        player["status"] = "UNSOLD"
        msg = f"❌ UNSOLD: {player['name']}"

    auc["log"].insert(0, msg)
    auc["idx"] += 1
    has_next = _prepare_lot(auc, p_map)
    conn.execute("UPDATE dynasties SET auction_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(auc), dynasty_id))
    if not has_next:
        finish_auction_phase(conn, dynasty_id)
    return msg


def quick_draft_finish(conn: sqlite3.Connection, dynasty_id: int) -> None:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn or dyn["phase"] != "AUCTION":
        raise ValueError("Not in Auction phase.")
    auc = json.loads(dyn["auction_state_json"])
    players = get_dynasty_players(conn, dynasty_id)
    p_map = {p["id"]: p for p in players}
    teams_map = get_teams_map(conn, dynasty_id)
    squads = {tid: [p for p in players if p["team"] == tid] for tid in TEAM_IDS}

    while auc["idx"] < len(auc["queue"]):
        player = p_map[auc["queue"][auc["idx"]]]
        if player["status"] == "AVAILABLE":
            eligible = [tid for tid in TEAM_IDS if len(squads[tid]) < 17 and can_team_bid(teams_map[tid]["purse"], squads[tid], player["basePrice"], player)]
            if eligible:
                eligible.sort(
                    key=lambda tid: (max(0, 16 - len(squads[tid])) * 200 + get_ai_max_for_player(tid, player, teams_map[tid]["purse"], squads[tid])),
                    reverse=True,
                )
                winner = eligible[0]
                max_w = get_ai_max_for_player(winner, player, teams_map[winner]["purse"], squads[winner])
                price = max(player["basePrice"], min(calc_hard_limit(teams_map[winner]["purse"], squads[winner]), round((player["basePrice"] + max_w) / 2 / 10) * 10))
                if can_team_bid(teams_map[winner]["purse"], squads[winner], price, player):
                    player["status"] = "SOLD"
                    player["team"] = winner
                    player["soldPrice"] = price
                    teams_map[winner]["purse"] -= price
                    squads[winner].append(player)
                    conn.execute(
                        "UPDATE dynasty_players SET status = 'SOLD', team_id = ?, sold_price = ? WHERE dynasty_id = ? AND player_id = ?",
                        (winner, price, dynasty_id, player["id"]),
                    )
                    conn.execute(
                        "UPDATE franchise_states SET purse = ? WHERE dynasty_id = ? AND team_id = ?",
                        (teams_map[winner]["purse"], dynasty_id, winner),
                    )
                else:
                    player["status"] = "UNSOLD"
                    conn.execute("UPDATE dynasty_players SET status = 'UNSOLD' WHERE dynasty_id = ? AND player_id = ?", (dynasty_id, player["id"]))
            else:
                player["status"] = "UNSOLD"
                conn.execute("UPDATE dynasty_players SET status = 'UNSOLD' WHERE dynasty_id = ? AND player_id = ?", (dynasty_id, player["id"]))
        auc["idx"] += 1

    conn.execute("UPDATE dynasties SET auction_state_json = ? WHERE id = ?", (json.dumps(auc), dynasty_id))
    finish_auction_phase(conn, dynasty_id)


def ensure_minimum_11_with_loans(conn: sqlite3.Connection, dynasty_id: int) -> None:
    players = get_dynasty_players(conn, dynasty_id)
    squads = {tid: [p for p in players if p["team"] == tid] for tid in TEAM_IDS}

    for tid in TEAM_IDS:
        while len(squads[tid]) < 11:
            os_cnt = sum(1 for p in squads[tid] if p["overseas"])
            avail = next((p for p in players if p["status"] != "SOLD" and (not p["overseas"] or os_cnt < 8)), None)
            if avail:
                avail["status"] = "SOLD"
                avail["team"] = tid
                avail["soldPrice"] = 0
                avail["isLoanCover"] = True
                avail["loanedFrom"] = "FREE_AGENT"
                squads[tid].append(avail)
                conn.execute(
                    "UPDATE dynasty_players SET status = 'SOLD', team_id = ?, sold_price = 0, is_loan_cover = 1, loaned_from = 'FREE_AGENT' WHERE dynasty_id = ? AND player_id = ?",
                    (tid, dynasty_id, avail["id"]),
                )
                continue

            donors = sorted([d for d in TEAM_IDS if d != tid and len(squads[d]) > 11], key=lambda d: len(squads[d]), reverse=True)
            borrowed = None
            for d_tid in donors:
                d_sq = sorted(squads[d_tid], key=lambda x: x["ovr"])
                borrowed = next((p for p in d_sq if not p["overseas"] or os_cnt < 8), None)
                if borrowed:
                    squads[d_tid].remove(borrowed)
                    borrowed["team"] = tid
                    borrowed["isLoanCover"] = True
                    borrowed["loanedFrom"] = d_tid
                    squads[tid].append(borrowed)
                    conn.execute(
                        "UPDATE dynasty_players SET team_id = ?, is_loan_cover = 1, loaned_from = ? WHERE dynasty_id = ? AND player_id = ?",
                        (tid, d_tid, dynasty_id, borrowed["id"]),
                    )
                    break
            if not borrowed:
                break


def finish_auction_phase(conn: sqlite3.Connection, dynasty_id: int) -> None:
    players = get_dynasty_players(conn, dynasty_id)
    teams_map = get_teams_map(conn, dynasty_id)
    squads = {tid: [p for p in players if p["team"] == tid] for tid in TEAM_IDS}

    for tid in TEAM_IDS:
        while len(squads[tid]) < 15:
            os_cnt = sum(1 for p in squads[tid] if p["overseas"])
            avail = next((p for p in players if p["status"] != "SOLD" and (not p["overseas"] or os_cnt < 8)), None)
            if not avail:
                break
            price = min(avail["basePrice"], teams_map[tid]["purse"])
            avail["status"] = "SOLD"
            avail["team"] = tid
            avail["soldPrice"] = price
            teams_map[tid]["purse"] = max(0, teams_map[tid]["purse"] - price)
            squads[tid].append(avail)
            conn.execute(
                "UPDATE dynasty_players SET status = 'SOLD', team_id = ?, sold_price = ? WHERE dynasty_id = ? AND player_id = ?",
                (tid, price, dynasty_id, avail["id"]),
            )
            conn.execute(
                "UPDATE franchise_states SET purse = ? WHERE dynasty_id = ? AND team_id = ?",
                (teams_map[tid]["purse"], dynasty_id, tid),
            )

    ensure_minimum_11_with_loans(conn, dynasty_id)

    t_state = {
        "format": "SINGLE",
        "started": False,
        "standings": {},
        "champion": None,
        "runnerUp": None,
        "orangeCap": None,
        "purpleCap": None,
        "mvp": None,
    }
    conn.execute(
        "UPDATE dynasties SET phase = 'TOURNAMENT', tournament_state_json = ?, updated_at = datetime('now') WHERE id = ?",
        (json.dumps(t_state), dynasty_id),
    )


# =========================================================================
# TOURNAMENT & T20 MATCH ENGINE
# =========================================================================

def select_best_xi(players: List[Dict[str, Any]], team_id: str) -> List[Dict[str, Any]]:
    sq = [p for p in players if p["team"] == team_id]
    os_p = sorted([p for p in sq if p["overseas"]], key=lambda x: x["ovr"], reverse=True)[:4]
    ind_p = sorted([p for p in sq if not p["overseas"]], key=lambda x: x["ovr"], reverse=True)
    xi = sorted(ind_p + os_p, key=lambda x: x["ovr"], reverse=True)[:11]
    return xi if xi else sq[:11]


def get_batters_for_xi(xi: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return sorted(xi, key=lambda x: x["bat"], reverse=True)


def get_bowlers_for_xi(xi: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    bowlers = sorted([p for p in xi if p["role"] in ("BOWL", "AR") or p["bowl"] >= 65], key=lambda x: x["bowl"], reverse=True)
    if len(bowlers) >= 5:
        return bowlers[:5]
    return sorted(xi, key=lambda x: x["bowl"], reverse=True)[:5]


def create_innings_state() -> Dict[str, Any]:
    return {
        "runs": 0, "wkts": 0, "balls": 0, "extras": 0, "freeHit": False,
        "dots": 0, "ones": 0, "foursCount": 0, "sixesCount": 0,
        "partnership": {"r": 0, "b": 0}, "fow": [], "worm": [0],
        "overRuns": [], "overWkts": [], "wicketOvers": [],
        "curOverRuns": 0, "curOverWkts": 0, "recentBalls": [], "shots": [],
        "batters": {}, "bowlers": {},
        "batXIIds": None, "bowlXIIds": None,
        "strikerId": None, "nonStrikerId": None,
        "currentBowlerId": None, "lastBowlerId": None, "lastBall": None,
    }


def init_tournament(conn: sqlite3.Connection, dynasty_id: int, fmt: str) -> None:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn:
        raise ValueError("Dynasty not found.")
    ensure_minimum_11_with_loans(conn, dynasty_id)
    season = dyn["season"]

    conn.execute("UPDATE dynasty_players SET season_stats_json = ? WHERE dynasty_id = ?", (json.dumps(empty_season_stats()), dynasty_id))
    conn.execute("DELETE FROM matches WHERE dynasty_id = ? AND season = ?", (dynasty_id, season))

    standings = {tid: {"id": tid, "p": 0, "w": 0, "l": 0, "pts": 0, "runsFor": 0, "oversFor": 0.0, "runsAg": 0, "oversAg": 0.0, "nrr": 0.0} for tid in TEAM_IDS}
    pairs = [(TEAM_IDS[i], TEAM_IDS[j]) for i in range(len(TEAM_IDS)) for j in range(i + 1, len(TEAM_IDS))]
    random.shuffle(pairs)

    m_num = 1
    for a, b in pairs:
        conn.execute(
            "INSERT INTO matches (dynasty_id, season, match_num, stage, home_team, away_team, venue_json) VALUES (?, ?, ?, 'LEAGUE', ?, ?, ?)",
            (dynasty_id, season, m_num, a, b, json.dumps(FRANCHISES[a]["ground"])),
        )
        m_num += 1
    if fmt == "DOUBLE":
        for a, b in pairs:
            conn.execute(
                "INSERT INTO matches (dynasty_id, season, match_num, stage, home_team, away_team, venue_json) VALUES (?, ?, ?, 'LEAGUE', ?, ?, ?)",
                (dynasty_id, season, m_num, b, a, json.dumps(FRANCHISES[b]["ground"])),
            )
            m_num += 1

    t_state = {
        "format": fmt,
        "started": True,
        "standings": standings,
        "champion": None,
        "runnerUp": None,
        "orangeCap": None,
        "purpleCap": None,
        "mvp": None,
    }
    conn.execute("UPDATE dynasties SET phase = 'TOURNAMENT', tournament_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(t_state), dynasty_id))


def start_live_match(conn: sqlite3.Connection, dynasty_id: int, match_id: int) -> Dict[str, Any]:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    m = conn.execute("SELECT * FROM matches WHERE id = ? AND dynasty_id = ?", (match_id, dynasty_id)).fetchone()
    if not dyn or not m:
        raise ValueError("Match not found.")
    if m["done"]:
        raise ValueError("Match already completed.")
    if m["live_state_json"]:
        return json.loads(m["live_state_json"])

    uid = dyn["user_team_id"]
    players = get_dynasty_players(conn, dynasty_id)
    user_in = m["home_team"] == uid or m["away_team"] == uid
    default_xi = [p["id"] for p in select_best_xi(players, uid)] if user_in else []

    lm = {
        "matchId": match_id,
        "matchNum": m["match_num"],
        "home": m["home_team"],
        "away": m["away_team"],
        "venue": json.loads(m["venue_json"]),
        "stage": m["stage"],
        "xiDone": not user_in,
        "userXIIds": default_xi,
        "tossDone": False,
        "awaitingUserChoice": False,
        "tossWinner": None,
        "batFirst": None,
        "bowlFirst": None,
        "innings": 1,
        "tempo": "BALANCED",
        "bowlTactic": "STANDARD",
        "awaitingBatter": False,
        "awaitingBowler": False,
        "scorecardInn": 1,
        "impactSubUsed": False,
        "potm": None,
        "inn1": create_innings_state(),
        "inn2": create_innings_state(),
        "commentary": [],
        "done": False,
        "resultText": "",
    }
    conn.execute("UPDATE matches SET live_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(lm), match_id))
    return lm


def _ensure_innings_init(inn: Dict[str, Any], bat_tid: str, bowl_tid: str, lm: Dict[str, Any], players: List[Dict[str, Any]], user_tid: str) -> None:
    p_map = {p["id"]: p for p in players}
    custom_xi = [p_map[pid] for pid in lm.get("userXIIds", []) if pid in p_map] if len(lm.get("userXIIds", [])) == 11 else None
    if not inn["batXIIds"]:
        xi = custom_xi if (bat_tid == user_tid and custom_xi) else select_best_xi(players, bat_tid)
        inn["batXIIds"] = [p["id"] for p in get_batters_for_xi(xi)]
    if not inn["bowlXIIds"]:
        xi = custom_xi if (bowl_tid == user_tid and custom_xi) else select_best_xi(players, bowl_tid)
        inn["bowlXIIds"] = [p["id"] for p in get_bowlers_for_xi(xi)]
    if not inn["strikerId"] and inn["batXIIds"]:
        avail = [pid for pid in inn["batXIIds"] if not inn["batters"].get(str(pid), {}).get("out") and pid != inn["nonStrikerId"]]
        inn["strikerId"] = avail[0] if avail else inn["batXIIds"][0]
    if not inn["nonStrikerId"] and len(inn["batXIIds"]) > 1:
        avail = [pid for pid in inn["batXIIds"] if not inn["batters"].get(str(pid), {}).get("out") and pid != inn["strikerId"]]
        inn["nonStrikerId"] = avail[0] if avail else inn["batXIIds"][1]


def _pick_auto_bowler(inn: Dict[str, Any], p_map: Dict[int, Dict[str, Any]]) -> Optional[int]:
    eligible = [
        pid for pid in (inn["bowlXIIds"] or [])
        if inn["bowlers"].get(str(pid), {}).get("balls", 0) < 24 and pid != inn["lastBowlerId"]
    ]
    if eligible:
        eligible.sort(key=lambda pid: p_map.get(pid, {}).get("bowl", 0), reverse=True)
        return eligible[0]
    fallback = [pid for pid in (inn["bowlXIIds"] or []) if inn["bowlers"].get(str(pid), {}).get("balls", 0) < 24]
    return fallback[0] if fallback else (inn["bowlXIIds"][0] if inn["bowlXIIds"] else None)


def _sim_single_ball(lm: Dict[str, Any], p_map: Dict[int, Dict[str, Any]], players: List[Dict[str, Any]], user_tid: str, silent: bool = False) -> bool:
    if lm["done"]:
        return False
    is_inn1 = lm["innings"] == 1
    inn = lm["inn1"] if is_inn1 else lm["inn2"]
    bat_tid = lm["batFirst"] if is_inn1 else lm["bowlFirst"]
    bowl_tid = lm["bowlFirst"] if is_inn1 else lm["batFirst"]
    _ensure_innings_init(inn, bat_tid, bowl_tid, lm, players, user_tid)

    is_user_bat = bat_tid == user_tid
    is_user_bowl = bowl_tid == user_tid

    if not inn["strikerId"]:
        avail = [pid for pid in inn["batXIIds"] if not inn["batters"].get(str(pid), {}).get("out") and pid != inn["nonStrikerId"]]
        inn["strikerId"] = avail[0] if avail else inn["batXIIds"][0]
    if not inn["currentBowlerId"]:
        if not silent and is_user_bowl and lm.get("awaitingBowler"):
            return False
        inn["currentBowlerId"] = _pick_auto_bowler(inn, p_map)

    striker = p_map.get(inn["strikerId"]) or p_map[inn["batXIIds"][0]]
    bowler = p_map.get(inn["currentBowlerId"]) or p_map[inn["bowlXIIds"][0]]

    tempo = lm.get("tempo", "BALANCED") if is_user_bat else "BALANCED"
    bowl_tactic = lm.get("bowlTactic", "STANDARD") if is_user_bowl else "STANDARD"

    aggro_mod = 1.24 if tempo == "BLITZ" else 0.80 if tempo == "LOCKDOWN" else 1.0
    wkt_mod = 1.32 if tempo == "BLITZ" else 0.68 if tempo == "LOCKDOWN" else 1.0

    if bowl_tactic == "ATTACKING":
        wkt_mod *= 1.25
        aggro_mod *= 1.14
    elif bowl_tactic == "YORKER_LOCK":
        wkt_mod *= 0.90
        aggro_mod *= 0.80

    cur_over = inn["balls"] // 6
    if cur_over < 6:
        aggro_mod *= 1.16
        wkt_mod *= 1.05
    elif cur_over < 15:
        aggro_mod *= 0.93
    else:
        aggro_mod *= 1.04 if bowl_tactic == "YORKER_LOCK" else 1.28
        wkt_mod *= 1.22

    if get_bowler_style(bowler["name"]) == "SPIN":
        spin_diff = (lm["venue"]["spin"] - 65) / 100.0
        wkt_mod *= (1.0 + spin_diff * 0.45)
        aggro_mod *= (1.0 - spin_diff * 0.25)
    else:
        pace_diff = (lm["venue"]["pace"] - 72) / 100.0
        wkt_mod *= (1.0 + pace_diff * 0.40)

    s_key = str(striker["id"])
    b_key = str(bowler["id"])
    s_balls = inn["batters"].get(s_key, {}).get("b", 0)
    if s_balls >= 19:
        batter_eye = "Locked In"
        aggro_mod *= 1.14
        wkt_mod *= 0.85
    elif s_balls >= 7:
        batter_eye = "Settled"
        aggro_mod *= 1.04
        wkt_mod *= 0.95
    else:
        batter_eye = "New"
        aggro_mod *= 0.95
        wkt_mod *= 1.08

    b_balls = inn["bowlers"].get(b_key, {}).get("balls", 0)
    stamina_pct = max(62, 100 - int(b_balls * 1.4))
    if b_balls >= 18:
        aggro_mod *= 1.06
        wkt_mod *= 0.94

    # Occasional Extras
    extra_roll = random.random()
    if not inn["freeHit"] and extra_roll < 0.036:
        is_nb = extra_roll < 0.012
        inn["runs"] += 1
        inn["extras"] += 1
        inn["curOverRuns"] += 1
        inn["partnership"]["r"] += 1
        if b_key not in inn["bowlers"]:
            inn["bowlers"][b_key] = {"balls": 0, "r": 0, "w": 0}
        inn["bowlers"][b_key]["r"] += 1
        if is_nb:
            inn["freeHit"] = True
        badge = "Nb" if is_nb else "Wd"
        inn["recentBalls"].append(badge)
        inn["recentBalls"] = inn["recentBalls"][-18:]
        if not silent:
            ov_lbl = f"{inn['balls'] // 6}.{inn['balls'] % 6}"
            txt = f"{ov_lbl} — NO-BALL! {bowler['name']} oversteps — FREE HIT!" if is_nb else f"{ov_lbl} — WIDE! {bowler['name']} strays down leg."
            lm["commentary"].insert(0, {"text": txt, "outcome": badge})
            lm["commentary"] = lm["commentary"][:60]
        if not is_inn1 and inn["runs"] >= lm["inn1"]["runs"] + 1:
            _finalize_live_match(lm, p_map, silent)
        return True

    was_fh = inn["freeHit"]
    inn["freeHit"] = False

    b_style = get_bowler_style(bowler["name"])
    pitch_boost = (lm["venue"]["avg1st"] - 178) / 140.0
    dew_boost = (lm["venue"]["dew"] - 60) / 230.0 if not is_inn1 else 0.0
    skill_diff = (striker["bat"] - bowler["bowl"]) / 100.0

    # Player role & fielding unit rating
    striker_role = striker.get("role", "BAT")
    role_wkt_mult = 1.24 if striker_role == "BOWL" else 0.94 if striker_role in ("BAT", "WK") else 1.0
    bowl_xi_ovr = [p_map[pid]["ovr"] for pid in (inn.get("bowlXIIds") or []) if pid in p_map]
    fielding_rating = (sum(bowl_xi_ovr) / len(bowl_xi_ovr)) if bowl_xi_ovr else 80.0
    field_save_prob = max(0.05, min(0.22, 0.10 + (fielding_rating - 80.0) * 0.004 + (0.05 if bowl_tactic == "YORKER_LOCK" else 0.0)))

    aim_zone = lm.get("aimZone", "AUTO")
    fatigue_spd_drop = max(0.0, (b_balls - 12) * 0.22)
    wk_players = [p_map[pid] for pid in (inn.get("bowlXIIds") or []) if pid in p_map and p_map[pid].get("role") == "WK"]
    wk_ovr = wk_players[0]["ovr"] if wk_players else 76

    # Delivery physics: speed, length, line, swing/spin & bowler variation
    if b_style == "PACE":
        base_spd = 132.0 + (bowler["bowl"] - 70) * 0.38 - fatigue_spd_drop
        lengths = ["Yorker", "Full", "Good Length", "Short"]
        if is_user_bowl and aim_zone == "YORKER":
            l_weights = [0.68, 0.16, 0.12, 0.04]
        elif is_user_bowl and aim_zone == "GOOD":
            l_weights = [0.10, 0.18, 0.62, 0.10]
        elif is_user_bowl and aim_zone == "SHORT":
            l_weights = [0.05, 0.10, 0.20, 0.65]
        else:
            l_weights = [0.34, 0.22, 0.32, 0.12] if bowl_tactic == "YORKER_LOCK" else [0.14, 0.24, 0.44, 0.18]
        length_lbl = random.choices(lengths, weights=l_weights, k=1)[0]
        if length_lbl == "Yorker":
            variation = "Toe-Crusher Yorker"
            spd_delta = random.uniform(-1.0, 3.5)
        elif length_lbl == "Short":
            variation = "Heavy Bouncer"
            spd_delta = random.uniform(1.0, 5.2)
        elif random.random() < (0.28 if cur_over >= 14 else 0.14):
            variation = "Slower Off-Cutter"
            spd_delta = random.uniform(-18.5, -13.0)
            if tempo == "BLITZ":
                wkt_mod *= 1.15
                aggro_mod *= 0.90
        else:
            variation = random.choice(["Outswinger", "Inswinger", "Seam-Up"])
            spd_delta = random.uniform(-3.5, 4.5)
        speed_kmh = round(max(114.0, min(153.5, base_spd + spd_delta)), 1)
        movement_deg = round(random.uniform(0.6, 3.1) * (1.18 if cur_over < 6 else 0.78) * (stamina_pct / 100.0), 1)
    else:
        base_spd = 83.0 + (bowler["bowl"] - 70) * 0.22 - fatigue_spd_drop * 0.35
        lengths = ["Flighted", "Good Length", "Arm Ball", "Short"]
        if is_user_bowl and aim_zone == "YORKER":
            l_weights = [0.58, 0.18, 0.18, 0.06]
        elif is_user_bowl and aim_zone == "GOOD":
            l_weights = [0.16, 0.62, 0.14, 0.08]
        elif is_user_bowl and aim_zone == "SHORT":
            l_weights = [0.08, 0.18, 0.12, 0.62]
        else:
            l_weights = [0.34, 0.38, 0.16, 0.12] if bowl_tactic == "ATTACKING" else [0.22, 0.46, 0.18, 0.14]
        length_lbl = random.choices(lengths, weights=l_weights, k=1)[0]
        if length_lbl == "Arm Ball":
            variation = "Arm Ball"
            spd_delta = random.uniform(3.5, 7.2)
            turn_mult = 0.45
        elif random.random() < (0.26 if bowler["bowl"] >= 84 else 0.12):
            variation = random.choice(["Googly", "Carrom Ball"])
            spd_delta = random.uniform(-2.0, 2.5)
            turn_mult = 1.25
            wkt_mod *= 1.12
        else:
            variation = random.choice(["Stock Spin", "Top-Spinner"])
            spd_delta = random.uniform(-3.8, 3.8)
            turn_mult = 1.0
        speed_kmh = round(max(74.0, min(99.5, base_spd + spd_delta)), 1)
        movement_deg = round(random.uniform(2.4, 7.2) * (lm["venue"]["spin"] / 70.0) * turn_mult, 1)

    line_lbl = random.choices(["Off Stump", "4th Stump", "Middle", "Leg Stump"], weights=[0.36, 0.30, 0.22, 0.12], k=1)[0]

    wkt_prob = 0.0 if was_fh else max(0.020, min(0.17, (0.046 - skill_diff * 0.03) * wkt_mod * role_wkt_mult))
    boundary_prob = max(0.09, min(0.42, (0.18 + skill_diff * 0.09 + pitch_boost + dew_boost) * aggro_mod))
    six_prob = boundary_prob * (0.43 if cur_over >= 15 else 0.34)

    roll = random.random()
    outcome = 0
    is_wicket = False
    field_saved = False
    dropped_catch = False
    dismissal_type = None
    if roll < wkt_prob:
        is_wicket = True
        if b_style == "PACE":
            d_opts = ["Bowled", "LBW", "Caught Behind", "Caught at Cover", "Caught at Deep Mid-Wicket"]
            d_wts = [0.28, 0.18, 0.22 if bowl_tactic == "ATTACKING" else 0.15, 0.16, 0.23]
        else:
            d_opts = ["Bowled", "LBW", "Stumped", "Caught at Long-On", "Caught at Slip"]
            d_wts = [0.22, 0.20, 0.18 if tempo == "BLITZ" else 0.10, 0.34, 0.16]
        dismissal_type = random.choices(d_opts, weights=d_wts, k=1)[0]
        # Wicketkeeper glovework check on Caught Behind / Stumped
        if dismissal_type in ("Caught Behind", "Stumped"):
            drop_prob = max(0.03, (90 - wk_ovr) * 0.008)
            if random.random() < drop_prob:
                is_wicket = False
                dropped_catch = True
                dismissal_type = None
                outcome = 1
    elif roll < wkt_prob + six_prob:
        outcome = 6
    elif roll < wkt_prob + boundary_prob:
        if random.random() < field_save_prob:
            outcome = 2
            field_saved = True
        else:
            outcome = 4
    else:
        r2 = random.random()
        outcome = 0 if r2 < 0.36 else 1 if r2 < 0.82 else 2 if r2 < 0.96 else 3

    # Sector-aware shot angle & shot selection
    if is_user_bat and aim_zone == "OFF":
        shot_angle = round(random.uniform(2.4, 3.8), 3)
        shot_pool_6 = ["Inside-Out Loft", "Lofted Cover Drive"]
        shot_pool_4 = ["Cover Drive", "Square Cut", "Late Cut"]
    elif is_user_bat and aim_zone == "STRAIGHT":
        shot_angle = round(random.uniform(4.2, 5.2), 3)
        shot_pool_6 = ["Lofted Straight Drive", "Helicopter Shot"]
        shot_pool_4 = ["Straight Drive", "On Drive"]
    elif is_user_bat and aim_zone == "LEG":
        shot_angle = round(random.uniform(5.5, 6.9) % (math.pi * 2), 3)
        shot_pool_6 = ["Slog Sweep", "Pull Shot", "Pick-up Flick"]
        shot_pool_4 = ["Wristy Flick", "Pull Shot", "Sweep Shot"]
    else:
        shot_angle = round(random.random() * math.pi * 2, 3)
        shot_pool_6 = ["Lofted Straight Drive", "Slog Sweep", "Pull Shot", "Inside-Out Loft"]
        shot_pool_4 = ["Cover Drive", "Square Cut", "Wristy Flick", "Straight Drive", "Pull Shot"]

    if outcome == 6:
        exit_kmh = round(min(164.0, 128.0 + (striker["bat"] - 65) * 0.65 + random.uniform(2.0, 14.0)), 1)
        dist_m = int(round(74 + (exit_kmh - 125.0) * 0.72 + random.uniform(-3, 7)))
        shot_name = random.choice(shot_pool_6)
    elif outcome == 4:
        exit_kmh = round(min(152.0, 114.0 + (striker["bat"] - 65) * 0.55 + random.uniform(2.0, 12.0)), 1)
        dist_m = random.randint(66, 74)
        shot_name = random.choice(shot_pool_4)
    elif is_wicket:
        exit_kmh = round(random.uniform(65.0, 108.0), 1)
        dist_m = random.randint(0, 42)
        shot_name = dismissal_type
    else:
        exit_kmh = round(random.uniform(52.0, 106.0), 1)
        dist_m = random.randint(8, 58)
        shot_name = "Dropped Edge" if dropped_catch else ("Yorker Dig" if length_lbl == "Yorker" else random.choice(["Defensive Push", "Punch to Cover", "Nudge to Leg", "Late Dab"]))

    inn["lastBall"] = {
        "speedKmh": speed_kmh,
        "style": b_style,
        "variation": variation,
        "length": length_lbl,
        "line": line_lbl,
        "movementDeg": movement_deg,
        "exitKmh": exit_kmh,
        "distanceM": dist_m,
        "shotAngle": shot_angle,
        "shotName": shot_name,
        "dismissal": dismissal_type,
        "fieldSaved": field_saved,
        "droppedCatch": dropped_catch,
        "batterEye": batter_eye,
        "bowlerStamina": stamina_pct,
        "outcome": "W" if is_wicket else str(outcome),
    }

    inn["balls"] += 1
    inn["runs"] += outcome
    inn["curOverRuns"] += outcome
    inn["partnership"]["r"] += outcome
    inn["partnership"]["b"] += 1

    if is_wicket:
        inn["wkts"] += 1
        inn["curOverWkts"] += 1
        inn["wicketOvers"].append({"over": inn["balls"] / 6.0, "runs": inn["runs"]})
        ov_str = f"{(inn['balls'] - 1) // 6}.{(inn['balls'] - 1) % 6 + 1}"
        inn["fow"].append(f"{inn['wkts']}-{inn['runs']} ({striker['name']}, {ov_str})")
    elif outcome == 0:
        inn["dots"] += 1
    elif outcome == 4:
        inn["foursCount"] += 1
    elif outcome == 6:
        inn["sixesCount"] += 1
    else:
        inn["ones"] += 1

    if is_wicket or outcome in (4, 6):
        inn["shots"].append({"type": "W" if is_wicket else str(outcome), "ang": shot_angle})
        inn["shots"] = inn["shots"][-45:]

    inn["recentBalls"].append("W" if is_wicket else str(outcome))
    inn["recentBalls"] = inn["recentBalls"][-18:]

    if s_key not in inn["batters"]:
        inn["batters"][s_key] = {"r": 0, "b": 0, "fours": 0, "sixes": 0, "out": False}
    prev_r = inn["batters"][s_key]["r"]
    inn["batters"][s_key]["r"] += outcome
    inn["batters"][s_key]["b"] += 1
    if outcome == 4:
        inn["batters"][s_key]["fours"] += 1
    if outcome == 6:
        inn["batters"][s_key]["sixes"] += 1
    if is_wicket:
        inn["batters"][s_key]["out"] = True
    new_r = inn["batters"][s_key]["r"]

    if b_key not in inn["bowlers"]:
        inn["bowlers"][b_key] = {"balls": 0, "r": 0, "w": 0}
    inn["bowlers"][b_key]["balls"] += 1
    inn["bowlers"][b_key]["r"] += outcome
    if is_wicket:
        inn["bowlers"][b_key]["w"] += 1

    if not silent:
        ov_lbl = f"{(inn['balls'] - 1) // 6}.{(inn['balls'] - 1) % 6 + 1}"
        if is_wicket:
            line = f"{ov_lbl} — WICKET ({dismissal_type})! {bowler['name']} ({speed_kmh} km/h) removes {striker['name']}! ({inn['runs']}/{inn['wkts']})"
        elif outcome == 6:
            line = f"{ov_lbl} — SIX ({dist_m}m)! {striker['name']} nails a {shot_name} ({exit_kmh} km/h) off {bowler['name']}!"
        elif outcome == 4:
            line = f"{ov_lbl} — FOUR! {striker['name']} crunches a {shot_name} ({exit_kmh} km/h) off {bowler['name']}."
        elif dropped_catch:
            line = f"{ov_lbl} — DROPPED! Tough chance goes down behind the stumps — {striker['name']} survives and takes 1!"
        elif field_saved:
            line = f"{ov_lbl} — DIVING SAVE! Boundary stopped on the rope — {striker['name']} takes 2 runs."
        else:
            line = f"{ov_lbl} — {bowler['name']} ({speed_kmh} km/h, {length_lbl}) to {striker['name']}: {'Dot ball' if outcome == 0 else str(outcome) + ' run(s)'}."
        lm["commentary"].insert(0, {"text": line, "outcome": "W" if is_wicket else str(outcome)})
        if prev_r < 50 <= new_r:
            lm["commentary"].insert(0, {"text": f"🌟 FIFTY! {striker['name']} reaches 50 off {inn['batters'][s_key]['b']} balls!", "outcome": "INFO"})
        elif prev_r < 100 <= new_r:
            lm["commentary"].insert(0, {"text": f"💯 CENTURY! {striker['name']} brings up 100!", "outcome": "INFO"})
        lm["commentary"] = lm["commentary"][:60]

    end_of_over = inn["balls"] % 6 == 0
    if end_of_over:
        inn["worm"].append(inn["runs"])
        inn["overRuns"].append(inn["curOverRuns"])
        inn["overWkts"].append(inn["curOverWkts"])
        inn["curOverRuns"] = 0
        inn["curOverWkts"] = 0
        inn["lastBowlerId"] = inn["currentBowlerId"]
        inn["currentBowlerId"] = None

    if is_inn1 and (inn["balls"] >= 120 or inn["wkts"] >= 10):
        if not end_of_over:
            inn["worm"].append(inn["runs"])
            inn["overRuns"].append(inn["curOverRuns"])
            inn["overWkts"].append(inn["curOverWkts"])
            inn["curOverRuns"] = 0
            inn["curOverWkts"] = 0
        lm["innings"] = 2
        lm["scorecardInn"] = 2
        lm["awaitingBatter"] = False
        lm["awaitingBowler"] = False
        _ensure_innings_init(lm["inn2"], lm["bowlFirst"], lm["batFirst"], lm, players, user_tid)
        if not silent and lm["batFirst"] == user_tid:
            lm["awaitingBowler"] = True
        if not silent:
            lm["commentary"].insert(0, {"text": f"⏸️ End of 1st Innings: {lm['batFirst']} {inn['runs']}/{inn['wkts']}. Target: {inn['runs'] + 1}.", "outcome": "INFO"})
        return True

    if not is_inn1:
        target = lm["inn1"]["runs"] + 1
        if inn["runs"] >= target or inn["balls"] >= 120 or inn["wkts"] >= 10:
            if not end_of_over:
                inn["worm"].append(inn["runs"])
                inn["overRuns"].append(inn["curOverRuns"])
                inn["overWkts"].append(inn["curOverWkts"])
                inn["curOverRuns"] = 0
                inn["curOverWkts"] = 0
            lm["awaitingBatter"] = False
            lm["awaitingBowler"] = False
            _finalize_live_match(lm, p_map, silent)
            return True

    if is_wicket:
        inn["partnership"] = {"r": 0, "b": 0}
        remaining = [pid for pid in inn["batXIIds"] if not inn["batters"].get(str(pid), {}).get("out") and pid != inn["nonStrikerId"]]
        if not silent and is_user_bat and len(remaining) > 1:
            inn["strikerId"] = None
            lm["awaitingBatter"] = True
        else:
            inn["strikerId"] = remaining[0] if remaining else inn["batXIIds"][0]
    elif outcome % 2 == 1:
        inn["strikerId"], inn["nonStrikerId"] = inn["nonStrikerId"], inn["strikerId"]

    if end_of_over:
        inn["strikerId"], inn["nonStrikerId"] = inn["nonStrikerId"], inn["strikerId"]
        if not silent and is_user_bowl:
            lm["awaitingBowler"] = True
        else:
            inn["currentBowlerId"] = _pick_auto_bowler(inn, p_map)

    return True


def _finalize_live_match(lm: Dict[str, Any], p_map: Dict[int, Dict[str, Any]], silent: bool = False) -> None:
    lm["done"] = True
    lm["awaitingBatter"] = False
    lm["awaitingBowler"] = False
    r1 = lm["inn1"]["runs"]
    r2 = lm["inn2"]["runs"]

    if r2 > r1:
        winner, loser = lm["bowlFirst"], lm["batFirst"]
        margin = f"{winner} won by {10 - lm['inn2']['wkts']} wickets"
    elif r1 > r2:
        winner, loser = lm["batFirst"], lm["bowlFirst"]
        margin = f"{winner} won by {r1 - r2} runs"
    else:
        def sim_so():
            sr, sw = 0, 0
            for _ in range(6):
                if sw >= 2:
                    break
                r = random.random()
                if r < 0.11:
                    sw += 1
                elif r < 0.34:
                    sr += 6
                elif r < 0.58:
                    sr += 4
                else:
                    sr += 1 if random.random() < 0.5 else 2
            return sr, sw
        s1, w1 = sim_so()
        s2, w2 = sim_so()
        if s1 > s2:
            winner, loser = lm["bowlFirst"], lm["batFirst"]
            margin = f"{winner} won Super Over ({s1}/{w1} vs {s2}/{w2})"
        elif s2 > s1:
            winner, loser = lm["batFirst"], lm["bowlFirst"]
            margin = f"{winner} won Super Over ({s2}/{w2} vs {s1}/{w1})"
        else:
            winner, loser = lm["batFirst"], lm["bowlFirst"]
            margin = f"{winner} won Super Over on Boundary Countback!"

    lm["resultText"] = margin
    lm["winner"] = winner
    lm["loser"] = loser

    # POTM
    impact: Dict[int, Dict[str, Any]] = {}
    for inn_d, b_tid, w_tid in ((lm["inn1"], lm["batFirst"], lm["bowlFirst"]), (lm["inn2"], lm["bowlFirst"], lm["batFirst"])):
        for pid_s, st in inn_d["batters"].items():
            pid = int(pid_s)
            ent = impact.setdefault(pid, {"pid": pid, "team": b_tid, "pts": 0.0, "bat": None, "bowl": None})
            ent["pts"] += st["r"] * 1.1 + (15 if st["r"] >= 50 else 0) + st.get("fours", 0) + st.get("sixes", 0) * 2
            ent["bat"] = f"{st['r']}({st['b']})"
        for pid_s, st in inn_d["bowlers"].items():
            pid = int(pid_s)
            ent = impact.setdefault(pid, {"pid": pid, "team": w_tid, "pts": 0.0, "bat": None, "bowl": None})
            ent["pts"] += st["w"] * 24 + (15 if st["w"] >= 3 else 0)
            ent["bowl"] = f"{st['w']}/{st['r']}"

    if impact:
        best = max(impact.values(), key=lambda x: x["pts"] + (12 if x["team"] == winner else 0))
        po = p_map.get(best["pid"])
        summary = " & ".join([x for x in (best["bat"], best["bowl"]) if x])
        lm["potm"] = {"name": po["name"] if po else "MVP", "team": best["team"], "summary": summary, "pts": round(best["pts"])}

    if not silent:
        lm["commentary"].insert(0, {"text": f"🏆 MATCH RESULT: {margin}!", "outcome": "INFO"})


def _commit_match_to_db(conn: sqlite3.Connection, dynasty_id: int, match_id: int, lm: Dict[str, Any]) -> None:
    players = get_dynasty_players(conn, dynasty_id)
    p_map = {p["id"]: p for p in players}

    for inn_d in (lm["inn1"], lm["inn2"]):
        for pid_s, st in inn_d["batters"].items():
            pid = int(pid_s)
            p = p_map.get(pid)
            if not p:
                continue
            ss = p["seasonStats"]
            ss["m"] += 1
            ss["r"] += st["r"]
            ss["bf"] += st["b"]
            if st["r"] > ss["hs"]:
                ss["hs"] = st["r"]
                ss["hsNotOut"] = not st["out"]
            ss["mvp"] += st["r"] + (15 if st["r"] >= 50 else 0)
        for pid_s, st in inn_d["bowlers"].items():
            pid = int(pid_s)
            p = p_map.get(pid)
            if not p:
                continue
            ss = p["seasonStats"]
            if pid_s not in inn_d["batters"]:
                ss["m"] += 1
            ss["ballsBowled"] += st["balls"]
            ss["runsConceded"] += st["r"]
            ss["w"] += st["w"]
            if st["w"] > ss["bestW"] or (st["w"] == ss["bestW"] and st["r"] < ss["bestR"]):
                ss["bestW"] = st["w"]
                ss["bestR"] = st["r"]
            ss["mvp"] += st["w"] * 22 + (15 if st["w"] >= 3 else 0)

    for pid, p in p_map.items():
        conn.execute(
            "UPDATE dynasty_players SET season_stats_json = ? WHERE dynasty_id = ? AND player_id = ?",
            (json.dumps(p["seasonStats"]), dynasty_id, pid),
        )

    res = {
        "winner": lm["winner"],
        "loser": lm["loser"],
        "marginText": lm["resultText"],
        "score1": f"{lm['batFirst']} {lm['inn1']['runs']}/{lm['inn1']['wkts']} ({lm['inn1']['balls'] // 6}.{lm['inn1']['balls'] % 6})",
        "score2": f"{lm['bowlFirst']} {lm['inn2']['runs']}/{lm['inn2']['wkts']} ({lm['inn2']['balls'] // 6}.{lm['inn2']['balls'] % 6})",
        "potm": lm.get("potm"),
    }
    conn.execute(
        "UPDATE matches SET done = 1, result_json = ?, live_state_json = ?, updated_at = datetime('now') WHERE id = ?",
        (json.dumps(res), json.dumps(lm), match_id),
    )

    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    t_state = json.loads(dyn["tournament_state_json"])
    if lm["stage"] == "LEAGUE":
        st = t_state["standings"]
        st[lm["winner"]]["p"] += 1
        st[lm["winner"]]["w"] += 1
        st[lm["winner"]]["pts"] += 2
        st[lm["loser"]]["p"] += 1
        st[lm["loser"]]["l"] += 1

        ov1 = 20.0 if lm["inn1"]["wkts"] >= 10 else lm["inn1"]["balls"] / 6.0
        ov2 = 20.0 if lm["inn2"]["wkts"] >= 10 else lm["inn2"]["balls"] / 6.0
        st[lm["batFirst"]]["runsFor"] += lm["inn1"]["runs"]
        st[lm["batFirst"]]["oversFor"] += ov1
        st[lm["batFirst"]]["runsAg"] += lm["inn2"]["runs"]
        st[lm["batFirst"]]["oversAg"] += ov2
        st[lm["bowlFirst"]]["runsFor"] += lm["inn2"]["runs"]
        st[lm["bowlFirst"]]["oversFor"] += ov2
        st[lm["bowlFirst"]]["runsAg"] += lm["inn1"]["runs"]
        st[lm["bowlFirst"]]["oversAg"] += ov1

        for tid in TEAM_IDS:
            s = st[tid]
            rf = s["runsFor"] / s["oversFor"] if s["oversFor"] > 0 else 0.0
            ra = s["runsAg"] / s["oversAg"] if s["oversAg"] > 0 else 0.0
            s["nrr"] = round(rf - ra, 3)

    conn.execute("UPDATE dynasties SET tournament_state_json = ? WHERE id = ?", (json.dumps(t_state), dynasty_id))
    _check_tournament_progression(conn, dynasty_id)


def _check_tournament_progression(conn: sqlite3.Connection, dynasty_id: int) -> None:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    season = dyn["season"]
    t_state = json.loads(dyn["tournament_state_json"])
    matches = conn.execute(
        "SELECT * FROM matches WHERE dynasty_id = ? AND season = ? ORDER BY match_num ASC",
        (dynasty_id, season),
    ).fetchall()

    league_done = all(m["done"] for m in matches if m["stage"] == "LEAGUE")
    has_playoffs = any(m["stage"] != "LEAGUE" for m in matches)

    if league_done and not has_playoffs:
        sorted_st = sorted(t_state["standings"].values(), key=lambda s: (s["pts"], s["nrr"]), reverse=True)
        top4 = [s["id"] for s in sorted_st[:4]]
        next_num = len(matches) + 1
        conn.execute(
            "INSERT INTO matches (dynasty_id, season, match_num, stage, home_team, away_team, venue_json) VALUES (?, ?, ?, 'Q1', ?, ?, ?)",
            (dynasty_id, season, next_num, top4[0], top4[1], json.dumps(FRANCHISES[top4[0]]["ground"])),
        )
        conn.execute(
            "INSERT INTO matches (dynasty_id, season, match_num, stage, home_team, away_team, venue_json) VALUES (?, ?, ?, 'ELIM', ?, ?, ?)",
            (dynasty_id, season, next_num + 1, top4[2], top4[3], json.dumps(FRANCHISES[top4[2]]["ground"])),
        )
        matches = conn.execute("SELECT * FROM matches WHERE dynasty_id = ? AND season = ? ORDER BY match_num ASC", (dynasty_id, season)).fetchall()

    by_stage = {m["stage"]: m for m in matches if m["stage"] != "LEAGUE"}
    q1, elim, q2, fin = by_stage.get("Q1"), by_stage.get("ELIM"), by_stage.get("Q2"), by_stage.get("FINAL")

    if q1 and q1["done"] and elim and elim["done"] and not q2:
        r_q1 = json.loads(q1["result_json"])
        r_el = json.loads(elim["result_json"])
        conn.execute(
            "INSERT INTO matches (dynasty_id, season, match_num, stage, home_team, away_team, venue_json) VALUES (?, ?, ?, 'Q2', ?, ?, ?)",
            (dynasty_id, season, len(matches) + 1, r_q1["loser"], r_el["winner"], json.dumps(FRANCHISES[r_q1["loser"]]["ground"])),
        )
        matches = conn.execute("SELECT * FROM matches WHERE dynasty_id = ? AND season = ? ORDER BY match_num ASC", (dynasty_id, season)).fetchall()
        by_stage = {m["stage"]: m for m in matches if m["stage"] != "LEAGUE"}
        q2 = by_stage.get("Q2")

    if q1 and q1["done"] and q2 and q2["done"] and not fin:
        r_q1 = json.loads(q1["result_json"])
        r_q2 = json.loads(q2["result_json"])
        conn.execute(
            "INSERT INTO matches (dynasty_id, season, match_num, stage, home_team, away_team, venue_json) VALUES (?, ?, ?, 'FINAL', ?, ?, ?)",
            (dynasty_id, season, len(matches) + 1, r_q1["winner"], r_q2["winner"], json.dumps(FRANCHISES[r_q1["winner"]]["ground"])),
        )
        matches = conn.execute("SELECT * FROM matches WHERE dynasty_id = ? AND season = ? ORDER BY match_num ASC", (dynasty_id, season)).fetchall()
        fin = next((m for m in matches if m["stage"] == "FINAL"), None)

    if fin and fin["done"] and not t_state.get("champion"):
        r_fin = json.loads(fin["result_json"])
        t_state["champion"] = r_fin["winner"]
        t_state["runnerUp"] = r_fin["loser"]
        players = get_dynasty_players(conn, dynasty_id)
        s_runs = sorted(players, key=lambda x: x["seasonStats"]["r"], reverse=True)
        s_wkts = sorted(players, key=lambda x: x["seasonStats"]["w"], reverse=True)
        s_mvp = sorted(players, key=lambda x: x["seasonStats"]["mvp"], reverse=True)
        t_state["orangeCap"] = {"name": s_runs[0]["name"], "team": s_runs[0]["team"], "r": s_runs[0]["seasonStats"]["r"]}
        t_state["purpleCap"] = {"name": s_wkts[0]["name"], "team": s_wkts[0]["team"], "w": s_wkts[0]["seasonStats"]["w"]}
        t_state["mvp"] = {"name": s_mvp[0]["name"], "team": s_mvp[0]["team"], "pts": round(s_mvp[0]["seasonStats"]["mvp"])}

        uid = dyn["user_team_id"]
        user_st = t_state["standings"][uid]
        home_m = sum(1 for m in matches if m["home_team"] == uid and m["done"])
        away_m = sum(1 for m in matches if m["away_team"] == uid and m["done"])
        home_gate = home_m * 140
        away_tv = away_m * 70
        win_bonus = user_st["w"] * 80
        sorted_st = sorted(t_state["standings"].values(), key=lambda s: (s["pts"], s["nrr"]), reverse=True)
        playoff_prize = 2000 if r_fin["winner"] == uid else 1250 if r_fin["loser"] == uid else 600 if any(s["id"] == uid for s in sorted_st[:4]) else 0
        cap_bonus = (250 if s_runs[0]["team"] == uid else 0) + (250 if s_wkts[0]["team"] == uid else 0) + (300 if s_mvp[0]["team"] == uid else 0)
        total_earned = home_gate + away_tv + win_bonus + playoff_prize + cap_bonus

        conn.execute("UPDATE franchise_states SET treasury = treasury + ? WHERE dynasty_id = ? AND team_id = ?", (total_earned, dynasty_id, uid))
        new_treas = conn.execute("SELECT treasury FROM franchise_states WHERE dynasty_id = ? AND team_id = ?", (dynasty_id, uid)).fetchone()["treasury"]

        off_state = json.loads(dyn["offseason_state_json"])
        off_state["earnings"] = {
            "homeGate": home_gate, "awayTv": away_tv, "winBonus": win_bonus,
            "playoffPrize": playoff_prize, "capBonus": cap_bonus, "totalEarned": total_earned,
        }
        off_state["releasesThisSeason"] = 0
        off_state["advisorList"] = None
        off_state["incomingOffer"] = _generate_incoming_offer(players, uid, get_teams_map(conn, dynasty_id))

        # Return loaned-out players
        conn.execute("UPDATE dynasty_players SET loaned_to = NULL WHERE dynasty_id = ?", (dynasty_id,))

        user_rank_idx = next((i + 1 for i, s in enumerate(sorted_st) if s["id"] == uid), 6)
        user_rank_lbl = "Champion 🏆" if r_fin["winner"] == uid else "Runner-Up 🥈" if r_fin["loser"] == uid else f"#{user_rank_idx}"
        conn.execute(
            """
            INSERT INTO hall_of_fame (dynasty_id, season, champion, runner_up, user_team, user_rank, orange_cap, purple_cap, mvp, treasury)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                dynasty_id, season, r_fin["winner"], r_fin["loser"], uid, user_rank_lbl,
                f"{s_runs[0]['name']} ({s_runs[0]['seasonStats']['r']}r)",
                f"{s_wkts[0]['name']} ({s_wkts[0]['seasonStats']['w']}w)",
                f"{s_mvp[0]['name']} ({round(s_mvp[0]['seasonStats']['mvp'])} pts)",
                new_treas,
            ),
        )

        conn.execute(
            "UPDATE dynasties SET tournament_state_json = ?, offseason_state_json = ?, updated_at = datetime('now') WHERE id = ?",
            (json.dumps(t_state), json.dumps(off_state), dynasty_id),
        )
    else:
        conn.execute("UPDATE dynasties SET tournament_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(t_state), dynasty_id))


def _generate_incoming_offer(players: List[Dict[str, Any]], uid: str, teams_map: Dict[str, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    user_sq = sorted([p for p in players if p["team"] == uid], key=lambda x: x["ovr"], reverse=True)
    ai_tid = random.choice([t for t in TEAM_IDS if t != uid])
    ai_sq = sorted([p for p in players if p["team"] == ai_tid], key=lambda x: x["ovr"], reverse=True)
    if len(user_sq) > 4 and len(ai_sq) > 4:
        target_p = user_sq[min(2, len(user_sq) - 1)]
        offer_p = ai_sq[min(3, len(ai_sq) - 1)]
        cash = max(50, round((target_p["soldPrice"] - offer_p["soldPrice"] + 100) / 25) * 25)
        return {
            "fromTeam": ai_tid,
            "wantPlayerId": target_p["id"],
            "offerPlayerId": offer_p["id"],
            "cashSweetener": min(teams_map[ai_tid]["purse"], cash),
        }
    return None


def quick_sim_match(conn: sqlite3.Connection, dynasty_id: int, match_id: int) -> None:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    m = conn.execute("SELECT * FROM matches WHERE id = ? AND dynasty_id = ?", (match_id, dynasty_id)).fetchone()
    if not dyn or not m or m["done"]:
        return
    venue = json.loads(m["venue_json"])
    chase_pref = venue["chaseWin"] >= 52
    toss_winner = random.choice([m["home_team"], m["away_team"]])
    other = m["away_team"] if toss_winner == m["home_team"] else m["home_team"]
    lm = {
        "matchId": match_id, "home": m["home_team"], "away": m["away_team"],
        "venue": venue, "stage": m["stage"], "xiDone": True, "userXIIds": [],
        "tossDone": True, "tossWinner": toss_winner,
        "batFirst": other if chase_pref else toss_winner,
        "bowlFirst": toss_winner if chase_pref else other,
        "innings": 1, "tempo": "BALANCED", "bowlTactic": "STANDARD",
        "awaitingBatter": False, "awaitingBowler": False, "scorecardInn": 1, "potm": None,
        "inn1": create_innings_state(), "inn2": create_innings_state(),
        "commentary": [], "done": False, "resultText": "",
    }
    players = get_dynasty_players(conn, dynasty_id)
    p_map = {p["id"]: p for p in players}
    while not lm["done"]:
        _sim_single_ball(lm, p_map, players, dyn["user_team_id"], silent=True)
    _commit_match_to_db(conn, dynasty_id, match_id, lm)


def play_live_match_step(conn: sqlite3.Connection, dynasty_id: int, match_id: int, mode: str) -> Dict[str, Any]:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    m = conn.execute("SELECT * FROM matches WHERE id = ? AND dynasty_id = ?", (match_id, dynasty_id)).fetchone()
    if not dyn or not m:
        raise ValueError("Match not found.")
    if m["done"]:
        return json.loads(m["live_state_json"])
    lm = json.loads(m["live_state_json"]) if m["live_state_json"] else start_live_match(conn, dynasty_id, match_id)
    if not lm["xiDone"] or not lm["tossDone"]:
        raise ValueError("Complete Playing XI selection and Coin Toss first.")

    players = get_dynasty_players(conn, dynasty_id)
    p_map = {p["id"]: p for p in players}
    uid = dyn["user_team_id"]

    if mode == "BALL":
        _sim_single_ball(lm, p_map, players, uid, silent=False)
    elif mode == "OVER":
        start_inn = lm["innings"]
        cur_inn = lm["inn1"] if start_inn == 1 else lm["inn2"]
        rem = 6 - (cur_inn["balls"] % 6)
        for _ in range(rem):
            if lm["done"] or lm["innings"] != start_inn or lm.get("awaitingBatter") or lm.get("awaitingBowler"):
                break
            _sim_single_ball(lm, p_map, players, uid, silent=False)
    elif mode == "INNINGS":
        start_inn = lm["innings"]
        while not lm["done"] and lm["innings"] == start_inn:
            _sim_single_ball(lm, p_map, players, uid, silent=True)
    elif mode == "MATCH":
        while not lm["done"]:
            _sim_single_ball(lm, p_map, players, uid, silent=True)

    if lm["done"]:
        _commit_match_to_db(conn, dynasty_id, match_id, lm)
    else:
        conn.execute("UPDATE matches SET live_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(lm), match_id))
    return lm
