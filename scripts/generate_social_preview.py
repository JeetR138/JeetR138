#!/usr/bin/env python3
"""
Generate a crisp 1280x640 Social Preview banner (social-preview.png)
matching Jeet Rathod's dark matte + #f97932 orange T-Rex profile theme.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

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


def trex_svg(px: int = 16) -> str:
    w = len(TREX_PIXELS[0]) * px
    h = len(TREX_PIXELS) * px
    rects = []
    for r, row in enumerate(TREX_PIXELS):
        for c, ch in enumerate(row):
            if ch == "#":
                rects.append(f'<rect x="{c * px}" y="{r * px}" width="{px}" height="{px}" fill="#f97932"/>')
            elif ch == "E":
                rects.append(f'<rect x="{c * px}" y="{r * px}" width="{px}" height="{px}" fill="#ffffff"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(rects)}</svg>'


def main() -> None:
    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1280px;
    height: 640px;
    background: #0d1117;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif;
  }}
  .card {{
    width: 1140px;
    height: 500px;
    background: #0e1116;
    border: 1.5px solid #262c36;
    border-radius: 16px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }}
  .bar {{
    height: 54px;
    background: #161a22;
    border-bottom: 1.5px solid #262c36;
    padding: 0 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: 'JetBrains Mono', 'SF Mono', ui-monospace, Menlo, Consolas, monospace;
    font-size: 16px;
    color: #b8c0cc;
  }}
  .bar-left {{ display: flex; align-items: center; gap: 12px; }}
  .dot {{ width: 11px; height: 11px; border-radius: 3px; background: #f97932; }}
  .dim {{ color: #4e5663; }}
  .content {{
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 64px;
  }}
  .left {{ max-width: 650px; }}
  h1 {{
    font-size: 76px;
    font-weight: 700;
    color: #e6eaf0;
    letter-spacing: -2.2px;
    line-height: 1.05;
  }}
  .role {{
    margin-top: 14px;
    font-family: 'JetBrains Mono', 'SF Mono', ui-monospace, Menlo, Consolas, monospace;
    font-size: 22px;
    font-weight: 600;
    color: #f97932;
  }}
  .bio {{
    margin-top: 28px;
    font-size: 22px;
    line-height: 1.48;
    color: #b8c0cc;
  }}
  .meta {{
    margin-top: 38px;
    padding-top: 22px;
    border-top: 1px solid #1e242e;
    display: flex;
    gap: 36px;
    font-family: 'JetBrains Mono', 'SF Mono', ui-monospace, Menlo, Consolas, monospace;
    font-size: 15px;
    color: #727b89;
  }}
  .meta strong {{ color: #e6eaf0; font-weight: 500; margin-left: 8px; }}
  .right {{
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-end;
    padding-left: 44px;
    border-left: 1px solid #1e242e;
    height: 330px;
  }}
  .ground {{
    width: 300px;
    height: 4px;
    background: #5c4a3e;
    margin-top: -2px;
    border-radius: 2px;
    opacity: 0.7;
  }}
  .pebbles {{
    width: 300px;
    height: 16px;
    position: relative;
  }}
  .p {{ position: absolute; height: 4px; background: #5c4a3e; opacity: 0.55; border-radius: 1px; }}
</style>
</head>
<body>
  <div class="card">
    <div class="bar">
      <div class="bar-left"><span class="dot"></span><span>profile.py</span><span class="dim">— JeetR138</span></div>
      <span class="dim">github.com/JeetR138</span>
    </div>
    <div class="content">
      <div class="left">
        <h1>Jeet Rathod</h1>
        <div class="role">AI Engineer</div>
        <div class="bio">Focused on AI automation and integrating intelligent software into business applications to streamline workflows and solve real problems.</div>
        <div class="meta">
          <span>role<strong>AI Engineer</strong></span>
          <span>base<strong>Mumbai, India</strong></span>
        </div>
      </div>
      <div class="right">
        {trex_svg(16)}
        <div class="ground"></div>
        <div class="pebbles">
          <span class="p" style="left:16px;top:6px;width:30px"></span>
          <span class="p" style="left:98px;top:9px;width:16px"></span>
          <span class="p" style="left:172px;top:5px;width:38px"></span>
          <span class="p" style="left:252px;top:9px;width:22px"></span>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""
    tmp_html = ROOT / ".tmp-social-preview.html"
    out_png = ROOT / "social-preview.png"
    tmp_html.write_text(html, encoding="utf-8")
    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--window-size=1280,640",
            f"--screenshot={out_png}",
            f"file://{tmp_html}",
        ],
        check=True,
        capture_output=True,
    )
    tmp_html.unlink(missing_ok=True)
    print(f"Generated {out_png}")


if __name__ == "__main__":
    main()
