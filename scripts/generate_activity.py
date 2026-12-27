#!/usr/bin/env python3
"""
Generate dual-theme (dark & light) contribution heatmap SVGs with a subtle
animated pixel T-Rex runner matching Jeet Rathod's avatar (#f97932).

Uses only Python stdlib so it runs cleanly inside GitHub Actions with zero installs.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "v3"

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', 'SF Mono', SFMono-Regular, ui-monospace, Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": {
        "bg": "#0e1116",
        "bar": "#161a22",
        "border": "#262c36",
        "rule": "#212732",
        "ground": "#5c4a3e",
        "text": "#e6eaf0",
        "body": "#b8c0cc",
        "muted": "#727b89",
        "dim": "#4e5663",
        "accent": "#f97932",
        "eye": "#ffffff",
        "levels": {
            "NONE": "#171c24",
            "FIRST_QUARTILE": "#4e2512",
            "SECOND_QUARTILE": "#8f4019",
            "THIRD_QUARTILE": "#cc5b20",
            "FOURTH_QUARTILE": "#f97932",
        },
    },
    "light": {
        "bg": "#ffffff",
        "bar": "#f4f6f8",
        "border": "#dce1e7",
        "rule": "#e6ebf0",
        "ground": "#a8988d",
        "text": "#161a20",
        "body": "#434b57",
        "muted": "#66707f",
        "dim": "#8c95a3",
        "accent": "#d95816",
        "eye": "#ffffff",
        "levels": {
            "NONE": "#ebedf0",
            "FIRST_QUARTILE": "#fed7aa",
            "SECOND_QUARTILE": "#fb923c",
            "THIRD_QUARTILE": "#ea580c",
            "FOURTH_QUARTILE": "#c2410c",
        },
    },
}

# Crisp 16x15 pixel T-Rex silhouette facing right (matching avatar style)
TREX_PIXELS = [
    "        ######  ",
    "       ##E##### ",
    "       ######## ",
    "       ######## ",
    "       #####    ",
    "       #######  ",
    "#     ####      ",
    "#    ######     ",
    "##  ########    ",
    " ########## #   ",
    "  ########      ",
    "   ######       ",
    "    ##  #       ",
    "    #   #       ",
    "    ##  ##      ",
]


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def fetch_contributions(login: str, token: str) -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": login}}).encode("utf-8"),
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "JeetR138-activity-generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_stats(cal: dict) -> tuple[int, int, int]:
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    total = cal["totalContributions"]
    active = sum(1 for d in days if d["contributionCount"] > 0)
    longest = cur = 0
    for d in days:
        if d["contributionCount"] > 0:
            cur += 1
            if cur > longest:
                longest = cur
        else:
            cur = 0
    return total, active, longest


def trex_sprite(color: str, eye_color: str, px: float = 1.65) -> str:
    rects = []
    for r, row in enumerate(TREX_PIXELS):
        for c, ch in enumerate(row):
            if ch == "#":
                rects.append(
                    f'<rect x="{c * px:.2f}" y="{r * px:.2f}" width="{px:.2f}" height="{px:.2f}" fill="{color}"/>'
                )
            elif ch == "E":
                rects.append(
                    f'<rect x="{c * px:.2f}" y="{r * px:.2f}" width="{px:.2f}" height="{px:.2f}" fill="{eye_color}"/>'
                )
    return f'<g shape-rendering="crispEdges">{"".join(rects)}</g>'


def render_section(theme: str) -> str:
    t = THEMES[theme]
    w, h = 880, 36
    label = "activity"
    note = "contributions"
    note_x = 18 + len(label) * 8.6 + 14
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="activity — contributions">
  <title>activity — contributions</title>
  <style>
    .m {{ font-family: {MONO}; }}
    .f {{ animation: up .85s cubic-bezier(0.22,1,0.36,1) both; }}
    @keyframes up {{ from {{ opacity: 0; transform: translateY(12px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; opacity: 1 !important; transform: none !important; }} }}
  </style>
  <g class="f" style="animation-delay:2.85s">
    <rect x="0" y="13" width="6" height="10" rx="1.5" fill="{t["accent"]}"/>
    <text x="16" y="22.5" class="m" font-size="13.5" font-weight="600" fill="{t["text"]}">{label}</text>
    <text x="{note_x:.1f}" y="22.5" class="m" font-size="13" fill="{t["muted"]}"># {note}</text>
  </g>
</svg>
'''


def render_activity(theme: str, cal: dict) -> str:
    t = THEMES[theme]
    w, h = 880, 248
    weeks = cal["weeks"][-53:]
    total, active, longest = compute_stats(cal)

    cell = 11.4
    gap = 3.2
    step = cell + gap
    grid_w = len(weeks) * step - gap
    gx = (w - grid_w) / 2 + 12  # slight right shift for weekday labels
    gy = 92

    # Month labels (skip tiny partial first week so months never duplicate)
    month_parts = []
    last_month = None
    last_mx = -100.0
    for wi, week in enumerate(weeks):
        first_day = week["contributionDays"][0]["date"]
        d_obj = dt.date.fromisoformat(first_day)
        if wi == 0 and d_obj.day > 14:
            continue
        m_num = d_obj.month
        if m_num != last_month:
            mx = gx + wi * step
            if mx - last_mx >= 34:
                m_label = d_obj.strftime("%b")
                month_parts.append(
                    f'<text x="{mx:.1f}" y="{gy - 8}" class="m" font-size="9.5" fill="{t["muted"]}">{m_label}</text>'
                )
                last_mx = mx
            last_month = m_num

    # Weekday labels
    day_labels = [(1, "Mon"), (3, "Wed"), (5, "Fri")]
    day_parts = [
        f'<text x="{gx - 8:.1f}" y="{gy + row * step + 9:.1f}" class="m" font-size="9" fill="{t["dim"]}" text-anchor="end">{lbl}</text>'
        for row, lbl in day_labels
    ]

    # Cells (subtle fade-in across columns)
    cell_parts = []
    for wi, week in enumerate(weeks):
        delay = 0.08 + wi * 0.018
        col_rects = []
        for di, day in enumerate(week["contributionDays"]):
            lvl = day["contributionLevel"]
            fill = t["levels"].get(lvl, t["levels"]["NONE"])
            cnt = day["contributionCount"]
            d_str = day["date"]
            title_txt = f"{cnt} contribution{'s' if cnt != 1 else ''} on {d_str}"
            cx = gx + wi * step
            cy = gy + di * step
            col_rects.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2.4" fill="{fill}">'
                f'<title>{esc(title_txt)}</title></rect>'
            )
        cell_parts.append(f'<g class="col" style="animation-delay:{delay:.2f}s">{"".join(col_rects)}</g>')

    # Legend (Less ... More)
    leg_order = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
    leg_x = gx + grid_w - (len(leg_order) * 13 + 66)
    leg_y = gy + 7 * step + 6
    leg_parts = [
        f'<text x="{leg_x:.1f}" y="{leg_y + 8.5:.1f}" class="m" font-size="9" fill="{t["dim"]}">Less</text>'
    ]
    for i, lvl in enumerate(leg_order):
        leg_parts.append(
            f'<rect x="{leg_x + 28 + i * 13:.1f}" y="{leg_y:.1f}" width="10" height="10" rx="2" fill="{t["levels"][lvl]}"/>'
        )
    leg_parts.append(
        f'<text x="{leg_x + 28 + len(leg_order) * 13 + 4:.1f}" y="{leg_y + 8.5:.1f}" class="m" font-size="9" fill="{t["dim"]}">More</text>'
    )

    # Subtle T-Rex baseline track at bottom
    track_y = 228
    track_left = 30
    track_right = w - 30
    trex_y = track_y - 15 * 1.65 + 1.5
    pebbles = [
        (82, 232, 16), (170, 236, 9), (265, 232, 22), (382, 236, 12),
        (515, 233, 18), (642, 236, 10), (748, 232, 20), (812, 236, 11),
    ]
    pebble_svg = "".join(
        f'<rect x="{px}" y="{py}" width="{pw}" height="2" rx="0.5" fill="{t["ground"]}" opacity="0.55"/>'
        for px, py, pw in pebbles
    )

    alt = (
        f"Contribution activity for Jeet Rathod: {total} contributions across "
        f"{active} active days in the past year, longest streak {longest} days."
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(alt)}">
  <title>{esc(alt)}</title>
  <style>
    .s {{ font-family: {SANS}; }}
    .m {{ font-family: {MONO}; }}
    .f {{ animation: up .85s cubic-bezier(0.22,1,0.36,1) both; }}
    .col {{ animation: pop .55s ease-out both; }}
    .p {{ animation: pulse 2.6s ease-in-out infinite; }}
    .trex {{ animation: run 18s linear infinite, hop 18s ease-in-out infinite; }}
    @keyframes up {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes pop {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .28; }} }}
    @keyframes run {{
      0% {{ transform: translateX({track_left}px) translateY(0px); }}
      22% {{ transform: translateX(210px) translateY(0px); }}
      25% {{ transform: translateX(240px) translateY(-10px); }}
      28% {{ transform: translateX(270px) translateY(0px); }}
      62% {{ transform: translateX(555px) translateY(0px); }}
      65% {{ transform: translateX(585px) translateY(-10px); }}
      68% {{ transform: translateX(615px) translateY(0px); }}
      100% {{ transform: translateX({track_right - 28}px) translateY(0px); }}
    }}
    @keyframes hop {{ 0%, 100% {{ opacity: 0.96; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .f, .col, .p, .trex {{ animation: none !important; opacity: 1 !important; transform: none !important; }}
      .trex {{ transform: translateX(426px) !important; }}
    }}
  </style>
  <defs>
    <clipPath id="clip-act">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10"/>
    </clipPath>
  </defs>

  <g class="f" style="animation-delay:0.15s">
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>
    <g clip-path="url(#clip-act)">
      <path d="M0.5 36V10.5A10 10 0 0 1 10.5 0.5H{w - 10.5}A10 10 0 0 1 {w - 0.5} 10.5V36Z" fill="{t["bar"]}"/>
      <line x1="0.5" y1="36" x2="{w - 0.5}" y2="36" stroke="{t["border"]}"/>

      <rect class="p" x="20" y="14" width="8" height="8" rx="2" fill="{t["accent"]}"/>
      <text x="36" y="22.5" class="m" font-size="12" fill="{t["body"]}">activity.log</text>
      <text x="{w - 20}" y="22.5" class="m" font-size="11" fill="{t["dim"]}" text-anchor="end">last 12 months</text>

      <!-- Summary row -->
      <text x="30" y="62" class="s" font-size="18" font-weight="700" fill="{t["text"]}">{total}</text>
      <text x="{30 + len(str(total)) * 11.5 + 8:.1f}" y="61" class="m" font-size="11.5" fill="{t["muted"]}">contributions</text>

      <text x="190" y="62" class="s" font-size="18" font-weight="700" fill="{t["text"]}">{active}</text>
      <text x="{190 + len(str(active)) * 11.5 + 8:.1f}" y="61" class="m" font-size="11.5" fill="{t["muted"]}">active days</text>

      <text x="336" y="62" class="s" font-size="18" font-weight="700" fill="{t["text"]}">{longest}d</text>
      <text x="{336 + (len(str(longest)) + 1) * 11.5 + 8:.1f}" y="61" class="m" font-size="11.5" fill="{t["muted"]}">longest streak</text>

      <!-- Heatmap -->
      {"".join(month_parts)}
      {"".join(day_parts)}
      {"".join(cell_parts)}
      {"".join(leg_parts)}

      <!-- Subtle pixel T-Rex runner track -->
      <line x1="{track_left}" y1="{track_y}" x2="{track_right}" y2="{track_y}" stroke="{t["ground"]}" stroke-width="1.4" opacity="0.65"/>
      {pebble_svg}
      <g class="trex">
        <g transform="translate(0, {trex_y:.2f})">
          {trex_sprite(t["accent"], t["eye"], px=1.65)}
        </g>
      </g>
    </g>
  </g>
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--login", default=os.environ.get("GH_LOGIN", "JeetR138"))
    parser.add_argument("--input", type=Path, default=None, help="Optional cached GraphQL JSON file")
    args = parser.parse_args()

    if args.input:
        data = json.loads(args.input.read_text(encoding="utf-8"))
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN or GH_TOKEN is required when --input is omitted.")
        data = fetch_contributions(args.login, token)

    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        (OUT_DIR / f"section-activity-{theme}.svg").write_text(render_section(theme), encoding="utf-8")
        (OUT_DIR / f"activity-{theme}.svg").write_text(render_activity(theme, cal), encoding="utf-8")

    print(f"Generated activity SVGs in {OUT_DIR} (total={cal['totalContributions']})")


if __name__ == "__main__":
    main()
