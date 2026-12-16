#!/usr/bin/env python3
"""Regenerates assets/tryhackme-stats.svg, assets/monkeytype-stats.svg, and assets/duolingo-stats.svg.

Run daily at 08:00 Tunis time (07:00 UTC) by .github/workflows/update-stats.yml:
  - Auto-increments TryHackMe streak (+1/day from 330 on 2026-12-14 -> 331 on 2026-12-15)
    and attempts live TryHackMe fetch if publicly reachable.
  - Pulls live Monkeytype typing speed & test stats from Monkeytype's public API.
  - Auto-increments Duolingo consistency streak (+1/day from 281 on 2026-12-15).
"""
from __future__ import annotations

import base64
import datetime as dt
import json
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
TROPHY_PATH = os.path.join(ASSETS, "media", "trophy-gold.png")

SANS = "'Segoe UI', 'Inter', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

# Anchors (Tunis time = UTC+1)
TUNIS_TZ = dt.timezone(dt.timedelta(hours=1))
THM_BASE_DATE = dt.date(2026, 12, 14)   # 330 on Dec 14 -> 331 on Dec 15
THM_BASE_STREAK = 330
DUO_BASE_DATE = dt.date(2026, 12, 15)   # 281 on Dec 15 -> 282 on Dec 16
DUO_BASE_STREAK = 281

THM_USER = "abdurrahmenneji"
MT_USER = "Abdurrahmen"
CHESS_USER = "kudothemaster"


def b64_uri(path: str, mime: str) -> str:
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode("ascii")


def fetch_json(url: str) -> dict | None:
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (compatible; ProfileStatsUpdater/1.0)"},
        )
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None


def today_tunis() -> dt.date:
    return dt.datetime.now(TUNIS_TZ).date()


def get_thm_stats() -> dict:
    delta = max(0, (today_tunis() - THM_BASE_DATE).days)
    stats = {
        "streak": THM_BASE_STREAK + delta,
        "top_pct": "Top 6%",
        "league": "Platinum",
        "events": "1,533",
        "cap_score": "46",
    }
    live = fetch_json(f"https://tryhackme.com/api/v2/public-profile?username={THM_USER}")
    if isinstance(live, dict):
        data = live.get("data") if isinstance(live.get("data"), dict) else live
        live_streak = data.get("streak") or data.get("highestStreak")
        if isinstance(live_streak, int) and live_streak > stats["streak"]:
            stats["streak"] = live_streak
        top_pct = data.get("topPercentage")
        if isinstance(top_pct, (int, float)) and 0 < top_pct <= 100:
            stats["top_pct"] = f"Top {int(round(top_pct))}%"
    return stats


def get_duo_stats() -> dict:
    delta = max(0, (today_tunis() - DUO_BASE_DATE).days)
    return {
        "streak": DUO_BASE_STREAK + delta,
    }


def get_monkeytype_stats() -> dict:
    stats = {
        "w10_wpm": 134, "w10_acc": 100,
        "t15_wpm": 109, "t15_acc": 100,
        "t30_wpm": 92, "t30_acc": 98,
        "t60_wpm": 83, "t60_acc": 96,
        "completed": 1223,
        "max_streak": 130,
        "time_hm": "4h 48m",
    }
    live = fetch_json(f"https://api.monkeytype.com/users/{MT_USER}/profile")
    if isinstance(live, dict) and isinstance(live.get("data"), dict):
        d = live["data"]
        pb = d.get("personalBests", {})

        def best(mode: str, key: str):
            arr = pb.get(mode, {}).get(key)
            if isinstance(arr, list) and arr:
                top = max(arr, key=lambda x: x.get("wpm", 0))
                return round(top.get("wpm", 0)), round(top.get("acc", 0))
            return None

        for attr, mode, key in [
            ("w10", "words", "10"),
            ("t15", "time", "15"),
            ("t30", "time", "30"),
            ("t60", "time", "60"),
        ]:
            res = best(mode, key)
            if res:
                stats[f"{attr}_wpm"], stats[f"{attr}_acc"] = res
        ts = d.get("typingStats", {})
        if isinstance(ts.get("completedTests"), int):
            stats["completed"] = ts["completedTests"]
        if isinstance(ts.get("timeTyping"), (int, float)):
            secs = int(ts["timeTyping"])
            stats["time_hm"] = f"{secs // 3600}h {(secs % 3600) // 60:02d}m"
        if isinstance(d.get("maxStreak"), int):
            stats["max_streak"] = d["maxStreak"]
    return stats


