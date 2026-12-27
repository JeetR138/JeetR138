#!/usr/bin/env python3
"""
Generate crisp 1280x640 Social Preview banners matching Jeet Rathod's
dark matte + #f97932 orange T-Rex theme for the profile and top repos.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "social-previews"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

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
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">{"".join(rects)}</svg>'


def render_banner(out_png: Path, tab: str, title: str, subtitle: str, desc: str, meta_left: str, meta_right: str, pipeline: list[str] | None = None, show_trex: bool = True) -> None:
    pipe_html = ""
    if pipeline:
        items = []
        for i, step in enumerate(pipeline):
            items.append(f'<span class="step">{step}</span>')
            if i < len(pipeline) - 1:
                items.append('<span class="arrow">→</span>')
        pipe_html = f'<div class="pipe">{"".join(items)}</div>'

    right_html = ""
    if show_trex:
        right_html = f"""
      <div class="right">
        {trex_svg(11)}
        <div class="ground"></div>
        <div class="pebbles">
          <span class="p" style="left:14px;top:6px;width:28px"></span>
          <span class="p" style="left:92px;top:9px;width:16px"></span>
          <span class="p" style="left:162px;top:5px;width:34px"></span>
          <span class="p" style="left:238px;top:9px;width:20px"></span>
        </div>
      </div>"""

    left_style = "max-width:650px" if show_trex else "max-width:100%"
    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1280px; height: 640px; background: #0d1117;
    display: flex; align-items: center; justify-content: center;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif;
  }}
  .card {{
    width: 1140px; height: 500px; background: #0e1116;
    border: 1.5px solid #262c36; border-radius: 16px; overflow: hidden;
    display: flex; flex-direction: column;
  }}
  .bar {{
    height: 54px; background: #161a22; border-bottom: 1.5px solid #262c36;
    padding: 0 28px; display: flex; align-items: center; justify-content: space-between;
    font-family: 'JetBrains Mono', 'SF Mono', ui-monospace, Menlo, Consolas, monospace;
    font-size: 16px; color: #b8c0cc;
  }}
  .bar-left {{ display: flex; align-items: center; gap: 12px; }}
  .dot {{ width: 11px; height: 11px; border-radius: 3px; background: #f97932; }}
  .dim {{ color: #4e5663; }}
  .content {{
    flex: 1; display: flex; align-items: center; justify-content: space-between; padding: 0 64px;
  }}
  .left {{ {left_style}; }}
  h1 {{ font-size: 68px; font-weight: 700; color: #e6eaf0; letter-spacing: -2px; line-height: 1.06; }}
  .role {{
    margin-top: 14px; font-family: 'JetBrains Mono', 'SF Mono', ui-monospace, Menlo, Consolas, monospace;
    font-size: 21px; font-weight: 600; color: #f97932;
  }}
  .bio {{ margin-top: 24px; font-size: 21px; line-height: 1.48; color: #b8c0cc; }}
  .pipe {{ margin-top: 28px; display: flex; align-items: center; gap: 12px; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 15px; }}
  .step {{ padding: 8px 16px; background: #161a22; border: 1px solid #262c36; border-radius: 8px; color: #e6eaf0; }}
  .arrow {{ color: #f97932; font-size: 18px; }}
  .meta {{
    margin-top: 30px; padding-top: 20px; border-top: 1px solid #1e242e;
    display: flex; gap: 36px; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 15px; color: #727b89;
  }}
  .meta strong {{ color: #e6eaf0; font-weight: 500; margin-left: 8px; }}
  .right {{
    display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
    padding-left: 44px; border-left: 1px solid #1e242e; height: 320px;
  }}
  .ground {{ width: 280px; height: 4px; background: #5c4a3e; margin-top: -2px; border-radius: 2px; opacity: 0.7; }}
  .pebbles {{ width: 280px; height: 16px; position: relative; }}
  .p {{ position: absolute; height: 4px; background: #5c4a3e; opacity: 0.55; border-radius: 1px; }}
</style>
</head>
<body>
  <div class="card">
    <div class="bar">
      <div class="bar-left"><span class="dot"></span><span>{tab}</span><span class="dim">— JeetR138</span></div>
      <span class="dim">github.com/JeetR138</span>
    </div>
    <div class="content">
      <div class="left">
        <h1>{title}</h1>
        <div class="role">{subtitle}</div>
        <div class="bio">{desc}</div>
        {pipe_html}
        <div class="meta">
          <span>{meta_left}</span>
          <span>{meta_right}</span>
        </div>
      </div>
      {right_html}
    </div>
  </div>
</body>
</html>
"""
    tmp_html = ROOT / ".tmp-banner.html"
    tmp_html.write_text(html, encoding="utf-8")
    subprocess.run(
        [
            CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--window-size=1280,640", f"--screenshot={out_png}", f"file://{tmp_html}",
        ],
        check=True,
        capture_output=True,
    )
    tmp_html.unlink(missing_ok=True)
    print(f"Generated {out_png.name}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    render_banner(
        ROOT / "social-preview.png",
        "profile.py", "Jeet Rathod", "AI Engineer",
        "Focused on AI automation and integrating intelligent software into business applications to streamline workflows and solve real problems.",
        "role<strong>AI Engineer</strong>", "base<strong>Mumbai, India</strong>",
    )
    repos = [
        (
            "EduScribe_AI.png", "EduScribe_AI", "EduScribe AI", "lecture notes · quizzes · analytics",
            "Records lectures, transcribes audio with Whisper, and generates tiered notes, flashcards, MCQs, and an AI doubt solver.",
            "stack<strong>React 19 · Node · Groq · SQLite</strong>", "by<strong>Jeet Rathod</strong>",
            ["audio", "whisper", "notes · quiz"],
        ),
        (
            "Smart_Accounting.png", "Smart_Accounting", "Smart Accounting", "workflow automation · llm",
            "Multi-tenant FastAPI backend that parses PDF and Excel bank statements, classifies entries with Claude, and automates Zoho Books posting.",
            "stack<strong>Python · FastAPI · Claude · Docker</strong>", "by<strong>Jeet Rathod</strong>",
            ["pdf/xlsx", "claude", "zoho books"],
        ),
        (
            "beverage-bottle-detection-model.png", "beverage-bottle-detection-model", "Bottle Detection", "retail vision · yolov8n",
            "Retail shelf monitoring object detector trained on 73 beverage-bottle classes and 5,000+ labeled images with checkpoints.",
            "stack<strong>YOLOv8n · Python · Jupyter</strong>", "by<strong>Jeet Rathod</strong>",
            ["image", "yolov8n", "73 classes"],
        ),
        (
            "flappy-bird-ai.png", "flappy-bird-ai", "Flappy Bird AI", "neuroevolution · neat",
            "Flappy Bird wired up to NEAT. Birds start with zero knowledge and evolve stronger neural network policies every generation.",
            "stack<strong>Python · NEAT · Pygame</strong>", "by<strong>Jeet Rathod</strong>",
            ["state", "neat", "evolve"],
        ),
    ]
    for fname, tab, title, sub, desc, ml, mr, pipe in repos:
        render_banner(OUT_DIR / fname, tab, title, sub, desc, ml, mr, pipeline=None, show_trex=True)


if __name__ == "__main__":
    main()
