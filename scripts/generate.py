#!/usr/bin/env python3
"""
Generate clean, flat, animated dual-theme (dark & light) SVG assets and README.md
for Jeet Rathod's GitHub profile (JeetR138).

Pure-CSS animations with deliberate, noticeable scroll-paced cascade timing
across sections (zero JS, respects prefers-reduced-motion).
"""

from __future__ import annotations

import html
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets" / "v12"

# Refined modern-pixel bitmap font (8 rows tall, crisp proportions — clean, not chunky)
PIXEL_FONT: dict[str, list[str]] = {
    "J": [
        "  ###",
        "   # ",
        "   # ",
        "   # ",
        "   # ",
        "#  # ",
        "#  # ",
        " ##  ",
    ],
    "R": [
        "#### ",
        "#   #",
        "#   #",
        "#### ",
        "# #  ",
        "#  # ",
        "#   #",
        "#   #",
    ],
    "e": [
        "     ",
        "     ",
        " ### ",
        "#   #",
        "#####",
        "#    ",
        "#   #",
        " ### ",
    ],
    "t": [
        " #  ",
        " #  ",
        "####",
        " #  ",
        " #  ",
        " #  ",
        " # #",
        "  # ",
    ],
    "a": [
        "     ",
        "     ",
        " ### ",
        "    #",
        " ####",
        "#   #",
        "#   #",
        " ####",
    ],
    "h": [
        "#    ",
        "#    ",
        "#### ",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
    ],
    "o": [
        "     ",
        "     ",
        " ### ",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        " ### ",
    ],
    "d": [
        "    #",
        "    #",
        " ####",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        " ####",
    ],
}

# Tiny crisp 5x5 pixel star for repo star badges
PIXEL_STAR = [
    "  #  ",
    " ### ",
    "#####",
    " ### ",
    "#   #",
]

# Tiny crisp 4x5 pixel right arrow for card pipeline strips
PIXEL_ARROW = [
    "  # ",
    "   #",
    "####",
    "   #",
    "  # ",
]


# Classic Chrome-dino 2-frame flapping pixel Pterodactyl (facing left toward T-Rex)
PTERO_A = [
    "     ##      ",
    "     ###     ",
    "  #  ####    ",
    " ###E#####   ",
    "###########  ",
    "    ######## ",
    "     ##### ##",
    "             ",
]
PTERO_B = [
    "             ",
    "  #          ",
    " ###E#####   ",
    "###########  ",
    "    ######## ",
    "     ####  ##",
    "     ###     ",
    "     ##      ",
]

# Minimal pixel cloud (faint sky detail)
CLOUD_PIXELS = [
    "     #####     ",
    "   #########   ",
    " ############# ",
    "###############",
]

def trex_body_and_legs(color: str, eye_color: str, px: float = 0.80, y0: float = 0.0) -> tuple[str, str, str]:
    """Split exact 21x22 avatar T-Rex into upper body + 2 crisp alternating running leg frames."""
    body_rows = TREX_PIXELS[:18]
    body_rects = []
    for r, row in enumerate(body_rows):
        for c, ch in enumerate(row):
            if ch == "#":
                body_rects.append(
                    f'<rect x="{c * px:.2f}" y="{y0 + r * px:.2f}" width="{px:.2f}" height="{px:.2f}" fill="{color}"/>'
                )
            elif ch == "E":
                body_rects.append(
                    f'<rect x="{c * px:.2f}" y="{y0 + r * px:.2f}" width="{px:.2f}" height="{px:.2f}" fill="{eye_color}"/>'
                )
    legs_a_rows = [
        "     ###  ##         ",
        "     ##    #         ",
        "     #               ",
        "     ##              ",
    ]
    legs_b_rows = [
        "     ###  ##         ",
        "     ##   ##         ",
        "           #         ",
        "           ##        ",
    ]
    def make_legs(rows):
        rs = []
        for r, row in enumerate(rows, start=18):
            for c, ch in enumerate(row):
                if ch == "#":
                    rs.append(
                        f'<rect x="{c * px:.2f}" y="{y0 + r * px:.2f}" width="{px:.2f}" height="{px:.2f}" fill="{color}"/>'
                    )
        return f'<g shape-rendering="crispEdges">{"".join(rs)}</g>'

    return (
        f'<g shape-rendering="crispEdges">{"".join(body_rects)}</g>',
        make_legs(legs_a_rows),
        make_legs(legs_b_rows),
    )


def render_pixel_text(
    text: str,
    x0: float,
    y0: float,
    px: float,
    gap: float,
    color: str,
    char_classes: list[str] | None = None,
) -> tuple[str, float]:
    """Render sleek rounded-micro-pixel text (modern LED feel, not chunky retro)."""
    cx = x0
    step = px + gap
    parts = []
    for idx, ch in enumerate(text):
        if ch == " ":
            cx += step * 2.8
            continue
        glyph = PIXEL_FONT[ch]
        gw = len(glyph[0])
        cls = f' class="{char_classes[idx]}"' if char_classes else ""
        rects = []
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "#":
                    rects.append(
                        f'<rect x="{cx + c * step:.2f}" y="{y0 + r * step:.2f}" '
                        f'width="{px:.2f}" height="{px:.2f}" rx="0.35" fill="{color}"/>'
                    )
        parts.append(f'<g{cls}>{"".join(rects)}</g>')
        cx += gw * step + step * 1.1
    return "".join(parts), cx

# Crisp 8x8 pixel section icons matching the T-Rex visual language
PIXEL_ICONS = {
    "folder": [
        "###     ",
        "########",
        "#      #",
        "#      #",
        "#      #",
        "#      #",
        "########",
        "        ",
    ],
    "flask": [
        "  ####  ",
        "   ##   ",
        "   ##   ",
        "  #  #  ",
        " #    # ",
        " ###### ",
        "########",
        "        ",
    ],
    "layers": [
        "   ##   ",
        " ###### ",
        "##    ##",
        " ###### ",
        "## ## ##",
        " ###### ",
        "   ##   ",
        "        ",
    ],
}

# Crisp tiny pixel cactus for Chrome-dino footer runner
CACTUS_PIXELS = [
    "  #  ",
    "  #  ",
    "# #  ",
    "# # #",
    "### #",
    "  ###",
    "  #  ",
    "  #  ",
    "  #  ",
]


def pixel_grid(pattern: list[str], color: str, px: float, x0: float, y0: float) -> str:
    rects = []
    for r, row in enumerate(pattern):
        for c, ch in enumerate(row):
            if ch == "#":
                rects.append(
                    f'<rect x="{x0 + c * px:.2f}" y="{y0 + r * px:.2f}" width="{px:.2f}" height="{px:.2f}" fill="{color}"/>'
                )
    return f'<g shape-rendering="crispEdges">{"".join(rects)}</g>'