def build_thm_svg(s: dict) -> str:
    trophy = b64_uri(TROPHY_PATH, "image/png")
    W, H = 560, 210
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">TryHackMe Stats — {THM_USER}</title>
  <desc id="d">TryHackMe {s['streak']}-day streak, {s['top_pct']}, {s['league']} League, Rank #1 Gold League.</desc>
  <style>
    .mono {{ font-family: {MONO}; }}
    .sans {{ font-family: {SANS}; }}
  </style>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#140b29"/>
      <stop offset="1" stop-color="#0d0818"/>
    </linearGradient>
    <linearGradient id="glint" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#a855f7"/>
      <stop offset=".5" stop-color="#38bdf8"/>
      <stop offset="1" stop-color="#f59e0b"/>
    </linearGradient>
    <radialGradient id="goldGlow" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="#f59e0b" stop-opacity=".48"/>
      <stop offset="1" stop-color="#f59e0b" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="purpGlow" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="#a855f7" stop-opacity=".34"/>
      <stop offset="1" stop-color="#a855f7" stop-opacity="0"/>
    </radialGradient>
    <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="url(#bg)" stroke="#3b1d6a" stroke-width="1.2"/>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="none" stroke="url(#glint)" stroke-width="1.5" pathLength="1000" stroke-dasharray="140 860" stroke-linecap="round" filter="url(#glow)">
    <animate attributeName="stroke-dashoffset" values="1000;0" dur="8s" repeatCount="indefinite"/>
  </rect>

  <!-- Header -->
  <circle cx="24" cy="28" r="4" fill="#a855f7" filter="url(#glow)">
    <animate attributeName="opacity" values=".45;1;.45" dur="2.4s" repeatCount="indefinite"/>
  </circle>
  <text x="36" y="32" class="mono" font-size="12" font-weight="700" fill="#c084fc" letter-spacing="1.8">TRYHACKME // {THM_USER.upper()}</text>
  <rect x="444" y="17" width="96" height="20" rx="10" fill="#1e1138" stroke="#3b1d6a"/>
  <circle cx="456" cy="27" r="3" fill="#38bdf8">
    <animate attributeName="opacity" values=".3;1;.3" dur="1.8s" repeatCount="indefinite"/>
  </circle>
  <text x="464" y="30.5" class="mono" font-size="9" font-weight="700" fill="#38bdf8" letter-spacing=".8">SYNC 08:00</text>
  <line x1="20" y1="48" x2="{W-20}" y2="48" stroke="#3b1d6a" stroke-opacity=".6"/>

  <!-- Left: Streak Ring -->
  <g transform="translate(88 112)">
    <circle r="52" fill="url(#purpGlow)"/>
    <circle r="44" fill="none" stroke="#241345" stroke-width="6"/>
    <circle r="44" fill="none" stroke="url(#glint)" stroke-width="6" stroke-dasharray="235 45" stroke-linecap="round" filter="url(#glow)">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="14s" repeatCount="indefinite"/>
    </circle>
    <text y="-2" text-anchor="middle" class="sans" font-size="27" font-weight="800" fill="#f3e8ff">{s['streak']}</text>
    <text y="14" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="#c084fc" letter-spacing="1.6">DAY STREAK</text>
    <text y="27" text-anchor="middle" class="mono" font-size="8" fill="#38bdf8">AUTO-UPDATING</text>
  </g>

  <!-- Middle: Ranking & Platinum League -->
  <line x1="164" y1="66" x2="164" y2="158" stroke="#3b1d6a" stroke-opacity=".55"/>
  <g transform="translate(186 78)">
    <text y="10" class="mono" font-size="10" fill="#a78bfa" letter-spacing="1.5">GLOBAL RANKING</text>
    <text y="34" class="sans" font-size="23" font-weight="800" fill="#38bdf8" filter="url(#glow)">{s['top_pct']}</text>

    <text y="58" class="mono" font-size="10" fill="#a78bfa" letter-spacing="1.5">HIGHEST LEAGUE</text>
    <text y="80" class="sans" font-size="20" font-weight="800" fill="#f3e8ff">{s['league']}</text>
  </g>

  <!-- Right: Gold League #1 with SMIL-animated floating & tilting Trophy + sparkles -->
  <line x1="364" y1="66" x2="364" y2="158" stroke="#3b1d6a" stroke-opacity=".55"/>
  <g transform="translate(460 105)">
    <circle r="48" fill="url(#goldGlow)">
      <animate attributeName="r" values="42;52;42" dur="2.6s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values=".6;1;.6" dur="2.6s" repeatCount="indefinite"/>
    </circle>
    <!-- Twinkling golden sparkles -->
    <circle cx="-36" cy="-28" r="2.2" fill="#fde047" filter="url(#glow)">
      <animate attributeName="opacity" values="0;1;0" dur="1.8s" begin="0s" repeatCount="indefinite"/>
      <animate attributeName="r" values="1;2.8;1" dur="1.8s" begin="0s" repeatCount="indefinite"/>
    </circle>
    <circle cx="38" cy="-22" r="2" fill="#fef08a" filter="url(#glow)">
      <animate attributeName="opacity" values="0;1;0" dur="2.1s" begin="0.7s" repeatCount="indefinite"/>
      <animate attributeName="r" values="1;2.6;1" dur="2.1s" begin="0.7s" repeatCount="indefinite"/>
    </circle>
    <circle cx="32" cy="8" r="1.8" fill="#fbbf24">
      <animate attributeName="opacity" values="0;.95;0" dur="1.9s" begin="1.2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="-34" cy="4" r="1.8" fill="#38bdf8">
      <animate attributeName="opacity" values="0;.9;0" dur="2.3s" begin="0.4s" repeatCount="indefinite"/>
    </circle>
    <!-- Bouncing + gently tilting trophy via SMIL -->
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 2;0 -7;0 2" dur="2.4s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
      <g>
        <animateTransform attributeName="transform" type="rotate" values="-6 0 -12;6 0 -12;-6 0 -12" dur="3.4s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
        <image href="{trophy}" x="-32" y="-44" width="64" height="64"/>
      </g>
    </g>
    <text y="36" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="#fbbf24" letter-spacing="1.2">RANK #1 · GOLD</text>
    <text y="50" text-anchor="middle" class="mono" font-size="9" fill="#a78bfa">LEAGUE CHAMPION</text>
  </g>

  <!-- Footer strip -->
  <line x1="20" y1="173" x2="{W-20}" y2="173" stroke="#3b1d6a" stroke-opacity=".55"/>
  <text x="24" y="194" class="mono" font-size="10" fill="#a78bfa">{s['events']} yearly events · Capability {s['cap_score']}</text>
  <text x="{W-24}" y="194" text-anchor="end" class="mono" font-size="10" fill="#c084fc">tryhackme.com/p/{THM_USER}</text>
