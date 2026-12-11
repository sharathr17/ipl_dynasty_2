import html
import json
from typing import Dict, List, Optional, Tuple

from .config import SITE_NAME, SITE_URL
from .seed_data import FRANCHISES, RAW_PLAYERS, TEAM_IDS


def _esc(val: str) -> str:
    return html.escape(str(val), quote=True)


def _render_layout(
    *,
    path: str,
    title: str,
    description: str,
    h1: str,
    body_html: str,
    breadcrumbs: Optional[List[Tuple[str, str]]] = None,
    schemas: Optional[List[Dict]] = None,
    noindex: bool = False,
    include_app_js: bool = False,
) -> str:
    canonical = f"{SITE_URL}{path}"
    og_image = f"{SITE_URL}/static/og-image.png"
    og_alt = "IPL Franchise Dynasty Simulator 2: Mega Auction, Live T20 Match Engine, and Multi-Season Career preview"

    schema_list: List[Dict] = list(schemas or [])
    if breadcrumbs:
        schema_list.append({
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": idx + 1,
                    "name": label,
                    "item": f"{SITE_URL}{href}",
                }
                for idx, (label, href) in enumerate(breadcrumbs)
            ],
        })

    schema_tags = "\n  ".join(
        f'<script type="application/ld+json">{json.dumps(s, separators=(",", ":"))}</script>'
        for s in schema_list
    )

    nav_items = [
        ("/", "Home"),
        ("/play", "Play Simulator"),
        ("/teams", "Franchises & Stadiums"),
        ("/rules", "Game Rules"),
        ("/about", "About & Studio"),
    ]
    nav_html = "".join(
        f'<a href="{href}" class="site-link {"active" if path == href else ""}">{_esc(label)}</a>'
        for href, label in nav_items
    )

    bc_html = ""
    if breadcrumbs:
        parts = []
        for idx, (label, href) in enumerate(breadcrumbs):
            if idx == len(breadcrumbs) - 1:
                parts.append(f'<span aria-current="page" class="text-white font-medium">{_esc(label)}</span>')
            else:
                parts.append(f'<a href="{href}">{_esc(label)}</a><span aria-hidden="true">/</span>')
        bc_html = f'<nav aria-label="Breadcrumb" class="breadcrumbs">{"".join(parts)}</nav>'

    robots_meta = '<meta name="robots" content="noindex, follow" />' if noindex else '<meta name="robots" content="index, follow" />'
    app_script = '<script src="/static/app.js" defer></script>' if include_app_js else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{_esc(title)}</title>
  <meta name="description" content="{_esc(description)}" />
  {robots_meta}
  <link rel="canonical" href="{_esc(canonical)}" />
  <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
  <link rel="alternate icon" href="/favicon.ico" />
  <link rel="manifest" href="/manifest.webmanifest" />
  <link rel="apple-touch-icon" href="/static/icon-192.png" />
  <meta name="theme-color" content="#0c0f14" />
  <meta name="mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
  <meta name="apple-mobile-web-app-title" content="IPL Dynasty 2" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="{_esc(SITE_NAME)}" />
  <meta property="og:title" content="{_esc(title)}" />
  <meta property="og:description" content="{_esc(description)}" />
  <meta property="og:url" content="{_esc(canonical)}" />
  <meta property="og:image" content="{_esc(og_image)}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="{_esc(og_alt)}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{_esc(title)}" />
  <meta name="twitter:description" content="{_esc(description)}" />
  <meta name="twitter:image" content="{_esc(og_image)}" />
  <meta name="twitter:image:alt" content="{_esc(og_alt)}" />
  <link rel="stylesheet" href="/static/styles.css" />
  {schema_tags}
