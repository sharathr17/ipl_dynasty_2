import unittest

from backend.engine import (
    calc_fair_value,
    calc_hard_limit,
    calc_war_room_eval,
    can_team_bid,
    create_innings_state,
    fmt_money,
    get_next_increment,
    select_best_xi,
)


def _sample_player(pid=1, name="Test Player", role="BAT", ovr=85, bat=86, bowl=35, overseas=False, base=200, team="MI"):
    return {
        "id": pid,
        "name": name,
        "set": "Set 1: Marquee",
        "ovr": ovr,
        "bat": bat,
        "bowl": bowl,
        "role": role,
        "overseas": overseas,
        "country": "Australia" if overseas else "India",
        "basePrice": base,
        "team": team,
        "career": {"m": 80, "r": 2400, "sr": 142.0, "w": 10, "econ": 7.8},
    }


class TestUnitEngineLogic(unittest.TestCase):
    def test_bid_increment_tiers_and_formatting(self):
        self.assertEqual(get_next_increment(50), 10)
        self.assertEqual(get_next_increment(150), 10)
        self.assertEqual(get_next_increment(250), 25)
        self.assertEqual(get_next_increment(600), 50)
        self.assertEqual(get_next_increment(1200), 100)
        self.assertEqual(fmt_money(50), "₹50 L")
        self.assertEqual(fmt_money(250), "₹2.50 Cr")

    def test_fair_value_and_hard_cap(self):
        star = _sample_player(ovr=95, bat=94, bowl=40)
        bench = _sample_player(pid=2, ovr=65, bat=64, bowl=30)
        self.assertGreater(calc_fair_value(star), calc_fair_value(bench))
        # Purse 15000L with empty squad: reserves 20L * (15 - 1) = 280L -> 14720L
        self.assertEqual(calc_hard_limit(15000, []), 14580)
        # With >= 15 players, entire remaining purse is available
        squad_15 = [_sample_player(pid=10 + i) for i in range(15)]
        self.assertEqual(calc_hard_limit(1000, squad_15), 1000)

    def test_can_team_bid_enforces_squad_overseas_and_purse(self):
        player_os = _sample_player(overseas=True, base=200)
        self.assertTrue(can_team_bid(5000, [], 200, player_os))

        # 8 overseas players already -> reject 9th overseas
        squad_8_os = [_sample_player(pid=100 + i, overseas=True) for i in range(8)]
        self.assertFalse(can_team_bid(5000, squad_8_os, 200, player_os))

        # 22 players already -> squad full
        squad_22 = [_sample_player(pid=200 + i, overseas=False) for i in range(22)]
        player_ind = _sample_player(pid=300, overseas=False)
        self.assertFalse(can_team_bid(5000, squad_22, 200, player_ind))

        # Insufficient purse beyond hard limit
        self.assertFalse(can_team_bid(100, [], 200, player_ind))

    def test_select_best_xi_constraints(self):
        squad = []
        for i in range(1, 16):
            role = "WK" if i == 1 else "BOWL" if i >= 10 else "AR" if i in (7, 8, 9) else "BAT"
            squad.append(_sample_player(pid=i, name=f"P{i}", role=role, ovr=95 - i, overseas=(i % 2 == 0), team="MI"))
        xi = select_best_xi(squad, "MI")
        self.assertEqual(len(xi), 11)
        os_count = sum(1 for p in xi if p["overseas"])
        self.assertLessEqual(os_count, 4)

    def test_innings_state_and_war_room_eval(self):
        inn = create_innings_state()
        self.assertEqual(inn["runs"], 0)
        self.assertEqual(inn["wkts"], 0)
        self.assertEqual(inn["balls"], 0)
        self.assertEqual(inn["worm"], [0])

        wr = calc_war_room_eval(_sample_player(pid=1, name="Bat1", role="BAT"), "MI", 12000, [])
        self.assertIn("fair", wr)
        self.assertIn("coachMax", wr)
        self.assertIn("importance", wr)
        self.assertGreater(wr["fair"], 0)


if __name__ == "__main__":
    unittest.main()
