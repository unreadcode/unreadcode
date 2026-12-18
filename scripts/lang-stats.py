"""Render languages-{dark,light}.svg from the owner's repos via the GitHub API.

Usage: python3 scripts/lang-stats.py <out_dir>

Env:
  GITHUB_USER   account to measure (default: unreadcode)
  STATS_TOKEN   optional PAT; when set, private repos you own are counted too
  GITHUB_TOKEN  fallback token (public repos only, avoids rate limits)
  LANG_DEMO     render from fixed sample numbers instead of the API (for previews)
"""
import html
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme import winter, snow, snow_css, PAIR_H, FONT, THEME, STITCH, REDUCE, PASTELS, sparkle, heart, dots_pattern, write_variants  # noqa: E402

OUT = sys.argv[1]
USER = os.environ.get("GITHUB_USER", "unreadcode")
PAT = os.environ.get("STATS_TOKEN", "").strip()
TOKEN = PAT or os.environ.get("GITHUB_TOKEN", "").strip()
EXCLUDE_REPOS = {USER}            # the profile repo itself
EXCLUDE_LANGS = set()             # e.g. {"HTML", "CSS"} to ignore markup
TOP = 7

COLORS = {  # all-pink pastel family, one gentle shade per language
    "Swift": "#FF8FBF", "Rust": "#FFB48F", "Go": "#FFC7DD", "PHP": "#F2A6D2",
    "Python": "#FFD08F", "TypeScript": "#F7A1C4", "JavaScript": "#FFE3A3",
    "Shell": "#FFB8C8", "CSS": "#F5B5E6", "HTML": "#FFC2A6", "C": "#E8C4D4",
    "C++": "#FF9EB8", "Objective-C": "#FFCCE0", "Kotlin": "#F0B0DA", "Java": "#FFCFA8",
    "Ruby": "#FF9A9A", "Vue": "#FFD6C2", "Dockerfile": "#EBC6D6", "Makefile": "#F5D6B8",
    "Lua": "#F2B8E0", "Dart": "#FFC4C4", "Metal": "#F0A8D8", "SCSS": "#FFA6CF",
    "Svelte": "#FFB08F", "Zig": "#FFD09A", "Nix": "#F2C2E6", "Vim Script": "#FFD1DC",
}
OTHER = "#EBD3DF"