# Exact 21x22 pixel T-Rex silhouette extracted directly from Jeet's avatar
TREX_PIXELS = [
    "            ######## ",
    "           ##E#######",
    "           ##########",
    "           ##########",
    "           ##########",
    "           #####     ",
    "           ########  ",
    "#         #####      ",
    "#       #######      ",
    "##     ##########    ",
    "###   ######### #    ",
    "###############      ",
    "###############      ",
    " ##############      ",
    "  ############       ",
    "   ##########        ",
    "    ########         ",
    "    ########         ",
    "     ###  ##         ",
    "     ##    #         ",
    "     #     #         ",
    "     ##    ##        ",
]


def trex_sprite(color: str, eye_color: str, px: float = 2.0, x0: float = 0.0, y0: float = 0.0) -> str:
    rects = []
    for r, row in enumerate(TREX_PIXELS):
        for c, ch in enumerate(row):
            if ch == "#":
                rects.append(
                    f'<rect x="{x0 + c * px:.2f}" y="{y0 + r * px:.2f}" width="{px:.2f}" height="{px:.2f}" fill="{color}"/>'
                )
            elif ch == "E":
                rects.append(
                    f'<rect x="{x0 + c * px:.2f}" y="{y0 + r * px:.2f}" width="{px:.2f}" height="{px:.2f}" fill="{eye_color}"/>'
                )
    return f'<g shape-rendering="crispEdges">{"".join(rects)}</g>'

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', 'SF Mono', SFMono-Regular, ui-monospace, Menlo, Consolas, 'Liberation Mono', monospace"

LINKEDIN_URL = "https://www.linkedin.com/in/jeet-khimchand-rathod"
EMAIL = "jeet.khimchand.rathod@gmail.com"

# Measured exact x-offsets for "Jeet Rathod" at 44px bold sans (-1.2 tracking)
NAME_TEXT = "Jeet Rathod"
NAME_XS = [0, 23.72, 47.31, 70.91, 85.7, 93.58, 120.27, 143.52, 158.31, 183.2, 207.56]

THEMES = {
    "dark": {
        "bg": "#0e1116",
        "bar": "#161a22",
        "border": "#262c36",
        "rule": "#1e242e",
        "text": "#e6eaf0",
        "body": "#b8c0cc",
        "muted": "#727b89",
        "dim": "#4e5663",
        "accent": "#f97932",     # exact orange sampled from profile picture
        "key": "#9fb1c8",        # muted slate-blue for code keys
        "str": "#a8c7a3",        # soft muted sage for code strings
        "live": "#3fb950",       # subtle active dot
    },
    "light": {
        "bg": "#ffffff",
        "bar": "#f4f6f8",
        "border": "#dce1e7",
        "rule": "#eaeef2",
        "text": "#161a20",
        "body": "#434b57",
        "muted": "#66707f",
        "dim": "#8c95a3",
        "accent": "#d95816",     # crisp high-contrast orange for light mode
        "key": "#35537a",        # muted ink-blue for code keys
        "str": "#2c6b43",        # muted forest green for code strings
        "live": "#1a7f37",
    },
}

SHARED_CSS = f"""
  .s {{ font-family: {SANS}; }}
  .m {{ font-family: {MONO}; }}
  .k {{ animation: on .04s ease-out both; }}
  .f {{ animation: up .85s cubic-bezier(0.22, 1, 0.36, 1) both; }}
  .fs {{ animation: up-sm .75s cubic-bezier(0.22, 1, 0.36, 1) both; }}
  .draw {{ stroke-dasharray: 900; stroke-dashoffset: 900; animation: draw 1.1s ease-out both; }}
  .b {{ animation: on .04s both, blink 1.05s steps(1) infinite; }}
  .p {{ animation: pulse 2.6s ease-in-out infinite; }}
  @keyframes on {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
  @keyframes up {{ from {{ opacity: 0; transform: translateY(16px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes up-sm {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .25; }} }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; opacity: 1 !important; transform: none !important; stroke-dashoffset: 0 !important; }}
  }}
""".strip()


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def bar_header(w: int, h_bar: int, t: dict[str, str], rx: int = 10) -> str:
    return (
        f'<path d="M0.5 {h_bar}V{rx + 0.5}A{rx} {rx} 0 0 1 {rx + 0.5} 0.5'
        f'H{w - rx - 0.5}A{rx} {rx} 0 0 1 {w - 0.5} {rx + 0.5}V{h_bar}Z" fill="{t["bar"]}"/>'
        f'<line x1="0.5" y1="{h_bar}" x2="{w - 0.5}" y2="{h_bar}" stroke="{t["border"]}"/>'
    )


def hero_cycle_css() -> str:
    """
    Build clean 16s loop keyframes for hero typing so visitors always catch the
    animation even if they scroll away and come back.
    Each element has its own exact reveal timestamp (t_on) and stays fully
    visible until 93% (~14.9s), then gently fades for a smooth replay.
    """
    return """
  @media (prefers-reduced-motion: reduce) {
    .hl, .hc, .hb { animation: none !important; opacity: 1 !important; transform: none !important; }
  }
"""


def make_hero_kf(cls: str, delay_s: float, slide: bool = False, period: float = 45.0) -> tuple[str, str]:
    """Return CSS rule for a long-hold looped reveal (readable ~39s, quick 0.6s reset)."""
    p_start = max(0.0, min(90.0, (delay_s / period) * 100.0))
    if slide:
        p_done = min(96.0, p_start + 1.9)  # ~0.85s gentle glide
        rule = (
            f".{cls}{{animation:{cls} {period:.1f}s cubic-bezier(0.22,1,0.36,1) infinite both}}"
            f"@keyframes {cls}{{"
            f"0%,{p_start:.2f}%{{opacity:0;transform:translateY(10px)}}"
            f"{p_done:.2f}%,97.6%{{opacity:1;transform:translateY(0)}}"
            f"98.8%,100%{{opacity:0;transform:translateY(0)}}}}"
        )
    else:
        p_done = min(96.0, p_start + 0.14)  # crisp typewriter pop
        rule = (
            f".{cls}{{animation:{cls} {period:.1f}s linear infinite both}}"
            f"@keyframes {cls}{{"
            f"0%,{p_start:.2f}%{{opacity:0}}"
            f"{p_done:.2f}%,97.6%{{opacity:1}}"
            f"98.8%,100%{{opacity:0}}}}"
        )
    return cls, rule


