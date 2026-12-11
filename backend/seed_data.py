"""Authoritative IPL Franchise, Ground, War Room, and 200-Player Seed Data."""

TEAM_IDS = ["MI","CSK","RCB","KKR","SRH","GT"]

FRANCHISES = {
  "MI": {
    "id": "MI",
    "name": "Mumbai Indians",
    "short": "MI",
    "color": "#004BA0",
    "accent": "#38BDF8",
    "badgeBg": "from-blue-600 to-blue-800",
    "titles": 5,
    "personality": "Balanced Core Hunter",
    "aiBias": {
      "bat": 1.08,
      "bowl": 1.1,
      "star": 1.12,
      "os": 1,
      "aggro": 0.72
    },
    "ground": {
      "name": "Wankhede Stadium",
      "city": "Mumbai",
      "capacity": "33,210",
      "pace": 82,
      "spin": 55,
      "dew": 78,
      "avg1st": 186,
      "chaseWin": 55,
      "note": "True bounce, short boundaries & heavy evening dew."
    },
    "warRoom": {
      "head": {
        "name": "Mahela Jayawardene",
        "role": "Head Coach",
        "style": "Tactical matchups & fearless middle-order"
      },
      "bowl": {
        "name": "Lasith Malinga",
        "role": "Bowling Coach",
        "style": "Death-over yorkers & express pace"
      },
      "scout": {
        "name": "John Wright",
        "role": "Chief Scout",
        "style": "Uncapped Indian gems & high-ceiling youth"
      },
      "mgr": {
        "name": "Akash-AI",
        "role": "Team Manager AI",
        "style": "Purse discipline & championship core"
      }
    }
  },
  "CSK": {
    "id": "CSK",
    "name": "Chennai Super Kings",
    "short": "CSK",
    "color": "#F59E0B",
    "accent": "#FBBF24",
    "badgeBg": "from-amber-400 to-yellow-600",
    "titles": 5,
    "personality": "Experience & Spin Strategist",
    "aiBias": {
      "bat": 1.05,
      "bowl": 1.08,
      "star": 1.06,
      "os": 1.02,
      "aggro": 0.68
    },
    "ground": {
      "name": "M. A. Chidambaram Stadium",
      "city": "Chennai",
      "capacity": "37,505",
      "pace": 58,
      "spin": 88,
      "dew": 60,
      "avg1st": 168,
      "chaseWin": 44,
      "note": "Chepauk grip rewards quality spin & smart cutters."
    },
    "warRoom": {
      "head": {
        "name": "Stephen Fleming",
        "role": "Head Coach",
        "style": "Calm role clarity & all-round depth"
      },
      "bowl": {
        "name": "Eric Simons",
        "role": "Bowling Coach",
        "style": "Spin choke & middle-over control"
      },
      "scout": {
        "name": "Kasi-Scout",
        "role": "Chief Scout",
        "style": "Clutch veterans & multi-skill ARs"
      },
      "mgr": {
        "name": "Super Kings AI",
        "role": "Team Manager AI",
        "style": "Consistent playoff qualification"
      }
    }
  },
  "RCB": {
    "id": "RCB",
    "name": "Royal Challengers Bengaluru",
    "short": "RCB",
    "color": "#DC2626",
    "accent": "#F87171",
    "badgeBg": "from-red-600 to-rose-800",
    "titles": 1,
    "personality": "Star Power Aggressor",
    "aiBias": {
      "bat": 1.15,
      "bowl": 1.02,
      "star": 1.22,
      "os": 1.08,
      "aggro": 0.85
    },
    "ground": {
      "name": "M. Chinnaswamy Stadium",
      "city": "Bengaluru",
      "capacity": "33,677",
      "pace": 76,
      "spin": 52,
      "dew": 82,
      "avg1st": 196,
      "chaseWin": 58,
      "note": "Flat batting paradise with tiny boundaries."
    },
    "warRoom": {
      "head": {
        "name": "Andy Flower",
        "role": "Head Coach",
        "style": "High-SR intent & boundary firepower"
      },
      "bowl": {
        "name": "Omkar Salvi",
        "role": "Bowling Coach",
        "style": "Brave death bowling for small grounds"
      },
      "scout": {
        "name": "M. Rangarajan",
        "role": "Chief Scout",
        "style": "Explosive Indian finishers & pace"
      },
      "mgr": {
        "name": "Bold Strategist AI",
        "role": "Team Manager AI",
        "style": "Marquee bidding & net run-rate surge"
      }
    }
  },
  "KKR": {
    "id": "KKR",
    "name": "Kolkata Knight Riders",
    "short": "KKR",
    "color": "#7C3AED",
    "accent": "#C084FC",
    "badgeBg": "from-purple-600 to-violet-900",
    "titles": 3,
    "personality": "Mystery & Power Specialist",
    "aiBias": {
      "bat": 1.08,
      "bowl": 1.12,
      "star": 1.1,
      "os": 1.08,
      "aggro": 0.78
    },
    "ground": {
      "name": "Eden Gardens",
      "city": "Kolkata",
      "capacity": "67,551",
      "pace": 74,
      "spin": 72,
      "dew": 76,
      "avg1st": 183,
      "chaseWin": 54,
      "note": "Fast outfield, early swing & evening dew."
    },
    "warRoom": {
      "head": {
        "name": "Abhishek Nayar",
        "role": "Head Coach",
        "style": "Aggressive powerplay & spin-hitter core"
      },
      "bowl": {
        "name": "Tim Southee",
        "role": "Bowling Coach",
        "style": "Mystery spin & new-ball swing"
      },
      "scout": {
        "name": "AR Srikkanth",
        "role": "Chief Scout",
        "style": "X-factor hitters & domestic pacers"
      },
      "mgr": {
        "name": "Knight Ops AI",
        "role": "Team Manager AI",
        "style": "Matchup analytics & flexibility"
      }
    }
  },
  "SRH": {
    "id": "SRH",
    "name": "Sunrisers Hyderabad",
    "short": "SRH",
    "color": "#EA580C",
    "accent": "#FB923C",
    "badgeBg": "from-orange-500 to-red-700",
    "titles": 1,
    "personality": "Pace & Firepower Blitz",
    "aiBias": {
      "bat": 1.14,
      "bowl": 1.07,
      "star": 1.12,
      "os": 1.06,
      "aggro": 0.8
    },
    "ground": {
      "name": "Rajiv Gandhi Intl. Stadium",
      "city": "Hyderabad",
      "capacity": "39,952",
      "pace": 75,
      "spin": 65,
      "dew": 74,
      "avg1st": 189,
      "chaseWin": 52,
      "note": "Uppal belter built for 200+ totals & hard lengths."
    },
    "warRoom": {
      "head": {
        "name": "Daniel Vettori",
        "role": "Head Coach",
        "style": "Ultra-attacking top 4 & 220+ blueprint"
      },
      "bowl": {
        "name": "Varun Aaron",
        "role": "Bowling Coach",
        "style": "145+ kph pace & wrist-spin traps"
      },
      "scout": {
        "name": "Muttiah Muralitharan",
        "role": "Chief Scout",
        "style": "Strike bowlers & fearless left-handers"
      },
      "mgr": {
        "name": "Orange Analytics AI",
        "role": "Team Manager AI",
        "style": "Strike-rate & economy differential"
      }
    }
  },
  "GT": {
    "id": "GT",
    "name": "Gujarat Titans",
    "short": "GT",
    "color": "#0F766E",
    "accent": "#2DD4BF",
    "badgeBg": "from-teal-600 to-slate-800",
    "titles": 1,
    "personality": "Value & All-Rounder Sniper",
    "aiBias": {
      "bat": 1.06,
      "bowl": 1.11,
      "star": 1.04,
      "os": 0.98,
      "aggro": 0.7
    },
    "ground": {
      "name": "Narendra Modi Stadium",
      "city": "Ahmedabad",
      "capacity": "135,000",
      "pace": 78,
      "spin": 68,
      "dew": 72,
      "avg1st": 180,
      "chaseWin": 51,
      "note": "Vast outfields & balanced red/black soil tracks."
    },
    "warRoom": {
      "head": {
        "name": "Ashish Nehra",
        "role": "Head Coach",
        "style": "Bowling-led wins & calm finishers"
      },
      "bowl": {
        "name": "Naeem Amin",
        "role": "Bowling Coach",
        "style": "Disciplined lengths & wicket-taking middle"
      },
      "scout": {
        "name": "Parthiv Patel",
        "role": "Chief Scout",
        "style": "Undervalued domestic stars & finishers"
      },
      "mgr": {
        "name": "Titans Quant AI",
        "role": "Team Manager AI",
        "style": "Peak value-per-crore efficiency"
      }
    }
  }
}

