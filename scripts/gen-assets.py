import random, sys, os, html

OUT = sys.argv[1]
random.seed(7)

FONT = '"JetBrains Mono","SF Mono",ui-monospace,Menlo,Consolas,"PingFang SC",monospace'

# shared theme: dark by default, light via media query
THEME = """
    .bg{fill:#0D1117} .bd{stroke:#30363D} .grid{stroke:#1B2230}
    .t1{fill:#E6EDF3} .t2{fill:#9DA7B3} .t3{fill:#6E7681}
    .pill{fill:#161B22;stroke:#30363D}
    .hr{stroke:#21262D}
    .blob{opacity:.22}
    .rain{fill:#00F0FF;opacity:.32}
    .s0{stop-color:#E6EDF3} .s1{stop-color:#7DF9FF}
    @media (prefers-color-scheme: light){
      .bg{fill:#F6F8FA} .bd{stroke:#D0D7DE} .grid{stroke:#E6EAEF}
      .t1{fill:#1F2328} .t2{fill:#4B535D} .t3{fill:#818B98}
      .pill{fill:#FFFFFF;stroke:#D0D7DE}
      .hr{stroke:#D8DEE4}
      .blob{opacity:.10}
      .rain{fill:#0969DA;opacity:.22}
      .s0{stop-color:#1F2328} .s1{stop-color:#6F42C1}
    }
"""

COMET = """
    .comet{animation:comet 7s linear infinite}
    .comet.b{animation-delay:-3.5s}
    @keyframes comet{from{stroke-dashoffset:1000}to{stroke-dashoffset:0}}
"""

REDUCE = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def write(name, s):
    """Emit <name>-dark.svg and <name>-light.svg.

    GitHub picks between them with <picture> + prefers-color-scheme, which follows
    the GitHub theme; a media query inside an <img> SVG follows the OS instead.
    """
    q = "@media (prefers-color-scheme: light)"
    assert q in s, name
    base = name[:-4]
    for suffix, rule in (("dark", "@media not all"), ("light", "@media all")):
        with open(os.path.join(OUT, f"{base}-{suffix}.svg"), "w") as f:
            f.write(s.replace(q, rule))


# ───────────────────────────── banner ─────────────────────────────
W, H = 900, 240
CMD = "> Backend Engineer → Native macOS & Systems Builder"
CMD_X, CMD_Y, CMD_FS = 40, 150, 17
CMD_W = round(len(CMD) * CMD_FS * 0.6)  # exact width forced via textLength
N = len(CMD)

# code rain on the right
rain = []
chars = "0123456789abcdef{}<>/;=$#"
rx0, rx1 = 610, 884
col = 0
for x in range(rx0, rx1, 17):
    n = 14
    seq = "".join(random.choice(chars) for _ in range(n))
    dur = random.uniform(5, 11)
    delay = -random.uniform(0, dur)
    tsp = "".join(f'<tspan x="{x}" dy="16">{html.escape(c)}</tspan>' for c in seq + seq)
    rain.append(
        f'<text class="rain" font-size="12" style="animation:fall {dur:.1f}s linear {delay:.1f}s infinite">{tsp}</text>'
    )
    col += 1