def render_hero(theme: str) -> str:
    t = THEMES[theme]
    w, h = 880, 308
    alt = (
        "Jeet Rathod. AI Engineer. Focused on AI automation and integrating "
        "intelligent software into business applications to streamline workflows, "
        "boost efficiency, and solve real problems. Based in Mumbai, India."
    )

    extra_rules: list[str] = []
    seq = 0

    def reg(delay_s: float, slide: bool = False) -> str:
        nonlocal seq
        seq += 1
        cls, rule = make_hero_kf(f"h{seq}", delay_s, slide=slide)
        extra_rules.append(rule)
        return cls

    # 1. Name rendered in sleek refined modern-pixel bitmap, typed letter-by-letter!
    name_classes = []
    for i, ch in enumerate(NAME_TEXT):
        if ch == " ":
            name_classes.append("")
        else:
            name_classes.append(reg(0.25 + i * 0.11, slide=False))
    name_svg, name_end_x = render_pixel_text(
        NAME_TEXT, x0=34, y0=71, px=4.3, gap=0.18, color=t["text"], char_classes=name_classes
    )
    trex_body_svg, trex_legs_a, trex_legs_b = trex_body_and_legs(t["accent"], "#ffffff", px=0.80)

    # 2. Title types cleanly after name (~1.0s)
    role_parts = []
    role_cw = 13.5 * 0.602
    for i, ch in enumerate("AI Engineer"):
        if ch == " ":
            continue
        cls = reg(1.55 + i * 0.085, slide=False)
        role_parts.append(
            f'<text x="{34 + i * role_cw:.2f}" y="136" class="m {cls}" font-size="13.5" font-weight="600" '
            f'fill="{t["accent"]}">{esc(ch)}</text>'
        )
    role_svg = "".join(role_parts)

    # 3. Bio glides up smoothly (~2.5s -> 3.6s)
    bio1_cls = reg(2.55, slide=True)
    bio2_cls = reg(2.80, slide=True)
    bio3_cls = reg(3.05, slide=True)

    # 4. Bottom metadata row glides up (~3.25s -> 3.9s)
    meta1_cls = reg(3.35, slide=True)
    meta2_cls = reg(3.55, slide=True)
    meta3_cls = reg(3.75, slide=True)

    # 5. Right-side Python class block types gracefully line-by-line (~1.8s -> 5.3s)
    code_x = 548
    cw = 12.2 * 0.602
    code_lines = [
        (1.85, 82, f'<tspan fill="{t["accent"]}">class</tspan> <tspan fill="{t["text"]}" font-weight="600">JeetRathod</tspan><tspan fill="{t["muted"]}">:</tspan>'),
        (2.30, 106, f'<tspan fill="{t["key"]}">    role</tspan> <tspan fill="{t["muted"]}">=</tspan> <tspan fill="{t["str"]}">&quot;AI Engineer&quot;</tspan>'),
        (2.75, 130, f'<tspan fill="{t["key"]}">    focus</tspan> <tspan fill="{t["muted"]}">= [</tspan>'),
        (3.15, 152, f'<tspan fill="{t["str"]}">        &quot;workflow automation&quot;</tspan><tspan fill="{t["muted"]}">,</tspan>'),
        (3.55, 174, f'<tspan fill="{t["str"]}">        &quot;ai integration&quot;</tspan><tspan fill="{t["muted"]}">,</tspan>'),
        (3.95, 196, f'<tspan fill="{t["str"]}">        &quot;computer vision&quot;</tspan><tspan fill="{t["muted"]}">,</tspan>'),
        (4.30, 218, f'<tspan fill="{t["muted"]}">    ]</tspan>'),
        (4.65, 242, f'<tspan fill="{t["key"]}">    base</tspan> <tspan fill="{t["muted"]}">=</tspan> <tspan fill="{t["str"]}">&quot;Mumbai, India&quot;</tspan>'),
    ]
    code_svg = "\n  ".join(
        f'<g class="{reg(delay, slide=True)}"><text x="{code_x}" y="{y}" class="m" font-size="12.2" xml:space="preserve">{content}</text></g>'
        for delay, y, content in code_lines
    )

    # Final line: `    handle = "@JeetR138"` typed frame-by-frame (5.05s -> 6.15s)
    prefix_cls = reg(5.05, slide=False)
    prefix_str = "    handle = "
    prefix_svg = (
        f'<g class="{prefix_cls}">'
        f'<text x="{code_x}" y="266" class="m" font-size="12.2" xml:space="preserve">'
        f'<tspan fill="{t["key"]}">    handle</tspan> <tspan fill="{t["muted"]}">=</tspan></text></g>'
    )
    handle_val = '"@JeetR138"'
    handle_x = code_x + len(prefix_str) * cw
    handle_parts = []
    for i, ch in enumerate(handle_val):
        cls = reg(5.20 + i * 0.09, slide=False)
        handle_parts.append(
            f'<text x="{handle_x + i * cw:.2f}" y="266" class="m {cls}" font-size="12.2" '
            f'fill="{t["str"]}">{esc(ch)}</text>'
        )
    handle_svg = "".join(handle_parts)
    cursor_x = handle_x + len(handle_val) * cw + 4

    # Tiny vertical typing caret indicator during the name? Keep hero clean: persistent blinking amber caret at end!
    hero_rules = "\n  ".join(extra_rules)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(alt)}">
  <title>{esc(alt)}</title>
  <style>
  {SHARED_CSS}
  {hero_rules}
  .roam-pos {{ animation: roamPos 30s ease-in-out infinite; }}
  .roam-flip {{ transform-box: fill-box; transform-origin: center; animation: roamFlip 30s steps(1) infinite; }}
  .roam-bob {{ animation: roamBob 0.34s ease-in-out infinite; }}
  .leg-a {{ animation: legA 0.24s steps(1) infinite; }}
  .leg-b {{ animation: legB 0.24s steps(1) infinite; }}
  .hero-wing-a {{ animation: legA 0.45s steps(1) infinite; }}
  .hero-wing-b {{ animation: legB 0.45s steps(1) infinite; }}
  @keyframes roamBob {{
    0%, 100% {{ transform: translateY(0px); }}
    50% {{ transform: translateY(-2.0px); }}
  }}
  @keyframes legA {{
    0%, 49.9% {{ opacity: 1; }}
    50%, 100% {{ opacity: 0; }}
  }}
  @keyframes legB {{
    0%, 49.9% {{ opacity: 0; }}
    50%, 100% {{ opacity: 1; }}
  }}
  @keyframes roamPos {{
    0%   {{ transform: translate(532px, 42px); }}
    5%   {{ transform: translate(662px, 42px); }}
    7%   {{ transform: translate(684px, 39px); }}
    9%   {{ transform: translate(710px, 42px); }}
    12%  {{ transform: translate(840px, 42px); }}
    15%  {{ transform: translate(840px, 42px); }}
    17%  {{ transform: translate(848px, 50px); }}
    26%  {{ transform: translate(848px, 286px); }}
    29%  {{ transform: translate(848px, 286px); }}
    37%  {{ transform: translate(540px, 286px); }}
    40%  {{ transform: translate(511px, 260px); }}
    43%  {{ transform: translate(482px, 286px); }}
    47%  {{ transform: translate(212px, 286px); }}
    49%  {{ transform: translate(181px, 278px); }}
    51%  {{ transform: translate(152px, 286px); }}
    54%  {{ transform: translate(12px, 286px); }}
    56%  {{ transform: translate(12px, 286px); }}
    59%  {{ transform: translate(12px, 260px); }}
    62%  {{ transform: translate(12px, 230px); }}
    64%  {{ transform: translate(34px, 230px); }}
    76%  {{ transform: translate(414px, 230px); }}
    79%  {{ transform: translate(441px, 204px); }}
    82%  {{ transform: translate(468px, 230px); }}
    85%  {{ transform: translate(486px, 230px); }}
    87%  {{ transform: translate(495px, 212px); }}
    94%  {{ transform: translate(495px, 48px); }}
    97%  {{ transform: translate(504px, 42px); }}
    100% {{ transform: translate(532px, 42px); }}
  }}
  @keyframes roamFlip {{
    0%   {{ transform: scaleX(1); }}
    14%  {{ transform: scaleX(-1); }}
    16%  {{ transform: scaleX(1); }}
    27%  {{ transform: scaleX(-1); }}
    54%  {{ transform: scaleX(1); }}
    83%  {{ transform: scaleX(-1); }}
    85%  {{ transform: scaleX(1); }}
    100% {{ transform: scaleX(1); }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    g, text, rect, line {{ animation: none !important; opacity: 1 !important; transform: none !important; }}
    .leg-b, .hero-wing-b {{ opacity: 0 !important; }}
    .roam-pos {{ transform: translate(374px, 230px) !important; }}
  }}
  </style>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>
  {bar_header(w, 38, t)}

  <!-- Minimal file bar -->
  <rect class="p" x="20" y="15" width="8" height="8" rx="2" fill="{t["accent"]}"/>
  <text x="36" y="23.5" class="m" font-size="12" fill="{t["body"]}">profile.py</text>
  <text x="116" y="23.5" class="m" font-size="11.5" fill="{t["dim"]}">—  JeetR138</text>
  <text x="{w - 20}" y="23.5" class="m" font-size="11.5" fill="{t["dim"]}" text-anchor="end">Python</text>

  <!-- Subtle column divider -->
  <line x1="518" y1="62" x2="518" y2="{h - 24}" stroke="{t["rule"]}" stroke-width="1"/>

  <!-- Left: slow, noticeable typing + playful pixel T-Rex -->
  {name_svg}
  <!-- Tiny pixel world obstacles along roaming T-Rex corridors (zero text overlap) -->
  {pixel_grid(CLOUD_PIXELS, "#242b36" if theme == "dark" else "#dde3ea", px=1.15, x0=394, y0=60)}
  {pixel_grid(CLOUD_PIXELS, "#242b36" if theme == "dark" else "#dde3ea", px=1.0, x0=764, y0=45)}
  <g class="hero-wing-a">{pixel_grid(PTERO_A, t["muted"], px=1.15, x0=432, y0=86)}</g>
  <g class="hero-wing-b">{pixel_grid(PTERO_B, t["muted"], px=1.15, x0=432, y0=86)}</g>
  {pixel_grid(CACTUS_PIXELS, t["muted"], px=1.1, x0=690, y0=60 - 9 * 1.1)}
  {pixel_grid(CACTUS_PIXELS, t["muted"], px=1.25, x0=446, y0=248 - 9 * 1.25 + 0.5)}
  {pixel_grid(CACTUS_PIXELS, t["muted"], px=1.25, x0=516, y0=304 - 9 * 1.25 + 0.5)}
  {pixel_grid(CACTUS_PIXELS, t["muted"], px=1.1, x0=180, y0=304 - 9 * 1.1)}
  {pixel_grid(CACTUS_PIXELS, t["muted"], px=0.95, x0=189, y0=304 - 9 * 0.95)}

  <!-- Tiny living exact-avatar pixel T-Rex with real 2-frame running legs + bounce -->
  <g class="roam-pos">
    <g class="roam-flip">
      <g class="roam-bob">
        {trex_body_svg}
        <g class="leg-a">{trex_legs_a}</g>
        <g class="leg-b">{trex_legs_b}</g>
      </g>
    </g>
  </g>
  {role_svg}

  <g class="{bio1_cls}"><text x="34" y="174" class="s" font-size="14.5" fill="{t["body"]}">Focused on AI automation and integrating intelligent</text></g>
  <g class="{bio2_cls}"><text x="34" y="197" class="s" font-size="14.5" fill="{t["body"]}">software into business applications to streamline</text></g>
  <g class="{bio3_cls}"><text x="34" y="220" class="s" font-size="14.5" fill="{t["body"]}">workflows, boost efficiency, and solve real problems.</text></g>

  <!-- Quiet bottom row -->
  <line class="draw" style="animation-delay:3.20s" x1="34" y1="248" x2="492" y2="248" stroke="{t["rule"]}"/>
  <g class="{meta1_cls}">
    <text x="34" y="274" class="m" font-size="11.5" fill="{t["muted"]}">role</text>
    <text x="74" y="274" class="m" font-size="11.5" fill="{t["text"]}">AI Engineer</text>
    <rect class="p" x="162" y="267" width="5.5" height="5.5" fill="{t["live"]}" shape-rendering="crispEdges"/>
  </g>
  <g class="{meta2_cls}">
    <text x="190" y="274" class="m" font-size="11.5" fill="{t["muted"]}">base</text>
    <text x="232" y="274" class="m" font-size="11.5" fill="{t["text"]}">Mumbai, India</text>
  </g>
  <g class="{meta3_cls}">
    <text x="372" y="274" class="m" font-size="11.5" fill="{t["muted"]}">repos</text>
    <text x="422" y="274" class="m" font-size="11.5" fill="{t["text"]}">8 public</text>
  </g>

  <!-- Right: Python class card typing line-by-line -->
  {code_svg}
  {prefix_svg}
  {handle_svg}
  <rect class="b" x="{cursor_x:.2f}" y="255" width="6.5" height="12.5" fill="{t["accent"]}" style="animation-delay:0.20s,0.20s"/>
</svg>
'''


def render_link(theme: str, label: str, text: str, icon: str, delay: float = 0.0) -> str:
    t = THEMES[theme]
    h = 36
    text_w = len(text) * 7.25
    w = int(round(36 + text_w + 30))

    if icon == "linkedin":
        icon_svg = (
            f'<rect x="12" y="11" width="14" height="14" rx="2.5" fill="none" stroke="{t["accent"]}" stroke-width="1.35"/>'
            f'<circle cx="15.8" cy="15" r="1" fill="{t["accent"]}"/>'
            f'<line x1="15.8" y1="17.5" x2="15.8" y2="21.5" stroke="{t["accent"]}" stroke-width="1.35" stroke-linecap="round"/>'
            f'<path d="M18.6 21.5 V17.8 M18.6 19 A1.6 1.6 0 0 1 21.8 19 V21.5" fill="none" stroke="{t["accent"]}" stroke-width="1.35" stroke-linecap="round"/>'
        )
    else:
        icon_svg = (
            f'<rect x="11.5" y="12.5" width="15" height="11" rx="2" fill="none" stroke="{t["accent"]}" stroke-width="1.35"/>'
            f'<path d="M12 13.5 L19 18.5 L26 13.5" fill="none" stroke="{t["accent"]}" stroke-width="1.35" stroke-linejoin="round"/>'
        )

    ax = w - 20
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <title>{esc(label)}</title>
  <style>
  {SHARED_CSS}
  </style>
  <g class="f" style="animation-delay:{delay:.2f}s">
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="{t["bar"]}" stroke="{t["border"]}"/>
    {icon_svg}
    <text x="35" y="22.2" class="m" font-size="12" fill="{t["text"]}">{esc(text)}</text>
    <path d="M{ax} 22 L{ax + 7} 15 M{ax + 2} 15 H{ax + 7} V20" fill="none" stroke="{t["muted"]}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</svg>
'''


def render_section(theme: str, label: str, note: str, delay: float = 0.0, icon: str = "folder") -> str:
    t = THEMES[theme]
    w, h = 880, 36
    note_x = 24 + len(label) * 8.6 + 14
    pat = PIXEL_ICONS.get(icon, PIXEL_ICONS["folder"])
    icon_svg = pixel_grid(pat, t["accent"], px=1.8, x0=0, y0=12)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)} {esc(note)}">
  <title>{esc(label)} — {esc(note)}</title>
  <style>
  {SHARED_CSS}
  </style>
  <g class="f" style="animation-delay:{delay:.2f}s">
    {icon_svg}
    <text x="22" y="22.5" class="m" font-size="13.5" font-weight="600" fill="{t["text"]}">{esc(label)}</text>
    <text x="{note_x:.1f}" y="22.5" class="m" font-size="13" fill="{t["muted"]}"># {esc(note)}</text>
  </g>