</svg>
"""


def build_mt_svg(s: dict) -> str:
    W, H = 560, 146
    cols = [
        ("10 WORDS", s["w10_wpm"], s["w10_acc"], "#c084fc"),
        ("15 SEC", s["t15_wpm"], s["t15_acc"], "#38bdf8"),
        ("30 SEC", s["t30_wpm"], s["t30_acc"], "#a855f7"),
        ("60 SEC", s["t60_wpm"], s["t60_acc"], "#e9d5ff"),
    ]
    cells = []
    for i, (label, wpm, acc, color) in enumerate(cols):
        cx = 74 + i * 136
        bar_w = min(92, max(24, int(wpm / 145 * 92)))
        sep = f'<line x1="{cx-68}" y1="54" x2="{cx-68}" y2="108" stroke="#3b1d6a" stroke-opacity=".5"/>' if i else ""
        cells.append(f"""  {sep}
  <g transform="translate({cx} 65)">
    <text text-anchor="middle" class="mono" font-size="9.5" fill="#a78bfa" letter-spacing="1.4">{label}</text>
    <text y="25" text-anchor="middle" class="sans" font-size="23" font-weight="800" fill="{color}">{wpm}<tspan font-size="10" fill="#a78bfa" font-weight="600"> WPM</tspan></text>
    <rect x="-46" y="33" width="92" height="4" rx="2" fill="#1f123a"/>
    <rect x="-46" y="33" width="{bar_w}" height="4" rx="2" fill="{color}"/>
    <text y="47" text-anchor="middle" class="mono" font-size="9.5" fill="#e9d5ff" opacity=".85">{acc}% acc</text>
  </g>""")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">Monkeytype Speed Stats — {MT_USER}</title>
  <desc id="d">Peak {s['w10_wpm']} WPM (10w), {s['t15_wpm']} WPM (15s, {s['t15_acc']}% acc), {s['completed']} tests completed.</desc>
  <style>
    .mono {{ font-family: {MONO}; }}
    .sans {{ font-family: {SANS}; }}
  </style>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#140b29"/>
      <stop offset="1" stop-color="#0d0818"/>
    </linearGradient>
    <linearGradient id="glint" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#38bdf8"/>
      <stop offset="1" stop-color="#a855f7"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="url(#bg)" stroke="#3b1d6a" stroke-width="1.2"/>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="none" stroke="url(#glint)" stroke-width="1.4" pathLength="1000" stroke-dasharray="110 890" stroke-linecap="round">
    <animate attributeName="stroke-dashoffset" values="1000;0" dur="9s" repeatCount="indefinite"/>
  </rect>
  <circle cx="24" cy="25" r="4" fill="#38bdf8"/>
  <text x="36" y="29" class="mono" font-size="11.5" font-weight="700" fill="#c084fc" letter-spacing="1.8">MONKEYTYPE // TYPING VELOCITY</text>
  <text x="{W-22}" y="29" text-anchor="end" class="mono" font-size="10" fill="#38bdf8" letter-spacing="1">PEAK {s['w10_wpm']} WPM · 100% ACC</text>
  <line x1="20" y1="42" x2="{W-20}" y2="42" stroke="#3b1d6a" stroke-opacity=".55"/>
{''.join(cells)}
  <line x1="20" y1="121" x2="{W-20}" y2="121" stroke="#3b1d6a" stroke-opacity=".5"/>
  <text x="24" y="137" class="mono" font-size="9.5" fill="#a78bfa">{s['completed']:,} tests · {s['max_streak']}-day max streak · {s['time_hm']} typed</text>
  <text x="{W-24}" y="137" text-anchor="end" class="mono" font-size="9.5" fill="#c084fc">monkeytype.com/profile/{MT_USER}</text>
</svg>
"""


