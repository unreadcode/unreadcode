import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme import (PAIR_H, FONT, THEME, STITCH, REDUCE, PETAL_CSS, sparkle, heart,  # noqa: E402
                   petals, petal_keyframes, dots_pattern, write_variants,
                   winter, snow, snow_css)

OUT = sys.argv[1]
INK = "#6B2F57"      # cat outline, same in both themes
CREAM = "#FFF8FB"
SNOW = winter()      # snow + Santa hat in Dec–Feb; rebuild assets to switch


def write(name, s):
    write_variants(OUT, name, s)


def stitched(w, h, rx, stroke, width=2):
    return (f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{rx}" fill="none" class="bd" stroke-width="1.2"/>'
            f'<rect class="stitch" x="6" y="6" width="{w-12}" height="{h-12}" rx="{rx-4}" fill="none" '
            f'stroke="{stroke}" stroke-width="{width}" stroke-dasharray="7 7" stroke-linecap="round" opacity=".85"/>')


# ───────────────────────────── mascot ─────────────────────────────
def cat():
    """Original chibi cat holding a laptop; drawn around (0,0) = head centre."""
    return f'''
  <g class="tail"><path d="M44,62 C96,64 104,16 80,-4" fill="none" stroke="{INK}" stroke-width="17" stroke-linecap="round"/>
    <path d="M44,62 C96,64 104,16 80,-4" fill="none" stroke="{CREAM}" stroke-width="11" stroke-linecap="round"/></g>
  <ellipse cx="0" cy="62" rx="50" ry="34" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
  <g class="earL"><path d="M-54,-16 L-50,-72 L-12,-44 Z" fill="{CREAM}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>
    <path d="M-46,-28 L-44,-58 L-22,-43 Z" fill="#FFB3D4"/></g>
  <g class="earR"><path d="M54,-16 L50,-72 L12,-44 Z" fill="{CREAM}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>
    <path d="M46,-28 L44,-58 L22,-43 Z" fill="#FFB3D4"/></g>
  <ellipse cx="0" cy="0" rx="64" ry="52" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
  {hat_or_bow()}
  <g class="eyes">
    <ellipse cx="-24" cy="4" rx="8" ry="10" fill="#3A2742"/><ellipse cx="24" cy="4" rx="8" ry="10" fill="#3A2742"/>
    <circle cx="-21" cy="0" r="3.2" fill="#fff"/><circle cx="27" cy="0" r="3.2" fill="#fff"/>
    <circle cx="-26.5" cy="8.5" r="1.5" fill="#fff"/><circle cx="21.5" cy="8.5" r="1.5" fill="#fff"/>
  </g>
  <ellipse cx="-40" cy="20" rx="10" ry="5.5" fill="#FF9EC8" opacity=".75"/>
  <ellipse cx="40" cy="20" rx="10" ry="5.5" fill="#FF9EC8" opacity=".75"/>
  <path d="M-8,16 Q-4,22 0,16 Q4,22 8,16" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>
  <g stroke="{INK}" stroke-width="1.8" stroke-linecap="round" opacity=".7">
    <path d="M-52,10 L-72,6"/><path d="M-52,18 L-72,20"/><path d="M52,10 L72,6"/><path d="M52,18 L72,20"/>
  </g>
  <!-- laptop -->
  <g transform="translate(0,58)">
    <rect x="-44" y="-8" width="88" height="54" rx="9" fill="#FFB3D6" stroke="{INK}" stroke-width="3"/>
    <path d="M0,8 C-1,4 -8,3 -8,9 C-8,14 -2,17 0,21 C2,17 8,14 8,9 C8,3 1,4 0,8Z" fill="#FFF8FB"/>
    <ellipse cx="-40" cy="-6" rx="11" ry="9" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
    <ellipse cx="40" cy="-6" rx="11" ry="9" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
  </g>'''


BOW = f'''<g transform="translate(36,-42) rotate(18)">
    <path d="M0,0 L-15,-10 L-15,10 Z" fill="#FF9CCB" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>
    <path d="M0,0 L15,-10 L15,10 Z" fill="#FF9CCB" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>
    <circle r="4.5" fill="#FFB3D4" stroke="{INK}" stroke-width="2"/>
  </g>'''