</svg>
'''


def render_card(
    theme: str,
    repo: str,
    title: str,
    subtitle: str,
    lines: list[str],
    stack: str,
    right_label: str = "repo",
    delay: float = 0.0,
    pulse_delay: float = 0.0,
    pipeline: list[str] | None = None,
) -> str:
    t = THEMES[theme]
    w, h = 434, 218
    alt = f"{title} ({subtitle}): {' '.join(lines)} Stack: {stack}."
    desc_svg = "\n  ".join(
        f'<g class="fs" style="animation-delay:{delay + 0.55 + i * 0.14:.2f}s">'
        f'<text x="24" y="{120 + i * 20}" class="s" font-size="13.8" fill="{t["body"]}">{esc(ln)}</text></g>'
        for i, ln in enumerate(lines)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(alt)}">
  <title>{esc(alt)}</title>
  <style>
  {SHARED_CSS}
  </style>
  <g class="f" style="animation-delay:{delay:.2f}s">
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>
    {bar_header(w, 34, t)}

    <rect class="p" x="17.5" y="15" width="5" height="5" fill="{t["accent"]}" shape-rendering="crispEdges" style="animation-delay:{pulse_delay:.2f}s"/>
    <text x="30" y="21.5" class="m" font-size="11.5" fill="{t["muted"]}">{esc(repo)}</text>
    {pixel_grid(PIXEL_STAR, t["accent"], px=1.55, x0=w - 50, y0=13.5) if right_label.startswith("★") else ""}
    <text x="{w - 30}" y="21.5" class="m" font-size="11" fill="{t["muted"]}" text-anchor="end">{esc(right_label.replace("★ ", ""))}</text>
    <path d="M{w - 23} 20.5 L{w - 16.5} 14 M{w - 21.5} 14 H{w - 16.5} V19" fill="none" stroke="{t["muted"]}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>

    <g class="fs" style="animation-delay:{delay + 0.22:.2f}s">
      <text x="24" y="70" class="s" font-size="20.5" font-weight="700" fill="{t["text"]}" letter-spacing="-0.3">{esc(title)}</text>
    </g>
    <g class="fs" style="animation-delay:{delay + 0.38:.2f}s">
      <text x="24" y="92" class="m" font-size="11.5" fill="{t["accent"]}">{esc(subtitle)}</text>
    </g>

    {desc_svg}

    <line class="draw" style="animation-delay:{delay + 0.88:.2f}s" x1="24" y1="176" x2="{w - 24}" y2="176" stroke="{t["rule"]}"/>
    <g class="fs" style="animation-delay:{delay + 1.02:.2f}s">
      <text x="24" y="198" class="m" font-size="11" fill="{t["muted"]}">{esc(stack)}</text>
    </g>
  </g>
</svg>
'''