</head>
<body class="min-h-screen flex flex-col">
  <header class="site-header">
    <div class="site-nav-inner">
      <a href="/" class="flex items-center gap-2.5">
        <img src="/favicon.svg" alt="IPL Franchise Dynasty Simulator 2 shield logo" width="32" height="32" class="w-8 h-8 shrink-0" />
        <span class="font-bold text-white tracking-tight text-sm sm:text-base">{_esc(SITE_NAME)}</span>
      </a>
      <nav aria-label="Primary Navigation" class="site-links">
        {nav_html}
      </nav>
    </div>
  </header>

  {bc_html}

  <main class="max-w-7xl mx-auto w-full px-4 py-6 flex-1">
    <div class="mb-6">
      <h1 class="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">{_esc(h1)}</h1>
    </div>
    {body_html}
  </main>

  <footer class="site-footer">
    <div class="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-4">
      <div>
        <strong class="text-slate-200">{_esc(SITE_NAME)}</strong> | IPL Dynasty Studio, Bengaluru, Karnataka, India.
      </div>
      <div class="flex flex-wrap gap-4">
        <a href="/play">Launch Game</a>
        <a href="/teams">Franchises</a>
        <a href="/rules">Rules</a>
        <a href="/about">About</a>
        <a href="/terms">Terms of Service</a>
        <a href="/privacy">Privacy Policy</a>
        <a href="/sitemap.xml">Sitemap</a>
        <a href="/robots.txt">Robots</a>
        <a href="/llms.txt">LLMs.txt</a>
      </div>
    </div>
  </footer>
  {app_script}