def color(name):
    if name == "Other":
        return OTHER
    return COLORS.get(name) or PASTELS[sum(map(ord, name)) % len(PASTELS)]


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
    if os.environ.get("LANG_DEMO"):
        return ({"Swift": 1780000, "Rust": 287000, "TypeScript": 75000, "Python": 59000,
                 "CSS": 39000, "Shell": 27000, "JavaScript": 7000, "HTML": 4000}, 3)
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

    W = 440
    PAD = 30
    BAR_Y, BAR_H = 112, 22
    H = PAIR_H                      # same height as the about-me card beside it
    FOOT_Y = H - 30
    ROW_Y0 = 188
    ROW_H = min(56, (FOOT_Y - 26 - ROW_Y0) / max(len(items) - 1, 1))
    bar_w = W - 2 * PAD

    # stacked candy bar segments, with little gaps between flavours
    segs, x = [], PAD
    for name, v in items:
        w = bar_w * v / total
        segs.append(f'<rect x="{x:.2f}" y="{BAR_Y}" width="{max(w, 1):.2f}" height="{BAR_H}" fill="{color(name)}"/>')
        x += w
    gaps, x = [], PAD
    for name, v in items[:-1]:
        x += bar_w * v / total
        gaps.append(f'<rect x="{x - 1:.2f}" y="{BAR_Y}" width="2" height="{BAR_H}" class="gap"/>')

    # one row per language: heart · name · bar · percent
    NAME_W, PCT_W = 112, 52
    track_x, track_w = PAD + NAME_W, bar_w - NAME_W - PCT_W
    legend = []
    for i, (name, v) in enumerate(items):
        cy = ROW_Y0 + i * ROW_H
        pct = 100 * v / total
        c = color(name)
        mini = track_w * v / items[0][1]
        legend.append(f'''
  <g class="leg" style="animation-delay:{0.9 + i*0.08:.2f}s" transform="translate({PAD},{cy})">
    {heart(8, -11, .85, c)}
    <text x="24" y="0" class="t1" font-size="14" font-weight="800">{html.escape(name)}</text>
    <rect x="{NAME_W}" y="-10" width="{track_w}" height="10" rx="5" class="track"/>
    <rect class="grow" style="animation-delay:{1.0 + i*0.08:.2f}s" x="{NAME_W}" y="-10" width="{max(mini, 10):.1f}" height="10" rx="5" fill="{c}"/>
    <text x="{bar_w}" y="0" text-anchor="end" class="t2" font-size="13" font-weight="800">{pct:.1f}%</text>
  </g>''')

    top = items[0][0] if items else "—"
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    scope = "public + private" if PAT else "public"
    summary = (f'<tspan class="t1" font-weight="900">{len(totals)}</tspan> langs · '
               f'<tspan class="t1" font-weight="900">{nrepos}</tspan> repos · '
               f'<tspan class="t1" font-weight="900">{human(total)}</tspan> · '
               f'fav <tspan class="pk" font-weight="900">{html.escape(top)}</tspan> ♡')
    alt = ", ".join(f"{k} {100*v/total:.1f}%" for k, v in items)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Languages: {html.escape(alt)}">
  <defs>
    {dots_pattern()}
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF9ECF"/><stop offset=".5" stop-color="#FFB3D6"/><stop offset="1" stop-color="#FFB8DC"/></linearGradient>
    <linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <pattern id="candy" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">
      <rect width="6" height="14" fill="#fff" opacity=".28"/>
      <animateTransform attributeName="patternTransform" type="translate" from="0 0" to="14 0" dur="1.2s" repeatCount="indefinite" additive="sum"/>
    </pattern>
    <pattern id="tapeStripe" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="4" height="8" fill="#fff"/></pattern>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="50"/></filter>
    <clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="26"/></clipPath>
    <clipPath id="bar"><rect class="reveal" x="{PAD}" y="{BAR_Y}" width="{bar_w}" height="{BAR_H}" rx="{BAR_H/2}"/></clipPath>
  </defs>
  <style>
    text{{font-family:{FONT};white-space:pre}}
    {THEME}
    {STITCH}
    .track{{fill:#FFD9EA}} .gap{{fill:#FFF6FA}} .barbd{{stroke:#FFC4DE}}
    @media (prefers-color-scheme: light){{
      .track{{fill:#FCE4F0}} .gap{{fill:#FFFFFF}} .barbd{{stroke:#FFC9E2}}
    }}
    {snow_css(H) if winter() else ""}
    .reveal{{transform-box:fill-box;transform-origin:left center;animation:reveal 1.4s cubic-bezier(.2,.8,.2,1) .3s both}}
    @keyframes reveal{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
    .leg{{opacity:0;animation:in .5s ease both}}
    @keyframes in{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1}}}}
    .grow{{transform-box:fill-box;transform-origin:left center;animation:grow 1s cubic-bezier(.2,.8,.2,1) both}}
    @keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
    .breathe{{animation:breathe 6s ease-in-out infinite alternate}}
    @keyframes breathe{{from{{opacity:.22}}to{{opacity:.42}}}}
    {REDUCE}
  </style>

  <g clip-path="url(#c)">
    <rect width="{W}" height="{H}" class="bg"/>
    <circle class="breathe" cx="{W-40}" cy="40" r="130" fill="#FFB8DC" filter="url(#blur)"/>
    <circle class="breathe" cx="60" cy="{H-40}" r="120" fill="#FF9ECF" filter="url(#blur)" style="animation-delay:-3s"/>
    <rect width="{W}" height="{H}" fill="url(#dots)"/>
    {snow(12, W, H, seed=8) if winter() else ""}
  </g>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="26" fill="none" class="bd" stroke-width="1.2"/>
  <rect class="stitch" x="6" y="6" width="{W-12}" height="{H-12}" rx="22" fill="none" stroke="url(#edge)" stroke-width="2" stroke-dasharray="7 7" stroke-linecap="round" opacity=".85"/>
  <g transform="rotate(4 {W/2} 18)"><rect x="{W/2-43}" y="6" width="86" height="22" rx="3" fill="#FFB8DC" opacity=".6"/><rect x="{W/2-43}" y="6" width="86" height="22" rx="3" fill="url(#tapeStripe)" opacity=".35"/></g>

  <text x="{PAD}" y="62" font-size="19" font-weight="900" class="t1"><tspan class="bt">✧</tspan> languages I speak <tspan class="pk">♡</tspan></text>
  <text x="{PAD}" y="88" font-size="13" font-weight="700" class="t2">{summary}</text>
  {sparkle(W-44, 52, 8, "#FFE08F", .4)}
  {sparkle(W-64, 74, 4.5, "#FF9ECF", 1.5)}

  <!-- candy bar -->
  <g clip-path="url(#bar)">
    {"".join(segs)}
    {"".join(gaps)}
    <rect x="{PAD}" y="{BAR_Y}" width="{bar_w}" height="{BAR_H}" fill="url(#candy)"/>
    <rect x="{PAD}" y="{BAR_Y}" width="{bar_w}" height="{BAR_H}" fill="url(#gloss)"/>
  </g>
  <rect x="{PAD - 3}" y="{BAR_Y - 3}" width="{bar_w + 6}" height="{BAR_H + 6}" rx="{BAR_H/2 + 3}" fill="none" class="barbd" stroke-width="1.5"/>

  {"".join(legend)}

  <text x="{W/2}" y="{FOOT_Y + 6}" text-anchor="middle" font-size="11.5" font-weight="700" class="t3">by bytes · {scope} repos · no forks · {today}  (=^･ω･^=)</text>
</svg>
'''
    write_variants(OUT, "languages.svg", svg)
    print(alt)


if __name__ == "__main__":
    render(*collect())
