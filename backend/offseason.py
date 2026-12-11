import json
import sqlite3
from typing import Any, Dict, List

from .seed_data import FRANCHISES, TEAM_IDS
from .engine import (
    build_auction_queue,
    calc_fair_value,
    empty_season_stats,
    fmt_money,
    get_dynasty_players,
    get_teams_map,
    _prepare_lot,
)


def convert_treasury(conn: sqlite3.Connection, dynasty_id: int, treasury_lakhs: int) -> Dict[str, int]:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn:
        raise ValueError("Dynasty not found.")
    uid = dyn["user_team_id"]
    teams = get_teams_map(conn, dynasty_id)
    if teams[uid]["treasury"] < treasury_lakhs:
        raise ValueError("Insufficient Treasury balance.")
    purse_gain = treasury_lakhs // 2
    conn.execute(
        "UPDATE franchise_states SET treasury = treasury - ?, purse = purse + ? WHERE dynasty_id = ? AND team_id = ?",
        (treasury_lakhs, purse_gain, dynasty_id, uid),
    )
    updated = conn.execute(
        "SELECT purse, treasury FROM franchise_states WHERE dynasty_id = ? AND team_id = ?",
        (dynasty_id, uid),
    ).fetchone()
    return {"purse": updated["purse"], "treasury": updated["treasury"], "purseGain": purse_gain}


