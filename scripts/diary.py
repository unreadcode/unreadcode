"""Render the self-updating cute cards: diary (stats), recently (activity), omikuji (daily fortune).

Usage: python3 scripts/diary.py <out_dir>

Env:
  GITHUB_USER   account (default: unreadcode)
  GITHUB_TOKEN  token for the GitHub API (GraphQL needs one)
"""
import hashlib
import html
import json
import os
import sys
import time
import urllib.request
from datetime import date, datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme import winter, snow, snow_css, FONT, THEME, STITCH, REDUCE, sparkle, heart, dots_pattern, write_variants  # noqa: E402

OUT = sys.argv[1]
USER = os.environ.get("GITHUB_USER", "unreadcode")
TOKEN = (os.environ.get("GITHUB_TOKEN") or os.environ.get("STATS_TOKEN") or "").strip()
NOW = datetime.now(timezone.utc)
TODAY = NOW.date()


# ───────────────────────────── API ─────────────────────────────
def _req(url, data=None):
    req = urllib.request.Request(url, data=data, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-diary",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
        **({"Content-Type": "application/json"} if data else {}),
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


def graphql(query, **variables):
    out = _req("https://api.github.com/graphql", json.dumps({"query": query, "variables": variables}).encode())
    if out.get("errors"):
        raise RuntimeError(out["errors"])
    return out["data"]


STATS_Q = """
query($login:String!){
  user(login:$login){
    followers{totalCount}
    contributionsCollection{
      totalCommitContributions totalPullRequestContributions totalIssueContributions
      contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } }
    }
    repositories(ownerAffiliations:OWNER, isFork:false, first:100){ totalCount nodes{ stargazerCount } }
  }
}"""


# ───────────────────────────── shared chrome ─────────────────────────────
EDGE = '<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF9ECF"/><stop offset=".5" stop-color="#FFB3D6"/><stop offset="1" stop-color="#FFB8DC"/></linearGradient>'
TAPE_DEF = '<pattern id="tapeStripe" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="4" height="8" fill="#fff"/></pattern>'
BASE_CSS = """
    .row{opacity:0;animation:in .5s cubic-bezier(.2,.7,.2,1) both}
    @keyframes in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
    .grow{transform-box:fill-box;transform-origin:center bottom;animation:growY .9s cubic-bezier(.2,.8,.2,1) both}
    @keyframes growY{from{transform:scaleY(0)}to{transform:scaleY(1)}}
    .breathe{animation:breathe 6s ease-in-out infinite alternate}
    @keyframes breathe{from{opacity:.22}to{opacity:.42}}
    .track{fill:#FFD9EA} .ink{fill:#FF6FAE}
    @media (prefers-color-scheme: light){ .track{fill:#FCE4F0} .ink{fill:#E8407F} }
"""


def frame(w, h, body, label, blob1="#FF9ECF", blob2="#FFB8DC", tape_col=None, extra_defs="", extra_css=""):
    tape = ""
    if tape_col:
        tape = (f'<g transform="rotate(-3 {w/2} 18)"><rect x="{w/2-43}" y="6" width="86" height="22" rx="3" fill="{tape_col}" opacity=".6"/>'
                f'<rect x="{w/2-43}" y="6" width="86" height="22" rx="3" fill="url(#tapeStripe)" opacity=".35"/></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}">
  <defs>
    {dots_pattern()}
    {EDGE}
    {TAPE_DEF}
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="50"/></filter>
    <clipPath id="c"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="26"/></clipPath>
    {extra_defs}
  </defs>
  <style>
    text{{font-family:{FONT};white-space:pre}}
    {THEME}
    {STITCH}
    {BASE_CSS}
    {snow_css(h) if winter() else ""}
    {extra_css}
    {REDUCE}
  </style>
  <g clip-path="url(#c)">
    <rect width="{w}" height="{h}" class="bg"/>
    <circle class="breathe" cx="{w-50}" cy="40" r="130" fill="{blob1}" filter="url(#blur)"/>
    <circle class="breathe" cx="60" cy="{h-30}" r="120" fill="{blob2}" filter="url(#blur)" style="animation-delay:-3s"/>
    <rect width="{w}" height="{h}" fill="url(#dots)"/>
    {snow(max(8, w // 50), w, h, seed=w + h) if winter() else ""}
  </g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="26" fill="none" class="bd" stroke-width="1.2"/>
  <rect class="stitch" x="6" y="6" width="{w-12}" height="{h-12}" rx="22" fill="none" stroke="url(#edge)" stroke-width="2" stroke-dasharray="7 7" stroke-linecap="round" opacity=".85"/>
  {tape}
{body}
</svg>
'''


def fmt(n):
    return f"{n/1000:.1f}k" if n >= 10000 else f"{n:,}"


# ───────────────────────────── diary (stats) ─────────────────────────────
def streaks(days):
    counts = {d["date"]: d["contributionCount"] for d in days}
    ordered = sorted(counts)
    longest = run = 0
    for d in ordered:
        run = run + 1 if counts[d] else 0
        longest = max(longest, run)
    cur, d = 0, TODAY
    if not counts.get(d.isoformat()):
        d -= timedelta(days=1)          # today isn't over yet
    while counts.get(d.isoformat()):
        cur += 1
        d -= timedelta(days=1)
    return cur, longest


def diary():
    u = graphql(STATS_Q, login=USER)["user"]
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    recent = sorted(days, key=lambda d: d["date"])[-30:]
    weekly = [(d["date"], d["contributionCount"]) for d in recent]
    cur, longest = streaks(days)
    stars = sum(n["stargazerCount"] for n in u["repositories"]["nodes"])
    tiles = [
        ("contributions", cal["totalContributions"], "past year", "#FF9ECF", "♡"),
        ("current streak", cur, "days in a row", "#FFB89A", "✦"),
        ("longest streak", longest, "days", "#FFB3D6", "☾"),
        ("stars earned", stars, f"{u['repositories']['totalCount']} repos", "#FFE08F", "★"),
        ("pull requests", cc["totalPullRequestContributions"], "past year", "#FFCDB8", "✿"),
    ]
    return tiles, weekly


def render_diary(tiles, weekly):
    W, H = 900, 300
    PAD = 36
    tw, gap = (W - 2 * PAD - 4 * 14) / 5, 14
    body = [f'''  <text x="{PAD}" y="54" font-size="20" font-weight="900" class="t1"><tspan class="pk">♡</tspan> github diary <tspan class="t3" font-size="14" font-weight="700">· {TODAY:%b %d, %Y}</tspan></text>
  {sparkle(W-60, 44, 8, "#FFE08F", .3)}{sparkle(W-84, 66, 4.5, "#FF9ECF", 1.4)}''']
    for i, (label, val, sub, col, icon) in enumerate(tiles):
        x = PAD + i * (tw + gap)
        body.append(f'''  <g transform="translate({x:.1f},76)"><g class="row" style="animation-delay:{.15 + i*.1:.2f}s">
    <rect width="{tw:.1f}" height="104" rx="20" class="paper" stroke-width="1.4"/>
    <rect width="{tw:.1f}" height="104" rx="20" fill="{col}" opacity=".13"/>
    <circle cx="26" cy="26" r="13" fill="{col}" opacity=".35"/>
    <text x="26" y="31" text-anchor="middle" font-size="14" font-weight="900" class="pk">{icon}</text>
    <text x="{tw/2:.1f}" y="68" text-anchor="middle" font-size="30" font-weight="900" class="t1">{fmt(val)}</text>
    <text x="{tw/2:.1f}" y="87" text-anchor="middle" font-size="12" font-weight="800" class="t2">{label}</text>
    <text x="{tw-14:.1f}" y="30" text-anchor="end" font-size="10.5" font-weight="700" class="t3">{sub}</text>
  </g></g>''')
    # weekly bars
    BY, BH = 212, 56
    n = len(weekly) or 1
    bw = (W - 2 * PAD) / n
    counts = [c for _, c in weekly]
    top = max(counts, default=0) or 1
    palette = ["#FF9ECF", "#FFB3D6", "#FFB8DC", "#FFCDB8", "#FFE08F", "#FFB89A"]
    bars = []
    for i, (_, v) in enumerate(weekly):
        h = max(3, BH * v / top)
        col = palette[i % len(palette)]
        bars.append(f'<rect class="grow" style="animation-delay:{.6 + i*.012:.2f}s" x="{PAD + i*bw + 3:.1f}" y="{BY + BH - h:.1f}" width="{bw - 6:.1f}" height="{h:.1f}" rx="{min(6, (bw-6)/2):.1f}" fill="{col}" opacity="{.45 + .55*v/top:.2f}"/>')
    peak = counts.index(top) if counts else 0
    peak_day = datetime.fromisoformat(weekly[peak][0]).strftime("%b %d") if weekly else "—"
    body.append(f'''  <text x="{PAD}" y="{BY - 8}" font-size="12" font-weight="800" class="t3">last 30 days</text>
  <text x="{W-PAD}" y="{BY - 8}" text-anchor="end" font-size="12" font-weight="800" class="t3">busiest day {peak_day} · <tspan class="pk">{top}</tspan> ♪</text>
  <rect x="{PAD}" y="{BY + BH + 1}" width="{W - 2*PAD}" height="2" rx="1" class="track"/>
  {"".join(bars)}
  {heart(PAD + peak*bw + bw/2, BY + 2, .6, "#FF9CCB", "bob")}''')
    label = "GitHub diary — " + ", ".join(f"{t[0]} {t[1]}" for t in tiles)
    write_variants(OUT, "diary.svg", frame(W, H, "\n".join(body), label, tape_col="#FF9ECF"))
    print(label)


# ───────────────────────────── recently (activity) ─────────────────────────────
def ago(ts):
    s = (NOW - datetime.fromisoformat(ts.replace("Z", "+00:00"))).total_seconds()
    for unit, size in (("d", 86400), ("h", 3600), ("m", 60)):
        if s >= size:
            return f"{int(s // size)}{unit} ago"
    return "just now"


def short(repo):
    owner, name = repo.split("/", 1)
    return name if owner.lower() == USER.lower() else repo


def activity(limit=6):
    events = _req(f"https://api.github.com/users/{USER}/events/public?per_page=100")
    events.sort(key=lambda e: e["created_at"], reverse=True)
    rows, seen = [], {}
    for e in events:
        t, p, repo = e["type"], e["payload"], e["repo"]["name"]
        when = e["created_at"]
        if t == "PushEvent":
            key = ("push", repo, when[:10])
            if key in seen:
                seen[key][3] += 1
                continue
            row = ["♪", "#FFB8DC", short(repo), 1, p.get("ref", "").replace("refs/heads/", ""), when, "push"]
            seen[key] = row
        elif t == "ReleaseEvent" and p.get("action") == "published":
            row = ["✿", "#FF9ECF", f"released {short(repo)} {p['release'].get('tag_name', '')}", 0, "release", when, ""]
        elif t == "PullRequestEvent" and p.get("action") in ("opened", "merged", "closed"):
            act = "merged" if p.get("action") == "merged" or (p.get("pull_request") or {}).get("merged") else p["action"]
            if act == "closed":
                continue
            row = ["♡", "#FFB3D6", f"PR {act} · {short(repo)} #{p.get('number', '')}", 0, "pull request", when, ""]
        elif t == "WatchEvent":
            row = ["★", "#FFE08F", f"starred {short(repo)}", 0, "star", when, ""]
        elif t == "CreateEvent" and p.get("ref_type") == "repository":
            row = ["✧", "#FFCDB8", f"created {short(repo)}", 0, "new repo", when, ""]
        elif t == "IssuesEvent" and p.get("action") == "opened":
            row = ["☁", "#FFB89A", f"issue · {short(repo)} #{(p.get('issue') or {}).get('number', '')}", 0, "issue", when, ""]
        else:
            continue
        rows.append(row)
    return rows[:limit]


def render_activity(rows, H):
    W, PAD = 440, 30
    body = [f'''  <text x="{PAD}" y="62" font-size="19" font-weight="900" class="t1"><tspan class="sk">♪</tspan> recently…</text>
  <text x="{W-PAD}" y="62" text-anchor="end" font-size="12" font-weight="700" class="t3">public activity</text>''']
    Y0, STEP = 104, (H - 104 - 34) / max(len(rows), 1)
    if rows:
        body.append(f'<line x1="{PAD+14}" y1="{Y0-6}" x2="{PAD+14}" y2="{Y0 + STEP*(len(rows)-1) + 4}" class="hr" stroke-width="2.5" stroke-dasharray="0.1 7" stroke-linecap="round"/>')
    for i, (icon, col, text, count, sub, when, kind) in enumerate(rows):
        y = Y0 + i * STEP
        if kind == "push":
            text = f"pushed {count} time{'s' if count > 1 else ''} to {text}"
            sub = sub or "push"
        body.append(f'''  <g class="row" style="animation-delay:{.2 + i*.1:.2f}s">
    <circle cx="{PAD+14}" cy="{y-5}" r="13" class="paper" stroke-width="1.4"/>
    <circle cx="{PAD+14}" cy="{y-5}" r="13" fill="{col}" opacity=".3"/>
    <text x="{PAD+14}" y="{y}" text-anchor="middle" font-size="13" font-weight="900" class="pk">{icon}</text>
    <text x="{PAD+38}" y="{y-6}" font-size="13.5" font-weight="800" class="t1">{html.escape(text[:40])}</text>
    <text x="{PAD+38}" y="{y+11}" font-size="11.5" font-weight="700" class="t3">{html.escape(sub)} · {ago(when)}</text>
  </g>''')
    if not rows:
        body.append(f'<text x="{W/2}" y="{H/2}" text-anchor="middle" font-size="14" font-weight="800" class="t3">taking a nap… (=｀ω´=)</text>')
    body.append(f'  <text x="{W/2}" y="{H-22}" text-anchor="middle" font-size="11.5" font-weight="700" class="t3">updated {NOW:%Y-%m-%d %H:%M} UTC</text>')
    label = "Recent activity — " + "; ".join(r[2] for r in rows)
    write_variants(OUT, "activity.svg", frame(W, H, "\n".join(body), label, "#FFB8DC", "#FFB3D6", tape_col="#FFB8DC"))
    print(label)


# ───────────────────────────── omikuji (daily fortune) ─────────────────────────────
FORTUNES = [  # (kanji, romaji, meaning, colour)
    ("大吉", "daikichi", "great blessing", "#FF6FAE"),
    ("中吉", "chūkichi", "middle blessing", "#E58BFF"),
    ("小吉", "shōkichi", "small blessing", "#8F9BFF"),
    ("吉", "kichi", "blessing", "#4FB8E8"),
    ("末吉", "suekichi", "future blessing", "#3FBF96"),
    ("凶", "kyō", "bad luck… stay calm", "#A08BB0"),
]
WEIGHTS = [16, 22, 20, 20, 14, 8]
LUCKY_LANG = ["Swift", "Rust", "Go", "Python", "PHP", "TypeScript", "WebAssembly", "SQL", "Shell"]
LUCKY_ITEM = ["rubber duck", "iced latte", "mechanical keyboard", "cat on the desk", "fresh coffee", "noise-cancelling headphones",
              "a clean git status", "dark mode", "strawberry milk", "sticky notes", "a long walk", "tea & cookies"]
OMENS = [  # (thing, verdict) — verdict index into ("大吉","吉","凶","大凶")
    ("git push --force", 2), ("deploy on Friday", 3), ("writing tests first", 0), ("rubber duck debugging", 0),
    ("refactoring legacy code", 1), ("reading the docs", 0), ("coding at 3 AM", 2), ("naming variables", 1),
    ("rm -rf in prod", 3), ("small atomic commits", 0), ("asking for code review", 0), ("hotfix without a ticket", 2),
    ("upgrading dependencies", 1), ("trusting the cache", 2), ("taking a break", 0), ("yak shaving", 1),
]
VERDICTS = [("大吉", "#FF6FAE"), ("吉", "#4FB8E8"), ("凶", "#A08BB0"), ("大凶", "#8A7399")]


def omikuji():
    seed = int(hashlib.sha256(f"{USER}:{TODAY.isoformat()}".encode()).hexdigest(), 16)

    def pick(seq, salt):
        return seq[(seed >> salt) % len(seq)]

    r = (seed >> 3) % sum(WEIGHTS)
    for f, w in zip(FORTUNES, WEIGHTS):
        if r < w:
            fortune = f
            break
        r -= w
    omens, s = [], 40
    while len(omens) < 3:
        o = pick(OMENS, s)
        if o not in omens:
            omens.append(o)
        s += 7
    return fortune, pick(LUCKY_LANG, 17), pick(LUCKY_ITEM, 29), omens


def render_omikuji(data, H):
    (kanji, romaji, meaning, col), lang, item, omens = data
    W, PAD = 440, 30
    body = [f'''  <text x="{PAD}" y="62" font-size="19" font-weight="900" class="t1"><tspan class="pk">⛩</tspan> today's omikuji</text>
  <text x="{W-PAD}" y="62" text-anchor="end" font-size="12" font-weight="700" class="t3">{TODAY:%Y-%m-%d}</text>
  {sparkle(W-58, 108, 9, "#FFE08F", .2)}{sparkle(W-90, 140, 5, "#FF9ECF", 1.1)}{sparkle(PAD+24, 186, 5, "#FFB3D6", 1.8)}
  <g class="row" style="animation-delay:.2s">
    <g class="stamp">
      <circle cx="{PAD+66}" cy="134" r="50" fill="{col}" opacity=".16"/>
      <circle cx="{PAD+66}" cy="134" r="44" fill="none" stroke="{col}" stroke-width="3"/>
      <circle cx="{PAD+66}" cy="134" r="38" fill="none" stroke="{col}" stroke-width="1.2" stroke-dasharray="3 4"/>
      <text x="{PAD+66}" y="{134 + (13 if len(kanji) > 1 else 15)}" text-anchor="middle" font-size="{36 if len(kanji) > 1 else 42}" font-weight="900" fill="{col}" font-family='"Hiragino Mincho ProN","Yu Mincho","Noto Serif CJK JP","Songti SC",serif'>{kanji}</text>
    </g>
    <text x="{PAD+136}" y="122" font-size="22" font-weight="900" class="t1">{romaji}</text>
    <text x="{PAD+136}" y="146" font-size="13" font-weight="700" class="t2">{meaning}</text>
  </g>
  <g class="row" style="animation-delay:.35s" font-size="13" font-weight="700">
    <text x="{PAD+4}" y="214" class="t3">lucky lang</text><text x="{PAD+104}" y="214" class="t1"><tspan class="lv">✿</tspan> {lang}</text>
    <text x="{PAD+4}" y="238" class="t3">lucky item</text><text x="{PAD+104}" y="238" class="t1"><tspan class="bt">✧</tspan> {html.escape(item)}</text>
  </g>
  <line x1="{PAD}" y1="256" x2="{W-PAD}" y2="256" class="hr" stroke-width="2" stroke-dasharray="0.1 7" stroke-linecap="round"/>''']
    y = 284
    for i, (thing, v) in enumerate(omens):
        vk, vc = VERDICTS[v]
        body.append(f'''  <g class="row" style="animation-delay:{.5 + i*.1:.2f}s">
    <text x="{PAD+4}" y="{y}" font-size="13" font-weight="800" class="t2">{html.escape(thing)}</text>
    <rect x="{W-PAD-50}" y="{y-16}" width="50" height="22" rx="11" fill="{vc}" opacity=".2"/>
    <text x="{W-PAD-25}" y="{y}" text-anchor="middle" font-size="13" font-weight="900" fill="{vc}">{vk}</text>
  </g>''')
        y += 28
    body.append(f'  <text x="{W/2}" y="{H-22}" text-anchor="middle" font-size="11.5" font-weight="700" class="t3">a new fortune every day ♡ (◕ᴗ◕✿)</text>')
    css = """.stamp{transform-box:fill-box;transform-origin:center;animation:stamp .6s cubic-bezier(.3,1.6,.5,1) .3s both, wob 4s ease-in-out 1s infinite alternate}
    @keyframes stamp{from{transform:scale(1.8) rotate(-20deg);opacity:0}to{transform:scale(1) rotate(-8deg);opacity:1}}
    @keyframes wob{from{transform:rotate(-8deg)}to{transform:rotate(-3deg)}}"""
    label = f"Today's omikuji: {kanji} ({romaji}), lucky language {lang}, lucky item {item}"
    write_variants(OUT, "omikuji.svg", frame(W, H, "\n".join(body), label, "#FFB89A", "#FF9ECF", tape_col="#FFB89A", extra_css=css))
    print(label)


if __name__ == "__main__":
    PAIR_H = 400
    render_diary(*diary())
    render_activity(activity(), PAIR_H)
    render_omikuji(omikuji(), PAIR_H)