banner = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="unreadcode — Backend Engineer → Native macOS &amp; Systems Builder">
  <defs>
    <pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" class="grid"/></pattern>
    <linearGradient id="fadeX" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".35" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>
    <linearGradient id="fadeY" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".25" stop-color="#fff"/><stop offset=".75" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <mask id="mX" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect x="{rx0-10}" y="36" width="{rx1-rx0+20}" height="134" fill="url(#fadeX)"/></mask>
    <mask id="mY" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect x="{rx0-10}" y="36" width="{rx1-rx0+20}" height="134" fill="url(#fadeY)"/></mask>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#00F0FF"/><stop offset=".5" stop-color="#A855F7"/><stop offset="1" stop-color="#FF2BD6"/></linearGradient>
    <linearGradient id="title" x1="0" y1="0" x2="1" y2="0"><stop offset="0" class="s0"/><stop offset=".55" class="s0"/><stop offset="1" class="s1"/></linearGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="55"/></filter>
    <filter id="glow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <clipPath id="card"><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14"/></clipPath>
    <clipPath id="typeClip"><rect class="typer" x="{CMD_X}" y="{CMD_Y-18}" width="{CMD_W+2}" height="26"/></clipPath>
  </defs>
  <style>
    text{{font-family:{FONT}}}
    {THEME}
    {COMET}
    .drift1{{animation:drift1 14s ease-in-out infinite alternate}}
    .drift2{{animation:drift2 18s ease-in-out infinite alternate}}
    @keyframes drift1{{to{{transform:translate(-120px,40px)}}}}
    @keyframes drift2{{to{{transform:translate(140px,-30px)}}}}
    @keyframes fall{{from{{transform:translateY(-{14*16}px)}}to{{transform:translateY(0)}}}}
    .typer{{transform-box:fill-box;transform-origin:left center;animation:type 11s steps({N},end) infinite}}
    .caret{{animation:caret 11s steps({N},end) infinite}}
    .blink{{animation:blink 1s steps(1) infinite}}
    @keyframes type{{0%{{transform:scaleX(0)}}22%,90%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}
    @keyframes caret{{0%{{transform:translateX(0)}}22%,90%{{transform:translateX({CMD_W}px)}}100%{{transform:translateX(0)}}}}
    @keyframes blink{{0%,50%{{opacity:1}}50.01%,100%{{opacity:0}}}}
    .gA{{fill:#00F0FF;opacity:0;animation:gA 5s steps(1) infinite}}
    .gB{{fill:#FF2BD6;opacity:0;animation:gB 5s steps(1) infinite}}
    .gM{{animation:gM 5s steps(1) infinite}}
    @keyframes gA{{0%,86%{{opacity:0;transform:none}}87%{{opacity:.85;transform:translate(-4px,1px)}}89%{{opacity:.85;transform:translate(3px,-2px)}}91%{{opacity:.7;transform:translate(-2px,0)}}93%,100%{{opacity:0;transform:none}}}}
    @keyframes gB{{0%,86%{{opacity:0;transform:none}}87%{{opacity:.85;transform:translate(4px,-1px)}}89%{{opacity:.85;transform:translate(-3px,2px)}}91%{{opacity:.7;transform:translate(2px,0)}}93%,100%{{opacity:0;transform:none}}}}
    @keyframes gM{{0%,86%{{transform:none}}88%{{transform:skewX(-8deg) translateX(10px)}}90%{{transform:translateX(-3px)}}92%,100%{{transform:none}}}}
    .pulse{{animation:pulse 1.8s ease-out infinite;transform-box:fill-box;transform-origin:center}}
    @keyframes pulse{{0%{{opacity:.7;transform:scale(1)}}100%{{opacity:0;transform:scale(3)}}}}
    .scan{{animation:scan 6s cubic-bezier(.5,0,.5,1) infinite}}
    @keyframes scan{{from{{transform:translateY(-40px)}}to{{transform:translateY({H+40}px)}}}}
    {REDUCE}
  </style>

  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" class="bg"/>
    <g class="blob" filter="url(#blur)">
      <circle class="drift1" cx="760" cy="30" r="150" fill="#A855F7"/>
      <circle class="drift2" cx="120" cy="230" r="140" fill="#00F0FF"/>
      <circle class="drift1" cx="470" cy="260" r="90" fill="#FF2BD6"/>
    </g>
    <rect width="{W}" height="{H}" fill="url(#grid)"/>
    <g mask="url(#mX)"><g mask="url(#mY)">{"".join(rain)}</g></g>
    <rect class="scan" x="0" y="0" width="{W}" height="2" fill="#7DF9FF" opacity=".08"/>
  </g>

  <!-- border + travelling comets -->
  <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" class="bd"/>
  <rect class="comet" x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="url(#edge)" stroke-width="1.6" pathLength="1000" stroke-dasharray="160 840" stroke-linecap="round" filter="url(#glow)"/>
  <rect class="comet b" x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="url(#edge)" stroke-width="1.6" pathLength="1000" stroke-dasharray="90 910" stroke-linecap="round" filter="url(#glow)"/>

  <!-- chrome -->
  <circle cx="24" cy="22" r="5.5" fill="#FF5F57"/><circle cx="43" cy="22" r="5.5" fill="#FEBC2E"/><circle cx="62" cy="22" r="5.5" fill="#28C840"/>
  <text x="{W-24}" y="26" text-anchor="end" class="t3" font-size="11">unreadcode@dev-null: ~ — zsh — 120×32</text>

  <!-- glitch title -->
  <g font-size="54" font-weight="800" letter-spacing="-1">
    <text x="40" y="104" class="gA">unreadcode</text>
    <text x="40" y="104" class="gB">unreadcode</text>
    <text x="40" y="104" class="gM" fill="url(#title)">unreadcode</text>
  </g>

  <!-- typing command line -->
  <g clip-path="url(#typeClip)">
    <text x="{CMD_X}" y="{CMD_Y}" font-size="{CMD_FS}" textLength="{CMD_W}" lengthAdjust="spacingAndGlyphs"><tspan fill="#3FB950">&gt;</tspan><tspan class="t1"> Backend Engineer </tspan><tspan fill="#A855F7">→</tspan><tspan class="t1"> Native macOS &amp; Systems Builder</tspan></text>
  </g>
  <g class="caret"><rect class="blink" x="{CMD_X+2}" y="{CMD_Y-14}" width="9" height="18" fill="#00F0FF"/></g>

  <line x1="40" y1="174" x2="{W-40}" y2="174" class="hr"/>

  <!-- status pills -->
  <g font-size="12.5">
    <g transform="translate(40,188)">
      <rect width="130" height="30" rx="15" class="pill"/>
      <circle cx="18" cy="15" r="4" fill="#3FB950"/><circle class="pulse" cx="18" cy="15" r="4" fill="#3FB950"/>
      <text x="32" y="19.5" class="t2">/dev/null</text>
    </g>
    <g transform="translate(182,188)">
      <rect width="154" height="30" rx="15" class="pill"/>
      <text x="77" y="19.5" text-anchor="middle" class="t2"><tspan fill="#00F0FF">◆</tspan> Swift·Rust·Go</text>
    </g>
  </g>
</svg>
'''
write("banner.svg", banner)


# ───────────────────────────── project cards ─────────────────────────────
CW, CH = 300, 200


def card(fname, name, accent, accent2, glyph, line1, line2, tags, extra=""):
    pills, x = [], 22
    for t in tags:
        w = round(len(t) * 6.6 + 18)
        pills.append(
            f'<g transform="translate({x},152)"><rect width="{w}" height="24" rx="12" class="pill"/>'
            f'<text x="{w/2}" y="16" text-anchor="middle" font-size="11" class="t2">{t}</text></g>'
        )
        x += w + 6
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}" role="img" aria-label="{name}">
  <defs>
    <linearGradient id="e" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="{accent2}"/></linearGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" class="grid"/></pattern>
    <clipPath id="c"><rect x=".5" y=".5" width="{CW-1}" height="{CH-1}" rx="12"/></clipPath>
  </defs>
  <style>
    text{{font-family:{FONT}}}
    {THEME}
    {COMET}
    .blink{{animation:blink 1.2s steps(1) infinite}}
    @keyframes blink{{0%,50%{{opacity:1}}50.01%,100%{{opacity:.15}}}}
    .breathe{{animation:breathe 5s ease-in-out infinite alternate}}
    @keyframes breathe{{from{{opacity:.12}}to{{opacity:.3}}}}
    {REDUCE}
  </style>
  <g clip-path="url(#c)">
    <rect width="{CW}" height="{CH}" class="bg"/>
    <circle class="breathe" cx="{CW-30}" cy="20" r="90" fill="{accent}" filter="url(#blur)"/>
    <rect width="{CW}" height="{CH}" fill="url(#grid)" opacity=".7"/>
  </g>
  <rect x=".5" y=".5" width="{CW-1}" height="{CH-1}" rx="12" fill="none" class="bd"/>
  <rect class="comet" x=".5" y=".5" width="{CW-1}" height="{CH-1}" rx="12" fill="none" stroke="url(#e)" stroke-width="1.6" pathLength="1000" stroke-dasharray="180 820" stroke-linecap="round" filter="url(#glow)"/>

  <g transform="translate(22,22)">
    <rect width="40" height="40" rx="10" fill="none" stroke="url(#e)" stroke-width="1.5"/>
    {glyph}
  </g>
  {extra}
  <text x="22" y="96" font-size="22" font-weight="800" class="t1">{name}</text>
  <text x="22" y="120" font-size="12" class="t2">{line1}</text>
  <text x="22" y="138" font-size="12" class="t3">{line2}</text>
  {"".join(pills)}
</svg>
'''
    write(fname, s)


card(
    "card-refbin.svg", "Refbin", "#00F0FF", "#A855F7",
    '<g fill="url(#e)"><rect x="10" y="10" width="8" height="8" rx="2"/><rect x="22" y="10" width="8" height="8" rx="2" opacity=".55"/>'
    '<rect x="10" y="22" width="8" height="8" rx="2" opacity=".55"/><rect class="blink" x="22" y="22" width="8" height="8" rx="2"/></g>',
    "Local-first macOS reference lib.", "75MB RAM · 1ms OCR · MCP server",
    ["Swift 6", "AppKit", "MCP"],
)
card(
    "card-3am.svg", "3am-in-prod", "#FF4D4D", "#F0B429",
    '<text x="7" y="26" font-size="15" font-weight="800" fill="#FF4D4D">&gt;</text><rect class="blink" x="20" y="14" width="10" height="14" fill="#F0B429"/>',
    "3 AM prod-outage simulator.", "Rust state engine · pseudo-tty",
    ["Rust", "WASM", "Preact"],
    extra=f'<text x="{CW-22}" y="40" text-anchor="end" font-size="13" font-weight="700" fill="#FF4D4D" class="blink">● 03:00</text>',
)
card(
    "card-sail.svg", "Sail", "#58A6FF", "#00F0FF",
    '<path d="M21 8 L21 30 L9 30 Z" fill="url(#e)"/><path d="M23 12 L31 30 L23 30 Z" fill="url(#e)" opacity=".55"/><path d="M7 33 H33" stroke="url(#e)" stroke-width="2" stroke-linecap="round"/>',
    "Clean native macOS proxy client", "built around sing-box.",
    ["Swift", "SwiftUI", "sing-box"],
)


# ───────────────────────────── config (editor) card ─────────────────────────────
def q(s):
    return f'<tspan class="st">"{html.escape(s)}"</tspan>'


def arr(items):
    inner = '<tspan class="op">, </tspan>'.join(q(i) for i in items)
    return f'<tspan class="br">[</tspan>{inner}<tspan class="br">]</tspan>'


def kv(k, v, pad):
    return f'<tspan class="k">{html.escape(k.ljust(pad))}</tspan><tspan class="op"> = </tspan>{v}'


def sec(name, comment=None):
    s = f'<tspan class="br">[</tspan><tspan class="sec">{name}</tspan><tspan class="br">]</tspan>'
    if comment:
        s += f'<tspan class="cm">  # {html.escape(comment)}</tspan>'
    return s


def cm(t):
    return f'<tspan class="cm"># {html.escape(t)}</tspan>'


LEFT = [  # unreadcode.toml
    cm("~/.config/unreadcode.toml"),
    sec("user"),
    kv("handle", q("unreadcode"), 6),
    kv("role", q("Backend → Native macOS & Systems"), 6),
    kv("home", q("/dev/null"), 6),
    "",
    sec("roots", "where I came from"),
    kv("langs", arr(["PHP", "Go", "Python"]), 5),
    kv("data", arr(["MySQL", "Redis"]), 5),
    kv("ops", arr(["Linux", "Docker"]), 5),
]
RIGHT = [  # now.toml
    cm("what I'm building right now"),
    sec("now"),
    kv("macos", arr(["Swift 6", "AppKit", "SwiftUI"]), 7),
    kv("systems", arr(["Rust", "WebAssembly"]), 7),
    kv("ai", arr(["Agents", "MCP servers"]), 7),
    "",
    sec("shipping"),
    kv("refbin", q("reference library"), 11),
    kv("3am-in-prod", q("outage simulator"), 11),
    kv("sail", q("sing-box client"), 11),
]

EW = 900
TB = 40          # title bar height
Y0, STEP = 72, 22
ROWS = max(len(LEFT), len(RIGHT)) + 1  # + one "~" row
SB_H = 30
EH = Y0 + STEP * (ROWS - 1) + 20 + SB_H
SB_Y = EH - SB_H
MID = EW // 2
GW = 44  # gutter width per pane
FS_CHAR = 8.4  # 14px mono


def pane(rows, x0, delay0, tilde=True):
    out = []
    gx = x0 + GW - 12
    cx = x0 + GW + 6
    for i, r in enumerate(rows):
        y = Y0 + i * STEP
        out.append(f'<text x="{gx}" y="{y}" text-anchor="end" class="ln">{i+1}</text>')
        if r:
            out.append(f'<text x="{cx}" y="{y}" class="row" style="animation-delay:{delay0 + i*0.12:.2f}s">{r}</text>')
    if tilde:
        out.append(f'<text x="{gx}" y="{Y0 + len(rows)*STEP}" text-anchor="end" class="tl">~</text>')
    return "".join(out)


# cursor-line highlight walks the key/value rows of the left pane, then the right pane
walk = [(0, r) for r in (2, 3, 4, 7, 8, 9)] + [(1, r) for r in (2, 3, 4, 7, 8, 9)]
n = len(walk)
kf = []
for j, (p, r) in enumerate(walk):
    a, b = j * 100 / n, (j + 1) * 100 / n - 0.01
    kf.append(f"{a:.2f}%,{b:.2f}%{{transform:translate({p*MID}px,{r*STEP}px)}}")
hl_kf = "".join(kf)
hl_y = Y0 - 16

editor = f'''<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="{EW}" height="{EH}" viewBox="0 0 {EW} {EH}" role="img" aria-label="unreadcode.toml and now.toml">
  <defs>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#00F0FF"/><stop offset=".5" stop-color="#A855F7"/><stop offset="1" stop-color="#FF2BD6"/></linearGradient>
    <linearGradient id="hl" x1="0" x2="1"><stop offset="0" stop-color="#A855F7" stop-opacity=".24"/><stop offset="1" stop-color="#A855F7" stop-opacity=".02"/></linearGradient>
    <filter id="glow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>
    <pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" class="grid"/></pattern>
    <clipPath id="c"><rect x=".5" y=".5" width="{EW-1}" height="{EH-1}" rx="14"/></clipPath>
  </defs>
  <style>
    text{{font-family:{FONT};font-size:14px;white-space:pre}}
    {THEME}
    {COMET}
    .bar{{fill:#161B22}} .gut{{fill:#0B0F15}} .tab{{fill:#0D1117}} .split{{stroke:#30363D}}
    .ln{{fill:#484F58}} .tl{{fill:#A855F7;opacity:.6}}
    .k{{fill:#7DF9FF}} .op{{fill:#6E7681}} .st{{fill:#A5F3A1}} .br{{fill:#C084FC}} .sec{{fill:#FF6AD5;font-weight:700}} .cm{{fill:#6E7681;font-style:italic}}
    .sb{{fill:#161B22}} .sbt{{fill:#9DA7B3;font-size:11.5px}} .mode{{fill:#0D1117;font-size:11.5px;font-weight:800}} .pos{{fill:#C084FC}}
    @media (prefers-color-scheme: light){{
      .bar{{fill:#EAEEF2}} .gut{{fill:#EFF2F5}} .tab{{fill:#F6F8FA}} .split{{stroke:#D0D7DE}}
      .ln{{fill:#A0A8B1}}
      .k{{fill:#0550AE}} .op{{fill:#6E7781}} .st{{fill:#116329}} .br{{fill:#8250DF}} .sec{{fill:#BF3989}} .cm{{fill:#8C959F}}
      .sb{{fill:#EAEEF2}} .sbt{{fill:#57606A}} .pos{{fill:#8250DF}}
    }}
    .row{{opacity:0;animation:in .45s cubic-bezier(.2,.7,.2,1) both}}
    @keyframes in{{from{{opacity:0;transform:translateX(-8px)}}to{{opacity:1;transform:none}}}}
    .hl{{animation:hl 15s steps(1) 2.4s infinite}}
    @keyframes hl{{{hl_kf}}}
    .blink{{animation:blink 1s steps(1) infinite}}
    @keyframes blink{{0%,50%{{opacity:1}}50.01%,100%{{opacity:0}}}}
    .breathe{{animation:breathe 6s ease-in-out infinite alternate}}
    @keyframes breathe{{from{{opacity:.10}}to{{opacity:.22}}}}
    {REDUCE}
  </style>

  <g clip-path="url(#c)">
    <rect width="{EW}" height="{EH}" class="bg"/>
    <circle class="breathe" cx="{EW-60}" cy="{EH-30}" r="150" fill="#A855F7" filter="url(#blur)"/>
    <circle class="breathe" cx="80" cy="60" r="110" fill="#00F0FF" filter="url(#blur)" style="animation-delay:-3s"/>
    <rect width="{EW}" height="{EH}" fill="url(#grid)" opacity=".45"/>

    <!-- title bar + tabs -->
    <rect width="{EW}" height="{TB}" class="bar"/>
    <rect x="86" y="8" width="196" height="32" rx="6" class="tab"/>
    <rect x="86" y="8" width="196" height="2" fill="url(#edge)"/>
    <text x="102" y="29" font-size="12" class="t1"><tspan fill="#F0B429">⚙</tspan> unreadcode.toml</text>
    <text x="268" y="29" font-size="12" text-anchor="end" class="t3">×</text>
    <text x="300" y="29" font-size="12" class="t3"><tspan fill="#7DF9FF">⚙</tspan> now.toml</text>
    <text x="{EW-20}" y="26" font-size="11" text-anchor="end" class="t3">nvim — :vsplit</text>

    <!-- gutters + split -->
    <rect x="0" y="{TB}" width="{GW}" height="{SB_Y-TB}" class="gut"/>
    <rect x="{MID}" y="{TB}" width="{GW}" height="{SB_Y-TB}" class="gut"/>
    <line x1="{MID}" y1="{TB}" x2="{MID}" y2="{SB_Y}" class="split"/>

    <!-- cursor-line highlight (walks both panes) -->
    <g class="hl">
      <rect x="{GW}" y="{hl_y}" width="{MID-GW}" height="{STEP}" fill="url(#hl)"/>
      <rect x="{GW}" y="{hl_y}" width="2" height="{STEP}" fill="#A855F7"/>
    </g>

    <!-- status bar -->
    <rect x="0" y="{SB_Y}" width="{EW}" height="{SB_H}" class="sb"/>
  </g>

  {pane(LEFT, 0, 0.2)}
  {pane(RIGHT, MID, 0.9)}

  <!-- status bar content (lualine-ish) -->
  <g transform="translate(0,{SB_Y})">
    <rect x="12" y="6" width="70" height="18" rx="9" fill="#00F0FF"/>
    <text x="47" y="19" text-anchor="middle" class="mode">NORMAL</text>
    <text x="96" y="19" class="sbt"><tspan fill="#A855F7">⎇</tspan> main   unreadcode.toml │ now.toml</text>
    <text x="{EW-20}" y="19" text-anchor="end" class="sbt">2 buffers · toml · utf-8 · LF   <tspan class="pos">0 errors</tspan></text>
  </g>

  <rect x=".5" y=".5" width="{EW-1}" height="{EH-1}" rx="14" fill="none" class="bd"/>
  <rect class="comet" x=".5" y=".5" width="{EW-1}" height="{EH-1}" rx="14" fill="none" stroke="url(#edge)" stroke-width="1.6" pathLength="1000" stroke-dasharray="140 860" stroke-linecap="round" filter="url(#glow)"/>
  <circle cx="24" cy="20" r="5.5" fill="#FF5F57"/><circle cx="43" cy="20" r="5.5" fill="#FEBC2E"/><circle cx="62" cy="20" r="5.5" fill="#28C840"/>
</svg>
'''
write("config.svg", editor)


# ───────────────────────────── divider ─────────────────────────────
divider = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="24" viewBox="0 0 900 24" role="img" aria-label="divider">
  <defs>
    <linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#00F0FF" stop-opacity="0"/><stop offset=".5" stop-color="#A855F7"/><stop offset="1" stop-color="#FF2BD6" stop-opacity="0"/></linearGradient>
  </defs>
  <style>
    .hr{{stroke:#30363D}} @media (prefers-color-scheme: light){{.hr{{stroke:#D0D7DE}}}}
    .run{{animation:run 4.5s cubic-bezier(.6,0,.4,1) infinite}}
    @keyframes run{{from{{transform:translateX(-220px)}}to{{transform:translateX(920px)}}}}
    {REDUCE}
  </style>
  <line x1="0" y1="12" x2="900" y2="12" class="hr"/>
  <rect class="run" x="0" y="11" width="200" height="2" fill="url(#g)"/>
  <rect x="444" y="6" width="12" height="12" transform="rotate(45 450 12)" fill="none" stroke="#A855F7"/>
</svg>
'''
write("divider.svg", divider)
print("ok")
