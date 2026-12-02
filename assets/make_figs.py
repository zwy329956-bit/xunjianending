# -*- coding: utf-8 -*-
"""把车屏幕截图压成适合放 GitHub 的尺寸，输出到 docs/img/。

用法（在仓库根目录）：
    python assets/make_figs.py <源目录>

源目录里需要这四张（缺哪张跳过哪张）：
    车屏幕-传感器页.png / 车屏幕-双摄像头页.png / 车屏幕-巡检页.png / 车屏幕-裂缝报告页.png

地图不再由脚本重绘：首页用的是现场导出的原标注图
docs/img/tunnel_1131-annotated.webp，保留原始朝向与标注，不做坐标反推。
"""
import os
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("需要 Pillow：pip install pillow")

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "docs", "img")
os.makedirs(OUT, exist_ok=True)

SHOTS = (
    ("车屏幕-传感器页.png", "screen-sensors.png"),
    ("车屏幕-双摄像头页.png", "screen-cams.png"),
    ("车屏幕-巡检页.png", "screen-flow.png"),
    ("车屏幕-裂缝报告页.png", "screen-defects.png"),
)


def shrink(src, out, max_w=1400, quality=82):
    im = Image.open(src).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    im.save(out, optimize=True, quality=quality)
    print("wrote", out, im.size)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    for name, dst in SHOTS:
        p = os.path.join(src, name)
        if os.path.exists(p):
            shrink(p, os.path.join(OUT, dst))
        else:
            print("skip (missing):", p)