</body>
</html>"""


def render_home_page() -> str:
    game_schema = {
        "@context": "https://schema.org",
        "@type": "VideoGame",
        "name": SITE_NAME,
        "url": f"{SITE_URL}/",
        "image": f"{SITE_URL}/static/og-image.png",
        "description": "Manage an IPL cricket franchise across Mega Auctions, interactive ball-by-ball T20 matches, playoffs, and unlimited off-season cycles.",
        "genre": ["Sports", "Strategy", "Simulation"],
        "applicationCategory": "GameApplication",
        "operatingSystem": "Web Browser",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"},
    }
    sample_players = sorted(RAW_PLAYERS, key=lambda x: x["ovr"], reverse=True)[:8]
    sample_rows = "".join(
        f"""
        <tr class="border-b border-slate-800/60">
          <td class="py-2 px-2 font-medium text-white">{_esc(p['name'])}</td>
          <td class="py-2 px-2 font-mono text-blue-300">{_esc(p['role'])}</td>
          <td class="py-2 px-2 font-mono font-bold text-white">{p['ovr']}</td>
          <td class="py-2 px-2 font-mono text-slate-300">{p['bat']} / {p['bowl']}</td>
          <td class="py-2 px-2 font-mono text-emerald-400">Rs {p['basePrice']} L</td>
        </tr>
        """
        for p in sample_players
    )

    body = f"""
    <section class="panel p-6 sm:p-8 mb-6">
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
        <div class="lg:col-span-7 space-y-4">
          <p class="text-base text-slate-300">
            Take command of one of six IPL franchises with a <strong>Rs 150 Cr Mega Auction purse</strong>, scout
            <strong>{len(RAW_PLAYERS)} T20 players</strong>, call tactical shots in the live ball-by-ball match center,
            and manage an unlimited multi-season championship dynasty.
          </p>
          <div class="flex flex-wrap gap-3 pt-2">
            <a href="/play" class="btn-primary px-6 py-3 text-sm">Launch Simulator</a>
            <a href="/teams" class="btn-secondary px-5 py-3 text-sm">Explore 6 Franchises</a>
            <a href="/rules" class="btn-secondary px-5 py-3 text-sm">Read Dynasty Rules</a>
          </div>
        </div>
        <div class="lg:col-span-5">
          <img src="/static/og-image.png"
               alt="IPL Franchise Dynasty Simulator 2 preview showing Mega Auction, Live T20 Engine, and 200 players"
               width="1200" height="630"
               class="w-full rounded-lg border border-slate-800 shadow-subtle" style="height:auto;" />
        </div>
      </div>
    </section>

    <section class="grid grid-cols-1 lg:grid-cols-12 gap-6">
      <div class="lg:col-span-7 panel p-6 space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <h2 class="text-lg font-bold text-white">Live Player Pool Preview (Top Marquee Lots)</h2>
          <a href="/play" class="text-xs text-blue-300 font-semibold">Open full 200-player auction</a>
        </div>
        <p class="text-xs text-slate-400">
          Real ratings from the server catalog powering every franchise save. Filter all 200 players inside the simulator.
        </p>
        <div class="overflow-x-auto">
          <table class="w-full text-xs text-left">
            <thead>
              <tr class="border-b border-slate-800 text-slate-400 font-mono uppercase">
                <th class="py-2 px-2">Player</th>
                <th class="py-2 px-2">Role</th>
                <th class="py-2 px-2">OVR</th>
                <th class="py-2 px-2">BAT / BOWL</th>
                <th class="py-2 px-2">Base Price</th>
              </tr>
            </thead>
            <tbody>
              {sample_rows}
            </tbody>
          </table>
        </div>
      </div>

      <div class="lg:col-span-5 panel p-6 space-y-4">
        <h2 class="text-lg font-bold text-white">Core Simulation Systems</h2>
        <div class="space-y-3 text-sm">
          <div class="panel-inner p-3.5">
            <div class="font-bold text-white">War Room Mega &amp; Mini Auctions</div>
            <p class="text-xs text-slate-400 mt-1">
              Dynamic bid increments, 4-coach valuations, AI counter-bidding, Auto-Run ticker, Quick-Draft, and Under-11 Emergency Loan Cover.
            </p>
          </div>
          <div class="panel-inner p-3.5">
            <div class="font-bold text-white">Ball-by-Ball T20 Match Engine</div>
            <p class="text-xs text-slate-400 mt-1">
              Playing XI selection (max 4 overseas), Coin Toss, Tempo &amp; Bowling tactics, Impact Sub, Super Over tie-breakers, and SVG Worm, Manhattan, and Wagon Wheel charts.
            </p>
          </div>
          <div class="panel-inner p-3.5">
            <div class="font-bold text-white">Off-Season &amp; Multi-Season Evolution</div>
            <p class="text-xs text-slate-400 mt-1">
              2:1 Treasury conversion, AI Release Advisor, player swaps and loans, MVP-driven OVR progression, and Hall of Fame tracking.
            </p>
          </div>
        </div>
      </div>
    </section>
    """
    return _render_layout(
        path="/",
        title=f"{SITE_NAME} | T20 Cricket Auction & Franchise Strategy Game",
        description="Play IPL Franchise Dynasty Simulator 2: draft 200 players in a live Mega Auction, manage Playing XI tactics ball-by-ball, and win unlimited IPL seasons.",
        h1="Build Your Championship IPL Cricket Dynasty",
        body_html=body,
        schemas=[game_schema],
    )


def render_play_page() -> str:
    app_schema = {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": SITE_NAME,
        "url": f"{SITE_URL}/play",
        "applicationCategory": "GameApplication",
        "operatingSystem": "All",
    }
    body = """
    <p class="text-sm text-slate-400 mb-4">
      Sign in, create a franchise or continue a saved dynasty, and manage every auction lot, match over, and off-season trade.
      Need a refresher? Check the <a href="/rules" class="text-blue-300 font-medium">Game Rules</a> or <a href="/teams" class="text-blue-300 font-medium">Franchises &amp; Stadiums</a>.
    </p>
    <div id="toast-container" class="fixed top-4 right-4 z-50 flex flex-col gap-2 max-w-sm pointer-events-none"></div>
    <div id="global-loading" class="hidden fixed inset-0 z-40 bg-black/40 items-center justify-center">
      <div class="panel p-5 w-full max-w-sm shadow-subtle space-y-3" aria-busy="true" aria-label="Loading">
        <div class="skeleton skeleton-line w-36"></div>
        <div class="skeleton skeleton-line w-full"></div>
        <div class="skeleton skeleton-line" style="width: 75%;"></div>
      </div>
    </div>
    <div id="app-root" class="min-h-screen flex flex-col">
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div class="lg:col-span-7 skeleton-card space-y-4">
          <div class="skeleton skeleton-line" style="width: 45%; height: 1.5rem;"></div>
          <div class="skeleton skeleton-line w-full"></div>
          <div class="skeleton" style="height: 11rem;"></div>
        </div>
        <div class="lg:col-span-5 skeleton-card space-y-4">
          <div class="skeleton skeleton-line" style="width: 55%; height: 1.5rem;"></div>
          <div class="skeleton" style="height: 5rem;"></div>
          <div class="skeleton" style="height: 5rem;"></div>
        </div>
      </div>
    </div>
    """
    return _render_layout(
        path="/play",
        title=f"Play {SITE_NAME} | Live Auction & T20 Match Simulator",
        description="Launch your IPL Franchise Dynasty Simulator 2 session: sign in or play as guest, bid in the live auction, and simulate T20 matches ball-by-ball.",
        h1="Franchise War Room & Live Simulator",
        body_html=body,
        breadcrumbs=[("Home", "/"), ("Play Simulator", "/play")],
        schemas=[app_schema],
        include_app_js=True,
    )


def render_teams_page() -> str:
    cards = []
    for tid in TEAM_IDS:
        f = FRANCHISES[tid]
        g = f["ground"]
        wr = f["warRoom"]
        cards.append(f"""
        <article class="panel p-5 space-y-3">
          <div class="flex items-center justify-between gap-3">
            <div>
              <h2 class="text-lg font-bold text-white">{_esc(f['name'])} ({_esc(f['short'])})</h2>
              <p class="text-xs text-slate-400">{_esc(f['personality'])} | {f['titles']} Titles</p>
            </div>
            <span class="px-2.5 py-1 rounded text-xs font-mono bg-slate-800 text-amber-300">{_esc(tid)}</span>
          </div>
          <div class="panel-inner p-3 text-xs space-y-1">
            <div class="font-semibold text-slate-200">Home Ground: {_esc(g['name'])}, {_esc(g['city'])}</div>
            <div class="font-mono text-slate-400">Avg 1st Inn: {g['avg1st']} | Chase Win: {g['chaseWin']}% | Pace {g['pace']} / Spin {g['spin']}</div>
            <p class="text-slate-400">{_esc(g['note'])}</p>
          </div>
          <div class="text-xs text-slate-300 space-y-1">
            <div><strong>Head Coach:</strong> {_esc(wr['head']['name'])}: {_esc(wr['head']['style'])}</div>
            <div><strong>Bowling Coach:</strong> {_esc(wr['bowl']['name'])}: {_esc(wr['bowl']['style'])}</div>
            <div><strong>Chief Scout:</strong> {_esc(wr['scout']['name'])}: {_esc(wr['scout']['style'])}</div>
          </div>
        </article>
        """)

    body = f"""
    <p class="text-sm text-slate-300 mb-6">
      Every franchise starts with a Rs 150 Cr Mega Auction purse, Rs 15 Cr Treasury, distinct AI bidding tendencies, and a calibrated home stadium pitch model.
      <a href="/play" class="text-blue-300 font-semibold">Pick your franchise in the simulator</a>.
    </p>
    <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
      {"".join(cards)}
    </div>
    """
    return _render_layout(
        path="/teams",
        title=f"Franchises, Stadiums & War Rooms | {SITE_NAME}",
        description="Compare all 6 IPL franchises, home stadium pace/spin ratings, chase win percentages, and coaching War Rooms in IPL Franchise Dynasty Simulator 2.",
        h1="IPL Franchises, Home Stadiums & War Rooms",
        body_html=body,
        breadcrumbs=[("Home", "/"), ("Franchises & Stadiums", "/teams")],
    )


def render_rules_page() -> str:
    body = """
    <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <section class="panel p-6 space-y-2">
        <h2 class="text-lg font-bold text-white">1. Mega &amp; Mini Auction Rules</h2>
        <p class="text-sm text-slate-300">
          Draft from 200 players across 6 sets within a Rs 150 Cr Mega Purse (up to 22 squad players, max 8 overseas).
          Hard-cap protection reserves Rs 30 L per remaining mandatory slot up to 15 players.
        </p>
        <p class="text-sm text-slate-400">
          If any team finishes below 11 players, the engine automatically assigns Emergency Loan Cover players so all fixtures can proceed.
        </p>
      </section>
      <section class="panel p-6 space-y-2">
        <h2 class="text-lg font-bold text-white">2. Playing XI &amp; Live T20 Engine</h2>
        <p class="text-sm text-slate-300">
          Select 11 players (maximum 4 overseas) before the Coin Toss. Simulate ball-by-ball, over-by-over, or full matches
          with Batting Tempo (Balanced, Blitz, Lockdown), Bowling Plans (Standard, Wicket Hunt, Yorker Lock), and 1 Impact Sub per match.
        </p>
        <p class="text-sm text-slate-400">
          Tied matches trigger an automatic Super Over, and the top 4 league teams advance to Q1, Eliminator, Q2, and Final.
        </p>
      </section>
      <section class="panel p-6 space-y-2">
        <h2 class="text-lg font-bold text-white">3. Off-Season Hub &amp; Season Evolution</h2>
        <p class="text-sm text-slate-300">
          Collect gate receipts, TV rights, win bonuses, playoff prizes, and Cap awards into your Treasury, then convert Treasury to Purse at a 2:1 ratio.
        </p>
        <p class="text-sm text-slate-400">
          Release 1 to 3 players (100% purse refund) using the AI Release Advisor, negotiate swaps or loans, and advance into a +Rs 25 Cr Mini Auction or Rs 150 Cr Mega Reset.
        </p>
      </section>
      <section class="panel p-6 space-y-2">
        <h2 class="text-lg font-bold text-white">4. Ready to Manage?</h2>
        <p class="text-sm text-slate-300">
          Create a persistent manager account or jump straight in with 1-click Guest access. All saves are stored securely in SQLite on the server.
        </p>
        <div class="pt-2">
          <a href="/play" class="btn-primary px-5 py-2.5 text-sm">Start Playing</a>
        </div>
      </section>
    </div>
    """
    return _render_layout(
        path="/rules",
        title=f"Auction, Match & Off-Season Rules | {SITE_NAME}",
        description="Learn the official Mega Auction caps, Emergency Loan Cover, Playing XI overseas limits, Super Over rules, and Off-Season mechanics.",
        h1="Dynasty Simulator Rules & Mechanics",
        body_html=body,
        breadcrumbs=[("Home", "/"), ("Game Rules", "/rules")],
    )


def render_about_page() -> str:
    local_biz_schema = {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": "IPL Dynasty Studio",
        "url": SITE_URL,
        "image": f"{SITE_URL}/static/og-image.png",
        "description": "Independent cricket strategy game studio building IPL Franchise Dynasty Simulator 2.",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Indiranagar 100 Feet Road",
            "addressLocality": "Bengaluru",
            "addressRegion": "Karnataka",
            "postalCode": "560038",
            "addressCountry": "IN",
        },
        "openingHours": "Mo-Fr 09:30-18:30",
        "priceRange": "Free",
    }
    body = f"""
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
      <section class="lg:col-span-7 panel p-6 space-y-3">
        <h2 class="text-lg font-bold text-white">Built for Cricket Tacticians</h2>
        <p class="text-sm text-slate-300">
          IPL Franchise Dynasty Simulator 2 is engineered by <strong>IPL Dynasty Studio</strong> as a server-authoritative T20 franchise simulation.
          Every auction bid, pitch matchup, wagon-wheel shot angle, and off-season contract negotiation runs on a FastAPI and SQLite backend with full state persistence.
        </p>
        <p class="text-sm text-slate-400">
          Explore <a href="/teams" class="text-blue-300 font-medium">Franchises &amp; Stadiums</a>, review the <a href="/rules" class="text-blue-300 font-medium">Game Rules</a>, or open <a href="/play" class="text-blue-300 font-medium">Play Simulator</a>.
        </p>
      </section>
      <aside class="lg:col-span-5 panel p-6 space-y-2 text-sm">
        <h2 class="text-lg font-bold text-white">Studio Details</h2>
        <p class="text-slate-300"><strong>IPL Dynasty Studio</strong></p>
        <p class="text-slate-400">Indiranagar 100 Feet Road, Bengaluru, Karnataka 560038, India</p>
        <p class="text-slate-400">Support Hours: Monday to Friday, 09:30 to 18:30 IST</p>
        <p class="text-slate-400">Canonical Domain: <a href="/" class="text-blue-300">{_esc(SITE_URL)}</a></p>
      </aside>
    </div>
    """
    return _render_layout(
        path="/about",
        title=f"About & Studio | {SITE_NAME}",
        description="About IPL Dynasty Studio in Bengaluru, India and the server-authoritative architecture powering IPL Franchise Dynasty Simulator 2.",
        h1="About IPL Franchise Dynasty Simulator 2",
        body_html=body,
        breadcrumbs=[("Home", "/"), ("About & Studio", "/about")],
        schemas=[local_biz_schema],
    )


def render_terms_page() -> str:
    body = f"""
    <div class="panel p-6 space-y-4 text-sm text-slate-300 max-w-4xl">
      <p class="text-xs font-mono text-slate-400">Effective Date: December 10, 2026 | Domain: {_esc(SITE_URL)}</p>
      <section class="space-y-2">
        <h2 class="text-lg font-bold text-white">1. Acceptance of Terms</h2>
        <p>By accessing or playing { _esc(SITE_NAME) }, you agree to use the simulator for personal, non-commercial entertainment and comply with applicable laws.</p>
      </section>
      <section class="space-y-2">
        <h2 class="text-lg font-bold text-white">2. Accounts &amp; Fair Play</h2>
        <p>You are responsible for keeping your manager credentials secure. Automated abuse, rate-limit bypassing, or attempts to access another user's dynasty data are prohibited.</p>
      </section>
      <section class="space-y-2">
        <h2 class="text-lg font-bold text-white">3. Virtual Currency &amp; Data</h2>
        <p>All auction purses, treasury balances, player contracts, and trophies are virtual game states with no real-world monetary value. Saved dynasties may be deleted by the account owner at any time.</p>
      </section>
      <section class="space-y-2">
        <h2 class="text-lg font-bold text-white">4. Disclaimer</h2>
        <p>The software is provided on an as-is basis without warranty. For questions, review our <a href="/privacy" class="text-blue-300 font-medium">Privacy Policy</a> or <a href="/about" class="text-blue-300 font-medium">About &amp; Studio</a> page.</p>
      </section>
    </div>
    """
    return _render_layout(
        path="/terms",
        title=f"Terms of Service | {SITE_NAME}",
        description="Terms of Service governing account usage, fair play, and virtual game data on IPL Franchise Dynasty Simulator 2.",
        h1="Terms of Service",
        body_html=body,
        breadcrumbs=[("Home", "/"), ("Terms of Service", "/terms")],
    )


def render_privacy_page() -> str:
    body = f"""
    <div class="panel p-6 space-y-4 text-sm text-slate-300 max-w-4xl">
      <p class="text-xs font-mono text-slate-400">Effective Date: December 10, 2026 | Operator: IPL Dynasty Studio</p>
      <section class="space-y-2">
        <h2 class="text-lg font-bold text-white">1. Data We Collect</h2>
        <p>When you register an account, we store your chosen username, email address, and a salted PBKDF2-HMAC-SHA256 password hash. Guest sessions generate a temporary manager identifier.</p>
      </section>
      <section class="space-y-2">
        <h2 class="text-lg font-bold text-white">2. How Data Is Used</h2>
        <p>Your data is used strictly to authenticate your session (via HMAC-SHA256 bearer tokens stored in browser localStorage) and persist your saved dynasties, match scorecards, and Hall of Fame records.</p>
      </section>
      <section class="space-y-2">
        <h2 class="text-lg font-bold text-white">3. Data Retention &amp; Deletion</h2>
        <p>You can delete any saved dynasty directly from the Dynasty Hub, which cascades and removes all associated squads, matches, and Hall of Fame records from the SQLite database.</p>
      </section>
      <section class="space-y-2">
        <h2 class="text-lg font-bold text-white">4. Third-Party Tracking</h2>
        <p>This application uses no third-party advertising trackers or external analytics scripts. See our <a href="/terms" class="text-blue-300 font-medium">Terms of Service</a> for usage rules.</p>
      </section>
    </div>
    """
    return _render_layout(
        path="/privacy",
        title=f"Privacy Policy | {SITE_NAME}",
        description="Privacy Policy explaining how IPL Franchise Dynasty Simulator 2 handles manager accounts, authentication tokens, and saved dynasty data.",
        h1="Privacy Policy",
        body_html=body,
        breadcrumbs=[("Home", "/"), ("Privacy Policy", "/privacy")],
    )


def render_404_page(requested_path: str) -> str:
    body = f"""
    <div class="panel p-8 max-w-xl mx-auto text-center space-y-4">
      <div class="text-3xl font-extrabold font-mono text-amber-400">404</div>
      <p class="text-sm text-slate-300">
        The page <code class="font-mono text-white">{_esc(requested_path)}</code> was hit for six out of the stadium and does not exist.
      </p>
      <div class="flex flex-wrap justify-center gap-3 pt-2">
        <a href="/" class="btn-primary px-5 py-2.5 text-sm">Back to Home</a>
        <a href="/play" class="btn-secondary px-5 py-2.5 text-sm">Launch Simulator</a>
        <a href="/teams" class="btn-secondary px-5 py-2.5 text-sm">View Franchises</a>
      </div>
    </div>
    """
    return _render_layout(
        path="/404",
        title=f"404 Page Not Found | {SITE_NAME}",
        description="The requested page could not be found on IPL Franchise Dynasty Simulator 2.",
        h1="Page Not Found (404)",
        body_html=body,
        breadcrumbs=[("Home", "/"), ("404 Not Found", "/404")],
        noindex=True,
    )