def render_small_card(
    theme: str,
    title: str,
    desc: str,
    stack: str,
    extra: str = "",
    delay: float = 0.0,
) -> str:
    t = THEMES[theme]
    w, h = 434, 102
    alt = f"{title}: {desc} ({stack})"
    right_txt = extra if extra else "↗"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(alt)}">
  <title>{esc(alt)}</title>
  <style>
  {SHARED_CSS}
  </style>
  <g class="f" style="animation-delay:{delay:.2f}s">
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>
    <g class="fs" style="animation-delay:{delay + 0.18:.2f}s">
      <text x="22" y="34" class="s" font-size="15.5" font-weight="650" fill="{t["text"]}">{esc(title)}</text>
      {pixel_grid(PIXEL_STAR, t["accent"], px=1.55, x0=w - 39, y0=25.5) if extra.startswith("★") else ""}
      <text x="{w - 20}" y="33" class="m" font-size="11" fill="{t["accent"] if extra else t["muted"]}" text-anchor="end">{esc(extra.replace("★ ", ""))}</text>
    </g>
    <g class="fs" style="animation-delay:{delay + 0.34:.2f}s">
      <text x="22" y="57" class="s" font-size="13" fill="{t["body"]}">{esc(desc)}</text>
    </g>
    <g class="fs" style="animation-delay:{delay + 0.50:.2f}s">
      <text x="22" y="80" class="m" font-size="10.8" fill="{t["muted"]}">{esc(stack)}</text>
    </g>
  </g>
