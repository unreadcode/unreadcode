"""Shared kawaii look for every generated SVG (banner, cards, about, languages)."""
import os
import random

FONT = ('ui-rounded,"SF Pro Rounded","Nunito","Quicksand","Varela Round","Arial Rounded MT Bold",'
        '"Hiragino Maru Gothic ProN","PingFang SC","Segoe UI",system-ui,sans-serif')

# shared theme: cozy night-purple by default, strawberry-milk via media query
THEME = """
    .bg{fill:#FFE6F1} .bd{stroke:#FFC4DE} .dot{fill:#FFD3E7}
    .t1{fill:#7A3A64} .t2{fill:#AE6B93} .t3{fill:#D297B8}
    .pill{fill:#FFF6FA;stroke:#FFC4DE}
    .paper{fill:#FFF8FB;stroke:#FFD0E5}
    .hr{stroke:#FFC4DE}
    .blob{opacity:.55}
    .pk{fill:#EE78AE} .lv{fill:#E48DBE} .mn{fill:#5CC4A0} .sk{fill:#EE90BA} .bt{fill:#E3A846}
    .s0{stop-color:#F27FB4} .s1{stop-color:#FF9FCB} .s2{stop-color:#F79AC2}
    @media (prefers-color-scheme: light){
      .bg{fill:#FFF0F7} .bd{stroke:#FFCCE3} .dot{fill:#FFDEEE}
      .t1{fill:#7A3A64} .t2{fill:#AE6B93} .t3{fill:#D29BBB}
      .pill{fill:#FFFFFF;stroke:#FFCCE3}
      .paper{fill:#FFFFFF;stroke:#FFD6E9}
      .hr{stroke:#FFCCE3}
      .blob{opacity:.5}
      .pk{fill:#EE78AE} .lv{fill:#E48DBE} .mn{fill:#5CC4A0} .sk{fill:#EE90BA} .bt{fill:#E3A846}
      .s0{stop-color:#F27FB4} .s1{stop-color:#FF9FCB} .s2{stop-color:#F79AC2}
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

PAIR_H = 660  # shared height of the side-by-side about/languages cards

PASTELS = ["#FFB3D6", "#FFC2DF", "#FFD0E6", "#FFCDB8", "#FFE3A3", "#F9BCE0"]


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


# ───────────────────────────── seasonal snow ─────────────────────────────
def winter(today=None):
    """Dec–Feb. Cards rebuilt by the Action follow this; static assets set SNOW at build time."""
    import datetime as _dt
    m = (today or _dt.date.today()).month
    return m in (12, 1, 2)


FLAKE = ("M0,-7 V7 M-6.06,-3.5 L6.06,3.5 M-6.06,3.5 L6.06,-3.5 "
         "M-2,-5.5 L0,-4 L2,-5.5 M-2,5.5 L0,4 L2,5.5")


def snow_css(h):
    return (".flake{animation-name:snowfall;animation-timing-function:linear;animation-iteration-count:infinite}"
            ".flake.b{animation-name:snowfallb}"
            ".twirl{transform-box:fill-box;transform-origin:center;animation:twirl 6s linear infinite}"
            "@keyframes twirl{to{transform:rotate(360deg)}}"
            f"@keyframes snowfall{{0%{{transform:translate(0,-16px)}}50%{{transform:translate(14px,{h/2:.0f}px)}}100%{{transform:translate(-4px,{h+16}px)}}}}"
            f"@keyframes snowfallb{{0%{{transform:translate(0,-16px)}}50%{{transform:translate(-14px,{h/2:.0f}px)}}100%{{transform:translate(6px,{h+16}px)}}}}")


def snow(n, w, h, seed=11):
    """White flakes + dots with a soft pink outline so they read on pastel pink; needs snow_css(h)."""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x = rnd.uniform(8, w - 8)
        dur = rnd.uniform(9, 16)
        delay = -rnd.uniform(0, dur)
        cls = "flake b" if i % 2 else "flake"
        if i % 3 == 0:  # little round snow dot
            r = rnd.uniform(2.4, 4.0)
            shape = f'<circle r="{r:.1f}" fill="#FFFFFF" stroke="#EC9CC1" stroke-width="1.1"/>'
        else:
            s = rnd.uniform(.95, 1.6)
            shape = (f'<g transform="scale({s:.2f})"><g class="twirl" style="animation-delay:{delay:.1f}s">'
                     f'<path d="{FLAKE}" fill="none" stroke="#EC9CC1" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
                     f'<path d="{FLAKE}" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
                     f'</g></g>')
        out.append(f'<g transform="translate({x:.0f},0)"><g class="{cls}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">{shape}</g></g>')
    return "".join(out)
