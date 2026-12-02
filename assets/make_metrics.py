# -*- coding: utf-8 -*-
"""生成实测数据对比图 docs/img/metrics.svg（纯文本 SVG，GitHub 可内联）。

数据来源：docs/自主导航-点哪跑哪-实施计划.md、docs/巷道建图-场景与计划.md 里的实测记录。
改数据只改下面的 CAL / ERR / TIME 三个列表即可重跑：python assets/make_metrics.py
"""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "docs", "img", "metrics.svg")

BG, PANEL, SURF = "#181818", "#201e1b", "#282521"
LINE, INK, MUTED = "#433d34", "#f4f2ed", "#adada6"
ACC, GREEN, BLUE = "#f5bd59", "#8dd5a9", "#7fb6d9"

# 里程标定：卷尺实测 vs 编码器换算（两条独立数据源）
CAL = [
    ("试验 1 · 直行 6 s @800", 66.5, 66.5),
    ("试验 2 · 直行 9 s @2000", 203.0, 204.3),
]
# 精度指标（(名称, 数值, 单位)）
ERR = [
    ("里程标定误差", 0.6, "%"),
    ("/odom 直线误差", 0.8, "%"),
    ("定位重复性（横向）", 1.5, "cm"),
    ("定位重复性（航向）", 0.6, "°"),
    ("巷道直行横向误差", 5.0, "cm"),
]
# 耗时（(名称, 下限, 上限, 单位)）
TIME = [
    ("单张缺陷识别", 1.3, 4.5, "s"),
    ("车载屏换页", 1.0, 1.0, "s"),
]

W, H = 1180, 560
parts = []


def add(s):
    parts.append(s)


def text(x, y, s, size=13, fill=INK, weight="400", anchor="start"):
    add('<text x="%d" y="%d" font-family="\'Noto Sans SC\',\'Microsoft YaHei\',sans-serif" '
        'font-size="%d" font-weight="%s" fill="%s" text-anchor="%s">%s</text>'
        % (x, y, size, weight, fill, anchor, s))


def box(x, y, w, h, fill=PANEL, stroke=LINE, rx=10):
    add('<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="%s" stroke="%s"/>'
        % (x, y, w, h, rx, fill, stroke))


add('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
    % (W, H, W, H))
add('<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG))
text(24, 34, "实测数据", size=20, weight="700")
text(116, 34, "全部为现场实测；方法与原始记录见 docs/", size=12, fill=MUTED)

# ── 面板 1：卷尺 vs 编码器 ─────────────────────────────────────────────
P1X, P1Y, P1W, P1H = 24, 56, 700, 236
box(P1X, P1Y, P1W, P1H)
add('<rect x="%d" y="%d" width="4" height="14" rx="2" fill="%s"/>' % (P1X + 16, P1Y + 16, ACC))
text(P1X + 28, P1Y + 27, "里程标定：卷尺实测 vs 编码器换算", size=14, weight="600")
text(P1X + 16, P1Y + 50, "两个互相独立的数据源，误差 0%%~0.6%%", size=11.5, fill=MUTED)

base_y = P1Y + 186
scale = 0.62          # cm → px
add('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s"/>'
    % (P1X + 40, base_y, P1X + P1W - 20, base_y, LINE))
for i, (name, tape, cnt) in enumerate(CAL):
    gx = P1X + 56 + i * 330
    text(gx, base_y - max(tape, cnt) * scale - 34, name, size=12, fill=INK)
    for j, (val, col, label) in enumerate(((tape, GREEN, "卷尺实测"), (cnt, BLUE, "编码器换算"))):
        bh = val * scale
        bx = gx + j * 74
        add('<rect x="%d" y="%d" width="54" height="%d" rx="4" fill="%s"/>'
            % (bx, base_y - bh, bh, col))
        text(bx + 27, base_y - bh - 8, "%.1f" % val, size=12, fill=col, weight="600",
             anchor="middle")
        text(bx + 27, base_y + 16, label, size=10.5, fill=MUTED, anchor="middle")
    err = abs(cnt - tape) / tape * 100
    text(gx + 160, base_y - 10, "误差 %.1f%%" % err, size=12, fill=ACC, weight="600")
text(P1X + 40, base_y + 42, "柱高单位：cm", size=10.5, fill=MUTED)

# ── 面板 2：精度指标 ───────────────────────────────────────────────────
P2X, P2Y, P2W, P2H = 748, 56, W - 24 - 748, 236
box(P2X, P2Y, P2W, P2H)
add('<rect x="%d" y="%d" width="4" height="14" rx="2" fill="%s"/>' % (P2X + 16, P2Y + 16, GREEN))
text(P2X + 28, P2Y + 27, "精度指标（越小越好）", size=14, weight="600", fill=GREEN)
yy = P2Y + 62
for name, val, unit in ERR:
    text(P2X + 16, yy, name, size=12, fill=MUTED)
    text(P2X + P2W - 16, yy, "%g" % val, size=18, fill=GREEN, weight="700", anchor="end")
    text(P2X + P2W - 40, yy, unit, size=11, fill=MUTED, anchor="end")
    yy += 35

# ── 面板 3：耗时 ───────────────────────────────────────────────────────
P3Y, P3H = 304, 130
box(24, P3Y, W - 48, P3H)
add('<rect x="40" y="%d" width="4" height="14" rx="2" fill="%s"/>' % (P3Y + 16, BLUE))
text(52, P3Y + 27, "响应与耗时", size=14, weight="600", fill=BLUE)
tx = 60
for name, lo, hi, unit in TIME:
    bw = max(90, int(hi * 80))
    text(tx, P3Y + 50, name, size=11.5, fill=MUTED)
    add('<rect x="%d" y="%d" width="%d" height="22" rx="11" fill="%s"/>'
        % (tx, P3Y + 58, bw, BLUE))
    label = ("%.1f %s" % (lo, unit)) if lo == hi else ("%.1f ~ %.1f %s" % (lo, hi, unit))
    text(tx + 12, P3Y + 74, label, size=11.5, fill="#14211c", weight="600")
    tx += 500
text(60, P3Y + 110, "识别为“拍完即算”，不占用实时视频；换页不重启浏览器", size=11, fill=MUTED)

# ── 面板 4：结论条 ─────────────────────────────────────────────────────
P4Y = 448
box(24, P4Y, W - 48, 88, fill="#392f1e", stroke=ACC, rx=12)
add('<rect x="40" y="%d" width="4" height="14" rx="2" fill="%s"/>' % (P4Y + 16, ACC))
text(52, P4Y + 27, "一句话总结", size=14, weight="600", fill=ACC)
text(52, P4Y + 54,
     "多趟总行程约 190 m 内里程误差 &lt;1%、定位重复性 ±1.5 cm、巷道直行 ≤5 cm，均可用卷尺与静止采样现场复现。",
     size=12.5, fill=INK)

add("</svg>")
io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(parts))
print("wrote", OUT)