</svg>
'''


def render_stack(theme: str) -> str:
    t = THEMES[theme]
    w, h = 880, 266
    alt = (
        "Toolbox as stack.toml. ai_and_automation: llms, genai, nlp, prompt-eng, "
        "workflow-automation, api-integration, claude-api, groq, whisper-stt. "
        "vision_and_ml: yolov8, object-detection, scikit-learn, neat, pandas. "
        "languages: python, javascript, sql, html/css. "
        "backend_and_tools: fastapi, node.js, express, mysql, sqlite, sqlalchemy, react-19, vite, streamlit, pygame, docker, joblib, git."
    )

    left_lines = [
        ("head", "[ai_and_automation]"),
        ("kv", ("core", '["llms", "genai", "nlp", "prompt-eng"]')),
        ("kv", ("apis", '["claude-api", "groq", "whisper-stt"]')),
        ("kv", ("work", '["workflow-automation", "integration"]')),
        ("blank", ""),
        ("head", "[vision_and_ml]"),
        ("kv", ("cv", '["yolov8", "object-detection"]')),
        ("kv", ("ml", '["scikit-learn", "neat", "pandas"]')),
    ]
    right_lines = [
        ("head", "[languages]"),
        ("kv", ("code", '["python", "javascript", "sql", "html/css"]')),
        ("blank", ""),
        ("head", "[backend_and_tools]"),
        ("kv", ("apis", '["fastapi", "node.js", "express"]')),
        ("kv", ("data", '["mysql", "sqlite", "sqlalchemy"]')),
        ("kv", ("ui", '["react-19", "vite", "streamlit", "pygame"]')),
        ("kv", ("ops", '["docker", "joblib", "git"]')),
    ]

    def draw_col(col_lines, x0: int, start_delay: float) -> str:
        out = []
        y = 74
        step = 0
        for kind, payload in col_lines:
            if kind == "blank":
                y += 14
                continue
            delay = start_delay + step * 0.22
            if kind == "head":
                out.append(
                    f'<g class="fs" style="animation-delay:{delay:.2f}s">'
                    f'<text x="{x0}" y="{y}" class="m" font-size="12.2" font-weight="600" fill="{t["accent"]}">{esc(payload)}</text>'
                    f'</g>'
                )
            else:
                k, v = payload
                out.append(
                    f'<g class="fs" style="animation-delay:{delay:.2f}s">'
                    f'<text x="{x0}" y="{y}" class="m" font-size="11.4" xml:space="preserve">'
                    f'<tspan fill="{t["key"]}">{k:<5}</tspan>'
                    f'<tspan fill="{t["muted"]}">= </tspan>'
                    f'<tspan fill="{t["str"]}">{esc(v)}</tspan>'
                    f'</text></g>'
                )
            y += 23
            step += 1
        return "\n  ".join(out)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(alt)}">
  <title>{esc(alt)}</title>
  <style>
  {SHARED_CSS}
  </style>
  <g class="f" style="animation-delay:3.20s">
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>
    {bar_header(w, 38, t)}

    <rect class="p" x="20" y="15" width="8" height="8" rx="2" fill="{t["accent"]}"/>
    <text x="36" y="23.5" class="m" font-size="12" fill="{t["body"]}">stack.toml</text>
    <text x="{w - 20}" y="23.5" class="m" font-size="11.5" fill="{t["dim"]}" text-anchor="end">TOML</text>

    {draw_col(left_lines, 30, 3.55)}
    <line class="draw" style="animation-delay:3.75s" x1="444" y1="58" x2="444" y2="{h - 24}" stroke="{t["rule"]}"/>
    {draw_col(right_lines, 468, 4.15)}
    <rect class="b" x="706" y="216" width="6" height="12" fill="{t["accent"]}" style="animation-delay:5.60s,5.60s"/>
  </g>
</svg>
'''


