#!/usr/bin/env python3
"""Regenerates assets/tryhackme-stats.svg and assets/monkeytype-stats.svg.

Run daily by .github/workflows/update-stats.yml:
  - Increments the TryHackMe streak automatically (+1 every UTC day from THM_BASE_DATE)
    and attempts to fetch live TryHackMe rank/streak if publicly reachable.
  - Pulls live Monkeytype typing speed & test stats from Monkeytype's public API.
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

# Anchor: 330 days on 2026-12-15 -> increments +1 automatically every UTC day.
THM_BASE_DATE = dt.date(2026, 12, 15)
THM_BASE_STREAK = 330
THM_USER = "abdurrahmenneji"
MT_USER = "Abdurrahmen"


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


def get_thm_stats() -> dict:
    today = dt.datetime.now(dt.timezone.utc).date()
    delta = max(0, (today - THM_BASE_DATE).days)
    stats = {
        "streak": THM_BASE_STREAK + delta,
        "top_pct": "Top 6%",
        "league": "Platinum",
        "gold_rank": "#1 Gold League",
        "events": "1,533",
        "cap_score": "46",
    }
    # Try live API in case TryHackMe returns public JSON without rate-limiting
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


def get_monkeytype_stats() -> dict:
    # Verified fallback defaults from live API on 2026-12-15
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
    .pulse {{ animation: p 2.8s ease-in-out infinite; }}
    @keyframes p {{ 0%,100% {{ opacity: .55; }} 50% {{ opacity: 1; }} }}
    .float {{ animation: fl 3.2s ease-in-out infinite; }}
    @keyframes fl {{ 0%,100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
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
      <stop offset="0" stop-color="#f59e0b" stop-opacity=".42"/>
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
  <circle cx="24" cy="28" r="4" fill="#a855f7" filter="url(#glow)" class="pulse"/>
  <text x="36" y="32" class="mono" font-size="12" font-weight="700" fill="#c084fc" letter-spacing="1.8">TRYHACKME // {THM_USER.upper()}</text>
  <rect x="458" y="17" width="80" height="20" rx="10" fill="#1e1138" stroke="#3b1d6a"/>
  <circle cx="471" cy="27" r="3" fill="#38bdf8" class="pulse"/>
  <text x="480" y="30.5" class="mono" font-size="9.5" font-weight="700" fill="#38bdf8" letter-spacing="1">DAILY +1</text>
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

  <!-- Right: Gold League #1 with Trophy -->
  <line x1="364" y1="66" x2="364" y2="158" stroke="#3b1d6a" stroke-opacity=".55"/>
  <g transform="translate(460 105)">
    <circle r="46" fill="url(#goldGlow)" class="pulse"/>
    <g class="float">
      <image href="{trophy}" x="-32" y="-44" width="64" height="64"/>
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
    W, H = 560, 152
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
        sep = f'<line x1="{cx-68}" y1="56" x2="{cx-68}" y2="112" stroke="#3b1d6a" stroke-opacity=".5"/>' if i else ""
        cells.append(f"""  {sep}
  <g transform="translate({cx} 68)">
    <text text-anchor="middle" class="mono" font-size="9.5" fill="#a78bfa" letter-spacing="1.4">{label}</text>
    <text y="26" text-anchor="middle" class="sans" font-size="24" font-weight="800" fill="{color}">{wpm}<tspan font-size="10" fill="#a78bfa" font-weight="600"> WPM</tspan></text>
    <rect x="-46" y="34" width="92" height="4" rx="2" fill="#1f123a"/>
    <rect x="-46" y="34" width="{bar_w}" height="4" rx="2" fill="{color}"/>
    <text y="49" text-anchor="middle" class="mono" font-size="9.5" fill="#e9d5ff" opacity=".85">{acc}% acc</text>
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
  <circle cx="24" cy="26" r="4" fill="#38bdf8"/>
  <text x="36" y="30" class="mono" font-size="11.5" font-weight="700" fill="#c084fc" letter-spacing="1.8">MONKEYTYPE // TYPING VELOCITY</text>
  <text x="{W-22}" y="30" text-anchor="end" class="mono" font-size="10" fill="#38bdf8" letter-spacing="1">PEAK {s['w10_wpm']} WPM · 100% ACC</text>
  <line x1="20" y1="44" x2="{W-20}" y2="44" stroke="#3b1d6a" stroke-opacity=".55"/>
{''.join(cells)}
  <line x1="20" y1="126" x2="{W-20}" y2="126" stroke="#3b1d6a" stroke-opacity=".5"/>
  <text x="24" y="143" class="mono" font-size="9.5" fill="#a78bfa">{s['completed']:,} tests · {s['max_streak']}-day max streak · {s['time_hm']} typed</text>
  <text x="{W-24}" y="143" text-anchor="end" class="mono" font-size="9.5" fill="#c084fc">monkeytype.com/profile/{MT_USER}</text>
</svg>
"""


def main() -> None:
    thm = get_thm_stats()
    mt = get_monkeytype_stats()
    with open(os.path.join(ASSETS, "tryhackme-stats.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(build_thm_svg(thm))
    with open(os.path.join(ASSETS, "monkeytype-stats.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(build_mt_svg(mt))
    print(f"Updated TryHackMe (streak={thm['streak']}) & Monkeytype (peak={mt['w10_wpm']} WPM)")


if __name__ == "__main__":
    main()
