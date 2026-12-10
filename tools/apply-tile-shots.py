#!/usr/bin/env python3
"""Swap a tile's drawn canvas art for a real in-game screenshot.

Usage: python3 tools/apply-tile-shots.py SHOT_DIR   (run from the repo root)

SHOT_DIR holds <slug>.png gameplay captures, where <slug> matches the tile's
canvas id (canvas-<slug>). Each one is saved as images/shots/<slug>.webp and
the tile's <canvas> + emoji icon are replaced with an <img>. Re-running is
safe: tiles that already show a screenshot just get their image refreshed.
"""
import re
import sys
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parent.parent
page = root / 'index.html'
out_dir = root / 'images' / 'shots'
out_dir.mkdir(parents=True, exist_ok=True)
src = page.read_text(encoding='utf-8')

W, H = 960, 540
for png in sorted(Path(sys.argv[1]).glob('*.png')):
    slug = png.stem
    canvas_re = re.compile(
        r'<canvas id="canvas-' + re.escape(slug) + r'"></canvas>\s*<div class="game-icon">[^<]*</div>')
    has_img = f'src="images/shots/{slug}.webp"' in src
    if not canvas_re.search(src) and not has_img:
        print(f'skip {slug}: no tile')
        continue
    img = Image.open(png).convert('RGB').resize((W, H), Image.LANCZOS)
    img.save(out_dir / f'{slug}.webp', 'WEBP', quality=80, method=6)
    if not has_img:
        tag = (f'<img class="card-shot" src="images/shots/{slug}.webp" alt="" '
               f'width="{W}" height="{H}" loading="lazy" decoding="async">')
        src = canvas_re.sub(tag, src, count=1)
    print(f'ok {slug}')

page.write_text(src, encoding='utf-8')
