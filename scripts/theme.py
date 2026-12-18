"""Shared kawaii look for every generated SVG (banner, cards, about, languages)."""
import os
import random

FONT = ('ui-rounded,"SF Pro Rounded","Nunito","Quicksand","Varela Round","Arial Rounded MT Bold",'
        '"Hiragino Maru Gothic ProN","PingFang SC","Segoe UI",system-ui,sans-serif')

# shared theme: cozy night-purple by default, strawberry-milk via media query
THEME = """
    .bg{fill:#1F1A2E} .bd{stroke:#4A3B5C} .dot{fill:#342A48}
    .t1{fill:#FFF0F7} .t2{fill:#E3C9EC} .t3{fill:#A890B8}
    .pill{fill:#2B2340;stroke:#5A4672}
    .paper{fill:#262037;stroke:#4A3B5C}
    .hr{stroke:#3E3352}
    .blob{opacity:.30}
    .pk{fill:#FF9ECF} .lv{fill:#C9B0FF} .mn{fill:#8EF0D0} .sk{fill:#9AD8FF} .bt{fill:#FFE08F}
    .s0{stop-color:#FFB3DA} .s1{stop-color:#C9B0FF} .s2{stop-color:#9AD8FF}
    @media (prefers-color-scheme: light){
      .bg{fill:#FFF6FB} .bd{stroke:#FFC9E2} .dot{fill:#FCE1EE}
      .t1{fill:#5A3A63} .t2{fill:#86668F} .t3{fill:#B69BBE}
      .pill{fill:#FFFFFF;stroke:#FFC9E2}
      .paper{fill:#FFFFFF;stroke:#FFD3E7}
      .hr{stroke:#FBD3E6}
      .blob{opacity:.40}
      .pk{fill:#E8559F} .lv{fill:#8B6CE0} .mn{fill:#25A77F} .sk{fill:#3A98D6} .bt{fill:#D9961A}
      .s0{stop-color:#FF7EB9} .s1{stop-color:#A884FF} .s2{stop-color:#58B7F0}
    }
"""

# stitched border that slowly crawls around, plus twinkling sparkles
STITCH = """
    .stitch{animation:march 30s linear infinite}
    @keyframes march{to{stroke-dashoffset:-300}}
    .tw{transform-box:fill-box;transform-origin:center;animation:tw 2.6s ease-in-out infinite}
    @keyframes tw{0%,100%{opacity:.25;transform:scale(.45) rotate(0)}50%{opacity:1;transform:scale(1) rotate(45deg)}}
    .bob{animation:bob 2.4s ease-in-out infinite alternate}
    @keyframes bob{to{transform:translateY(-5px)}}
"""

REDUCE = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"

PASTELS = ["#FF9ECF", "#C9B0FF", "#9AD8FF", "#8EF0D0", "#FFE08F", "#FFB89A"]


def sparkle(x, y, r, color, delay=0.0):
    """Four-point anime sparkle that twinkles."""
    d = f"M0,{-r} Q0,0 {r},0 Q0,0 0,{r} Q0,0 {-r},0 Q0,0 0,{-r}Z"
    return (f'<g transform="translate({x},{y})"><path class="tw" style="animation-delay:{delay:.2f}s" '
            f'd="{d}" fill="{color}"/></g>')


def heart(x, y, s, color, cls="", style=""):
    d = "M0,3 C-1,-1 -7,-2 -7,3 C-7,7 -2,9 0,12 C2,9 7,7 7,3 C7,-2 1,-1 0,3Z"
    c = f' class="{cls}"' if cls else ""
    st = f' style="{style}"' if style else ""
    return f'<g transform="translate({x},{y}) scale({s})"><path{c}{st} d="{d}" fill="{color}"/></g>'


PETAL_CSS = """
    .petal{animation-name:fall;animation-timing-function:linear;animation-iteration-count:infinite}
    .petal.b{animation-name:fallb}
    .spin{transform-box:fill-box;transform-origin:center;animation:spin 3.2s ease-in-out infinite alternate}
    @keyframes spin{from{transform:rotate(-35deg) scaleX(1)}to{transform:rotate(40deg) scaleX(.55)}}
"""


def petals(n, w, h, seed=3):
    """Sakura petals drifting down across a w×h box; needs PETAL_CSS + petal_keyframes(h)."""
    rnd = random.Random(seed)
    d = "M0,-6 C5,-10 10,-3 7,3 C5,7 2,8 0,10 C-2,8 -5,7 -7,3 C-10,-3 -5,-10 0,-6Z"
    out = []
    for i in range(n):
        x = rnd.uniform(10, w - 10)
        dur = rnd.uniform(7, 13)
        delay = -rnd.uniform(0, dur)
        s = rnd.uniform(.55, 1.05)
        col = rnd.choice(["#FFB3DA", "#FFC9E2", "#FF9ECF", "#FFD6EA"])
        cls = "petal b" if i % 2 else "petal"
        out.append(
            f'<g transform="translate({x:.0f},0)"><g class="{cls}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">'
            f'<g transform="scale({s:.2f})"><path class="spin" style="animation-delay:{delay/3:.1f}s" d="{d}" fill="{col}" opacity=".85"/></g></g></g>'
        )
    return "".join(out)


def petal_keyframes(h):
    return (f"@keyframes fall{{0%{{transform:translate(0,-20px)}}50%{{transform:translate(28px,{h/2:.0f}px)}}"
            f"100%{{transform:translate(-6px,{h+20}px)}}}}"
            f"@keyframes fallb{{0%{{transform:translate(0,-20px)}}50%{{transform:translate(-30px,{h/2:.0f}px)}}"
            f"100%{{transform:translate(10px,{h+20}px)}}}}")


def dots_pattern(pid="dots", step=18, r=1.6):
    return (f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{step/4}" cy="{step/4}" r="{r}" class="dot"/>'
            f'<circle cx="{step*3/4}" cy="{step*3/4}" r="{r}" class="dot"/></pattern>')


def write_variants(out, name, s):
    """Emit <name>-dark.svg and <name>-light.svg.

    GitHub picks between them with <picture> + prefers-color-scheme, which follows
    the GitHub theme; a media query inside an <img> SVG follows the OS instead.
    """
    q = "@media (prefers-color-scheme: light)"
    assert q in s, name
    base = name[:-4]
    os.makedirs(out, exist_ok=True)
    for suffix, rule in (("dark", "@media not all"), ("light", "@media all")):
        with open(os.path.join(out, f"{base}-{suffix}.svg"), "w") as f:
            f.write(s.replace(q, rule))