HAT = f'''<g class="hat">
    <path d="M-44,-34 C-40,-74 -2,-104 34,-96 C56,-92 66,-74 62,-58 C58,-66 50,-72 40,-72 C30,-60 26,-46 28,-38 Z" fill="#FF9CC2" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>
    <path d="M-50,-34 C-30,-48 14,-50 36,-38 C40,-36 40,-28 34,-26 C12,-38 -26,-36 -46,-22 C-54,-24 -55,-31 -50,-34 Z" fill="#FFFFFF" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>
    <circle cx="62" cy="-58" r="9.5" fill="#FFFFFF" stroke="{INK}" stroke-width="3"/>
  </g>'''


def hat_or_bow():
    return HAT if SNOW else BOW


CAT_CSS = """
    .tail{transform-origin:44px 62px;animation:tail 1.8s ease-in-out infinite alternate}
    @keyframes tail{from{transform:rotate(-8deg)}to{transform:rotate(10deg)}}
    .eyes{transform-box:fill-box;transform-origin:center;animation:blinkEye 4.2s infinite}
    @keyframes blinkEye{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}
    .earL{transform-origin:-30px -30px;animation:ear 5s ease-in-out infinite}
    @keyframes ear{0%,80%,100%{transform:rotate(0)}85%{transform:rotate(-9deg)}90%{transform:rotate(3deg)}}
    .float{animation:float 3.4s ease-in infinite}
    @keyframes float{0%{opacity:0;transform:translateY(0) scale(.6)}20%{opacity:1}100%{opacity:0;transform:translateY(-70px) scale(1.1)}}
"""


# ───────────────────────────── banner ─────────────────────────────
W, H = 900, 260
CAT_X, CAT_Y = 760, 138