def build_duo_svg(s: dict) -> str:
    W, H = 560, 108
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">Duolingo Consistency — {s['streak']}-Day Streak</title>
  <desc id="d">{s['streak']}-day Duolingo streak showcasing daily consistency across languages: Arabic, English C2, French, German.</desc>
  <style>
    .mono {{ font-family: {MONO}; }}
    .sans {{ font-family: {SANS}; }}
  </style>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#140b29"/>
      <stop offset="1" stop-color="#0d0818"/>
    </linearGradient>
    <linearGradient id="glint" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#22c55e"/>
      <stop offset=".5" stop-color="#a855f7"/>
      <stop offset="1" stop-color="#38bdf8"/>
    </linearGradient>
    <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="url(#bg)" stroke="#3b1d6a" stroke-width="1.2"/>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="none" stroke="url(#glint)" stroke-width="1.4" pathLength="1000" stroke-dasharray="110 890" stroke-linecap="round">
    <animate attributeName="stroke-dashoffset" values="1000;0" dur="7.5s" repeatCount="indefinite"/>
  </rect>

  <!-- Animated flame emblem -->
  <g transform="translate(52 54)">
    <circle r="32" fill="#1e1138" stroke="#3b1d6a"/>
    <circle r="32" fill="none" stroke="#22c55e" stroke-width="2" stroke-dasharray="165 36" stroke-linecap="round" filter="url(#glow)">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="12s" repeatCount="indefinite"/>
    </circle>
    <g>
      <animateTransform attributeName="transform" type="scale" values="1;1.08;1" dur="2.2s" repeatCount="indefinite"/>
      <path d="M0 -17 C7 -8 13 -2 13 6 A13 13 0 1 1 -13 6 C-13 -1 -8 -7 -4 -11 C-4 -6 -1 -4 1 -6 C1 -10 -1 -14 0 -17 Z" fill="#f97316"/>
      <path d="M0 -5 C4 0 7 3 7 7 A7 7 0 1 1 -7 7 C-7 3 -4 0 0 -5 Z" fill="#fde047"/>
    </g>
  </g>

  <text x="102" y="34" class="mono" font-size="10.5" font-weight="700" fill="#4ade80" letter-spacing="1.8">DUOLINGO // DAILY CONSISTENCY</text>
  <text x="102" y="64" class="sans" font-size="25" font-weight="800" fill="#f3e8ff">{s['streak']} <tspan font-size="14" fill="#c084fc" font-weight="700">DAY STREAK</tspan></text>
  <text x="102" y="88" class="mono" font-size="10" fill="#a78bfa">Languages: <tspan fill="#e9d5ff">Arabic · English (C2) · French · German</tspan></text>

  <rect x="444" y="20" width="96" height="20" rx="10" fill="#1e1138" stroke="#3b1d6a"/>
  <circle cx="456" cy="30" r="3" fill="#4ade80">
    <animate attributeName="opacity" values=".3;1;.3" dur="1.8s" repeatCount="indefinite"/>
  </circle>
  <text x="464" y="33.5" class="mono" font-size="9" font-weight="700" fill="#4ade80" letter-spacing=".8">SYNC 08:00</text>
  <text x="{W-22}" y="88" text-anchor="end" class="mono" font-size="9.5" fill="#38bdf8">LINKEDIN VERIFIED ↗</text>