RAW_PLAYERS = [
  {
    "id": 1,
    "name": "Virat Kohli",
    "set": "Set 1: Marquee",
    "ovr": 96,
    "bat": 97,
    "bowl": 20,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 268,
      "r": 8730,
      "hs": "113*",
      "sr": 132.4,
      "w": 4,
      "econ": 8.8,
      "best": "1/13"
    }
  },
  {
    "id": 2,
    "name": "Jasprit Bumrah",
    "set": "Set 1: Marquee",
    "ovr": 97,
    "bat": 18,
    "bowl": 98,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 145,
      "r": 69,
      "hs": "16*",
      "sr": 71.9,
      "w": 183,
      "econ": 7.3,
      "best": "5/10"
    }
  },
  {
    "id": 3,
    "name": "Rohit Sharma",
    "set": "Set 1: Marquee",
    "ovr": 92,
    "bat": 93,
    "bowl": 25,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 273,
      "r": 7124,
      "hs": "109*",
      "sr": 131.6,
      "w": 15,
      "econ": 8,
      "best": "4/6"
    }
  },
  {
    "id": 4,
    "name": "Suryakumar Yadav",
    "set": "Set 1: Marquee",
    "ovr": 94,
    "bat": 96,
    "bowl": 15,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 166,
      "r": 4311,
      "hs": "103*",
      "sr": 148.6,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 5,
    "name": "Rashid Khan",
    "set": "Set 1: Marquee",
    "ovr": 95,
    "bat": 64,
    "bowl": 95,
    "role": "BOWL",
    "overseas": True,
    "country": "AFG",
    "basePrice": 200,
    "career": {
      "m": 136,
      "r": 585,
      "hs": "79*",
      "sr": 160.2,
      "w": 170,
      "econ": 6.82,
      "best": "4/24"
    }
  },
  {
    "id": 6,
    "name": "Hardik Pandya",
    "set": "Set 1: Marquee",
    "ovr": 93,
    "bat": 87,
    "bowl": 84,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 151,
      "r": 2749,
      "hs": "91",
      "sr": 146.9,
      "w": 78,
      "econ": 9,
      "best": "5/36"
    }
  },
  {
    "id": 7,
    "name": "Shubman Gill",
    "set": "Set 1: Marquee",
    "ovr": 93,
    "bat": 94,
    "bowl": 15,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 134,
      "r": 4598,
      "hs": "129",
      "sr": 142.1,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 8,
    "name": "Jos Buttler",
    "set": "Set 1: Marquee",
    "ovr": 93,
    "bat": 94,
    "bowl": 10,
    "role": "WK",
    "overseas": True,
    "country": "ENG",
    "basePrice": 200,
    "career": {
      "m": 121,
      "r": 4108,
      "hs": "124",
      "sr": 148.4,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 9,
    "name": "KL Rahul",
    "set": "Set 1: Marquee",
    "ovr": 92,
    "bat": 93,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 159,
      "r": 5815,
      "hs": "152*",
      "sr": 137.8,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 10,
    "name": "Sunil Narine",
    "set": "Set 1: Marquee",
    "ovr": 93,
    "bat": 78,
    "bowl": 94,
    "role": "AR",
    "overseas": True,
    "country": "WI",
    "basePrice": 200,
    "career": {
      "m": 189,
      "r": 1622,
      "hs": "109",
      "sr": 166.1,
      "w": 192,
      "econ": 6.79,
      "best": "5/19"
    }
  },
  {
    "id": 11,
    "name": "Ravindra Jadeja",
    "set": "Set 1: Marquee",
    "ovr": 91,
    "bat": 80,
    "bowl": 88,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 254,
      "r": 3260,
      "hs": "66*",
      "sr": 130.4,
      "w": 170,
      "econ": 7.65,
      "best": "5/16"
    }
  },
  {
    "id": 12,
    "name": "Pat Cummins",
    "set": "Set 1: Marquee",
    "ovr": 91,
    "bat": 66,
    "bowl": 90,
    "role": "BOWL",
    "overseas": True,
    "country": "AUS",
    "basePrice": 200,
    "career": {
      "m": 72,
      "r": 560,
      "hs": "66*",
      "sr": 149.2,
      "w": 79,
      "econ": 8.65,
      "best": "4/34"
    }
  },
  {
    "id": 13,
    "name": "Yashasvi Jaiswal",
    "set": "Set 2: Batters",
    "ovr": 91,
    "bat": 93,
    "bowl": 15,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 67,
      "r": 2166,
      "hs": "124",
      "sr": 151.8,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 14,
    "name": "Shreyas Iyer",
    "set": "Set 2: Batters",
    "ovr": 90,
    "bat": 91,
    "bowl": 15,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 132,
      "r": 3625,
      "hs": "101*",
      "sr": 132.5,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 15,
    "name": "Ruturaj Gaikwad",
    "set": "Set 2: Batters",
    "ovr": 90,
    "bat": 91,
    "bowl": 12,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 80,
      "r": 2880,
      "hs": "108*",
      "sr": 137.4,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 16,
    "name": "Travis Head",
    "set": "Set 2: Batters",
    "ovr": 91,
    "bat": 93,
    "bowl": 48,
    "role": "BAT",
    "overseas": True,
    "country": "AUS",
    "basePrice": 200,
    "career": {
      "m": 39,
      "r": 1146,
      "hs": "102",
      "sr": 174.5,
      "w": 4,
      "econ": 7.9,
      "best": "1/7"
    }
  },
  {
    "id": 17,
    "name": "Sai Sudharsan",
    "set": "Set 2: Batters",
    "ovr": 89,
    "bat": 91,
    "bowl": 10,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 150,
    "career": {
      "m": 42,
      "r": 1756,
      "hs": "103",
      "sr": 144.2,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 18,
    "name": "Tilak Varma",
    "set": "Set 2: Batters",
    "ovr": 88,
    "bat": 90,
    "bowl": 32,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 150,
    "career": {
      "m": 54,
      "r": 1658,
      "hs": "101*",
      "sr": 147.8,
      "w": 1,
      "econ": 7,
      "best": "1/7"
    }
  },
  {
    "id": 19,
    "name": "Rinku Singh",
    "set": "Set 2: Batters",
    "ovr": 87,
    "bat": 89,
    "bowl": 15,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 150,
    "career": {
      "m": 60,
      "r": 1288,
      "hs": "67*",
      "sr": 146.5,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 20,
    "name": "Rajat Patidar",
    "set": "Set 2: Batters",
    "ovr": 87,
    "bat": 89,
    "bowl": 10,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 150,
    "career": {
      "m": 42,
      "r": 1300,
      "hs": "112*",
      "sr": 158.8,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 21,
    "name": "Shivam Dube",
    "set": "Set 2: Batters",
    "ovr": 86,
    "bat": 88,
    "bowl": 52,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 150,
    "career": {
      "m": 79,
      "r": 1860,
      "hs": "95*",
      "sr": 147.9,
      "w": 5,
      "econ": 8.9,
      "best": "2/15"
    }
  },
  {
    "id": 22,
    "name": "Faf du Plessis",
    "set": "Set 2: Batters",
    "ovr": 85,
    "bat": 87,
    "bowl": 12,
    "role": "BAT",
    "overseas": True,
    "country": "SA",
    "basePrice": 150,
    "career": {
      "m": 154,
      "r": 4773,
      "hs": "96",
      "sr": 136.4,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 23,
    "name": "David Miller",
    "set": "Set 2: Batters",
    "ovr": 86,
    "bat": 88,
    "bowl": 10,
    "role": "BAT",
    "overseas": True,
    "country": "SA",
    "basePrice": 150,
    "career": {
      "m": 141,
      "r": 3077,
      "hs": "101*",
      "sr": 139.2,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 24,
    "name": "Jake Fraser-McGurk",
    "set": "Set 2: Batters",
    "ovr": 83,
    "bat": 86,
    "bowl": 10,
    "role": "BAT",
    "overseas": True,
    "country": "AUS",
    "basePrice": 100,
    "career": {
      "m": 21,
      "r": 550,
      "hs": "84",
      "sr": 192.3,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 25,
    "name": "Tristan Stubbs",
    "set": "Set 2: Batters",
    "ovr": 85,
    "bat": 87,
    "bowl": 30,
    "role": "BAT",
    "overseas": True,
    "country": "SA",
    "basePrice": 100,
    "career": {
      "m": 32,
      "r": 810,
      "hs": "71*",
      "sr": 168.4,
      "w": 3,
      "econ": 8.5,
      "best": "2/14"
    }
  },
  {
    "id": 26,
    "name": "Shashank Singh",
    "set": "Set 2: Batters",
    "ovr": 83,
    "bat": 85,
    "bowl": 30,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 39,
      "r": 785,
      "hs": "68*",
      "sr": 162.1,
      "w": 1,
      "econ": 9,
      "best": "1/10"
    }
  },
  {
    "id": 27,
    "name": "Devdutt Padikkal",
    "set": "Set 2: Batters",
    "ovr": 81,
    "bat": 83,
    "bowl": 10,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 78,
      "r": 1995,
      "hs": "101*",
      "sr": 127.8,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 28,
    "name": "Ajinkya Rahane",
    "set": "Set 2: Batters",
    "ovr": 82,
    "bat": 84,
    "bowl": 10,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 199,
      "r": 5099,
      "hs": "105*",
      "sr": 124.9,
      "w": 1,
      "econ": 5,
      "best": "1/5"
    }
  },
  {
    "id": 29,
    "name": "Shimron Hetmyer",
    "set": "Set 2: Batters",
    "ovr": 84,
    "bat": 86,
    "bowl": 10,
    "role": "BAT",
    "overseas": True,
    "country": "WI",
    "basePrice": 100,
    "career": {
      "m": 86,
      "r": 1580,
      "hs": "75",
      "sr": 153.8,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 30,
    "name": "Vaibhav Sooryavanshi",
    "set": "Set 2: Batters",
    "ovr": 84,
    "bat": 87,
    "bowl": 10,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 21,
      "r": 1028,
      "hs": "103",
      "sr": 204.5,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 31,
    "name": "Tim David",
    "set": "Set 2: Batters",
    "ovr": 84,
    "bat": 87,
    "bowl": 20,
    "role": "BAT",
    "overseas": True,
    "country": "AUS",
    "basePrice": 100,
    "career": {
      "m": 52,
      "r": 940,
      "hs": "50*",
      "sr": 171.2,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 32,
    "name": "Angkrish Raghuvanshi",
    "set": "Set 2: Batters",
    "ovr": 79,
    "bat": 82,
    "bowl": 10,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 24,
      "r": 580,
      "hs": "64",
      "sr": 148,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 33,
    "name": "Rishabh Pant",
    "set": "Set 3: Keepers",
    "ovr": 91,
    "bat": 92,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 125,
      "r": 3690,
      "hs": "128*",
      "sr": 148.9,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 34,
    "name": "Sanju Samson",
    "set": "Set 3: Keepers",
    "ovr": 90,
    "bat": 91,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 178,
      "r": 4710,
      "hs": "119",
      "sr": 141.2,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 35,
    "name": "Heinrich Klaasen",
    "set": "Set 3: Keepers",
    "ovr": 92,
    "bat": 95,
    "bowl": 10,
    "role": "WK",
    "overseas": True,
    "country": "SA",
    "basePrice": 200,
    "career": {
      "m": 50,
      "r": 1617,
      "hs": "104",
      "sr": 171.4,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 36,
    "name": "Nicholas Pooran",
    "set": "Set 3: Keepers",
    "ovr": 90,
    "bat": 92,
    "bowl": 10,
    "role": "WK",
    "overseas": True,
    "country": "WI",
    "basePrice": 200,
    "career": {
      "m": 90,
      "r": 2295,
      "hs": "87*",
      "sr": 165.6,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 37,
    "name": "Ishan Kishan",
    "set": "Set 3: Keepers",
    "ovr": 87,
    "bat": 89,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 150,
    "career": {
      "m": 119,
      "r": 3246,
      "hs": "106*",
      "sr": 138.9,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 38,
    "name": "MS Dhoni",
    "set": "Set 3: Keepers",
    "ovr": 85,
    "bat": 84,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 150,
    "career": {
      "m": 278,
      "r": 5439,
      "hs": "84*",
      "sr": 137.8,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 39,
    "name": "Phil Salt",
    "set": "Set 3: Keepers",
    "ovr": 88,
    "bat": 90,
    "bowl": 10,
    "role": "WK",
    "overseas": True,
    "country": "ENG",
    "basePrice": 150,
    "career": {
      "m": 36,
      "r": 1120,
      "hs": "89*",
      "sr": 175.4,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 40,
    "name": "Quinton de Kock",
    "set": "Set 3: Keepers",
    "ovr": 86,
    "bat": 88,
    "bowl": 10,
    "role": "WK",
    "overseas": True,
    "country": "SA",
    "basePrice": 150,
    "career": {
      "m": 118,
      "r": 3560,
      "hs": "140*",
      "sr": 135.7,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 41,
    "name": "Dhruv Jurel",
    "set": "Set 3: Keepers",
    "ovr": 84,
    "bat": 86,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 42,
      "r": 862,
      "hs": "70*",
      "sr": 152.3,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 42,
    "name": "Jitesh Sharma",
    "set": "Set 3: Keepers",
    "ovr": 82,
    "bat": 84,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 54,
      "r": 1040,
      "hs": "58*",
      "sr": 154.6,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 43,
    "name": "Prabhsimran Singh",
    "set": "Set 3: Keepers",
    "ovr": 83,
    "bat": 85,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 48,
      "r": 1266,
      "hs": "103",
      "sr": 151.2,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 44,
    "name": "Ryan Rickelton",
    "set": "Set 3: Keepers",
    "ovr": 84,
    "bat": 86,
    "bowl": 10,
    "role": "WK",
    "overseas": True,
    "country": "SA",
    "basePrice": 100,
    "career": {
      "m": 24,
      "r": 780,
      "hs": "123*",
      "sr": 162.5,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 45,
    "name": "Josh Inglis",
    "set": "Set 3: Keepers",
    "ovr": 82,
    "bat": 84,
    "bowl": 10,
    "role": "WK",
    "overseas": True,
    "country": "AUS",
    "basePrice": 100,
    "career": {
      "m": 18,
      "r": 520,
      "hs": "72",
      "sr": 158.4,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 46,
    "name": "Abishek Porel",
    "set": "Set 3: Keepers",
    "ovr": 79,
    "bat": 81,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 32,
      "r": 690,
      "hs": "65",
      "sr": 149.8,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 47,
    "name": "Andre Russell",
    "set": "Set 4: All-Rounders",
    "ovr": 91,
    "bat": 89,
    "bowl": 82,
    "role": "AR",
    "overseas": True,
    "country": "WI",
    "basePrice": 200,
    "career": {
      "m": 138,
      "r": 2685,
      "hs": "88*",
      "sr": 174.9,
      "w": 122,
      "econ": 9.25,
      "best": "5/15"
    }
  },
  {
    "id": 48,
    "name": "Abhishek Sharma",
    "set": "Set 4: All-Rounders",
    "ovr": 90,
    "bat": 92,
    "bowl": 64,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 78,
      "r": 2050,
      "hs": "135*",
      "sr": 169.5,
      "w": 13,
      "econ": 8.6,
      "best": "2/4"
    }
  },
  {
    "id": 49,
    "name": "Axar Patel",
    "set": "Set 4: All-Rounders",
    "ovr": 90,
    "bat": 78,
    "bowl": 88,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 164,
      "r": 1890,
      "hs": "66",
      "sr": 133.6,
      "w": 135,
      "econ": 7.45,
      "best": "4/21"
    }
  },
  {
    "id": 50,
    "name": "Cameron Green",
    "set": "Set 4: All-Rounders",
    "ovr": 88,
    "bat": 86,
    "bowl": 81,
    "role": "AR",
    "overseas": True,
    "country": "AUS",
    "basePrice": 200,
    "career": {
      "m": 38,
      "r": 920,
      "hs": "100*",
      "sr": 151.4,
      "w": 24,
      "econ": 8.9,
      "best": "2/12"
    }
  },
  {
    "id": 51,
    "name": "Liam Livingstone",
    "set": "Set 4: All-Rounders",
    "ovr": 86,
    "bat": 86,
    "bowl": 74,
    "role": "AR",
    "overseas": True,
    "country": "ENG",
    "basePrice": 150,
    "career": {
      "m": 49,
      "r": 1150,
      "hs": "94",
      "sr": 160.2,
      "w": 21,
      "econ": 8.8,
      "best": "3/27"
    }
  },
  {
    "id": 52,
    "name": "Marcus Stoinis",
    "set": "Set 4: All-Rounders",
    "ovr": 86,
    "bat": 85,
    "bowl": 76,
    "role": "AR",
    "overseas": True,
    "country": "AUS",
    "basePrice": 150,
    "career": {
      "m": 109,
      "r": 2120,
      "hs": "124*",
      "sr": 144.3,
      "w": 48,
      "econ": 9.4,
      "best": "4/15"
    }
  },
  {
    "id": 53,
    "name": "Glenn Maxwell",
    "set": "Set 4: All-Rounders",
    "ovr": 86,
    "bat": 85,
    "bowl": 77,
    "role": "AR",
    "overseas": True,
    "country": "AUS",
    "basePrice": 150,
    "career": {
      "m": 142,
      "r": 2890,
      "hs": "95",
      "sr": 156.4,
      "w": 41,
      "econ": 8.2,
      "best": "2/15"
    }
  },
  {
    "id": 54,
    "name": "Mitchell Marsh",
    "set": "Set 4: All-Rounders",
    "ovr": 88,
    "bat": 89,
    "bowl": 76,
    "role": "AR",
    "overseas": True,
    "country": "AUS",
    "basePrice": 150,
    "career": {
      "m": 58,
      "r": 1410,
      "hs": "111",
      "sr": 146.8,
      "w": 41,
      "econ": 8.6,
      "best": "4/25"
    }
  },
  {
    "id": 55,
    "name": "Sam Curran",
    "set": "Set 4: All-Rounders",
    "ovr": 85,
    "bat": 76,
    "bowl": 84,
    "role": "AR",
    "overseas": True,
    "country": "ENG",
    "basePrice": 150,
    "career": {
      "m": 68,
      "r": 1020,
      "hs": "63*",
      "sr": 136.5,
      "w": 66,
      "econ": 9.1,
      "best": "4/11"
    }
  },
  {
    "id": 56,
    "name": "Venkatesh Iyer",
    "set": "Set 4: All-Rounders",
    "ovr": 85,
    "bat": 86,
    "bowl": 66,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 150,
    "career": {
      "m": 64,
      "r": 1620,
      "hs": "104",
      "sr": 142.8,
      "w": 6,
      "econ": 9.2,
      "best": "2/29"
    }
  },
  {
    "id": 57,
    "name": "Nitish Kumar Reddy",
    "set": "Set 4: All-Rounders",
    "ovr": 85,
    "bat": 84,
    "bowl": 75,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 30,
      "r": 620,
      "hs": "76*",
      "sr": 146.5,
      "w": 12,
      "econ": 9.1,
      "best": "2/17"
    }
  },
  {
    "id": 58,
    "name": "Riyan Parag",
    "set": "Set 4: All-Rounders",
    "ovr": 86,
    "bat": 87,
    "bowl": 72,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 84,
      "r": 1580,
      "hs": "84*",
      "sr": 141.6,
      "w": 12,
      "econ": 8.7,
      "best": "2/10"
    }
  },
  {
    "id": 59,
    "name": "Krunal Pandya",
    "set": "Set 4: All-Rounders",
    "ovr": 83,
    "bat": 72,
    "bowl": 83,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 141,
      "r": 1790,
      "hs": "86",
      "sr": 132.4,
      "w": 91,
      "econ": 7.42,
      "best": "4/15"
    }
  },
  {
    "id": 60,
    "name": "Washington Sundar",
    "set": "Set 4: All-Rounders",
    "ovr": 82,
    "bat": 72,
    "bowl": 82,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 68,
      "r": 495,
      "hs": "40",
      "sr": 121,
      "w": 46,
      "econ": 7.62,
      "best": "3/16"
    }
  },
  {
    "id": 61,
    "name": "Marco Jansen",
    "set": "Set 4: All-Rounders",
    "ovr": 85,
    "bat": 68,
    "bowl": 86,
    "role": "AR",
    "overseas": True,
    "country": "SA",
    "basePrice": 100,
    "career": {
      "m": 34,
      "r": 245,
      "hs": "42*",
      "sr": 138,
      "w": 38,
      "econ": 8.7,
      "best": "3/25"
    }
  },
  {
    "id": 62,
    "name": "Will Jacks",
    "set": "Set 4: All-Rounders",
    "ovr": 84,
    "bat": 85,
    "bowl": 71,
    "role": "AR",
    "overseas": True,
    "country": "ENG",
    "basePrice": 100,
    "career": {
      "m": 22,
      "r": 540,
      "hs": "100*",
      "sr": 168,
      "w": 8,
      "econ": 8.4,
      "best": "2/21"
    }
  },
  {
    "id": 63,
    "name": "Rahul Tewatia",
    "set": "Set 4: All-Rounders",
    "ovr": 82,
    "bat": 81,
    "bowl": 72,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 105,
      "r": 1180,
      "hs": "53",
      "sr": 138.8,
      "w": 34,
      "econ": 8.1,
      "best": "3/18"
    }
  },
  {
    "id": 64,
    "name": "Cooper Connolly",
    "set": "Set 4: All-Rounders",
    "ovr": 82,
    "bat": 83,
    "bowl": 73,
    "role": "AR",
    "overseas": True,
    "country": "AUS",
    "basePrice": 50,
    "career": {
      "m": 16,
      "r": 491,
      "hs": "107*",
      "sr": 164.2,
      "w": 7,
      "econ": 8.1,
      "best": "2/19"
    }
  },
  {
    "id": 65,
    "name": "Jason Holder",
    "set": "Set 4: All-Rounders",
    "ovr": 83,
    "bat": 68,
    "bowl": 84,
    "role": "AR",
    "overseas": True,
    "country": "WI",
    "basePrice": 100,
    "career": {
      "m": 58,
      "r": 340,
      "hs": "47*",
      "sr": 129,
      "w": 70,
      "econ": 8.2,
      "best": "4/24"
    }
  },
  {
    "id": 66,
    "name": "Shardul Thakur",
    "set": "Set 4: All-Rounders",
    "ovr": 80,
    "bat": 64,
    "bowl": 80,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 106,
      "r": 340,
      "hs": "68",
      "sr": 138,
      "w": 108,
      "econ": 9.2,
      "best": "4/36"
    }
  },
  {
    "id": 67,
    "name": "Mitchell Starc",
    "set": "Set 5: Pacers",
    "ovr": 91,
    "bat": 42,
    "bowl": 92,
    "role": "BOWL",
    "overseas": True,
    "country": "AUS",
    "basePrice": 200,
    "career": {
      "m": 52,
      "r": 145,
      "hs": "29",
      "sr": 108,
      "w": 68,
      "econ": 8.6,
      "best": "4/15"
    }
  },
  {
    "id": 68,
    "name": "Kagiso Rabada",
    "set": "Set 5: Pacers",
    "ovr": 91,
    "bat": 38,
    "bowl": 92,
    "role": "BOWL",
    "overseas": True,
    "country": "SA",
    "basePrice": 200,
    "career": {
      "m": 94,
      "r": 220,
      "hs": "31*",
      "sr": 104.5,
      "w": 146,
      "econ": 8.35,
      "best": "4/21"
    }
  },
  {
    "id": 69,
    "name": "Arshdeep Singh",
    "set": "Set 5: Pacers",
    "ovr": 90,
    "bat": 25,
    "bowl": 91,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 79,
      "r": 42,
      "hs": "10*",
      "sr": 75,
      "w": 94,
      "econ": 8.8,
      "best": "5/32"
    }
  },
  {
    "id": 70,
    "name": "Mohammed Shami",
    "set": "Set 5: Pacers",
    "ovr": 89,
    "bat": 24,
    "bowl": 90,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 133,
      "r": 115,
      "hs": "21",
      "sr": 103.6,
      "w": 145,
      "econ": 8.67,
      "best": "4/11"
    }
  },
  {
    "id": 71,
    "name": "Mohammed Siraj",
    "set": "Set 5: Pacers",
    "ovr": 88,
    "bat": 24,
    "bowl": 89,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 107,
      "r": 112,
      "hs": "14",
      "sr": 90.2,
      "w": 112,
      "econ": 8.6,
      "best": "4/21"
    }
  },
  {
    "id": 72,
    "name": "Trent Boult",
    "set": "Set 5: Pacers",
    "ovr": 90,
    "bat": 30,
    "bowl": 91,
    "role": "BOWL",
    "overseas": True,
    "country": "NZ",
    "basePrice": 200,
    "career": {
      "m": 118,
      "r": 95,
      "hs": "17*",
      "sr": 98,
      "w": 138,
      "econ": 8.28,
      "best": "4/18"
    }
  },
  {
    "id": 73,
    "name": "Josh Hazlewood",
    "set": "Set 5: Pacers",
    "ovr": 90,
    "bat": 25,
    "bowl": 92,
    "role": "BOWL",
    "overseas": True,
    "country": "AUS",
    "basePrice": 200,
    "career": {
      "m": 42,
      "r": 35,
      "hs": "11*",
      "sr": 85,
      "w": 54,
      "econ": 7.95,
      "best": "4/12"
    }
  },
  {
    "id": 74,
    "name": "Jofra Archer",
    "set": "Set 5: Pacers",
    "ovr": 89,
    "bat": 45,
    "bowl": 90,
    "role": "BOWL",
    "overseas": True,
    "country": "ENG",
    "basePrice": 200,
    "career": {
      "m": 54,
      "r": 225,
      "hs": "27*",
      "sr": 148,
      "w": 73,
      "econ": 7.65,
      "best": "3/15"
    }
  },
  {
    "id": 75,
    "name": "Bhuvneshwar Kumar",
    "set": "Set 5: Pacers",
    "ovr": 87,
    "bat": 34,
    "bowl": 88,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 150,
    "career": {
      "m": 190,
      "r": 310,
      "hs": "27",
      "sr": 95,
      "w": 198,
      "econ": 7.56,
      "best": "5/19"
    }
  },
  {
    "id": 76,
    "name": "Matheesha Pathirana",
    "set": "Set 5: Pacers",
    "ovr": 87,
    "bat": 15,
    "bowl": 89,
    "role": "BOWL",
    "overseas": True,
    "country": "SL",
    "basePrice": 150,
    "career": {
      "m": 34,
      "r": 12,
      "hs": "6*",
      "sr": 75,
      "w": 48,
      "econ": 8.15,
      "best": "4/28"
    }
  },
  {
    "id": 77,
    "name": "Harshit Rana",
    "set": "Set 5: Pacers",
    "ovr": 85,
    "bat": 35,
    "bowl": 86,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 34,
      "r": 65,
      "hs": "18",
      "sr": 112,
      "w": 42,
      "econ": 8.9,
      "best": "3/24"
    }
  },
  {
    "id": 78,
    "name": "Prasidh Krishna",
    "set": "Set 5: Pacers",
    "ovr": 85,
    "bat": 18,
    "bowl": 86,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 64,
      "r": 22,
      "hs": "6*",
      "sr": 68,
      "w": 67,
      "econ": 8.75,
      "best": "4/28"
    }
  },
  {
    "id": 79,
    "name": "T Natarajan",
    "set": "Set 5: Pacers",
    "ovr": 84,
    "bat": 15,
    "bowl": 85,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 68,
      "r": 12,
      "hs": "3*",
      "sr": 60,
      "w": 72,
      "econ": 8.85,
      "best": "4/19"
    }
  },
  {
    "id": 80,
    "name": "Khaleel Ahmed",
    "set": "Set 5: Pacers",
    "ovr": 83,
    "bat": 18,
    "bowl": 84,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 70,
      "r": 18,
      "hs": "8",
      "sr": 70,
      "w": 84,
      "econ": 8.72,
      "best": "3/21"
    }
  },
  {
    "id": 81,
    "name": "Avesh Khan",
    "set": "Set 5: Pacers",
    "ovr": 83,
    "bat": 22,
    "bowl": 84,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 75,
      "r": 58,
      "hs": "12",
      "sr": 110,
      "w": 86,
      "econ": 8.95,
      "best": "4/24"
    }
  },
  {
    "id": 82,
    "name": "Mayank Yadav",
    "set": "Set 5: Pacers",
    "ovr": 84,
    "bat": 16,
    "bowl": 86,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 14,
      "r": 12,
      "hs": "5",
      "sr": 80,
      "w": 20,
      "econ": 7.85,
      "best": "3/14"
    }
  },
  {
    "id": 83,
    "name": "Mohsin Khan",
    "set": "Set 5: Pacers",
    "ovr": 83,
    "bat": 25,
    "bowl": 85,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 36,
      "r": 44,
      "hs": "13*",
      "sr": 98,
      "w": 44,
      "econ": 8.14,
      "best": "5/23"
    }
  },
  {
    "id": 84,
    "name": "Deepak Chahar",
    "set": "Set 5: Pacers",
    "ovr": 82,
    "bat": 42,
    "bowl": 83,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 92,
      "r": 128,
      "hs": "39",
      "sr": 134,
      "w": 88,
      "econ": 8.05,
      "best": "4/13"
    }
  },
  {
    "id": 85,
    "name": "Yuzvendra Chahal",
    "set": "Set 6: Spin & Gems",
    "ovr": 90,
    "bat": 18,
    "bowl": 92,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 174,
      "r": 42,
      "hs": "8*",
      "sr": 52,
      "w": 221,
      "econ": 7.82,
      "best": "5/40"
    }
  },
  {
    "id": 86,
    "name": "Kuldeep Yadav",
    "set": "Set 6: Spin & Gems",
    "ovr": 90,
    "bat": 28,
    "bowl": 91,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 200,
    "career": {
      "m": 98,
      "r": 215,
      "hs": "35*",
      "sr": 94,
      "w": 104,
      "econ": 8.1,
      "best": "4/14"
    }
  },
  {
    "id": 87,
    "name": "Varun Chakaravarthy",
    "set": "Set 6: Spin & Gems",
    "ovr": 90,
    "bat": 16,
    "bowl": 91,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 150,
    "career": {
      "m": 84,
      "r": 35,
      "hs": "10*",
      "sr": 70,
      "w": 98,
      "econ": 7.52,
      "best": "5/20"
    }
  },
  {
    "id": 88,
    "name": "Ravi Bishnoi",
    "set": "Set 6: Spin & Gems",
    "ovr": 86,
    "bat": 24,
    "bowl": 87,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 150,
    "career": {
      "m": 78,
      "r": 62,
      "hs": "14*",
      "sr": 88,
      "w": 79,
      "econ": 7.85,
      "best": "3/24"
    }
  },
  {
    "id": 89,
    "name": "Noor Ahmad",
    "set": "Set 6: Spin & Gems",
    "ovr": 86,
    "bat": 26,
    "bowl": 88,
    "role": "BOWL",
    "overseas": True,
    "country": "AFG",
    "basePrice": 150,
    "career": {
      "m": 38,
      "r": 48,
      "hs": "15",
      "sr": 92,
      "w": 46,
      "econ": 8.05,
      "best": "4/18"
    }
  },
  {
    "id": 90,
    "name": "Wanindu Hasaranga",
    "set": "Set 6: Spin & Gems",
    "ovr": 85,
    "bat": 56,
    "bowl": 86,
    "role": "AR",
    "overseas": True,
    "country": "SL",
    "basePrice": 150,
    "career": {
      "m": 36,
      "r": 195,
      "hs": "34",
      "sr": 124,
      "w": 46,
      "econ": 8.15,
      "best": "5/18"
    }
  },
  {
    "id": 91,
    "name": "Ravichandran Ashwin",
    "set": "Set 6: Spin & Gems",
    "ovr": 84,
    "bat": 52,
    "bowl": 85,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 150,
    "career": {
      "m": 221,
      "r": 810,
      "hs": "50",
      "sr": 118.4,
      "w": 186,
      "econ": 7.12,
      "best": "4/34"
    }
  },
  {
    "id": 92,
    "name": "Sai Kishore",
    "set": "Set 6: Spin & Gems",
    "ovr": 82,
    "bat": 34,
    "bowl": 84,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 22,
      "r": 38,
      "hs": "13*",
      "sr": 115,
      "w": 28,
      "econ": 7.75,
      "best": "4/33"
    }
  },
  {
    "id": 93,
    "name": "Harpreet Brar",
    "set": "Set 6: Spin & Gems",
    "ovr": 81,
    "bat": 52,
    "bowl": 82,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 52,
      "r": 245,
      "hs": "30*",
      "sr": 126,
      "w": 42,
      "econ": 7.65,
      "best": "4/19"
    }
  },
  {
    "id": 94,
    "name": "Suyash Sharma",
    "set": "Set 6: Spin & Gems",
    "ovr": 79,
    "bat": 15,
    "bowl": 81,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 24,
      "r": 10,
      "hs": "5",
      "sr": 66,
      "w": 24,
      "econ": 8.25,
      "best": "3/30"
    }
  },
  {
    "id": 95,
    "name": "Nehal Wadhera",
    "set": "Set 6: Spin & Gems",
    "ovr": 80,
    "bat": 82,
    "bowl": 20,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 32,
      "r": 640,
      "hs": "64",
      "sr": 145.2,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 96,
    "name": "Naman Dhir",
    "set": "Set 6: Spin & Gems",
    "ovr": 80,
    "bat": 82,
    "bowl": 55,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 22,
      "r": 440,
      "hs": "62*",
      "sr": 171.5,
      "w": 3,
      "econ": 8.9,
      "best": "1/14"
    }
  },
  {
    "id": 97,
    "name": "Priyansh Arya",
    "set": "Set 6: Spin & Gems",
    "ovr": 81,
    "bat": 84,
    "bowl": 15,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 18,
      "r": 540,
      "hs": "103",
      "sr": 178.4,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 98,
    "name": "Anshul Kamboj",
    "set": "Set 6: Spin & Gems",
    "ovr": 80,
    "bat": 42,
    "bowl": 82,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 19,
      "r": 78,
      "hs": "24*",
      "sr": 132,
      "w": 26,
      "econ": 8.3,
      "best": "3/21"
    }
  },
  {
    "id": 99,
    "name": "Ashutosh Sharma",
    "set": "Set 6: Spin & Gems",
    "ovr": 80,
    "bat": 83,
    "bowl": 12,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 24,
      "r": 485,
      "hs": "66*",
      "sr": 169.8,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 100,
    "name": "Prashant Veer",
    "set": "Set 6: Spin & Gems",
    "ovr": 79,
    "bat": 78,
    "bowl": 72,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 15,
      "r": 340,
      "hs": "58*",
      "sr": 156,
      "w": 11,
      "econ": 8.1,
      "best": "2/22"
    }
  },
  {
    "id": 101,
    "name": "Nitish Rana",
    "set": "Set 2: Batters",
    "ovr": 82,
    "bat": 84,
    "bowl": 45,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 112,
      "r": 2740,
      "hs": "87",
      "sr": 135.4,
      "w": 10,
      "econ": 8.1,
      "best": "2/11"
    }
  },
  {
    "id": 102,
    "name": "Rahul Tripathi",
    "set": "Set 2: Batters",
    "ovr": 81,
    "bat": 83,
    "bowl": 10,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 98,
      "r": 2310,
      "hs": "93",
      "sr": 139.2,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 103,
    "name": "Manish Pandey",
    "set": "Set 2: Batters",
    "ovr": 79,
    "bat": 81,
    "bowl": 10,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 172,
      "r": 3860,
      "hs": "114*",
      "sr": 121.8,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 104,
    "name": "Mayank Agarwal",
    "set": "Set 2: Batters",
    "ovr": 79,
    "bat": 81,
    "bowl": 10,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 128,
      "r": 2680,
      "hs": "106",
      "sr": 133.1,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 105,
    "name": "Prithvi Shaw",
    "set": "Set 2: Batters",
    "ovr": 80,
    "bat": 83,
    "bowl": 10,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 79,
      "r": 1892,
      "hs": "99",
      "sr": 147.4,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 106,
    "name": "Ayush Badoni",
    "set": "Set 2: Batters",
    "ovr": 80,
    "bat": 82,
    "bowl": 30,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 46,
      "r": 785,
      "hs": "59*",
      "sr": 136.8,
      "w": 2,
      "econ": 8.5,
      "best": "1/9"
    }
  },
  {
    "id": 107,
    "name": "Sameer Rizvi",
    "set": "Set 2: Batters",
    "ovr": 77,
    "bat": 80,
    "bowl": 20,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 16,
      "r": 245,
      "hs": "44",
      "sr": 148,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 108,
    "name": "Rahmanullah Gurbaz",
    "set": "Set 3: Keepers",
    "ovr": 82,
    "bat": 84,
    "bowl": 10,
    "role": "WK",
    "overseas": True,
    "country": "AFG",
    "basePrice": 100,
    "career": {
      "m": 22,
      "r": 495,
      "hs": "81",
      "sr": 138.6,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 109,
    "name": "Anuj Rawat",
    "set": "Set 3: Keepers",
    "ovr": 77,
    "bat": 79,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 28,
      "r": 410,
      "hs": "66",
      "sr": 126.5,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 110,
    "name": "Kumar Kushagra",
    "set": "Set 3: Keepers",
    "ovr": 76,
    "bat": 78,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 12,
      "r": 160,
      "hs": "38",
      "sr": 135,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 111,
    "name": "Robin Minz",
    "set": "Set 3: Keepers",
    "ovr": 77,
    "bat": 80,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 10,
      "r": 195,
      "hs": "46*",
      "sr": 158,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 112,
    "name": "Deepak Hooda",
    "set": "Set 4: All-Rounders",
    "ovr": 79,
    "bat": 79,
    "bowl": 64,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 122,
      "r": 1520,
      "hs": "64",
      "sr": 129.8,
      "w": 12,
      "econ": 8.5,
      "best": "2/16"
    }
  },
  {
    "id": 113,
    "name": "Shahbaz Ahmed",
    "set": "Set 4: All-Rounders",
    "ovr": 80,
    "bat": 72,
    "bowl": 79,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 58,
      "r": 580,
      "hs": "59*",
      "sr": 126.4,
      "w": 28,
      "econ": 8.4,
      "best": "3/7"
    }
  },
  {
    "id": 114,
    "name": "Swapnil Singh",
    "set": "Set 4: All-Rounders",
    "ovr": 78,
    "bat": 68,
    "bowl": 78,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 20,
      "r": 145,
      "hs": "24",
      "sr": 142,
      "w": 16,
      "econ": 8.2,
      "best": "2/19"
    }
  },
  {
    "id": 115,
    "name": "Abdul Samad",
    "set": "Set 4: All-Rounders",
    "ovr": 80,
    "bat": 82,
    "bowl": 45,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 54,
      "r": 680,
      "hs": "44*",
      "sr": 152.8,
      "w": 2,
      "econ": 9,
      "best": "1/12"
    }
  },
  {
    "id": 116,
    "name": "Shahrukh Khan",
    "set": "Set 4: All-Rounders",
    "ovr": 80,
    "bat": 82,
    "bowl": 42,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 48,
      "r": 690,
      "hs": "58",
      "sr": 144.6,
      "w": 1,
      "econ": 8.5,
      "best": "1/7"
    }
  },
  {
    "id": 117,
    "name": "Ramandeep Singh",
    "set": "Set 4: All-Rounders",
    "ovr": 81,
    "bat": 82,
    "bowl": 68,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 28,
      "r": 340,
      "hs": "42*",
      "sr": 174.2,
      "w": 8,
      "econ": 8.7,
      "best": "3/20"
    }
  },
  {
    "id": 118,
    "name": "Azmatullah Omarzai",
    "set": "Set 4: All-Rounders",
    "ovr": 82,
    "bat": 76,
    "bowl": 80,
    "role": "AR",
    "overseas": True,
    "country": "AFG",
    "basePrice": 100,
    "career": {
      "m": 22,
      "r": 280,
      "hs": "41*",
      "sr": 138,
      "w": 19,
      "econ": 8.4,
      "best": "3/24"
    }
  },
  {
    "id": 119,
    "name": "Mukesh Kumar",
    "set": "Set 5: Pacers",
    "ovr": 82,
    "bat": 15,
    "bowl": 84,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 32,
      "r": 18,
      "hs": "6*",
      "sr": 75,
      "w": 38,
      "econ": 9.2,
      "best": "4/33"
    }
  },
  {
    "id": 120,
    "name": "Sandeep Sharma",
    "set": "Set 5: Pacers",
    "ovr": 83,
    "bat": 18,
    "bowl": 85,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 100,
    "career": {
      "m": 132,
      "r": 56,
      "hs": "9",
      "sr": 80,
      "w": 142,
      "econ": 7.88,
      "best": "5/18"
    }
  },
  {
    "id": 121,
    "name": "Tushar Deshpande",
    "set": "Set 5: Pacers",
    "ovr": 82,
    "bat": 18,
    "bowl": 83,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 42,
      "r": 24,
      "hs": "10*",
      "sr": 90,
      "w": 48,
      "econ": 9.1,
      "best": "4/27"
    }
  },
  {
    "id": 122,
    "name": "Akash Deep",
    "set": "Set 5: Pacers",
    "ovr": 80,
    "bat": 28,
    "bowl": 82,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 18,
      "r": 42,
      "hs": "17",
      "sr": 120,
      "w": 18,
      "econ": 9.3,
      "best": "3/45"
    }
  },
  {
    "id": 123,
    "name": "Vaibhav Arora",
    "set": "Set 5: Pacers",
    "ovr": 81,
    "bat": 16,
    "bowl": 83,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 28,
      "r": 14,
      "hs": "6*",
      "sr": 85,
      "w": 32,
      "econ": 8.9,
      "best": "3/27"
    }
  },
  {
    "id": 124,
    "name": "Yash Dayal",
    "set": "Set 5: Pacers",
    "ovr": 82,
    "bat": 18,
    "bowl": 84,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 34,
      "r": 12,
      "hs": "5*",
      "sr": 70,
      "w": 36,
      "econ": 9,
      "best": "3/20"
    }
  },
  {
    "id": 125,
    "name": "Rasikh Salam",
    "set": "Set 5: Pacers",
    "ovr": 81,
    "bat": 22,
    "bowl": 83,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 24,
      "r": 28,
      "hs": "12",
      "sr": 105,
      "w": 28,
      "econ": 8.85,
      "best": "4/24"
    }
  },
  {
    "id": 126,
    "name": "Umesh Yadav",
    "set": "Set 5: Pacers",
    "ovr": 80,
    "bat": 32,
    "bowl": 81,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 148,
      "r": 225,
      "hs": "24*",
      "sr": 102,
      "w": 144,
      "econ": 8.42,
      "best": "4/23"
    }
  },
  {
    "id": 127,
    "name": "Rahul Chahar",
    "set": "Set 6: Spin & Gems",
    "ovr": 81,
    "bat": 28,
    "bowl": 83,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 82,
      "r": 125,
      "hs": "25*",
      "sr": 112,
      "w": 78,
      "econ": 7.72,
      "best": "4/27"
    }
  },
  {
    "id": 128,
    "name": "Mayank Markande",
    "set": "Set 6: Spin & Gems",
    "ovr": 79,
    "bat": 22,
    "bowl": 81,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 42,
      "r": 48,
      "hs": "14*",
      "sr": 98,
      "w": 41,
      "econ": 8.45,
      "best": "4/23"
    }
  },
  {
    "id": 129,
    "name": "Karn Sharma",
    "set": "Set 6: Spin & Gems",
    "ovr": 79,
    "bat": 36,
    "bowl": 80,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 88,
      "r": 355,
      "hs": "39*",
      "sr": 118,
      "w": 78,
      "econ": 7.98,
      "best": "4/16"
    }
  },
  {
    "id": 130,
    "name": "Manav Suthar",
    "set": "Set 6: Spin & Gems",
    "ovr": 78,
    "bat": 38,
    "bowl": 80,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 14,
      "r": 44,
      "hs": "16",
      "sr": 115,
      "w": 16,
      "econ": 7.8,
      "best": "3/21"
    }
  },
  {
    "id": 131,
    "name": "Devon Conway",
    "set": "Set 2: Batters",
    "ovr": 86,
    "bat": 88,
    "bowl": 10,
    "role": "BAT",
    "overseas": True,
    "country": "NZ",
    "basePrice": 150,
    "career": {
      "m": 29,
      "r": 1080,
      "hs": "92*",
      "sr": 141.2,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 132,
    "name": "Rachin Ravindra",
    "set": "Set 4: All-Rounders",
    "ovr": 84,
    "bat": 84,
    "bowl": 72,
    "role": "AR",
    "overseas": True,
    "country": "NZ",
    "basePrice": 150,
    "career": {
      "m": 18,
      "r": 410,
      "hs": "61",
      "sr": 152.4,
      "w": 6,
      "econ": 8.1,
      "best": "2/21"
    }
  },
  {
    "id": 133,
    "name": "Daryl Mitchell",
    "set": "Set 4: All-Rounders",
    "ovr": 83,
    "bat": 84,
    "bowl": 68,
    "role": "AR",
    "overseas": True,
    "country": "NZ",
    "basePrice": 150,
    "career": {
      "m": 17,
      "r": 350,
      "hs": "63",
      "sr": 141.8,
      "w": 3,
      "econ": 8.9,
      "best": "1/18"
    }
  },
  {
    "id": 134,
    "name": "Dewald Brevis",
    "set": "Set 2: Batters",
    "ovr": 81,
    "bat": 84,
    "bowl": 35,
    "role": "BAT",
    "overseas": True,
    "country": "SA",
    "basePrice": 75,
    "career": {
      "m": 18,
      "r": 380,
      "hs": "57",
      "sr": 146.5,
      "w": 1,
      "econ": 8,
      "best": "1/8"
    }
  },
  {
    "id": 135,
    "name": "Harry Brook",
    "set": "Set 2: Batters",
    "ovr": 84,
    "bat": 86,
    "bowl": 15,
    "role": "BAT",
    "overseas": True,
    "country": "ENG",
    "basePrice": 150,
    "career": {
      "m": 16,
      "r": 320,
      "hs": "100*",
      "sr": 138,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 136,
    "name": "Rovman Powell",
    "set": "Set 2: Batters",
    "ovr": 82,
    "bat": 84,
    "bowl": 35,
    "role": "BAT",
    "overseas": True,
    "country": "WI",
    "basePrice": 100,
    "career": {
      "m": 32,
      "r": 495,
      "hs": "67*",
      "sr": 149.5,
      "w": 2,
      "econ": 9.1,
      "best": "1/17"
    }
  },
  {
    "id": 137,
    "name": "Sherfane Rutherford",
    "set": "Set 2: Batters",
    "ovr": 81,
    "bat": 83,
    "bowl": 32,
    "role": "BAT",
    "overseas": True,
    "country": "WI",
    "basePrice": 75,
    "career": {
      "m": 24,
      "r": 390,
      "hs": "52*",
      "sr": 148.2,
      "w": 1,
      "econ": 9,
      "best": "1/14"
    }
  },
  {
    "id": 138,
    "name": "Karun Nair",
    "set": "Set 2: Batters",
    "ovr": 80,
    "bat": 82,
    "bowl": 12,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 82,
      "r": 1680,
      "hs": "89",
      "sr": 132.4,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 139,
    "name": "Sarfaraz Khan",
    "set": "Set 2: Batters",
    "ovr": 79,
    "bat": 82,
    "bowl": 10,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 50,
      "r": 585,
      "hs": "67",
      "sr": 130.6,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 140,
    "name": "Abhinav Manohar",
    "set": "Set 2: Batters",
    "ovr": 79,
    "bat": 82,
    "bowl": 15,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 24,
      "r": 345,
      "hs": "43",
      "sr": 144.8,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 141,
    "name": "Mahipal Lomror",
    "set": "Set 2: Batters",
    "ovr": 79,
    "bat": 81,
    "bowl": 45,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 44,
      "r": 580,
      "hs": "54*",
      "sr": 141.5,
      "w": 1,
      "econ": 8.6,
      "best": "1/12"
    }
  },
  {
    "id": 142,
    "name": "Anmolpreet Singh",
    "set": "Set 2: Batters",
    "ovr": 77,
    "bat": 80,
    "bowl": 10,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 14,
      "r": 215,
      "hs": "44",
      "sr": 134,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 143,
    "name": "Atharva Taide",
    "set": "Set 2: Batters",
    "ovr": 78,
    "bat": 80,
    "bowl": 30,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 15,
      "r": 310,
      "hs": "66",
      "sr": 139.2,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 144,
    "name": "Shaik Rasheed",
    "set": "Set 2: Batters",
    "ovr": 76,
    "bat": 79,
    "bowl": 20,
    "role": "BAT",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 8,
      "r": 145,
      "hs": "42",
      "sr": 136,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 145,
    "name": "Musheer Khan",
    "set": "Set 2: Batters",
    "ovr": 77,
    "bat": 79,
    "bowl": 62,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 6,
      "r": 110,
      "hs": "38",
      "sr": 134,
      "w": 4,
      "econ": 7.9,
      "best": "2/22"
    }
  },
  {
    "id": 146,
    "name": "Jonny Bairstow",
    "set": "Set 3: Keepers",
    "ovr": 85,
    "bat": 87,
    "bowl": 10,
    "role": "WK",
    "overseas": True,
    "country": "ENG",
    "basePrice": 150,
    "career": {
      "m": 54,
      "r": 1620,
      "hs": "114",
      "sr": 144.8,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 147,
    "name": "Shai Hope",
    "set": "Set 3: Keepers",
    "ovr": 81,
    "bat": 83,
    "bowl": 10,
    "role": "WK",
    "overseas": True,
    "country": "WI",
    "basePrice": 75,
    "career": {
      "m": 14,
      "r": 295,
      "hs": "55",
      "sr": 141,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 148,
    "name": "Donovan Ferreira",
    "set": "Set 3: Keepers",
    "ovr": 79,
    "bat": 82,
    "bowl": 30,
    "role": "WK",
    "overseas": True,
    "country": "SA",
    "basePrice": 50,
    "career": {
      "m": 10,
      "r": 165,
      "hs": "44*",
      "sr": 156,
      "w": 1,
      "econ": 8.5,
      "best": "1/11"
    }
  },
  {
    "id": 149,
    "name": "Matthew Wade",
    "set": "Set 3: Keepers",
    "ovr": 79,
    "bat": 81,
    "bowl": 10,
    "role": "WK",
    "overseas": True,
    "country": "AUS",
    "basePrice": 75,
    "career": {
      "m": 18,
      "r": 280,
      "hs": "42",
      "sr": 131.5,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 150,
    "name": "Vishnu Vinod",
    "set": "Set 3: Keepers",
    "ovr": 77,
    "bat": 79,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 12,
      "r": 175,
      "hs": "36",
      "sr": 139,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 151,
    "name": "Narayan Jagadeesan",
    "set": "Set 3: Keepers",
    "ovr": 77,
    "bat": 79,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 16,
      "r": 230,
      "hs": "39*",
      "sr": 124.5,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 152,
    "name": "KS Bharat",
    "set": "Set 3: Keepers",
    "ovr": 77,
    "bat": 78,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 14,
      "r": 220,
      "hs": "78*",
      "sr": 122.8,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 153,
    "name": "Urvil Patel",
    "set": "Set 3: Keepers",
    "ovr": 78,
    "bat": 81,
    "bowl": 10,
    "role": "WK",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 10,
      "r": 210,
      "hs": "52*",
      "sr": 168,
      "w": 0,
      "econ": 0,
      "best": "-"
    }
  },
  {
    "id": 154,
    "name": "Moeen Ali",
    "set": "Set 4: All-Rounders",
    "ovr": 82,
    "bat": 80,
    "bowl": 79,
    "role": "AR",
    "overseas": True,
    "country": "ENG",
    "basePrice": 100,
    "career": {
      "m": 72,
      "r": 1210,
      "hs": "93",
      "sr": 141.6,
      "w": 41,
      "econ": 7.25,
      "best": "4/23"
    }
  },
  {
    "id": 155,
    "name": "Romario Shepherd",
    "set": "Set 4: All-Rounders",
    "ovr": 81,
    "bat": 79,
    "bowl": 78,
    "role": "AR",
    "overseas": True,
    "country": "WI",
    "basePrice": 75,
    "career": {
      "m": 24,
      "r": 245,
      "hs": "39*",
      "sr": 169,
      "w": 18,
      "econ": 9.4,
      "best": "2/22"
    }
  },
  {
    "id": 156,
    "name": "Sikandar Raza",
    "set": "Set 4: All-Rounders",
    "ovr": 81,
    "bat": 78,
    "bowl": 80,
    "role": "AR",
    "overseas": True,
    "country": "ZIM",
    "basePrice": 75,
    "career": {
      "m": 14,
      "r": 225,
      "hs": "57",
      "sr": 138,
      "w": 11,
      "econ": 7.9,
      "best": "2/19"
    }
  },
  {
    "id": 157,
    "name": "Matthew Short",
    "set": "Set 4: All-Rounders",
    "ovr": 80,
    "bat": 81,
    "bowl": 70,
    "role": "AR",
    "overseas": True,
    "country": "AUS",
    "basePrice": 75,
    "career": {
      "m": 12,
      "r": 235,
      "hs": "48",
      "sr": 143,
      "w": 5,
      "econ": 8.2,
      "best": "2/20"
    }
  },
  {
    "id": 158,
    "name": "Vijay Shankar",
    "set": "Set 4: All-Rounders",
    "ovr": 79,
    "bat": 79,
    "bowl": 66,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 74,
      "r": 1160,
      "hs": "63*",
      "sr": 129.4,
      "w": 11,
      "econ": 8.6,
      "best": "2/19"
    }
  },
  {
    "id": 159,
    "name": "Lalit Yadav",
    "set": "Set 4: All-Rounders",
    "ovr": 77,
    "bat": 75,
    "bowl": 74,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 30,
      "r": 340,
      "hs": "48*",
      "sr": 118,
      "w": 14,
      "econ": 8.1,
      "best": "2/11"
    }
  },
  {
    "id": 160,
    "name": "Rishi Dhawan",
    "set": "Set 4: All-Rounders",
    "ovr": 77,
    "bat": 70,
    "bowl": 78,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 42,
      "r": 240,
      "hs": "25*",
      "sr": 115,
      "w": 28,
      "econ": 8.15,
      "best": "2/14"
    }
  },
  {
    "id": 161,
    "name": "Raj Angad Bawa",
    "set": "Set 4: All-Rounders",
    "ovr": 76,
    "bat": 74,
    "bowl": 74,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 10,
      "r": 95,
      "hs": "28",
      "sr": 132,
      "w": 6,
      "econ": 8.7,
      "best": "2/24"
    }
  },
  {
    "id": 162,
    "name": "Nishant Sindhu",
    "set": "Set 4: All-Rounders",
    "ovr": 77,
    "bat": 74,
    "bowl": 76,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 12,
      "r": 135,
      "hs": "34",
      "sr": 135,
      "w": 9,
      "econ": 7.9,
      "best": "2/18"
    }
  },
  {
    "id": 163,
    "name": "Shams Mulani",
    "set": "Set 4: All-Rounders",
    "ovr": 78,
    "bat": 70,
    "bowl": 79,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 14,
      "r": 120,
      "hs": "26*",
      "sr": 131,
      "w": 14,
      "econ": 7.65,
      "best": "3/22"
    }
  },
  {
    "id": 164,
    "name": "Tanush Kotian",
    "set": "Set 4: All-Rounders",
    "ovr": 77,
    "bat": 72,
    "bowl": 77,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 10,
      "r": 110,
      "hs": "31*",
      "sr": 128,
      "w": 10,
      "econ": 7.8,
      "best": "2/17"
    }
  },
  {
    "id": 165,
    "name": "Arshad Khan",
    "set": "Set 4: All-Rounders",
    "ovr": 78,
    "bat": 71,
    "bowl": 79,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 18,
      "r": 165,
      "hs": "58*",
      "sr": 148,
      "w": 14,
      "econ": 9.1,
      "best": "3/34"
    }
  },
  {
    "id": 166,
    "name": "Lockie Ferguson",
    "set": "Set 5: Pacers",
    "ovr": 84,
    "bat": 24,
    "bowl": 86,
    "role": "BOWL",
    "overseas": True,
    "country": "NZ",
    "basePrice": 150,
    "career": {
      "m": 52,
      "r": 78,
      "hs": "24*",
      "sr": 112,
      "w": 54,
      "econ": 8.85,
      "best": "4/28"
    }
  },
  {
    "id": 167,
    "name": "Gerald Coetzee",
    "set": "Set 5: Pacers",
    "ovr": 83,
    "bat": 34,
    "bowl": 85,
    "role": "BOWL",
    "overseas": True,
    "country": "SA",
    "basePrice": 125,
    "career": {
      "m": 18,
      "r": 52,
      "hs": "18",
      "sr": 125,
      "w": 22,
      "econ": 9.3,
      "best": "4/34"
    }
  },
  {
    "id": 168,
    "name": "Nathan Ellis",
    "set": "Set 5: Pacers",
    "ovr": 82,
    "bat": 25,
    "bowl": 84,
    "role": "BOWL",
    "overseas": True,
    "country": "AUS",
    "basePrice": 100,
    "career": {
      "m": 24,
      "r": 34,
      "hs": "12",
      "sr": 105,
      "w": 28,
      "econ": 8.45,
      "best": "4/30"
    }
  },
  {
    "id": 169,
    "name": "Spencer Johnson",
    "set": "Set 5: Pacers",
    "ovr": 81,
    "bat": 20,
    "bowl": 83,
    "role": "BOWL",
    "overseas": True,
    "country": "AUS",
    "basePrice": 75,
    "career": {
      "m": 14,
      "r": 18,
      "hs": "8*",
      "sr": 95,
      "w": 16,
      "econ": 8.95,
      "best": "3/25"
    }
  },
  {
    "id": 170,
    "name": "Anrich Nortje",
    "set": "Set 5: Pacers",
    "ovr": 84,
    "bat": 18,
    "bowl": 86,
    "role": "BOWL",
    "overseas": True,
    "country": "SA",
    "basePrice": 150,
    "career": {
      "m": 54,
      "r": 46,
      "hs": "11*",
      "sr": 98,
      "w": 68,
      "econ": 8.65,
      "best": "3/33"
    }
  },
  {
    "id": 171,
    "name": "Alzarri Joseph",
    "set": "Set 5: Pacers",
    "ovr": 81,
    "bat": 32,
    "bowl": 83,
    "role": "BOWL",
    "overseas": True,
    "country": "WI",
    "basePrice": 100,
    "career": {
      "m": 28,
      "r": 64,
      "hs": "18",
      "sr": 118,
      "w": 29,
      "econ": 9.4,
      "best": "6/12"
    }
  },
  {
    "id": 172,
    "name": "Fazalhaq Farooqi",
    "set": "Set 5: Pacers",
    "ovr": 82,
    "bat": 14,
    "bowl": 84,
    "role": "BOWL",
    "overseas": True,
    "country": "AFG",
    "basePrice": 75,
    "career": {
      "m": 18,
      "r": 10,
      "hs": "4*",
      "sr": 65,
      "w": 22,
      "econ": 8.4,
      "best": "3/26"
    }
  },
  {
    "id": 173,
    "name": "Naveen-ul-Haq",
    "set": "Set 5: Pacers",
    "ovr": 82,
    "bat": 18,
    "bowl": 84,
    "role": "BOWL",
    "overseas": True,
    "country": "AFG",
    "basePrice": 100,
    "career": {
      "m": 24,
      "r": 22,
      "hs": "8",
      "sr": 88,
      "w": 30,
      "econ": 8.75,
      "best": "4/38"
    }
  },
  {
    "id": 174,
    "name": "Nuwan Thushara",
    "set": "Set 5: Pacers",
    "ovr": 81,
    "bat": 14,
    "bowl": 83,
    "role": "BOWL",
    "overseas": True,
    "country": "SL",
    "basePrice": 75,
    "career": {
      "m": 16,
      "r": 12,
      "hs": "5",
      "sr": 75,
      "w": 19,
      "econ": 8.9,
      "best": "4/28"
    }
  },
  {
    "id": 175,
    "name": "Mustafizur Rahman",
    "set": "Set 5: Pacers",
    "ovr": 83,
    "bat": 16,
    "bowl": 85,
    "role": "BOWL",
    "overseas": True,
    "country": "BAN",
    "basePrice": 100,
    "career": {
      "m": 64,
      "r": 24,
      "hs": "8*",
      "sr": 78,
      "w": 69,
      "econ": 8.15,
      "best": "4/29"
    }
  },
  {
    "id": 176,
    "name": "Reece Topley",
    "set": "Set 5: Pacers",
    "ovr": 81,
    "bat": 18,
    "bowl": 83,
    "role": "BOWL",
    "overseas": True,
    "country": "ENG",
    "basePrice": 75,
    "career": {
      "m": 18,
      "r": 16,
      "hs": "7",
      "sr": 84,
      "w": 21,
      "econ": 8.9,
      "best": "3/29"
    }
  },
  {
    "id": 177,
    "name": "Will ORourke",
    "set": "Set 5: Pacers",
    "ovr": 81,
    "bat": 16,
    "bowl": 83,
    "role": "BOWL",
    "overseas": True,
    "country": "NZ",
    "basePrice": 75,
    "career": {
      "m": 12,
      "r": 12,
      "hs": "6*",
      "sr": 80,
      "w": 15,
      "econ": 8.6,
      "best": "3/27"
    }
  },
  {
    "id": 178,
    "name": "Ishant Sharma",
    "set": "Set 5: Pacers",
    "ovr": 80,
    "bat": 18,
    "bowl": 82,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 118,
      "r": 62,
      "hs": "10*",
      "sr": 82,
      "w": 98,
      "econ": 8.24,
      "best": "5/12"
    }
  },
  {
    "id": 179,
    "name": "Navdeep Saini",
    "set": "Set 5: Pacers",
    "ovr": 78,
    "bat": 24,
    "bowl": 80,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 36,
      "r": 42,
      "hs": "14",
      "sr": 96,
      "w": 28,
      "econ": 8.78,
      "best": "2/24"
    }
  },
  {
    "id": 180,
    "name": "Chetan Sakariya",
    "set": "Set 5: Pacers",
    "ovr": 79,
    "bat": 18,
    "bowl": 81,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 24,
      "r": 22,
      "hs": "7",
      "sr": 78,
      "w": 25,
      "econ": 8.45,
      "best": "3/31"
    }
  },
  {
    "id": 181,
    "name": "Mukesh Choudhary",
    "set": "Set 5: Pacers",
    "ovr": 79,
    "bat": 16,
    "bowl": 81,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 20,
      "r": 16,
      "hs": "6",
      "sr": 75,
      "w": 22,
      "econ": 9.05,
      "best": "4/46"
    }
  },
  {
    "id": 182,
    "name": "Simarjeet Singh",
    "set": "Set 5: Pacers",
    "ovr": 78,
    "bat": 18,
    "bowl": 80,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 16,
      "r": 18,
      "hs": "8",
      "sr": 85,
      "w": 16,
      "econ": 8.65,
      "best": "3/26"
    }
  },
  {
    "id": 183,
    "name": "Vyshak Vijaykumar",
    "set": "Set 5: Pacers",
    "ovr": 80,
    "bat": 20,
    "bowl": 82,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 18,
      "r": 24,
      "hs": "11",
      "sr": 95,
      "w": 21,
      "econ": 9.15,
      "best": "3/20"
    }
  },
  {
    "id": 184,
    "name": "Vidwath Kaverappa",
    "set": "Set 5: Pacers",
    "ovr": 78,
    "bat": 16,
    "bowl": 80,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 10,
      "r": 10,
      "hs": "5",
      "sr": 72,
      "w": 12,
      "econ": 8.4,
      "best": "2/22"
    }
  },
  {
    "id": 185,
    "name": "Kartik Tyagi",
    "set": "Set 5: Pacers",
    "ovr": 78,
    "bat": 20,
    "bowl": 80,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 24,
      "r": 28,
      "hs": "12",
      "sr": 92,
      "w": 21,
      "econ": 9.3,
      "best": "3/34"
    }
  },
  {
    "id": 186,
    "name": "Umran Malik",
    "set": "Set 5: Pacers",
    "ovr": 80,
    "bat": 16,
    "bowl": 82,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 75,
    "career": {
      "m": 32,
      "r": 24,
      "hs": "9*",
      "sr": 90,
      "w": 34,
      "econ": 9.45,
      "best": "5/25"
    }
  },
  {
    "id": 187,
    "name": "Kuldeep Sen",
    "set": "Set 5: Pacers",
    "ovr": 79,
    "bat": 16,
    "bowl": 81,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 18,
      "r": 14,
      "hs": "6*",
      "sr": 80,
      "w": 19,
      "econ": 9,
      "best": "4/20"
    }
  },
  {
    "id": 188,
    "name": "Yash Thakur",
    "set": "Set 5: Pacers",
    "ovr": 80,
    "bat": 16,
    "bowl": 82,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 26,
      "r": 18,
      "hs": "7*",
      "sr": 82,
      "w": 30,
      "econ": 9.1,
      "best": "5/30"
    }
  },
  {
    "id": 189,
    "name": "Akash Madhwal",
    "set": "Set 5: Pacers",
    "ovr": 80,
    "bat": 18,
    "bowl": 82,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 22,
      "r": 16,
      "hs": "6",
      "sr": 85,
      "w": 26,
      "econ": 8.95,
      "best": "5/5"
    }
  },
  {
    "id": 190,
    "name": "Shivam Mavi",
    "set": "Set 5: Pacers",
    "ovr": 79,
    "bat": 28,
    "bowl": 81,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 38,
      "r": 72,
      "hs": "22",
      "sr": 108,
      "w": 36,
      "econ": 8.75,
      "best": "4/21"
    }
  },
  {
    "id": 191,
    "name": "Adam Zampa",
    "set": "Set 6: Spin & Gems",
    "ovr": 84,
    "bat": 22,
    "bowl": 86,
    "role": "BOWL",
    "overseas": True,
    "country": "AUS",
    "basePrice": 125,
    "career": {
      "m": 26,
      "r": 24,
      "hs": "8*",
      "sr": 85,
      "w": 34,
      "econ": 7.95,
      "best": "6/19"
    }
  },
  {
    "id": 192,
    "name": "Maheesh Theekshana",
    "set": "Set 6: Spin & Gems",
    "ovr": 83,
    "bat": 24,
    "bowl": 85,
    "role": "BOWL",
    "overseas": True,
    "country": "SL",
    "basePrice": 125,
    "career": {
      "m": 34,
      "r": 32,
      "hs": "11*",
      "sr": 88,
      "w": 36,
      "econ": 7.68,
      "best": "4/33"
    }
  },
  {
    "id": 193,
    "name": "Keshav Maharaj",
    "set": "Set 6: Spin & Gems",
    "ovr": 81,
    "bat": 34,
    "bowl": 83,
    "role": "BOWL",
    "overseas": True,
    "country": "SA",
    "basePrice": 75,
    "career": {
      "m": 12,
      "r": 28,
      "hs": "14",
      "sr": 105,
      "w": 12,
      "econ": 7.75,
      "best": "2/23"
    }
  },
  {
    "id": 194,
    "name": "Mujeeb Ur Rahman",
    "set": "Set 6: Spin & Gems",
    "ovr": 81,
    "bat": 22,
    "bowl": 83,
    "role": "BOWL",
    "overseas": True,
    "country": "AFG",
    "basePrice": 75,
    "career": {
      "m": 24,
      "r": 24,
      "hs": "10",
      "sr": 90,
      "w": 25,
      "econ": 7.95,
      "best": "3/27"
    }
  },
  {
    "id": 195,
    "name": "Akeal Hosein",
    "set": "Set 6: Spin & Gems",
    "ovr": 80,
    "bat": 42,
    "bowl": 82,
    "role": "BOWL",
    "overseas": True,
    "country": "WI",
    "basePrice": 75,
    "career": {
      "m": 12,
      "r": 48,
      "hs": "19*",
      "sr": 122,
      "w": 12,
      "econ": 7.6,
      "best": "2/18"
    }
  },
  {
    "id": 196,
    "name": "Piyush Chawla",
    "set": "Set 6: Spin & Gems",
    "ovr": 80,
    "bat": 38,
    "bowl": 82,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 192,
      "r": 624,
      "hs": "24*",
      "sr": 112,
      "w": 192,
      "econ": 7.96,
      "best": "4/17"
    }
  },
  {
    "id": 197,
    "name": "Amit Mishra",
    "set": "Set 6: Spin & Gems",
    "ovr": 79,
    "bat": 34,
    "bowl": 81,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 162,
      "r": 381,
      "hs": "31",
      "sr": 92,
      "w": 174,
      "econ": 7.38,
      "best": "5/17"
    }
  },
  {
    "id": 198,
    "name": "Shreyas Gopal",
    "set": "Set 6: Spin & Gems",
    "ovr": 79,
    "bat": 42,
    "bowl": 81,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 50,
    "career": {
      "m": 54,
      "r": 195,
      "hs": "24",
      "sr": 108,
      "w": 54,
      "econ": 8.12,
      "best": "4/16"
    }
  },
  {
    "id": 199,
    "name": "Digvesh Rathi",
    "set": "Set 6: Spin & Gems",
    "ovr": 80,
    "bat": 24,
    "bowl": 82,
    "role": "BOWL",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 14,
      "r": 18,
      "hs": "8*",
      "sr": 95,
      "w": 18,
      "econ": 7.65,
      "best": "3/21"
    }
  },
  {
    "id": 200,
    "name": "Vipraj Nigam",
    "set": "Set 6: Spin & Gems",
    "ovr": 79,
    "bat": 66,
    "bowl": 80,
    "role": "AR",
    "overseas": False,
    "country": "IND",
    "basePrice": 30,
    "career": {
      "m": 14,
      "r": 165,
      "hs": "39",
      "sr": 158,
      "w": 14,
      "econ": 8.15,
      "best": "2/18"
    }
  }
]
