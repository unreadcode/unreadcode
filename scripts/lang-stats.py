"""Render languages-{dark,light}.svg from the owner's repos via the GitHub API.

Usage: python3 scripts/lang-stats.py <out_dir>

Env:
  GITHUB_USER   account to measure (default: unreadcode)
  STATS_TOKEN   optional PAT; when set, private repos you own are counted too
  GITHUB_TOKEN  fallback token (public repos only, avoids rate limits)
"""
import html
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme import FONT, THEME, COMET, REDUCE, write_variants  # noqa: E402

OUT = sys.argv[1]
USER = os.environ.get("GITHUB_USER", "unreadcode")
PAT = os.environ.get("STATS_TOKEN", "").strip()
TOKEN = PAT or os.environ.get("GITHUB_TOKEN", "").strip()
EXCLUDE_REPOS = {USER}            # the profile repo itself
EXCLUDE_LANGS = set()             # e.g. {"HTML", "CSS"} to ignore markup
TOP = 7

COLORS = {  # GitHub linguist colours
    "Swift": "#F05138", "Rust": "#DEA584", "Go": "#00ADD8", "PHP": "#4F5D95",
    "Python": "#3572A5", "TypeScript": "#3178C6", "JavaScript": "#F1E05A",
    "Shell": "#89E051", "CSS": "#663399", "HTML": "#E34C26", "C": "#555555",
    "C++": "#F34B7D", "Objective-C": "#438EFF", "Kotlin": "#A97BFF", "Java": "#B07219",
    "Ruby": "#701516", "Vue": "#41B883", "Dockerfile": "#384D54", "Makefile": "#427819",
    "Lua": "#000080", "Dart": "#00B4AB", "Metal": "#8F14E9", "SCSS": "#C6538C",
    "Svelte": "#FF3E00", "Zig": "#EC915C", "Nix": "#7E7EFF", "Vim Script": "#199F4B",
}
OTHER = "#6E7681"


def api(path):
    req = urllib.request.Request(f"https://api.github.com{path}", headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-lang-stats",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
    })
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (502, 503, 504) and attempt < 3:
                time.sleep(2 ** attempt)
                continue
            raise


def repos():
    path = (f"/user/repos?affiliation=owner&visibility=all&per_page=100" if PAT
            else f"/users/{USER}/repos?type=owner&per_page=100")
    page, out = 1, []
    while True:
        batch = api(f"{path}&page={page}")
        out += batch
        if len(batch) < 100:
            return out
        page += 1


def collect():
    totals, n = {}, 0
    for r in repos():
        if r["fork"] or r["name"] in EXCLUDE_REPOS or r["owner"]["login"].lower() != USER.lower():
            continue
        langs = api(f"/repos/{r['full_name']}/languages")
        if langs:
            n += 1
        for k, v in langs.items():
            if k not in EXCLUDE_LANGS:
                totals[k] = totals.get(k, 0) + v
    return totals, n


def human(b):
    for unit in ("B", "KB", "MB", "GB"):
        if b < 1024 or unit == "GB":
            return f"{b:.0f} {unit}" if unit == "B" else f"{b:.1f} {unit}"
        b /= 1024


