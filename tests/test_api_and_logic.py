import os
import tempfile
import unittest
from pathlib import Path

# Configure isolated temporary database before importing backend modules
_TMP_DIR = tempfile.TemporaryDirectory()
os.environ["DATABASE_PATH"] = str(Path(_TMP_DIR.name) / "test_ipl_dynasty_2.db")
os.environ["SECRET_KEY"] = "test-secret-key-for-qa-suite"
os.environ["RATE_LIMIT_PER_MINUTE"] = "2000"

from fastapi.testclient import TestClient  # noqa: E402
from backend.main import app  # noqa: E402
from backend.database import init_db  # noqa: E402


class TestIPLDynasty2QA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db(os.environ["DATABASE_PATH"])
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        _TMP_DIR.cleanup()

    def _auth_headers(self, token: str):
        return {"Authorization": f"Bearer {token}"}

    def test_01_health_and_catalog(self):
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["playersSeeded"], 200)

        cat = self.client.get("/api/catalog")
        self.assertEqual(cat.status_code, 200)
        data = cat.json()
        self.assertEqual(data["playerCount"], 200)
        self.assertEqual(len(data["teamIds"]), 6)

    def test_02_auth_and_permissions(self):
        # Register User A
        r1 = self.client.post("/api/auth/register", json={
            "username": "CoachAlpha",
            "email": "alpha@example.com",
            "password": "password123",
        })
        self.assertEqual(r1.status_code, 201)
        token_a = r1.json()["token"]

        # Duplicate registration -> 409
        r_dup = self.client.post("/api/auth/register", json={
            "username": "CoachAlpha",
            "email": "alpha@example.com",
            "password": "password123",
        })
        self.assertEqual(r_dup.status_code, 409)

        # Bad password -> 401
        r_bad = self.client.post("/api/auth/login", json={
            "email": "alpha@example.com",
            "password": "wrongpassword",
        })
        self.assertEqual(r_bad.status_code, 401)

        # Valid login
        r_ok = self.client.post("/api/auth/login", json={
            "email": "alpha@example.com",
            "password": "password123",
        })
        self.assertEqual(r_ok.status_code, 200)

        # Guest login (User B)
        r_guest = self.client.post("/api/auth/guest")
        self.assertEqual(r_guest.status_code, 201)
        token_b = r_guest.json()["token"]

        # Create dynasty as User A
        r_dyn = self.client.post(
            "/api/dynasties",
            json={"name": "Alpha MI", "user_team_id": "MI"},
            headers=self._auth_headers(token_a),
        )
        self.assertEqual(r_dyn.status_code, 201)
        dyn_id = r_dyn.json()["dynasty"]["id"]

        # User B cannot access or delete User A's dynasty
        r_forbid = self.client.get(f"/api/dynasties/{dyn_id}", headers=self._auth_headers(token_b))
        self.assertEqual(r_forbid.status_code, 403)
        r_forbid_del = self.client.delete(f"/api/dynasties/{dyn_id}", headers=self._auth_headers(token_b))
        self.assertEqual(r_forbid_del.status_code, 403)

        # Unauthenticated request -> 401
        r_unauth = self.client.get(f"/api/dynasties/{dyn_id}")
        self.assertEqual(r_unauth.status_code, 401)

    def test_03_full_dynasty_lifecycle_auction_match_offseason(self):
        # Guest account
        g = self.client.post("/api/auth/guest").json()
        hdr = self._auth_headers(g["token"])

        # Create dynasty
        dyn = self.client.post("/api/dynasties", json={"name": "QA Dynasty", "user_team_id": "CSK"}, headers=hdr).json()["dynasty"]
        did = dyn["id"]
        self.assertEqual(dyn["phase"], "AUCTION")
        self.assertEqual(dyn["teams"]["CSK"]["purse"], 15000)

        # Place user bid, run AI tick, hammer lot
        b = self.client.post(f"/api/dynasties/{did}/auction/bid", json={"jump_lakhs": 0}, headers=hdr)
        self.assertEqual(b.status_code, 200)
        self.assertIn(b.json()["dynasty"]["auction"]["highBidder"], ["MI", "CSK", "RCB", "KKR", "SRH", "GT"])

        t = self.client.post(f"/api/dynasties/{did}/auction/ai-tick", headers=hdr)
        self.assertEqual(t.status_code, 200)

        h = self.client.post(f"/api/dynasties/{did}/auction/hammer", headers=hdr)
        self.assertEqual(h.status_code, 200)

        # Quick-draft finish + finish auction
        qd = self.client.post(f"/api/dynasties/{did}/auction/quick-draft", headers=hdr)
        self.assertEqual(qd.status_code, 200)
        self.assertTrue(qd.json()["dynasty"]["auction"]["finished"])

        fin = self.client.post(f"/api/dynasties/{did}/auction/finish", headers=hdr)
        self.assertEqual(fin.status_code, 200)
        self.assertEqual(fin.json()["dynasty"]["phase"], "TOURNAMENT")

        # Verify every franchise has >= 11 players (loan cover works)
        players = fin.json()["dynasty"]["players"]
        for tid in ["MI", "CSK", "RCB", "KKR", "SRH", "GT"]:
            sq = [p for p in players if p["team"] == tid]
            self.assertGreaterEqual(len(sq), 11, f"{tid} should have at least 11 players")

        # Initialize Single Round-Robin Tournament
        ti = self.client.post(f"/api/dynasties/{did}/tournament/init", json={"format": "SINGLE"}, headers=hdr)
        self.assertEqual(ti.status_code, 200)
        matches = ti.json()["dynasty"]["matches"]
        self.assertEqual(len(matches), 15)

        # Pick first match involving CSK to test live match flow
        csk_match = next(m for m in matches if m["home"] == "CSK" or m["away"] == "CSK")
        mid = csk_match["id"]

        st = self.client.post(f"/api/dynasties/{did}/matches/{mid}/start", headers=hdr)
        self.assertEqual(st.status_code, 200)
        default_xi = st.json()["liveMatch"]["userXIIds"]
        self.assertEqual(len(default_xi), 11)

        # Invalid XI (<11) -> 422
        bad_xi = self.client.post(f"/api/dynasties/{did}/matches/{mid}/xi", json={"player_ids": default_xi[:10]}, headers=hdr)
        self.assertEqual(bad_xi.status_code, 422)

        # Confirm valid XI
        ok_xi = self.client.post(f"/api/dynasties/{did}/matches/{mid}/xi", json={"player_ids": default_xi}, headers=hdr)
        self.assertEqual(ok_xi.status_code, 200)
        self.assertTrue(ok_xi.json()["liveMatch"]["xiDone"])

        # Coin toss
        tc = self.client.post(f"/api/dynasties/{did}/matches/{mid}/toss-call", json={"call": "HEADS"}, headers=hdr)
        self.assertEqual(tc.status_code, 200)
        if tc.json()["liveMatch"].get("awaitingUserChoice"):
            td = self.client.post(f"/api/dynasties/{did}/matches/{mid}/toss-decision", json={"decision": "BAT"}, headers=hdr)
            self.assertEqual(td.status_code, 200)

        # Simulate 1 ball and then full match
        sb = self.client.post(f"/api/dynasties/{did}/matches/{mid}/step", json={"mode": "BALL"}, headers=hdr)
        self.assertEqual(sb.status_code, 200)
        sm = self.client.post(f"/api/dynasties/{did}/matches/{mid}/step", json={"mode": "MATCH"}, headers=hdr)
        self.assertEqual(sm.status_code, 200)
        self.assertTrue(sm.json()["liveMatch"]["done"])

        # Sim all remaining matches + playoffs
        sa = self.client.post(f"/api/dynasties/{did}/matches/sim-all", headers=hdr)
        self.assertEqual(sa.status_code, 200)
        sa_dyn = sa.json()["dynasty"]
        self.assertIsNotNone(sa_dyn["tournament"]["champion"])
        self.assertEqual(len(sa_dyn["hallOfFame"]), 1)

        # Enter Off-Season
        eo = self.client.post(f"/api/dynasties/{did}/enter-offseason", headers=hdr)
        self.assertEqual(eo.status_code, 200)
        self.assertEqual(eo.json()["dynasty"]["phase"], "OFFSEASON")

        # Run Release Advisor & Convert Treasury
        adv = self.client.post(f"/api/dynasties/{did}/offseason/release-advisor", headers=hdr)
        self.assertEqual(adv.status_code, 200)
        self.assertGreater(len(adv.json()["advisor"]), 0)

        conv = self.client.post(f"/api/dynasties/{did}/offseason/convert-treasury", json={"treasury_lakhs": 200}, headers=hdr)
        self.assertEqual(conv.status_code, 200)
        self.assertEqual(conv.json()["conversion"]["purseGain"], 100)

        # Release 1 recommended player to unlock Mini Auction
        rel_pid = adv.json()["advisor"][0]["player"]["id"]
        rel = self.client.post(f"/api/dynasties/{did}/offseason/release", json={"player_id": rel_pid}, headers=hdr)
        self.assertEqual(rel.status_code, 200)

        # Launch Season 2 Mini Auction
        s2 = self.client.post(f"/api/dynasties/{did}/offseason/launch-auction?mega=false", headers=hdr)
        self.assertEqual(s2.status_code, 200)
        self.assertEqual(s2.json()["dynasty"]["season"], 2)
        self.assertEqual(s2.json()["dynasty"]["phase"], "AUCTION")

        # Delete dynasty cleanly
        dl = self.client.delete(f"/api/dynasties/{did}", headers=hdr)
        self.assertEqual(dl.status_code, 200)
        self.assertTrue(dl.json()["deleted"])



    def test_04_seo_pages_metadata_and_404(self):
        pages = ["/", "/play", "/teams", "/rules", "/about", "/terms", "/privacy"]
        titles = set()
        descs = set()
        for path in pages:
            res = self.client.get(path)
            self.assertEqual(res.status_code, 200, f"Failed GET {path}")
            html_doc = res.text
            self.assertEqual(html_doc.count("<h1"), 1, f"Expected exactly 1 <h1> on {path}")
            self.assertIn(f'rel="canonical" href="https://ipldynasty2.com{path}"', html_doc)
            self.assertIn('property="og:image" content="https://ipldynasty2.com/static/og-image.png"', html_doc)
            self.assertIn('rel="icon" type="image/svg+xml" href="/favicon.svg"', html_doc)
            self.assertNotIn("cdn.tailwindcss.com", html_doc)
            self.assertNotIn("sourceMappingURL", html_doc)
            self.assertNotIn("Vite", html_doc)
            self.assertNotIn("React", html_doc)
            self.assertNotIn("backdrop-blur", html_doc)
            self.assertNotIn("md:grid-cols-3", html_doc)
            self.assertNotIn("—", html_doc)

            # Extract title and meta description to verify uniqueness
            t_start = html_doc.index("<title>") + 7
            t_end = html_doc.index("</title>")
            titles.add(html_doc[t_start:t_end])

            d_marker = '<meta name="description" content="'
            d_start = html_doc.index(d_marker) + len(d_marker)
            d_end = html_doc.index('"', d_start)
            descs.add(html_doc[d_start:d_end])

            if path != "/":
                self.assertIn('aria-label="Breadcrumb"', html_doc)
                self.assertIn("BreadcrumbList", html_doc)

        self.assertEqual(len(titles), len(pages))
        self.assertEqual(len(descs), len(pages))

        # LocalBusiness schema on /about & alt text on /
        about_html = self.client.get("/about").text
        self.assertIn("LocalBusiness", about_html)
        home_html = self.client.get("/").text
        self.assertIn('alt="IPL Franchise Dynasty Simulator 2 preview', home_html)

        # SEO & static assets
        sm = self.client.get("/sitemap.xml")
        self.assertEqual(sm.status_code, 200)
        self.assertIn("https://ipldynasty2.com/play", sm.text)

        rb = self.client.get("/robots.txt")
        self.assertEqual(rb.status_code, 200)
        self.assertIn("Sitemap: https://ipldynasty2.com/sitemap.xml", rb.text)

        for llm_path in ["/llms.txt", "/Ilms.txt"]:
            lr = self.client.get(llm_path)
            self.assertEqual(lr.status_code, 200)
            self.assertIn("IPL Franchise Dynasty Simulator 2", lr.text)

        self.assertEqual(self.client.get("/favicon.svg").status_code, 200)
        self.assertEqual(self.client.get("/favicon.ico").status_code, 200)
        self.assertEqual(self.client.get("/static/og-image.png").status_code, 200)
        self.assertEqual(self.client.get("/static/styles.css").status_code, 200)

        # Custom 404 HTML page vs API JSON 404
        r404 = self.client.get("/does-not-exist-page")
        self.assertEqual(r404.status_code, 404)
        self.assertIn("Page Not Found (404)", r404.text)
        self.assertIn('content="noindex, follow"', r404.text)

        r_api_404 = self.client.get("/api/does-not-exist")
        self.assertEqual(r_api_404.status_code, 404)
        self.assertIn("detail", r_api_404.json())



    def test_05_pwa_and_vercel_deployment_assets(self):
        mf = self.client.get("/manifest.webmanifest")
        self.assertEqual(mf.status_code, 200)
        self.assertEqual(mf.json().get("short_name"), "IPL Dynasty 2")
        sw = self.client.get("/sw.js")
        self.assertEqual(sw.status_code, 200)
        self.assertIn("CACHE_NAME", sw.text)
        self.assertEqual(self.client.get("/static/icon-192.png").status_code, 200)
        self.assertEqual(self.client.get("/static/icon-512.png").status_code, 200)
        from api.index import app as vercel_app
        self.assertIsNotNone(vercel_app)


if __name__ == "__main__":
    unittest.main()