def run_release_advisor(conn: sqlite3.Connection, dynasty_id: int) -> List[Dict[str, Any]]:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn:
        raise ValueError("Dynasty not found.")
    uid = dyn["user_team_id"]
    f = FRANCHISES[uid]
    players = get_dynasty_players(conn, dynasty_id)
    squad = [p for p in players if p["team"] == uid]

    scored = []
    for p in squad:
        fair = calc_fair_value(p)
        overpay = max(0, p["soldPrice"] - fair)
        low_mvp = max(0, 120 - p["seasonStats"]["mvp"])
        role_cnt = sum(1 for x in squad if x["role"] == p["role"])
        surplus = 35 if role_cnt > 5 else 0
        score = round(overpay * 0.12 + low_mvp * 0.35 + surplus + (25 if p["ovr"] < 82 else 0))
        scored.append({
            "player": {"id": p["id"], "name": p["name"], "role": p["role"], "ovr": p["ovr"], "soldPrice": p["soldPrice"]},
            "score": score,
            "reasons": {
                "head": f"Surplus {p['role']} ({role_cnt} in squad); frees tactical slot." if surplus > 0 else f"Low impact ({round(p['seasonStats']['mvp'])} MVP pts) this season.",
                "bowl": f"Underperformed with ball ({p['seasonStats']['w']} wkts)." if (p["bowl"] >= 70 and p["seasonStats"]["w"] < 6) else f"Not a core bowling option at {f['ground']['name']}.",
                "scout": f"OVR {p['ovr']} vs fair value {fmt_money(fair)}.",
                "mgr": f"Releasing refunds {fmt_money(p['soldPrice'])}.",
            },
        })
    scored.sort(key=lambda x: x["score"], reverse=True)
    top4 = scored[:4]

    off = json.loads(dyn["offseason_state_json"])
    off["advisorList"] = top4
    conn.execute("UPDATE dynasties SET offseason_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(off), dynasty_id))
    return top4


def release_player(conn: sqlite3.Connection, dynasty_id: int, player_id: int) -> str:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn or dyn["phase"] != "OFFSEASON":
        raise ValueError("Must be in Off-Season phase to release players.")
    off = json.loads(dyn["offseason_state_json"])
    if off.get("releasesThisSeason", 0) >= 3:
        raise ValueError("Maximum 3 players can be released per Mini Auction.")

    uid = dyn["user_team_id"]
    players = get_dynasty_players(conn, dynasty_id)
    squad = [p for p in players if p["team"] == uid]
    if len(squad) <= 8:
        raise ValueError("Keep at least 8 core players before the Mini Auction.")
    target = next((p for p in squad if p["id"] == player_id), None)
    if not target:
        raise ValueError("Player is not on your squad.")

    refund = target["soldPrice"]
    conn.execute(
        "UPDATE dynasty_players SET team_id = NULL, status = 'AVAILABLE', sold_price = 0 WHERE dynasty_id = ? AND player_id = ?",
        (dynasty_id, player_id),
    )
    conn.execute(
        "UPDATE franchise_states SET purse = purse + ? WHERE dynasty_id = ? AND team_id = ?",
        (refund, dynasty_id, uid),
    )
    off["releasesThisSeason"] = off.get("releasesThisSeason", 0) + 1
    off["advisorList"] = None
    conn.execute("UPDATE dynasties SET offseason_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(off), dynasty_id))
    return f"Released {target['name']} for 100% refund (+{fmt_money(refund)} Purse)."


def resell_player(conn: sqlite3.Connection, dynasty_id: int, player_id: int) -> str:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn or dyn["phase"] != "OFFSEASON":
        raise ValueError("Must be in Off-Season phase.")
    off = json.loads(dyn["offseason_state_json"])
    uid = dyn["user_team_id"]
    players = get_dynasty_players(conn, dynasty_id)
    squad = [p for p in players if p["team"] == uid]
    if len(squad) <= 8:
        raise ValueError("Minimum 8-player core required.")
    target = next((p for p in squad if p["id"] == player_id), None)
    if not target:
        raise ValueError("Player not on your squad.")

    m_val = max(30, round((calc_fair_value(target) * 1.15 + target["seasonStats"]["mvp"] * 0.8) / 10) * 10)
    conn.execute(
        "UPDATE dynasty_players SET team_id = NULL, status = 'AVAILABLE', sold_price = 0 WHERE dynasty_id = ? AND player_id = ?",
        (dynasty_id, player_id),
    )
    conn.execute(
        "UPDATE franchise_states SET purse = purse + ? WHERE dynasty_id = ? AND team_id = ?",
        (m_val, dynasty_id, uid),
    )
    off["releasesThisSeason"] = off.get("releasesThisSeason", 0) + 1
    conn.execute("UPDATE dynasties SET offseason_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(off), dynasty_id))
    return f"Resold {target['name']} for {fmt_money(m_val)} Purse."


def loan_out_player(conn: sqlite3.Connection, dynasty_id: int, player_id: int) -> str:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn or dyn["phase"] != "OFFSEASON":
        raise ValueError("Must be in Off-Season phase.")
    uid = dyn["user_team_id"]
    players = get_dynasty_players(conn, dynasty_id)
    target = next((p for p in players if p["id"] == player_id and p["team"] == uid), None)
    if not target:
        raise ValueError("Player not on your squad.")
    if target["loanedTo"]:
        raise ValueError("Player is already loaned out.")

    import random
    fee = max(40, round(target["soldPrice"] * 0.25))
    ai_tid = random.choice([t for t in TEAM_IDS if t != uid])
    conn.execute(
        "UPDATE dynasty_players SET loaned_to = ? WHERE dynasty_id = ? AND player_id = ?",
        (ai_tid, dynasty_id, player_id),
    )
    conn.execute(
        "UPDATE franchise_states SET treasury = treasury + ? WHERE dynasty_id = ? AND team_id = ?",
        (fee, dynasty_id, uid),
    )
    return f"Loaned {target['name']} to {ai_tid} for +{fmt_money(fee)} Treasury."


def handle_incoming_offer(conn: sqlite3.Connection, dynasty_id: int, accept: bool) -> str:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn or dyn["phase"] != "OFFSEASON":
        raise ValueError("Must be in Off-Season phase.")
    off = json.loads(dyn["offseason_state_json"])
    offer = off.get("incomingOffer")
    if not offer:
        raise ValueError("No incoming trade offer available.")

    if accept:
        uid = dyn["user_team_id"]
        ai_tid = offer["fromTeam"]
        cash = offer["cashSweetener"]
        conn.execute("UPDATE dynasty_players SET team_id = ? WHERE dynasty_id = ? AND player_id = ?", (ai_tid, dynasty_id, offer["wantPlayerId"]))
        conn.execute("UPDATE dynasty_players SET team_id = ? WHERE dynasty_id = ? AND player_id = ?", (uid, dynasty_id, offer["offerPlayerId"]))
        conn.execute("UPDATE franchise_states SET purse = purse + ? WHERE dynasty_id = ? AND team_id = ?", (cash, dynasty_id, uid))
        conn.execute("UPDATE franchise_states SET purse = MAX(0, purse - ?) WHERE dynasty_id = ? AND team_id = ?", (cash, dynasty_id, ai_tid))
        msg = f"Trade accepted with {ai_tid} (+{fmt_money(cash)} Purse)!"
    else:
        msg = "Declined incoming trade offer."

    off["incomingOffer"] = None
    conn.execute("UPDATE dynasties SET offseason_state_json = ?, updated_at = datetime('now') WHERE id = ?", (json.dumps(off), dynasty_id))
    return msg


def propose_swap(conn: sqlite3.Connection, dynasty_id: int, my_pid: int, ai_pid: int, cash_lakhs: int) -> str:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn or dyn["phase"] != "OFFSEASON":
        raise ValueError("Must be in Off-Season phase.")
    uid = dyn["user_team_id"]
    players = get_dynasty_players(conn, dynasty_id)
    my_p = next((p for p in players if p["id"] == my_pid and p["team"] == uid), None)
    ai_p = next((p for p in players if p["id"] == ai_pid and p["team"] and p["team"] != uid), None)
    if not my_p or not ai_p:
        raise ValueError("Invalid players selected for swap.")

    teams = get_teams_map(conn, dynasty_id)
    if teams[uid]["purse"] < cash_lakhs:
        raise ValueError("Insufficient Purse for cash sweetener.")

    if my_p["ovr"] + (cash_lakhs // 50) < ai_p["ovr"] - 1:
        raise ValueError(f"{ai_p['team']} rejected the swap—add more cash sweetener or offer higher OVR.")

    ai_tid = ai_p["team"]
    conn.execute("UPDATE dynasty_players SET team_id = ? WHERE dynasty_id = ? AND player_id = ?", (ai_tid, dynasty_id, my_pid))
    conn.execute("UPDATE dynasty_players SET team_id = ? WHERE dynasty_id = ? AND player_id = ?", (uid, dynasty_id, ai_pid))
    conn.execute("UPDATE franchise_states SET purse = purse - ? WHERE dynasty_id = ? AND team_id = ?", (cash_lakhs, dynasty_id, uid))
    conn.execute("UPDATE franchise_states SET purse = purse + ? WHERE dynasty_id = ? AND team_id = ?", (cash_lakhs, dynasty_id, ai_tid))
    return f"Swap accepted by {ai_tid}! Welcome {ai_p['name']}."


def execute_buyout(conn: sqlite3.Connection, dynasty_id: int, ai_pid: int) -> str:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn or dyn["phase"] != "OFFSEASON":
        raise ValueError("Must be in Off-Season phase.")
    uid = dyn["user_team_id"]
    players = get_dynasty_players(conn, dynasty_id)
    ai_p = next((p for p in players if p["id"] == ai_pid and p["team"] and p["team"] != uid), None)
    if not ai_p:
        raise ValueError("Invalid target player.")

    cost = round(calc_fair_value(ai_p) * 1.4)
    teams = get_teams_map(conn, dynasty_id)
    if teams[uid]["purse"] < cost:
        raise ValueError(f"Need {fmt_money(cost)} Purse for this buyout.")

    old_tid = ai_p["team"]
    conn.execute("UPDATE dynasty_players SET team_id = ?, sold_price = ? WHERE dynasty_id = ? AND player_id = ?", (uid, cost, dynasty_id, ai_pid))
    conn.execute("UPDATE franchise_states SET purse = purse - ? WHERE dynasty_id = ? AND team_id = ?", (cost, dynasty_id, uid))
    conn.execute("UPDATE franchise_states SET purse = purse + ? WHERE dynasty_id = ? AND team_id = ?", (cost, dynasty_id, old_tid))
    return f"Buyout complete! {ai_p['name']} joins {uid} for {fmt_money(cost)}."


def launch_next_auction(conn: sqlite3.Connection, dynasty_id: int, is_mega_cycle: bool = False) -> None:
    dyn = conn.execute("SELECT * FROM dynasties WHERE id = ?", (dynasty_id,)).fetchone()
    if not dyn or dyn["phase"] != "OFFSEASON":
        raise ValueError("Must be in Off-Season phase.")
    off = json.loads(dyn["offseason_state_json"])
    uid = dyn["user_team_id"]
    players = get_dynasty_players(conn, dynasty_id)
    user_sq = [p for p in players if p["team"] == uid]

    if not is_mega_cycle:
        rel_cnt = off.get("releasesThisSeason", 0)
        if not ((1 <= rel_cnt <= 3) or len(user_sq) <= 8):
            raise ValueError("Release 1 to 3 players to unlock the Mini Auction.")

    new_season = dyn["season"] + 1
    init_logs: List[str] = []

    if is_mega_cycle:
        conn.execute("UPDATE franchise_states SET purse = 15000 WHERE dynasty_id = ?", (dynasty_id,))
        conn.execute(
            "UPDATE dynasty_players SET team_id = NULL, status = 'AVAILABLE', sold_price = 0, loaned_to = NULL, is_loan_cover = 0, loaned_from = NULL, season_stats_json = ? WHERE dynasty_id = ?",
            (json.dumps(empty_season_stats()), dynasty_id),
        )
        init_logs.append(f"🔄 Season {new_season} Fresh Mega Auction (₹150 Cr Purse • All 200 Players Available)")
    else:
        conn.execute("UPDATE franchise_states SET purse = purse + 2500 WHERE dynasty_id = ?", (dynasty_id,))
        # Return emergency loan covers & evolve ratings
        evolved = 0
        unsold_cnt = 0
        for p in players:
            if p["isLoanCover"]:
                if p["loanedFrom"] and p["loanedFrom"] in TEAM_IDS:
                    p["team"] = p["loanedFrom"]
                    p["status"] = "SOLD"
                else:
                    p["team"] = None
                    p["status"] = "AVAILABLE"
                p["isLoanCover"] = False
                p["loanedFrom"] = None

            mvp = p["seasonStats"]["mvp"]
            if mvp >= 260 and p["ovr"] < 96:
                p["ovr"] = min(96, p["ovr"] + 1)
                if p["bat"] >= 65:
                    p["bat"] = min(97, p["bat"] + 1)
                if p["bowl"] >= 65:
                    p["bowl"] = min(97, p["bowl"] + 1)
                evolved += 1
            elif 0 < mvp < 35 and p["ovr"] > 76:
                p["ovr"] = max(76, p["ovr"] - 1)

            if p["status"] != "SOLD":
                p["status"] = "AVAILABLE"
                p["team"] = None
                p["soldPrice"] = 0
                unsold_cnt += 1

            conn.execute(
                """
                UPDATE dynasty_players
                SET team_id = ?, status = ?, sold_price = ?, ovr = ?, bat = ?, bowl = ?,
                    loaned_to = NULL, is_loan_cover = 0, loaned_from = NULL, season_stats_json = ?
                WHERE dynasty_id = ? AND player_id = ?
                """,
                (p["team"], p["status"], p["soldPrice"], p["ovr"], p["bat"], p["bowl"], json.dumps(empty_season_stats()), dynasty_id, p["id"]),
            )

        # AI releases 2-3 players keeping >= 12 core
        ai_rel_total = 0
        for tid in TEAM_IDS:
            if tid == uid:
                continue
            sq = [p for p in players if p["team"] == tid]
            max_rel = max(0, len(sq) - 12)
            target_rel = min(max_rel, 2 + (1 if len(sq) >= 16 else 0))
            if target_rel <= 0:
                continue
            scored = sorted(
                sq,
                key=lambda pl: max(0, pl["soldPrice"] - calc_fair_value(pl)) * 0.12 + (85 - pl["ovr"]) * 2 + (35 if sum(1 for x in sq if x["role"] == pl["role"]) > 5 else 0),
                reverse=True,
            )
            rel_names = []
            refund_sum = 0
            for pl in scored[:target_rel]:
                refund = pl["soldPrice"]
                pl["team"] = None
                pl["status"] = "AVAILABLE"
                pl["soldPrice"] = 0
                conn.execute(
                    "UPDATE dynasty_players SET team_id = NULL, status = 'AVAILABLE', sold_price = 0 WHERE dynasty_id = ? AND player_id = ?",
                    (dynasty_id, pl["id"]),
                )
                conn.execute(
                    "UPDATE franchise_states SET purse = purse + ? WHERE dynasty_id = ? AND team_id = ?",
                    (refund, dynasty_id, tid),
                )
                rel_names.append(pl["name"])
                refund_sum += refund
                ai_rel_total += 1
            if rel_names:
                init_logs.append(f"🔓 {tid} released {', '.join(rel_names)} (+{fmt_money(refund_sum)})")

        init_logs.insert(0, f"🔥 Season {new_season} Mini Auction: {unsold_cnt} unsold + {ai_rel_total} AI-released + your releases ({evolved} upgraded +1 OVR)!")

    refreshed_players = get_dynasty_players(conn, dynasty_id)
    p_map = {p["id"]: p for p in refreshed_players}
    queue = build_auction_queue(refreshed_players)
    auc = {
        "isMini": not is_mega_cycle,
        "queue": queue,
        "idx": 0,
        "currentBid": 0,
        "highBidder": None,
        "passedTeams": [],
        "autoBidActive": False,
        "log": init_logs,
    }
    _prepare_lot(auc, p_map)

    t_state = {"format": "SINGLE", "started": False, "standings": {}, "champion": None, "runnerUp": None, "orangeCap": None, "purpleCap": None, "mvp": None}
    off_new = {"releasesThisSeason": 0, "incomingOffer": None, "advisorList": None, "earnings": None}
    conn.execute(
        """
        UPDATE dynasties
        SET season = ?, phase = 'AUCTION', auction_state_json = ?, tournament_state_json = ?, offseason_state_json = ?, updated_at = datetime('now')
        WHERE id = ?
        """,
        (new_season, json.dumps(auc), json.dumps(t_state), json.dumps(off_new), dynasty_id),
    )