banner = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="unreadcode — Backend Engineer → Native macOS &amp; Systems Builder">
  <defs>
    {dots_pattern()}
    <linearGradient id="title" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" class="s0"/><stop offset=".5" class="s1"/><stop offset="1" class="s2"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF9ECF"/><stop offset=".5" stop-color="#FFB3D6"/><stop offset="1" stop-color="#FFB8DC"/></linearGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="50"/></filter>
    <filter id="soft" x="-10%" y="-30%" width="120%" height="160%"><feDropShadow dx="0" dy="3" stdDeviation="0" flood-color="#FF9ECF" flood-opacity=".45"/></filter>
    <clipPath id="card"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="26"/></clipPath>
    <clipPath id="wipe"><rect class="wipe" x="40" y="132" width="580" height="30"/></clipPath>
  </defs>
  <style>
    text{{font-family:{FONT}}}
    {THEME}
    {STITCH}
    {PETAL_CSS}
    {petal_keyframes(H)}
    {snow_css(H) if SNOW else ""}
    {CAT_CSS}
    .wipe{{transform-box:fill-box;transform-origin:left center;animation:wipe 9s cubic-bezier(.4,0,.2,1) infinite}}
    @keyframes wipe{{0%{{transform:scaleX(0)}}25%,88%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}
    .beat{{transform-box:fill-box;transform-origin:center;animation:beat 1.3s ease-in-out infinite}}
    @keyframes beat{{0%,100%{{transform:scale(1)}}15%{{transform:scale(1.35)}}30%{{transform:scale(1)}}45%{{transform:scale(1.2)}}}}
    .drift1{{animation:drift1 14s ease-in-out infinite alternate}}
    .drift2{{animation:drift2 18s ease-in-out infinite alternate}}
    @keyframes drift1{{to{{transform:translate(-90px,30px)}}}}
    @keyframes drift2{{to{{transform:translate(110px,-24px)}}}}
    .pop{{animation:pop 9s ease-in-out infinite}}
    @keyframes pop{{0%,4%{{opacity:0;transform:translateY(6px)}}9%,86%{{opacity:1;transform:none}}92%,100%{{opacity:0;transform:translateY(6px)}}}}
    {REDUCE}
  </style>

  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" class="bg"/>
    <g class="blob" filter="url(#blur)">
      <circle class="drift1" cx="780" cy="40" r="140" fill="#FF9ECF"/>
      <circle class="drift2" cx="110" cy="240" r="130" fill="#FFB3D6"/>
      <circle class="drift1" cx="460" cy="270" r="90" fill="#FFB8DC"/>
    </g>
    <rect width="{W}" height="{H}" fill="url(#dots)"/>
    {petals(8 if SNOW else 16, W, H)}
    {snow(26, W, H) if SNOW else ""}
  </g>
  {stitched(W, H, 26, "url(#edge)")}

  <!-- sparkles -->
  {sparkle(410, 70, 11, "#FFE08F", 0)}
  {sparkle(436, 98, 6, "#FF9ECF", .9)}
  {sparkle(600, 196, 8, "#FFB8DC", 1.6)}
  {sparkle(850, 40, 9, "#FFB3D6", .4)}
  {sparkle(640, 120, 5, "#FFE08F", 2.1)}
  {sparkle(28, 40, 7, "#FF9ECF", 1.2)}

  <!-- greeting + title -->
  <text x="44" y="62" font-size="17" font-weight="700" class="t2">♡ konnichiwa~ I'm</text>
  <text x="40" y="122" font-size="62" font-weight="900" letter-spacing="-1" fill="url(#title)" filter="url(#soft)">unreadcode</text>

  <g clip-path="url(#wipe)">
    <text x="44" y="154" font-size="17.5" font-weight="700"><tspan class="t1">Backend Engineer </tspan><tspan class="pk">→</tspan><tspan class="t1"> Native macOS &amp; Systems Builder </tspan><tspan class="bt">✧</tspan></text>
  </g>

  <!-- pills -->
  <g font-size="13.5" font-weight="700">
    <g transform="translate(44,184)">
      <rect width="124" height="34" rx="17" class="pill" stroke-width="1.5"/>
      {heart(21, 11, 1.05, "#FF9CCB", "beat")}
      <text x="36" y="22" class="t2">/dev/null</text>
    </g>
    <g transform="translate(180,184)">
      <rect width="166" height="34" rx="17" class="pill" stroke-width="1.5"/>
      <text x="83" y="22" text-anchor="middle" class="t2"><tspan class="lv">✿</tspan> Swift · Rust · Go</text>
    </g>
  </g>

  <!-- speech bubble -->
  <g class="pop">
    <rect x="532" y="26" width="168" height="40" rx="20" class="pill" stroke-width="1.5"/>
    <path d="M664,62 L688,80 L682,60" class="pill" stroke-width="1.5" stroke-linejoin="round"/>
    <rect x="665" y="59" width="16" height="6" class="pill" style="stroke:none"/>
    <text x="616" y="51.5" text-anchor="middle" font-size="14" font-weight="800" class="t1">nya~ hello world <tspan class="pk">♪</tspan></text>
  </g>

  <!-- mascot -->
  <g transform="translate({CAT_X},{CAT_Y})"><g class="bob">{cat()}</g></g>
  {heart(CAT_X-78, CAT_Y-30, .9, "#FF9CCB", "float")}
  {heart(CAT_X+86, CAT_Y-10, .7, "#FFB3D6", "float", "animation-delay:-1.2s")}
  {heart(CAT_X+70, CAT_Y-60, .6, "#FF9ECF", "float", "animation-delay:-2.3s")}
</svg>
'''
write("banner.svg", banner)


# ───────────────────────────── project cards ─────────────────────────────
CW, CH = 300, 200


def card(fname, name, accent, accent2, glyph, line1, line2, tags, extra="", tilt=0.0, tape_col="#FF9ECF"):
    pills, x = [], 22
    for t in tags:
        w = round(len(t) * 7.2 + 22)
        pills.append(
            f'<g transform="translate({x},150)"><rect width="{w}" height="26" rx="13" class="pill" stroke-width="1.3"/>'
            f'<text x="{w/2}" y="17.5" text-anchor="middle" font-size="12" font-weight="700" class="t2">{t}</text></g>'
        )
        x += w + 6
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{CW+24}" height="{CH+40}" viewBox="-12 -22 {CW+24} {CH+40}" role="img" aria-label="{name}">
  <defs>
    <linearGradient id="e" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="{accent2}"/></linearGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="36"/></filter>
    {dots_pattern(step=16, r=1.4)}
    <pattern id="tapeStripe" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="4" height="8" fill="#fff"/></pattern>
    <clipPath id="c"><rect x="1" y="1" width="{CW-2}" height="{CH-2}" rx="22"/></clipPath>
  </defs>
  <style>
    text{{font-family:{FONT}}}
    {THEME}
    {STITCH}
    {snow_css(CH) if SNOW else ""}
    .blink{{animation:blink 1.4s ease-in-out infinite alternate}}
    @keyframes blink{{from{{opacity:1}}to{{opacity:.25}}}}
    .breathe{{animation:breathe 5s ease-in-out infinite alternate}}
    @keyframes breathe{{from{{opacity:.18}}to{{opacity:.4}}}}
    .sway{{transform-origin:{CW/2}px 0;animation:sway 4s ease-in-out infinite alternate}}
    @keyframes sway{{from{{transform:rotate({tilt}deg)}}to{{transform:rotate({tilt*0.4:.2f}deg)}}}}
    {REDUCE}
  </style>
  <g class="sway" transform="rotate({tilt} {CW/2} 0)">
  <rect x="5" y="8" width="{CW-2}" height="{CH-2}" rx="22" fill="{accent}" opacity=".28"/>
  <g clip-path="url(#c)">
    <rect width="{CW}" height="{CH}" class="bg"/>
    <circle class="breathe" cx="{CW-30}" cy="20" r="90" fill="{accent}" filter="url(#blur)"/>
    <rect width="{CW}" height="{CH}" fill="url(#dots)"/>
    {snow(7, CW, CH, seed=len(name)) if SNOW else ""}
  </g>
  {stitched(CW, CH, 22, "url(#e)", 1.8)}
  {sparkle(CW-34, 60, 7, accent2, .3)}
  {sparkle(CW-58, 34, 4.5, "#FFE08F", 1.4)}

  <g transform="translate(22,22)"><g class="bob">
    <circle cx="22" cy="22" r="22" fill="url(#e)" opacity=".28"/>
    <circle cx="22" cy="22" r="21" fill="none" stroke="url(#e)" stroke-width="2"/>
    <g transform="translate(2,2)">{glyph}</g>
  </g></g>
  {extra}
  <text x="22" y="98" font-size="23" font-weight="900" class="t1">{name}</text>
  <text x="22" y="120" font-size="12.5" font-weight="600" class="t2">{line1}</text>
  <text x="22" y="138" font-size="12" font-weight="600" class="t3">{line2}</text>
  {"".join(pills)}
  <g transform="rotate({-tilt*2:.1f} {CW/2} -4)"><rect x="{CW/2-40}" y="-15" width="80" height="22" rx="3" fill="{tape_col}" opacity=".65"/>
    <rect x="{CW/2-40}" y="-15" width="80" height="22" rx="3" fill="url(#tapeStripe)" opacity=".35"/></g>
  </g>
</svg>
'''
    write(fname, s)


card(
    "card-refbin.svg", "Refbin", "#FF9ECF", "#FFB3D6",
    '<g fill="url(#e)"><rect x="10" y="10" width="8" height="8" rx="3"/><rect x="22" y="10" width="8" height="8" rx="3" opacity=".55"/>'
    '<rect x="10" y="22" width="8" height="8" rx="3" opacity=".55"/><rect class="blink" x="22" y="22" width="8" height="8" rx="3"/></g>',
    "Local-first macOS reference lib.", "75MB RAM · 1ms OCR · MCP server",
    ["Swift 6", "AppKit", "MCP"], tilt=-2.2, tape_col="#FFB3D6",
)
card(
    "card-3am.svg", "3am-in-prod", "#FFB3D6", "#FFB89A",
    '<path d="M26,8 A12,12 0 1 0 30,27 A9,9 0 1 1 26,8Z" fill="url(#e)"/>'
    '<path class="blink" d="M28,10 l1.4,3 3,1.4 -3,1.4 -1.4,3 -1.4,-3 -3,-1.4 3,-1.4Z" fill="#FFE08F"/>',
    "3 AM prod-outage simulator.", "Rust state engine · pseudo-tty",
    ["Rust", "WASM", "Preact"],
    tilt=1.8, tape_col="#FFB89A",
    extra=f'<text x="{CW-22}" y="98" text-anchor="end" font-size="13" font-weight="800" class="lv blink">☾ 03:00</text>',
)
card(
    "card-sail.svg", "Sail", "#FFB8DC", "#FFCDB8",
    '<path d="M21 8 L21 30 L9 30 Z" fill="url(#e)"/><path d="M23 12 L31 30 L23 30 Z" fill="url(#e)" opacity=".6"/>'
    '<path d="M7 33 Q13 37 20 33 Q27 29 33 33" fill="none" stroke="url(#e)" stroke-width="2.2" stroke-linecap="round"/>',
    "Clean native macOS proxy client", "built around sing-box.",
    ["Swift", "SwiftUI", "sing-box"], tilt=-1.4, tape_col="#FFCDB8",
)


# ───────────────────────────── about-me (portrait sticky note) ─────────────────────────────
CHIP_COLORS = ["#FF9ECF", "#FFB3D6", "#FFB8DC", "#FFCDB8", "#FFE08F", "#FFB89A"]
ROWS = [
    ("head", "♡ about-me", "pk"),
    ("kv", "handle", "unreadcode"),
    ("kv", "role", "Backend → Native macOS & Systems"),
    ("kv", "home", "/dev/null"),
    ("head", "✿ roots · where I came from", "lv"),
    ("kv", "langs", ["PHP", "Go", "Python"]),
    ("kv", "data", ["MySQL", "Redis"]),
    ("kv", "ops", ["Linux", "Docker"]),
    ("head", "✧ right-now", "sk"),
    ("kv", "macos", ["Swift 6", "AppKit", "SwiftUI"]),
    ("kv", "systems", ["Rust", "WebAssembly"]),
    ("kv", "ai", ["Agents", "MCP servers"]),
    ("head", "♪ shipping", "mn"),
    ("kv", "refbin", "reference library"),
    ("kv", "3am-in-prod", "outage simulator"),
    ("kv", "sail", "sing-box client"),
]

AW = 440
NX, NY, NW = 20, 34, 400
STEP = 32
HEAD_GAP = 14            # extra air above each section heading (except the first)
KEY_W = 94
VX = NX + 26 + KEY_W     # every value (plain text or chips) starts here

AH = PAIR_H
NH = AH - NY - 22
span = STEP * (len(ROWS) - 1) + HEAD_GAP * (sum(r[0] == "head" for r in ROWS) - 1)
ys, y = [], NY + (NH - span - 20) / 2 + 15   # centre the rows inside the note
for i, row in enumerate(ROWS):
    if row[0] == "head" and i:
        y += HEAD_GAP
    ys.append(round(y, 1))
    y += STEP


def note_rows():
    out, ci = [], 0
    for i, row in enumerate(ROWS):
        y = ys[i]
        d = f'style="animation-delay:{0.2 + i*0.07:.2f}s"'
        if row[0] == "head":
            out.append(f'<text x="{NX+22}" y="{y}" font-size="15" font-weight="900" class="{row[2]} row" {d}>{html.escape(row[1])}</text>')
            continue
        _, k, v = row
        parts = [f'<text x="{NX+32}" y="{y}" font-size="13" font-weight="700" class="t3">{html.escape(k)}</text>']
        if isinstance(v, str):
            parts.append(f'<text x="{VX}" y="{y}" font-size="13.5" font-weight="700" class="t1">{html.escape(v)}</text>')
        else:
            cx = VX
            for item in v:
                w = round(len(item) * 7.4 + 22)
                col = CHIP_COLORS[ci % len(CHIP_COLORS)]
                ci += 1
                parts.append(
                    f'<rect x="{cx}" y="{y-16}" width="{w}" height="22" rx="11" fill="{col}" opacity=".24"/>'
                    f'<rect x="{cx}" y="{y-16}" width="{w}" height="22" rx="11" fill="none" stroke="{col}" stroke-width="1.3"/>'
                    f'<text x="{cx + w/2}" y="{y-0.5}" text-anchor="middle" font-size="12.5" font-weight="800" class="t1">{html.escape(item)}</text>'
                )
                cx += w + 7
        out.append(f'<g class="row" {d}>{"".join(parts)}</g>')
    return "".join(out)


# a little heart cursor hops over the kv rows
walk = [i for i, row in enumerate(ROWS) if row[0] == "kv"]
kf = []
for j, r in enumerate(walk):
    a, b = j * 100 / len(walk), (j + 1) * 100 / len(walk) - 0.01
    kf.append(f"{a:.2f}%,{b:.2f}%{{transform:translate({NX}px,{ys[r]}px)}}")


def tape(x, y, rot, color):
    return (f'<g transform="rotate({rot} {x+43} {y+11})"><rect x="{x}" y="{y}" width="86" height="22" rx="3" fill="{color}" opacity=".6"/>'
            f'<rect x="{x}" y="{y}" width="86" height="22" rx="3" fill="url(#tapeStripe)" opacity=".35"/></g>')


about = f'''<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="{AW}" height="{AH}" viewBox="0 0 {AW} {AH}" role="img" aria-label="about me — handle unreadcode, home /dev/null; roots PHP, Go, Python, MySQL, Redis, Linux, Docker; right now Swift 6, AppKit, SwiftUI, Rust, WebAssembly, Agents, MCP servers">
  <defs>
    {dots_pattern()}
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF9ECF"/><stop offset=".5" stop-color="#FFB3D6"/><stop offset="1" stop-color="#FFB8DC"/></linearGradient>
    <linearGradient id="hl" x1="0" x2="1"><stop offset="0" stop-color="#FF9ECF" stop-opacity=".30"/><stop offset="1" stop-color="#FF9ECF" stop-opacity="0"/></linearGradient>
    <pattern id="tapeStripe" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="4" height="8" fill="#fff"/></pattern>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="50"/></filter>
    <clipPath id="c"><rect x="1" y="1" width="{AW-2}" height="{AH-2}" rx="26"/></clipPath>
  </defs>
  <style>
    text{{font-family:{FONT};white-space:pre}}
    {THEME}
    {STITCH}
    .row{{opacity:0;animation:in .5s cubic-bezier(.2,.7,.2,1) both}}
    @keyframes in{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
    {snow_css(AH) if SNOW else ""}
    .hl{{animation:hl 18s steps(1) 2s infinite}}
    @keyframes hl{{{"".join(kf)}}}
    .breathe{{animation:breathe 6s ease-in-out infinite alternate}}
    @keyframes breathe{{from{{opacity:.22}}to{{opacity:.42}}}}
    {REDUCE}
  </style>

  <g clip-path="url(#c)">
    <rect width="{AW}" height="{AH}" class="bg"/>
    <circle class="breathe" cx="{AW-40}" cy="{AH-40}" r="130" fill="#FFB3D6" filter="url(#blur)"/>
    <circle class="breathe" cx="60" cy="60" r="110" fill="#FF9ECF" filter="url(#blur)" style="animation-delay:-3s"/>
    <rect width="{AW}" height="{AH}" fill="url(#dots)"/>
    {snow(14, AW, AH, seed=5) if SNOW else ""}
  </g>
  {stitched(AW, AH, 26, "url(#edge)")}

  <rect x="{NX}" y="{NY}" width="{NW}" height="{NH}" rx="18" class="paper" stroke-width="1.5"/>
  {tape(NX + NW/2 - 43, NY - 12, -4, "#FF9ECF")}

  <g class="hl" transform="translate(-999,0)">
    <rect x="10" y="-21" width="{NW-20}" height="28" rx="14" fill="url(#hl)"/>
    {heart(20, -12, .75, "#FF9CCB")}
  </g>

  {note_rows()}

  {sparkle(NX + NW - 28, NY + 26, 7, "#FFE08F", .2)}
  {sparkle(NX + NW - 44, NY + 44, 4, "#FF9ECF", 1.3)}
</svg>
'''
write("config.svg", about)


# ───────────────────────────── now playing (music player) ─────────────────────────────
SONG, ARTIST, LENGTH = "晚安喵", "艾索", 120   # seconds; drives the progress bar
MW, MH = 900, 220
DX, DY, DR = 132, 110, 78          # vinyl centre + radius

grooves = "".join(f'<circle r="{r}" fill="none" stroke="#FFFFFF" stroke-width=".9" opacity="{.25 + (r % 3) * .08:.2f}"/>'
                  for r in range(34, DR - 3, 5))
eq = []
for i in range(16):
    h = 18 + (i * 37 % 34)
    dur = .55 + (i * 13 % 7) / 10
    eq.append(f'<rect class="eq" style="animation-duration:{dur:.2f}s;animation-delay:{-i*.13:.2f}s" '
              f'x="{i*11}" y="{-h}" width="7" height="{h}" rx="3.5" fill="{["#FF9CCB", "#FFB3D6", "#F7A1C4", "#FFCDB8"][i % 4]}"/>')
notes = "".join(
    f'<text class="note" x="{x}" y="{y}" font-size="{fs}" style="animation-delay:{d}s" fill="{c}">{g}</text>'
    for x, y, fs, d, c, g in [(238, 70, 18, 0, "#FF9CCB", "♪"), (214, 120, 14, -1.1, "#F7A1C4", "♫"),
                              (248, 170, 16, -2.2, "#FFB3D6", "♪"), (850, 60, 16, -.6, "#FF9CCB", "♫"),
                              (870, 150, 13, -1.7, "#F7A1C4", "♪")])
PX0, PW = 300, 330                 # progress bar
music = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{MW}" height="{MH}" viewBox="0 0 {MW} {MH}" role="img" aria-label="Now playing: {SONG} — {ARTIST}">
  <defs>
    {dots_pattern()}
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF9ECF"/><stop offset=".5" stop-color="#FFB3D6"/><stop offset="1" stop-color="#FFB8DC"/></linearGradient>
    <linearGradient id="prog" x1="0" x2="1"><stop offset="0" stop-color="#FFB3D6"/><stop offset="1" stop-color="#F27FB4"/></linearGradient>
    <radialGradient id="vinyl"><stop offset=".45" stop-color="#F59AC4"/><stop offset="1" stop-color="#E47FB0"/></radialGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="50"/></filter>
    <filter id="drop" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#E07AAE" flood-opacity=".35"/></filter>
    <clipPath id="c"><rect x="1" y="1" width="{MW-2}" height="{MH-2}" rx="26"/></clipPath>
    <clipPath id="progClip"><rect x="{PX0}" y="150" width="{PW}" height="8" rx="4"/></clipPath>
  </defs>
  <style>
    text{{font-family:{FONT}}}
    {THEME}
    {STITCH}
    {snow_css(MH) if SNOW else ""}
    .spin{{transform-box:fill-box;transform-origin:center;animation:spin 6s linear infinite}}
    @keyframes spin{{to{{transform:rotate(360deg)}}}}
    .arm{{transform-origin:{DX+92}px {DY-74}px;animation:arm 3s ease-in-out infinite alternate}}
    @keyframes arm{{from{{transform:rotate(0)}}to{{transform:rotate(3deg)}}}}
    .eq{{transform-box:fill-box;transform-origin:center bottom;animation-name:eq;animation-timing-function:ease-in-out;animation-iteration-count:infinite;animation-direction:alternate}}
    @keyframes eq{{from{{transform:scaleY(.25)}}to{{transform:scaleY(1)}}}}
    .fill{{transform-box:fill-box;transform-origin:left center;animation:fill {LENGTH}s linear infinite}}
    @keyframes fill{{from{{transform:scaleX(.02)}}to{{transform:scaleX(1)}}}}
    .knob{{animation:knob {LENGTH}s linear infinite}}
    @keyframes knob{{from{{transform:translateX(0)}}to{{transform:translateX({PW}px)}}}}
    .note{{animation:note 3.3s ease-out infinite}}
    @keyframes note{{0%{{opacity:0;transform:translateY(8px)}}25%{{opacity:1}}100%{{opacity:0;transform:translateY(-34px)}}}}
    .beat{{transform-box:fill-box;transform-origin:center;animation:beat 1.3s ease-in-out infinite}}
    @keyframes beat{{0%,100%{{transform:scale(1)}}15%{{transform:scale(1.12)}}30%{{transform:scale(1)}}45%{{transform:scale(1.06)}}}}
    .breathe{{animation:breathe 6s ease-in-out infinite alternate}}
    @keyframes breathe{{from{{opacity:.22}}to{{opacity:.42}}}}
    {REDUCE}
  </style>
  <g clip-path="url(#c)">
    <rect width="{MW}" height="{MH}" class="bg"/>
    <circle class="breathe" cx="{MW-80}" cy="40" r="140" fill="#FFB3D6" filter="url(#blur)"/>
    <circle class="breathe" cx="110" cy="{MH}" r="120" fill="#FF9ECF" filter="url(#blur)" style="animation-delay:-3s"/>
    <rect width="{MW}" height="{MH}" fill="url(#dots)"/>
    {snow(12, MW, MH, seed=21) if SNOW else ""}
  </g>
  {stitched(MW, MH, 26, "url(#edge)")}

  <!-- vinyl -->
  <g transform="translate({DX},{DY})" filter="url(#drop)">
    <g class="spin">
      <circle r="{DR}" fill="url(#vinyl)"/>
      {grooves}
      <path d="M-50,-50 A71,71 0 0 1 20,-68" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity=".25"/>
      <circle r="28" fill="#FFF0F7"/>
      <circle r="28" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-dasharray="3 4" opacity=".8"/>
      {heart(0, -7, 1.1, "#F27FB4")}
      <circle r="3.5" fill="#E47FB0"/>
    </g>
  </g>
  <!-- tonearm with cat-ear head -->
  <g class="arm">
    <circle cx="{DX+92}" cy="{DY-74}" r="11" class="pill" stroke-width="2"/>
    <circle cx="{DX+92}" cy="{DY-74}" r="4" fill="#F27FB4"/>
    <path d="M{DX+92},{DY-74} L{DX+70},{DY+6} L{DX+46},{DY+30}" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M{DX+92},{DY-74} L{DX+70},{DY+6} L{DX+46},{DY+30}" fill="none" stroke="#E79BC0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    <g transform="translate({DX+44},{DY+32}) rotate(40)">
      <path d="M-9,-2 L-7,-12 L-2,-6 L2,-6 L7,-12 L9,-2 Q9,7 0,7 Q-9,7 -9,-2Z" fill="#FFF8FB" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>
      <circle cx="-3" cy="0" r="1.2" fill="{INK}"/><circle cx="3" cy="0" r="1.2" fill="{INK}"/>
    </g>
  </g>
  {notes}

  <!-- title -->
  <text x="{PX0}" y="52" font-size="13" font-weight="800" class="t3"><tspan class="pk">♪</tspan> now playing <tspan class="pk">·</tspan> on repeat</text>
  <text x="{PX0}" y="96" font-size="34" font-weight="900" class="t1">{SONG}</text>
  <text x="{PX0}" y="124" font-size="16" font-weight="800" class="t2">{ARTIST} <tspan class="pk">♡</tspan></text>

  <!-- progress -->
  <rect x="{PX0}" y="150" width="{PW}" height="8" rx="4" class="track" fill="#FFD9EA"/>
  <g clip-path="url(#progClip)"><rect class="fill" x="{PX0}" y="150" width="{PW}" height="8" fill="url(#prog)"/></g>
  <g class="knob">{heart(PX0, 145.5, 1.05, "#F27FB4")}</g>
  <text x="{PX0 + PW + 12}" y="158" font-size="12" font-weight="800" class="t3">{LENGTH // 60}:{LENGTH % 60:02d}</text>

  <!-- controls -->
  <g transform="translate({PX0},170)" font-weight="900">
    <g transform="translate(0,4)"><rect width="34" height="34" rx="17" class="pill" stroke-width="1.5"/>
      <path d="M12,11 V23 M24,11 L15,17 L24,23Z" fill="#F27FB4" stroke="#F27FB4" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/></g>
    <g transform="translate(46,0)"><g class="beat"><circle cx="21" cy="21" r="21" fill="#F27FB4"/><circle cx="21" cy="21" r="21" fill="none" stroke="#FFFFFF" stroke-width="2" opacity=".7"/>
      <rect x="14" y="13" width="5" height="16" rx="2.5" fill="#FFFFFF"/><rect x="23" y="13" width="5" height="16" rx="2.5" fill="#FFFFFF"/></g></g>
    <g transform="translate(100,4)"><rect width="34" height="34" rx="17" class="pill" stroke-width="1.5"/>
      <path d="M22,11 V23 M10,11 L19,17 L10,23Z" fill="#F27FB4" stroke="#F27FB4" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/></g>
    <text x="150" y="27" font-size="12.5" class="t3">click to listen ♡</text>
  </g>

  <!-- equalizer -->
  <g transform="translate({MW-206},{MH-62})">{"".join(eq)}</g>
  <text x="{MW-32}" y="{MH-38}" text-anchor="end" font-size="11" font-weight="800" class="t3">(っ˘ω˘ς) ♪</text>
  {sparkle(MW-70, 44, 9, "#FFE08F", .3)}{sparkle(MW-100, 70, 5, "#FF9ECF", 1.4)}
</svg>
'''
write("music.svg", music)


# ───────────────────────────── divider ─────────────────────────────
divider = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="30" viewBox="0 0 900 30" role="img" aria-label="divider">
  <style>
    .hr{{stroke:#FFB3D6}} @media (prefers-color-scheme: light){{.hr{{stroke:#FFC4DE}}}}
    .hop{{animation:hop 8s linear infinite}}
    @keyframes hop{{from{{transform:translateX(-20px)}}to{{transform:translateX(920px)}}}}
    .jump{{animation:jump .5s ease-out infinite alternate}}
    @keyframes jump{{from{{transform:translateY(0)}}to{{transform:translateY(-7px)}}}}
    {STITCH}
    {REDUCE}
  </style>
  <line x1="20" y1="15" x2="400" y2="15" class="hr" stroke-width="3" stroke-dasharray="0.1 10" stroke-linecap="round"/>
  <line x1="500" y1="15" x2="880" y2="15" class="hr" stroke-width="3" stroke-dasharray="0.1 10" stroke-linecap="round"/>
  {heart(424, 8, .8, "#FFB3D6")}
  {heart(450, 5, 1.15, "#FF9CCB")}
  {heart(476, 8, .8, "#FFB8DC")}
  {sparkle(408, 15, 4, "#FFE08F", 0)}
  {sparkle(492, 15, 4, "#FFE08F", 1.3)}
  <g class="hop"><g class="jump">{heart(0, 6, .6, "#FF9ECF")}</g></g>
</svg>
'''
write("divider.svg", divider)
print("ok")