def render_footer(theme: str) -> str:
    t = THEMES[theme]
    w, h = 880, 118
    alt = f"Jeet Rathod — AI Engineer. {EMAIL}."
    ground = "#5c4a3e" if theme == "dark" else "#a8988d"
    cloud_col = "#242b36" if theme == "dark" else "#dde3ea"
    ground_y = 100.0
    trex_px = 1.05
    trex_h = len(TREX_PIXELS) * trex_px
    trex_y = ground_y - trex_h + 0.5
    c_px = 1.5
    c_h = len(CACTUS_PIXELS) * c_px
    cactus_y = ground_y - c_h + 0.5

    pebbles = [
        (56, 105, 18), (144, 108, 10), (218, 105, 22), (346, 108, 14),
        (462, 105, 18), (580, 108, 12), (734, 105, 22), (812, 108, 10),
    ]
    pebble_svg = "".join(
        f'<rect x="{px}" y="{py}" width="{pw}" height="2" rx="0.5" fill="{ground}" opacity="0.55"/>'
        for px, py, pw in pebbles
    )
    # Obstacles: single cactus (x=215), mini cactus (x=370), flying pterodactyl (x=470), double cactus (x=675)
    cactus_1 = pixel_grid(CACTUS_PIXELS, t["muted"], px=c_px, x0=215, y0=cactus_y)
    cactus_mid = pixel_grid(CACTUS_PIXELS, t["muted"], px=1.25, x0=370, y0=ground_y - 9 * 1.25 + 0.5)
    cactus_2a = pixel_grid(CACTUS_PIXELS, t["muted"], px=c_px, x0=675, y0=cactus_y)
    cactus_2b = pixel_grid(CACTUS_PIXELS, t["muted"], px=1.25, x0=685, y0=ground_y - 9 * 1.25 + 0.5)

    def ptero_svg(pattern: list[str], px: float, x0: float, y0: float) -> str:
        rs = []
        for r, row in enumerate(pattern):
            for c, ch in enumerate(row):
                if ch == "#":
                    rs.append(f'<rect x="{x0 + c * px:.2f}" y="{y0 + r * px:.2f}" width="{px:.2f}" height="{px:.2f}" fill="{t["muted"]}"/>')
                elif ch == "E":
                    rs.append(f'<rect x="{x0 + c * px:.2f}" y="{y0 + r * px:.2f}" width="{px:.2f}" height="{px:.2f}" fill="{t["bg"]}"/>')
        return f'<g shape-rendering="crispEdges">{"".join(rs)}</g>'

    ptero_1 = ptero_svg(PTERO_A, px=1.55, x0=470, y0=50)
    ptero_2 = ptero_svg(PTERO_B, px=1.55, x0=470, y0=50)
    cloud_1 = pixel_grid(CLOUD_PIXELS, cloud_col, px=1.5, x0=130, y0=46)
    cloud_2 = pixel_grid(CLOUD_PIXELS, cloud_col, px=1.3, x0=580, y0=42)

    body_svg, legs_a, legs_b = trex_body_and_legs(t["accent"], "#ffffff", px=trex_px, y0=trex_y)

    def parabola_samples(t_mid: float, half_span: float, height: float) -> list[str]:
        pts = []
        for i in range(9):
            frac = -1.0 + i * 0.25
            tp = t_mid + frac * half_span
            dy = -height * (1.0 - frac * frac)
            pts.append(f"{tp:.2f}% {{ transform: translateY({dy:.2f}px); }}")
        return pts

    # Constant linear X: 24 -> 836 (dx=812px in 16s).
    # Cactus 1 center = 218.75   -> t = 22.62%
    # Cactus mid center = 373.1  -> t = 41.63%
    # Double cactus center = 683 -> t = 79.82%
    jump_kf = ["0%, 16.6% { transform: translateY(0px); }"]
    jump_kf += parabola_samples(22.62, 6.0, 30.0)
    jump_kf += ["28.7%, 35.8% { transform: translateY(0px); }"]
    jump_kf += parabola_samples(41.63, 5.7, 26.0)
    jump_kf += ["47.4%, 73.2% { transform: translateY(0px); }"]
    jump_kf += parabola_samples(79.82, 6.6, 32.0)
    jump_kf += ["86.5%, 100% { transform: translateY(0px); }"]
    jump_css = "\n    ".join(jump_kf)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(alt)}">
  <title>{esc(alt)}</title>
  <defs>
    <clipPath id="clip-foot">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10"/>
    </clipPath>
  </defs>
  <style>
  {SHARED_CSS}
  .dino-x {{ animation: dinoX 16s linear infinite; }}
  .dino-y {{ animation: dinoY 16s linear infinite; }}
  .roam-bob {{ animation: roamBob 0.30s ease-in-out infinite; }}
  .leg-a {{ animation: legA 0.22s steps(1) infinite; }}
  .leg-b {{ animation: legB 0.22s steps(1) infinite; }}
  .wing-a {{ animation: wingA 0.42s steps(1) infinite; }}
  .wing-b {{ animation: wingB 0.42s steps(1) infinite; }}
  .cloud-drift {{ animation: cloudDrift 28s linear infinite; }}
  @keyframes roamBob {{
    0%, 100% {{ transform: translateY(0px); }}
    50% {{ transform: translateY(-1.8px); }}
  }}
  @keyframes legA {{ 0%, 49.9% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
  @keyframes legB {{ 0%, 49.9% {{ opacity: 0; }} 50%, 100% {{ opacity: 1; }} }}
  @keyframes wingA {{ 0%, 49.9% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
  @keyframes wingB {{ 0%, 49.9% {{ opacity: 0; }} 50%, 100% {{ opacity: 1; }} }}
  @keyframes cloudDrift {{
    0% {{ transform: translateX(0px); }}
    50% {{ transform: translateX(-28px); }}
    100% {{ transform: translateX(0px); }}
  }}
  @keyframes dinoX {{
    0%   {{ transform: translateX(24px); }}
    100% {{ transform: translateX(836px); }}
  }}
  @keyframes dinoY {{
    {jump_css}
  }}
  @media (prefers-reduced-motion: reduce) {{
    .dino-x {{ animation: none !important; transform: translateX(150px) !important; }}
    .dino-y, .roam-bob, .cloud-drift {{ animation: none !important; transform: none !important; }}
    .leg-a, .wing-a {{ animation: none !important; opacity: 1 !important; }}
    .leg-b, .wing-b {{ animation: none !important; opacity: 0 !important; }}
  }}
  </style>
  <g class="f" style="animation-delay:4.20s">
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bar"]}" stroke="{t["border"]}"/>
    <g clip-path="url(#clip-foot)">
      <rect class="p" x="22" y="21" width="7" height="7" fill="{t["accent"]}" shape-rendering="crispEdges"/>
      <text x="38" y="29" class="s" font-size="14" font-weight="600" fill="{t["text"]}">Jeet Rathod</text>
      <text x="132" y="29" class="m" font-size="12" fill="{t["muted"]}">·  AI Engineer</text>
      <text x="{w - 22}" y="29" class="m" font-size="11.8" fill="{t["body"]}" text-anchor="end">{esc(EMAIL)}</text>
      <text x="{w - 22}" y="52" class="m" font-size="9.5" fill="{t["dim"]}" text-anchor="end" letter-spacing="0.8">HI 00138</text>

      <!-- Subtle clouds -->
      <g class="cloud-drift">{cloud_1}{cloud_2}</g>

      <!-- Chrome-dino ground track, cacti, flying pterodactyl, and running T-Rex -->
      <line x1="22" y1="{ground_y}" x2="{w - 22}" y2="{ground_y}" stroke="{ground}" stroke-width="1.4" opacity="0.65"/>
      {pebble_svg}
      {cactus_1}
      {cactus_mid}
      {cactus_2a}
      {cactus_2b}
      <g class="wing-a">{ptero_1}</g>
      <g class="wing-b">{ptero_2}</g>
      <g class="dino-x">
        <g class="dino-y">
          <g class="roam-bob">
            {body_svg}
            <g class="leg-a">{legs_a}</g>
            <g class="leg-b">{legs_b}</g>
          </g>
        </g>
      </g>
    </g>
  </g>
</svg>
'''


def write_pair(name: str, fn) -> None:
    for th in ("dark", "light"):
        (ASSETS / f"{name}-{th}.svg").write_text(fn(th), encoding="utf-8")


def build_readme() -> str:
    def pic(name: str, width: str | None, alt: str, height: str | None = None) -> str:
        size_attr = f'width="{width}"' if width else f'height="{height}"'
        return (
            f'<picture>'
            f'<source media="(prefers-color-scheme: dark)" srcset="assets/v12/{name}-dark.svg">'
            f'<img src="assets/v12/{name}-light.svg" {size_attr} alt="{esc(alt)}">'
            f'</picture>'
        )

    return "\n".join([
        pic("hero", "100%", "Jeet Rathod. AI Engineer. Focused on AI automation and integrating intelligent software into business applications to streamline workflows, boost efficiency, and solve real problems."),
        "",
        "<p>",
        f'<a href="{LINKEDIN_URL}">{pic("link-linkedin", None, "linkedin", height="36")}</a>',
        f'<a href="mailto:{EMAIL}">{pic("link-email", None, EMAIL, height="36")}</a>',
        "</p>",
        "",
        pic("section-projects", "100%", "projects — selected work"),
        "",
        "<p>",
        f'<a href="https://github.com/JeetR138/EduScribe_AI">{pic("card-eduscribe", "49%", "EduScribe AI: lecture recording, transcription, multi-tier notes, flashcards, quizzes, and analytics.")}</a>',
        f'<a href="https://github.com/JeetR138/Smart_Accounting">{pic("card-accounting", "49%", "Smart Accounting: multi-tenant FastAPI backend automating bank statement parsing and Claude classification.")}</a>',
        "</p>",
        "<p>",
        f'<a href="https://github.com/JeetR138/beverage-bottle-detection-model">{pic("card-bottles", "49%", "Bottle Detection: YOLOv8n retail shelf monitoring model trained on 73 bottle classes and 5,000+ images.")}</a>',
        f'<a href="https://github.com/JeetR138/flappy-bird-ai">{pic("card-flappy", "49%", "Flappy Bird AI: NEAT neuroevolution agent in Python and Pygame.")}</a>',
        "</p>",
        "",
        pic("section-more", "100%", "more builds — smaller & earlier repos"),
        "",
        "<p>",
        f'<a href="https://github.com/JeetR138/smart-inventory-management">{pic("small-inventory", "49%", "Smart Inventory Forecast: automated demand forecasting model from historical sales data.")}</a>',
        f'<a href="https://github.com/JeetR138/auto-summary-teller">{pic("small-summary", "49%", "Auto Summary Teller: Python and Streamlit summarization app.")}</a>',
        "</p>",
        "<p>",
        f'<a href="https://github.com/JeetR138/movie-recommender-system">{pic("small-movies", "49%", "Movie Recommender System: content-based top-5 recommendations using cosine similarity.")}</a>',
        f'<a href="https://jeetr138.github.io/typing-test/">{pic("small-typing", "49%", "Typing Test: sentence-based typing speed test with live WPM and accuracy.")}</a>',
        "</p>",
        "",
        pic("section-stack", "100%", "stack — tools & capabilities"),
        "",
        pic("stack", "100%", "Technical stack in stack.toml."),
        "",
        f'<a href="mailto:{EMAIL}">{pic("footer", "100%", f"Jeet Rathod — AI Engineer — {EMAIL}")}</a>',
        "",
    ])


def main() -> None:
    if ASSETS.exists():
        shutil.rmtree(ASSETS)
    ASSETS.mkdir(parents=True, exist_ok=True)

    write_pair("hero", render_hero)
    write_pair("link-linkedin", lambda th: render_link(th, "LinkedIn", "linkedin", "linkedin", delay=0.75))
    write_pair("link-email", lambda th: render_link(th, EMAIL, EMAIL, "email", delay=1.05))

    write_pair("section-projects", lambda th: render_section(th, "projects", "selected work", delay=1.05, icon="folder"))
    write_pair("section-more", lambda th: render_section(th, "more builds", "earlier & smaller repos", delay=2.25, icon="flask"))
    write_pair("section-stack", lambda th: render_section(th, "stack", "tools & capabilities", delay=3.05, icon="layers"))

    cards = [
        (
            "card-eduscribe", "EduScribe_AI", "EduScribe AI",
            "lecture notes · quizzes · analytics",
            ["Records lectures, transcribes audio with Whisper,", "and generates tiered notes, flashcards, MCQs,", "plus a built-in AI doubt solver."],
            "react 19 · node · groq · sqlite",
            "★ 3", 1.25, 0.0, ["audio", "whisper", "notes · quiz"],
        ),
        (
            "card-accounting", "Smart_Accounting", "Smart Accounting",
            "workflow automation · llm",
            ["Multi-tenant FastAPI backend that parses PDF and", "Excel bank statements, classifies entries with", "Claude, and automates Zoho Books posting."],
            "python · fastapi · claude · mysql · docker",
            "★ 3", 1.60, 0.65, ["pdf/xlsx", "claude", "zoho books"],
        ),
        (
            "card-bottles", "beverage-bottle-detection-model", "Bottle Detection",
            "retail vision · yolov8n",
            ["Retail shelf monitoring model using YOLOv8n", "trained across 73 beverage-bottle classes and", "5,000+ labeled images with checkpoints."],
            "yolov8n · python · jupyter",
            "★ 1", 1.95, 1.30, ["image", "yolov8n", "73 classes"],
        ),
        (
            "card-flappy", "flappy-bird-ai", "Flappy Bird AI",
            "neuroevolution · neat",
            ["Flappy Bird wired up to NEAT. Birds start with", "zero knowledge and evolve stronger neural", "network policies each generation."],
            "python · neat · pygame",
            "★ 2", 2.30, 1.95, ["state", "neat", "evolve"],
        ),
    ]
    for name, repo, title, sub, lines, stack, rlabel, delay, pdelay, pipe in cards:
        write_pair(
            name,
            lambda th, rp=repo, ti=title, sb=sub, ls=lines, st=stack, rl=rlabel, dl=delay, pd=pdelay, pp=pipe:
                render_card(th, rp, ti, sb, ls, st, rl, dl, pd, pp),
        )

    small = [
        ("small-inventory", "Smart Inventory Forecast", "Forecasts product demand from historical sales data.", "python · scikit-learn · pandas · joblib", "★ 1", 2.45),
        ("small-summary", "Auto Summary Teller", "Lightweight summarization web app built with Streamlit.", "python · streamlit", "★ 1", 2.75),
        ("small-movies", "Movie Recommender", "Content-based top-5 recommendations using cosine similarity.", "python · pandas", "★ 2", 3.05),
        ("small-typing", "Typing Test", "Sentence-based typing test tracking live WPM and accuracy.", "html · css · javascript", "live demo ↗", 3.35),
    ]
    for name, title, desc, stack, extra, delay in small:
        write_pair(
            name,
            lambda th, ti=title, d=desc, st=stack, ex=extra, dl=delay:
                render_small_card(th, ti, d, st, ex, dl),
        )

    write_pair("stack", render_stack)
    write_pair("footer", render_footer)

    (ROOT / "README.md").write_text(build_readme(), encoding="utf-8")
    print(f"Generated {len(list(ASSETS.glob('*.svg')))} animated SVGs and README.md")


if __name__ == "__main__":
    main()
