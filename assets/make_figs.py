# -*- coding: utf-8 -*-
"""把几类"重要图片"生成/复制到 docs/img/，并压成适合放 GitHub 的尺寸。

用法（在仓库根目录）：
    python assets/make_figs.py <源目录>

源目录里需要：
    tunnel_1131.pgm                   —— 主图：现有巷道地图（无 json）
    demo_map2.pgm / demo_map2.json    —— 旧地图（可选）
    车屏幕-*.png                       —— 车屏幕截图（压成 JPEG 质量 82）
若没有源目录，只会做压缩（已存在的 docs/img/* 原样保留）。
"""
import io
import json
import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("需要 Pillow：pip install pillow")

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "docs", "img")
os.makedirs(OUT, exist_ok=True)

# 统一配色：与车屏幕（xunjian-main 视觉语言）一致
PAGE = (24, 24, 24)
FREE = (255, 255, 255)
OCC = (245, 189, 89)
UNKNOWN = (58, 54, 48)
GRID = (90, 84, 74)
ACC = (245, 189, 89)
GREEN = (141, 213, 169)


def read_pgm(path):
    with open(path, "rb") as f:
        data = f.read()
    # 跳过注释与魔数
    tok, i = [], 0
    while len(tok) < 4:
        while data[i:i + 1].isspace():
            i += 1
        if data[i:i + 1] == b"#":
            while data[i:i + 1] not in (b"\n", b""):
                i += 1
            continue
        j = i
        while not data[j:j + 1].isspace():
            j += 1
        tok.append(data[i:j])
        i = j
    w, h, maxv = int(tok[1]), int(tok[2]), int(tok[3])
    i += 1
    pix = data[i:i + w * h]
    return w, h, pix


def render_map(pgm, js, out, scale=3):
    w, h, pix = read_pgm(pgm)
    meta = json.load(io.open(js, encoding="utf-8"))
    res = meta["resolution"]
    ox, oy = meta["origin"][0], meta["origin"][1]
    im = Image.new("RGB", (w, h), UNKNOWN)
    px = im.load()
    for row in range(h):
        base = row * w
        y = h - 1 - row                      # PGM 行序：第一行是 +y 最大
        for col in range(w):
            v = pix[base + col]
            px[col, y] = OCC if v < 90 else (FREE if v > 200 else UNKNOWN)
    im = im.resize((w * scale, h * scale), Image.NEAREST)

    d = ImageDraw.Draw(im)
    # 1 m 网格 + 坐标标注
    x = 0
    while True:
        wx = ox + x
        cx = int(x / res * scale)
        if cx >= w * scale:
            break
        d.line([(cx, 0), (cx, h * scale)], fill=GRID, width=1)
        d.text((cx + 3, 3), "%+d m" % wx, fill=(170, 170, 166))
        x += 1
    y = 0
    while True:
        wy = oy + y
        cy = int((h - y / res) * scale)
        if cy < 0:
            break
        d.line([(0, cy), (w * scale, cy)], fill=GRID, width=1)
        d.text((3, cy + 2), "%+d m" % wy, fill=(170, 170, 166))
        y += 1

    # 起点十字（地图原点）
    zx = int((0 - ox) / res * scale)
    zy = int((h - (0 - oy) / res) * scale)
    d.line([(zx - 14, zy), (zx + 14, zy)], fill=(141, 213, 169), width=3)
    d.line([(zx, zy - 14), (zx, zy + 14)], fill=(141, 213, 169), width=3)
    d.text((zx + 18, zy - 6), "trajectory origin", fill=(141, 213, 169))

    im.save(out, optimize=True)
    print("wrote", out, im.size)


def render_tunnel(pgm, out, scale=3):
    """巷道地图（cartographer 原始 PGM，没有 json）：格点本身无色，用实心墙条定位原点与尺度。

    比例尺 0.02 m（与镜像里 occupancy_grid_node 的 -resolution 一致）。
    墙条中心 x=230 → 地图原点 x=0；左墙内沿 y≈22px、右墙内沿 y≈231px → 巷宽约 0.6 m，
    origin = (−4.60, −1.52)。检查点红线取 y=0.30（车道中心），与 HOME=(0,0.30) 一致。
    """
    w, h, pix = read_pgm(pgm)
    res, ox, oy = 0.02, -4.60, -1.52
    im = Image.new("RGB", (w, h), UNKNOWN)
    px = im.load()
    for row in range(h):
        base = row * w
        y = h - 1 - row
        for col in range(w):
            v = pix[base + col]
            px[col, y] = OCC if v < 90 else (FREE if v > 200 else UNKNOWN)
    im = im.resize((w * scale, h * scale), Image.NEAREST)
    d = ImageDraw.Draw(im)

    # 0.5 m 网格
    x = 0.0
    while x < w * res:
        cx = int(x / res * scale)
        d.line([(cx, 0), (cx, h * scale)], fill=GRID, width=1)
        x += 0.5
    y = 0.0
    while y < h * res:
        cy = int((h - y / res) * scale)
        d.line([(0, cy), (w * scale, cy)], fill=GRID, width=1)
        y += 0.5

    def to_px(mx, my):
        return (int((mx - ox) / res * scale), int((h - (my - oy) / res) * scale))

    # 车道中心线 y=0.30（与 HOME 同一口径）
    x0, y0 = to_px(0.0, 0.30)
    x1, _ = to_px(2.86, 0.30)
    d.line([(x0, y0), (x1, y0)], fill=(220, 38, 38), width=3)
    # 起点十字
    d.line([(x0 - 8, y0), (x0 + 8, y0)], fill=(46, 125, 50), width=3)
    d.line([(x0, y0 - 8), (x0, y0 + 8)], fill=(46, 125, 50), width=3)

    rc = ImageFont.load_default()
    d.text((x0 + 10, y0 - 16), "HOME (0, 0.30 m)", fill=(46, 125, 50), font=rc)

    # 比例尺 1 m
    sx, sy = to_px(0.0, -1.30)
    d.line([(sx, sy), (sx + int(1.0 / res * scale), sy)], fill=(60, 60, 60), width=3)
    d.text((sx + 4, sy - 13), "1 m", fill=(60, 60, 60), font=rc)

    im.save(out, optimize=True)
    print("wrote", out, im.size)


def shrink(src, out, max_w=1400, quality=82):
    im = Image.open(src).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    im.save(out, optimize=True, quality=quality)
    print("wrote", out, im.size)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        s = sys.argv[1]
        render_tunnel(os.path.join(s, "tunnel_1131.pgm"),
                      os.path.join(OUT, "tunnel_map.png"), scale=3)
        if os.path.exists(os.path.join(s, "demo_map2.json")):
            render_map(os.path.join(s, "demo_map2.pgm"),
                       os.path.join(s, "demo_map2.json"),
                       os.path.join(OUT, "demo_map2.png"))
        for name, dst in (("车屏幕-传感器页.png", "screen-sensors.png"),
                          ("车屏幕-双摄像头页.png", "screen-cams.png"),
                          ("车屏幕-巡检页.png", "screen-flow.png"),
                          ("车屏幕-裂缝报告页.png", "screen-defects.png")):
            p = os.path.join(s, name)
            if os.path.exists(p):
                shrink(p, os.path.join(OUT, dst))
