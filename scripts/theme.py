"""Shared look for every generated SVG (banner, cards, config, languages)."""
import os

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


def write_variants(out, name, s):
    """Emit <name>-dark.svg and <name>-light.svg.

    GitHub picks between them with <picture> + prefers-color-scheme, which follows
    the GitHub theme; a media query inside an <img> SVG follows the OS instead.
    """
    q = "@media (prefers-color-scheme: light)"
    assert q in s, name
    base = name[:-4]
    for suffix, rule in (("dark", "@media not all"), ("light", "@media all")):
        with open(os.path.join(out, f"{base}-{suffix}.svg"), "w") as f:
            f.write(s.replace(q, rule))