def render(totals, nrepos):
    total = sum(totals.values()) or 1
    ranked = sorted(totals.items(), key=lambda kv: -kv[1])
    items = ranked[:TOP]
    rest = sum(v for _, v in ranked[TOP:])
    if rest:
        items.append(("Other", rest))

    W = 900
    PAD = 40
    BAR_Y, BAR_H = 96, 14
    COLS = 4
    ROW_Y0, ROW_H = 148, 46
    rows = (len(items) + COLS - 1) // COLS
    SB_Y = ROW_Y0 + rows * ROW_H + 4
    H = SB_Y + 30
    bar_w = W - 2 * PAD

    # stacked bar segments
    segs, x = [], PAD
    for i, (name, v) in enumerate(items):
        w = bar_w * v / total
        color = COLORS.get(name, OTHER)
        segs.append(f'<rect x="{x:.2f}" y="{BAR_Y}" width="{max(w, 0.8):.2f}" height="{BAR_H}" fill="{color}"/>')
        x += w

    # legend
    cell_w = bar_w / COLS
    legend = []
    for i, (name, v) in enumerate(items):
        cx = PAD + (i % COLS) * cell_w
        cy = ROW_Y0 + (i // COLS) * ROW_H
        pct = 100 * v / total
        color = COLORS.get(name, OTHER)
        mini = (cell_w - 28) * v / items[0][1]
        legend.append(f'''
  <g class="leg" style="animation-delay:{0.9 + i*0.08:.2f}s" transform="translate({cx:.1f},{cy})">
    <circle cx="6" cy="-5" r="5" fill="{color}"/>
    <text x="18" y="0" class="t1" font-size="13.5" font-weight="700">{html.escape(name)}</text>
    <text x="{cell_w - 28:.1f}" y="0" text-anchor="end" class="t2" font-size="12.5">{pct:.1f}%</text>
    <rect x="0" y="10" width="{cell_w - 28:.1f}" height="4" rx="2" class="track"/>
    <rect class="grow" style="animation-delay:{1.0 + i*0.08:.2f}s" x="0" y="10" width="{max(mini, 2):.1f}" height="4" rx="2" fill="{color}"/>
  </g>''')

    top = items[0][0] if items else "—"
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    scope = "public + private" if PAT else "public"
    summary = (f'<tspan class="t1" font-weight="700">{len(totals)}</tspan> languages · '
               f'<tspan class="t1" font-weight="700">{nrepos}</tspan> repos · '
               f'<tspan class="t1" font-weight="700">{human(total)}</tspan> of source · '
               f'top <tspan fill="{COLORS.get(top, OTHER)}" font-weight="700">{html.escape(top)}</tspan>')
    alt = ", ".join(f"{k} {100*v/total:.1f}%" for k, v in items)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Languages: {html.escape(alt)}">
  <defs>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#00F0FF"/><stop offset=".5" stop-color="#A855F7"/><stop offset="1" stop-color="#FF2BD6"/></linearGradient>
    <linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <filter id="glow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>
    <filter id="barglow" x="-5%" y="-200%" width="110%" height="500%"><feGaussianBlur stdDeviation="6"/></filter>
    <pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" class="grid"/></pattern>
    <clipPath id="c"><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14"/></clipPath>
    <clipPath id="bar"><rect class="reveal" x="{PAD}" y="{BAR_Y}" width="{bar_w}" height="{BAR_H}" rx="7"/></clipPath>
  </defs>
  <style>
    text{{font-family:{FONT};white-space:pre}}
    {THEME}
    {COMET}
    .bar{{fill:#161B22}} .sb{{fill:#161B22}} .track{{fill:#21262D}} .sbt{{fill:#9DA7B3;font-size:11.5px}} .mode{{fill:#0D1117;font-size:11.5px;font-weight:800}}
    @media (prefers-color-scheme: light){{
      .bar{{fill:#EAEEF2}} .sb{{fill:#EAEEF2}} .track{{fill:#E1E5EA}} .sbt{{fill:#57606A}}
    }}
    .reveal{{transform-box:fill-box;transform-origin:left center;animation:reveal 1.4s cubic-bezier(.2,.8,.2,1) .3s both}}
    @keyframes reveal{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
    .shine{{animation:shine 4.5s ease-in-out 1.8s infinite}}
    @keyframes shine{{0%{{transform:translateX(-160px)}}60%,100%{{transform:translateX({bar_w + 40}px)}}}}
    .leg{{opacity:0;animation:in .5s ease both}}
    @keyframes in{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1}}}}
    .grow{{transform-box:fill-box;transform-origin:left center;animation:grow 1s cubic-bezier(.2,.8,.2,1) both}}
    @keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
    .breathe{{animation:breathe 6s ease-in-out infinite alternate}}
    @keyframes breathe{{from{{opacity:.10}}to{{opacity:.22}}}}
    {REDUCE}
  </style>

  <g clip-path="url(#c)">
    <rect width="{W}" height="{H}" class="bg"/>
    <circle class="breathe" cx="{W-80}" cy="40" r="150" fill="#00F0FF" filter="url(#blur)"/>
    <circle class="breathe" cx="120" cy="{H}" r="130" fill="#FF2BD6" filter="url(#blur)" style="animation-delay:-3s"/>
    <rect width="{W}" height="{H}" fill="url(#grid)" opacity=".45"/>
    <rect width="{W}" height="40" class="bar"/>
    <rect x="0" y="{SB_Y}" width="{W}" height="{H-SB_Y}" class="sb"/>
  </g>

  <circle cx="24" cy="20" r="5.5" fill="#FF5F57"/><circle cx="43" cy="20" r="5.5" fill="#FEBC2E"/><circle cx="62" cy="20" r="5.5" fill="#28C840"/>
  <text x="{W/2}" y="25" text-anchor="middle" font-size="12" class="t3">github-linguist --breakdown ~/src</text>

  <text x="{PAD}" y="74" font-size="13" class="t2"><tspan fill="#3FB950">❯</tspan> {summary}</text>

  <!-- stacked bar -->
  <g clip-path="url(#bar)">
    <g filter="url(#barglow)" opacity=".55">{"".join(segs)}</g>
    {"".join(segs)}
    <rect class="shine" x="{PAD}" y="{BAR_Y}" width="120" height="{BAR_H}" fill="url(#shine)" opacity=".5"/>
  </g>

  {"".join(legend)}

  <g transform="translate(0,{SB_Y})">
    <rect x="12" y="6" width="58" height="18" rx="9" fill="#A855F7"/>
    <text x="41" y="19" text-anchor="middle" class="mode">STATS</text>
    <text x="84" y="19" class="sbt">by bytes of code · {scope} repos · forks excluded</text>
    <text x="{W-20}" y="19" text-anchor="end" class="sbt">updated {today}</text>
  </g>

  <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" class="bd"/>
  <rect class="comet" x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="url(#edge)" stroke-width="1.6" pathLength="1000" stroke-dasharray="140 860" stroke-linecap="round" filter="url(#glow)"/>
</svg>
'''
    os.makedirs(OUT, exist_ok=True)
    write_variants(OUT, "languages.svg", svg)
    print(alt)


if __name__ == "__main__":
    render(*collect())
