#!/usr/bin/env python3
"""用 9 个项目的题图拼出仓库首页的总题图（浅色、深色各一张）。
用法：python3 scripts/make_cover.py   （在仓库根目录运行，需要 Pillow）
字体：优先用 projects/17-21-taoxianju 自带的思源黑体（SIL OFL 1.1），没有就用系统字体。
"""
import os, glob
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, 'gallery')
ORDER = ['01-10-jiang-an', '11-16-tuntun-huzhu', '17-21-taoxianju', '22-streetprint', '23-jiangan-guide',
         '24-culture-events', '25-aigc-check', '26-29-fengniao', '30-34-spu-community']
COLS, TW, GAP, PAD, HEAD = 3, 600, 22, 48, 190

def font(size, weight=700):
    cands = [os.path.join(ROOT, 'projects/17-21-taoxianju/app/src/m20/fonts/NotoSansSC-VF.ttf'),
             '/System/Library/Fonts/PingFang.ttc', '/System/Library/Fonts/STHeiti Medium.ttc']
    for p in cands:
        if os.path.exists(p):
            f = ImageFont.truetype(p, size)
            try: f.set_variation_by_axes([weight])
            except Exception: pass
            return f
    return ImageFont.load_default()

def build(mode):
    bg, fg, sub = ((246, 247, 251), (17, 24, 39), (75, 85, 99)) if mode == 'light' else ((13, 17, 23), (240, 246, 252), (139, 148, 158))
    tiles = []
    for n in ORDER:
        im = Image.open(os.path.join(G, n, f'banner-{mode}.jpg')).convert('RGB')
        tiles.append(im.resize((TW, round(im.height * TW / im.width)), Image.LANCZOS))
    th = max(t.height for t in tiles)
    rows = (len(tiles) + COLS - 1) // COLS
    W = PAD * 2 + COLS * TW + (COLS - 1) * GAP
    H = HEAD + rows * th + (rows - 1) * GAP + PAD
    c = Image.new('RGB', (W, H), bg)
    d = ImageDraw.Draw(c)
    d.text((PAD, 44), 'SAIG 黑客松 · 34 道赛题 · 9 个项目', font=font(60), fill=fg)
    d.text((PAD, 128), '真实接入大模型 · 在线演示 · 每题一支演示视频 · 开发方法沉淀成 Claude Code skill', font=font(28, 400), fill=sub)
    for i, t in enumerate(tiles):
        x = PAD + (i % COLS) * (TW + GAP)
        y = HEAD + (i // COLS) * (th + GAP)
        mask = Image.new('L', t.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, t.width - 1, t.height - 1], 18, fill=255)
        c.paste(t, (x, y + (th - t.height) // 2), mask)
    out = os.path.join(G, f'cover-{mode}.jpg')
    c.save(out, quality=88, optimize=True, progressive=True)
    print(out, c.size, os.path.getsize(out) // 1024, 'KB')

for m in ('light', 'dark'):
    build(m)