</svg>
"""


def get_chess_stats() -> dict:
    # Verified live defaults from api.chess.com on 2026-12-16
    stats = {
        "rapid": 1099, "rapid_best": 1110, "rapid_wins": 410,
        "blitz": 778, "blitz_best": 1037,
        "bullet": 763, "bullet_best": 923,
        "tactics": 1918, "rush": 30,
        "league": "Champion",
        "total_wins": 1037,
    }
    prof = fetch_json(f"https://api.chess.com/pub/player/{CHESS_USER}")
    if isinstance(prof, dict) and isinstance(prof.get("league"), str):
        stats["league"] = prof["league"]
    live = fetch_json(f"https://api.chess.com/pub/player/{CHESS_USER}/stats")
    if isinstance(live, dict):
        def pull(key: str):
            sec = live.get(key, {})
            last = sec.get("last", {}).get("rating")
            best = sec.get("best", {}).get("rating")
            wins = sec.get("record", {}).get("win", 0)
            return last, best, wins

        r_l, r_b, r_w = pull("chess_rapid")
        bz_l, bz_b, bz_w = pull("chess_blitz")
        bu_l, bu_b, bu_w = pull("chess_bullet")
        _, _, d_w = pull("chess_daily")
        if isinstance(r_l, int):
            stats["rapid"] = r_l
        if isinstance(r_b, int):
            stats["rapid_best"] = r_b
        if isinstance(r_w, int):
            stats["rapid_wins"] = r_w
        if isinstance(bz_l, int):
            stats["blitz"] = bz_l
        if isinstance(bz_b, int):
            stats["blitz_best"] = bz_b
        if isinstance(bu_l, int):
            stats["bullet"] = bu_l
        if isinstance(bu_b, int):
            stats["bullet_best"] = bu_b
        total_w = sum(x for x in (r_w, bz_w, bu_w, d_w) if isinstance(x, int))
        if total_w > 0:
            stats["total_wins"] = total_w
        tact = live.get("tactics", {}).get("highest", {}).get("rating")
        if isinstance(tact, int):
            stats["tactics"] = tact
        rush = live.get("puzzle_rush", {}).get("best", {}).get("score")
        if isinstance(rush, int):
            stats["rush"] = rush
    return stats


def build_chess_svg(s: dict) -> str:
    W, H = 840, 148
    cols = [
        ("RAPID", str(s["rapid"]), f"Best {s['rapid_best']}", "#38bdf8"),
        ("PUZZLES", str(s["tactics"]), f"Rush {s['rush']}", "#c084fc"),
        ("BLITZ", str(s["blitz"]), f"Best {s['blitz_best']}", "#a855f7"),
        ("BULLET", str(s["bullet"]), f"Best {s['bullet_best']}", "#f43f5e"),
    ]
    metric_svg = []
    for i, (label, val, sub, color) in enumerate(cols):
        cx = 496 + i * 94
        sep = f'<line x1="{cx-47}" y1="40" x2="{cx-47}" y2="112" stroke="#3b1d6a" stroke-opacity=".5"/>' if i else ""
        metric_svg.append(f"""  {sep}
  <g transform="translate({cx} 54)">
    <text text-anchor="middle" class="mono" font-size="9.5" fill="#a78bfa" letter-spacing="1.4">{label}</text>
    <text y="28" text-anchor="middle" class="sans" font-size="23" font-weight="800" fill="{color}">{val}</text>
    <text y="46" text-anchor="middle" class="mono" font-size="9.5" fill="#e9d5ff" opacity=".8">{sub}</text>
  </g>""")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">Chess.com — {CHESS_USER} — You think you can beat me at chess? Give it a try.</title>
  <desc id="d">Chess.com Champion League player {CHESS_USER}: Rapid {s['rapid']} (best {s['rapid_best']}), Puzzles {s['tactics']}, Blitz {s['blitz']}, Bullet {s['bullet']}.</desc>
  <style>
    .mono {{ font-family: {MONO}; }}
    .sans {{ font-family: {SANS}; }}
  </style>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#140b29"/>
      <stop offset=".5" stop-color="#0d0818"/>
      <stop offset="1" stop-color="#140b29"/>
    </linearGradient>
    <linearGradient id="glint" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#a855f7"/>
      <stop offset=".5" stop-color="#38bdf8"/>
      <stop offset="1" stop-color="#22c55e"/>
    </linearGradient>
    <radialGradient id="knGlow" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="#a855f7" stop-opacity=".38"/>
      <stop offset="1" stop-color="#a855f7" stop-opacity="0"/>
    </radialGradient>
    <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="soft" x="-20%" y="-40%" width="140%" height="180%">
      <feGaussianBlur stdDeviation="1.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="url(#bg)" stroke="#3b1d6a" stroke-width="1.2"/>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="none" stroke="url(#glint)" stroke-width="1.5" pathLength="1000" stroke-dasharray="140 860" stroke-linecap="round" filter="url(#glow)">
    <animate attributeName="stroke-dashoffset" values="1000;0" dur="8s" repeatCount="indefinite"/>
  </rect>

  <!-- Subtle dark purple accent strip on far left -->
  <rect x="1" y="24" width="3.5" height="100" rx="1.7" fill="#a855f7" filter="url(#glow)"/>

  <!-- Animated Chess Knight Emblem -->
  <g transform="translate(52 74)">
    <circle r="36" fill="url(#knGlow)">
      <animate attributeName="r" values="32;40;32" dur="3s" repeatCount="indefinite"/>
    </circle>
    <circle r="29" fill="#1a1033" stroke="#3b1d6a" stroke-width="1.4"/>
    <circle r="29" fill="none" stroke="url(#glint)" stroke-width="1.6" stroke-dasharray="116 66" stroke-linecap="round">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="14s" repeatCount="indefinite"/>
    </circle>
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 1;0 -3;0 1" dur="2.8s" repeatCount="indefinite"/>
      <path d="M-10 15 H11 V11 H9 L8 4 C11 -1 12 -8 7 -13 L6 -16 L2 -13 C-3 -13 -8 -9 -11 -4 L-9 -1 L-4 -2 C-6 2 -8 6 -8 11 H-10 Z" fill="#f3e8ff" stroke="#a855f7" stroke-width="1.1" stroke-linejoin="round"/>
      <circle cx="-3" cy="-7" r="1.4" fill="#38bdf8"/>
    </g>
  </g>

  <!-- Left Text & Challenge CTA -->
  <text x="96" y="34" class="mono" font-size="10" font-weight="700" fill="#38bdf8" letter-spacing="1.4">CHESS.COM // @{CHESS_USER.upper()} · {s['league'].upper()}</text>
  <text x="96" y="64" class="sans" font-size="16" font-weight="800" fill="#f3e8ff" filter="url(#soft)">“You think you can beat me at chess?”</text>
  <text x="96" y="86" class="sans" font-size="13" font-style="italic" fill="#c084fc">Give it a try — {s['total_wins']:,}+ wins on the board.</text>

  <rect x="96" y="102" width="168" height="26" rx="13" fill="#1e1138" stroke="#a855f7" stroke-width="1.2"/>
  <text x="180" y="119" text-anchor="middle" class="mono" font-size="10" font-weight="700" fill="#f3e8ff" letter-spacing="1.4">CHALLENGE ME ↗</text>

  <!-- Vertical separator -->
  <line x1="444" y1="24" x2="444" y2="124" stroke="#3b1d6a" stroke-opacity=".65"/>

  <!-- Live 4-column Ratings -->
{''.join(metric_svg)}

  <text x="{W-20}" y="136" text-anchor="end" class="mono" font-size="9" fill="#a78bfa" opacity=".8">chess.com/member/{CHESS_USER} · live synced 08:00</text>
</svg>
"""


def main() -> None:
    thm = get_thm_stats()
    mt = get_monkeytype_stats()
    duo = get_duo_stats()
    chess = get_chess_stats()
    with open(os.path.join(ASSETS, "tryhackme-stats.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(build_thm_svg(thm))
    with open(os.path.join(ASSETS, "monkeytype-stats.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(build_mt_svg(mt))
    with open(os.path.join(ASSETS, "duolingo-stats.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(build_duo_svg(duo))
    with open(os.path.join(ASSETS, "chess-stats.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(build_chess_svg(chess))
    print(f"Updated TryHackMe (streak={thm['streak']}), Monkeytype (peak={mt['w10_wpm']} WPM), Duolingo (streak={duo['streak']}), Chess (rapid={chess['rapid']}, puzzles={chess['tactics']})")


if __name__ == "__main__":
    main()
