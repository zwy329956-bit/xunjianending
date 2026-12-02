# -*- coding: utf-8 -*-
"""生成架构图 docs/img/arch.svg（纯文本，GitHub 能直接内联显示、可放大不糊）。

配色沿用 xunjian-main 视觉语言：深色面板 + 琥珀强调 + 在线绿。
坐标都是手摆的，改布局直接改这里的坐标常量。
"""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "docs", "img", "arch.svg")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

W, H = 1180, 760
BG = "#181818"
PANEL = "#201e1b"
SURF = "#282521"
LINE = "#433d34"
INK = "#f4f2ed"
MUTED = "#adada6"
ACC = "#f5bd59"
ACCBG = "#392f1e"
GREEN = "#8dd5a9"
BLUE = "#7fb6d9"

parts = []


def add(s):
    parts.append(s)


def text(x, y, s, size=13, fill=INK, weight="400", anchor="start", family="'Noto Sans SC','Microsoft YaHei',sans-serif"):
    add('<text x="%d" y="%d" font-family="%s" font-size="%d" font-weight="%s" fill="%s" '
        'text-anchor="%s">%s</text>' % (x, y, family, size, weight, fill, anchor, s))


def box(x, y, w, h, fill=PANEL, stroke=LINE, rx=10, sw=1.4):
    add('<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="%s" stroke="%s" '
        'stroke-width="%s"/>' % (x, y, w, h, rx, fill, stroke, sw))


def pill(x, y, s, fill=ACCBG, fg=ACC, size=12):
    wpx = 14 + len(s) * size * (0.62 if any(ord(c) > 127 for c in s) else 0.55)
    add('<rect x="%d" y="%d" width="%d" height="24" rx="12" fill="%s"/>' % (x, y, wpx, fill))
    text(x + 7, y + 16, s, size=size, fill=fg)


def bar(x, y, w=4, h=14, fill=ACC):
    add('<rect x="%d" y="%d" width="%d" height="%d" rx="2" fill="%s"/>' % (x, y, w, h, fill))


def arrow(x1, y1, x2, y2, label="", color=MUTED, dash="", lx=None, ly=None, anchor="middle"):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    add('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2"%s '
        'marker-end="url(#ah)"/>' % (x1, y1, x2, y2, color, d))
    if label:
        text(lx if lx is not None else (x1 + x2) // 2,
             ly if ly is not None else (y1 + y2) // 2 - 6, label, size=12, fill=MUTED, anchor=anchor)


add('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H))
add('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
    'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker></defs>' % MUTED)
add('<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG))

# ── 顶栏 ────────────────────────────────────────────────────────────────
add('<rect x="24" y="20" width="44" height="44" rx="10" fill="%s" stroke="%s"/>' % (ACCBG, ACC))
text(46, 49, "轮", size=20, fill=ACC, weight="700", anchor="middle")
text(82, 40, "巷道巡检小车 · 系统架构", size=20, weight="700")
text(82, 57, "STM32 实时控制 + 树莓派5 自主定位导航 + 双摄识别 + 车载屏报告", size=12, fill=MUTED)
add('<circle cx="%d" cy="34" r="4" fill="%s"/>' % (W - 132, GREEN))
text(W - 300, 38, "分层解耦 · 每层可独立验证", size=12, fill=GREEN)

# ── 第二层：感知 ──────────────────────────────────────────────────────────
Y1 = 88
box(24, Y1, W - 48, 104, fill=PANEL)
bar(40, Y1 + 16)
text(52, Y1 + 27, "感知层", size=14, weight="600")
text(112, Y1 + 27, "传感器 → 统一数据接口", size=12, fill=MUTED)

sensors = [
    ("LD14P 激光雷达", "6 Hz / 约 500 点·圈 / 2 cm 格", 40),
    ("USB 侧视相机", "640×480 裂缝检测源", 300),
    ("IMX219 前视相机", "1280×720 行车视角", 560),
    ("温湿度·光照·气敏", "10 Hz 串口遥测", 820),
]
for name, sub, x in sensors:
    box(x, Y1 + 38, 240, 52, fill=SURF, rx=8)
    text(x + 14, Y1 + 60, name, size=13, weight="600")
    text(x + 14, Y1 + 78, sub, size=11, fill=MUTED)

# ── 第三层：计算（左：定位导航；右：识别与交互） ──────────────────────────
Y2 = 216
LW = 660
box(24, Y2, LW, 244, fill=PANEL)
bar(40, Y2 + 16)
text(52, Y2 + 27, "定位与导航层", size=14, weight="600", fill=ACC)
text(160, Y2 + 27, "树莓派 5 · ROS2 Jazzy（Docker）", size=12, fill=MUTED)

# 定位链
chip = [
    ("/scan", "雷达扫描", 44),
    ("Cartographer 纯定位", "扫描匹配 → map→odom", 190),
    ("TF 链", "odom→base→laser", 404),
]
for i, (a, b, x) in enumerate(chip):
    box(x, Y2 + 44, 150 if i == 0 else (200 if i == 1 else 190), 50, fill=SURF, rx=8,
        stroke=(ACC if i == 1 else LINE))
    text(x + 12, Y2 + 66, a, size=12, weight="600", fill=(ACC if i == 1 else INK))
    text(x + 12, Y2 + 83, b, size=10.5, fill=MUTED)
arrow(196, Y2 + 69, 188, Y2 + 69, color=ACC)
arrow(392, Y2 + 69, 402, Y2 + 69, color=ACC)

# 导航链
navs = [
    ("里程计标定", "8860 counts/m · 轨距 0.245 m", 44, GREEN),
    ("地图坐标闭环", "分段直行 / 原地转正 / 位姿护栏", 250, INK),
    ("速度指令", "$C,&lt;vL&gt;,&lt;vR&gt;  · 10 Hz 心跳", 500, INK),
]
for name, sub, x, c in navs:
    box(x, Y2 + 118, 200, 56, fill=SURF, rx=8)
    text(x + 12, Y2 + 140, name, size=12, weight="600", fill=(c if c != INK else INK))
    text(x + 12, Y2 + 158, sub, size=10.5, fill=MUTED)
arrow(146, Y2 + 118, 120, Y2 + 96, color=MUTED)
arrow(250, Y2 + 146, 246, Y2 + 146, color=ACC)
arrow(452, Y2 + 146, 496, Y2 + 146, color=MUTED)

text(44, Y2 + 200, "验证记录", size=12, weight="600", fill=GREEN)
text(110, Y2 + 200, "静止重复性 ±1.5 cm / ±0.6°    ·    直线里程误差 0.8%    ·    巷道直行横向误差 ≤5 cm",
     size=12, fill=MUTED)
text(44, Y2 + 224, "关键约束", size=12, weight="600", fill=ACC)
text(110, Y2 + 224, "连续差速转向仅 ~0.5°/s，因此必须“点停 + 原地转正”；雷达量程锁 3 m 防匹配发散",
     size=12, fill=MUTED)

# 右侧：识别与交互
RX = 700
box(RX, Y2, W - 24 - RX, 244, fill=PANEL)
bar(RX + 16, Y2 + 16)
text(RX + 28, Y2 + 27, "识别与交互层", size=14, weight="600")
rows = [
    ("裂缝识别", "拍照 → 标注图 + 宽度(mm) + 置信度", GREEN),
    ("缺陷服务", "8003 /capture · /speak · /report", INK),
    ("车载屏 kiosk", "四页：传感器 / 双摄 / 报告 / 地图", INK),
    ("语音播报", "六步流程提示与预警（HDMI 喇叭）", INK),
]
yy = Y2 + 44
for name, sub, c in rows:
    box(RX + 16, yy, W - 40 - RX, 44, fill=SURF, rx=8)
    text(RX + 30, yy + 21, name, size=12, weight="600", fill=(c if c != INK else INK))
    text(RX + 30, yy + 36, sub, size=10.5, fill=MUTED)
    yy += 50

# ── 第四层：执行层 ─────────────────────────────────────────────────────────
Y3 = 488
box(24, Y3, W - 48, 116, fill=PANEL)
bar(40, Y3 + 16, fill=BLUE)
text(52, Y3 + 27, "执行层", size=14, weight="600", fill=BLUE)
text(112, Y3 + 27, "STM32F103RCT6 · 72 MHz · 全闭环", size=12, fill=MUTED)

ex = [
    ("电机 PID 闭环", "双 H 桥 · PWM 底 200 / 上限 1000", 40),
    ("编码器 10 ms 计数", "1804 counts/轮圈 · 4 倍频", 300),
    ("串口协议", "115200 · $C 指令 / 10 Hz 遥测", 560),
    ("安全逻辑", "失联 600ms 停车", 820),
]
for name, sub, x in ex:
    box(x, Y3 + 38, 240, 52, fill=SURF, rx=8)
    text(x + 14, Y3 + 60, name, size=13, weight="600")
    text(x + 14, Y3 + 78, sub, size=11, fill=MUTED)

# 层间箭头
arrow(360, Y3 - 4, 360, Y3 + 30)
arrow(820, Y2 + 244, 820, Y3 - 6, color=MUTED)
text(834, Y3 - 14, "$C 速度指令", size=11, fill=MUTED)
text(834, Y3 - 1, "", size=11)

arrow(150, Y2 - 4, 150, Y2 + 30, color=MUTED)
text(150, Y2 - 10, "/scan", size=11, fill=MUTED, anchor="start")
text(160, Y2 - 10, "", size=11)

arrow(700, Y3 - 4, 700, Y3 + 30, color=MUTED)
text(700, Y3 - 10, "遥测 10 Hz（VL/VR/温湿度/气敏/声呐）", size=11, fill=MUTED, anchor="start")

# ── 底部：数据流一句话 ─────────────────────────────────────────────────────
Y4 = 620
box(24, Y4, W - 48, 108, fill=ACCBG, stroke=ACC, rx=12)
bar(40, Y4 + 16)
text(52, Y4 + 27, "作业闭环", size=14, weight="600", fill=ACC)
flow = ["建图", "定位", "按坐标行驶", "采集（顶板/侧壁）", "识别", "报告"]
x = 52
for i, s in enumerate(flow):
    wpx = 26 + len(s) * 14
    add('<rect x="%d" y="%d" width="%d" height="34" rx="17" fill="%s"/>' %
        (x, Y4 + 42, wpx, SURF))
    text(x + wpx // 2, Y4 + 64, s, size=13, fill=INK, anchor="middle")
    x += wpx
    if i < len(flow) - 1:
        text(x + 12, Y4 + 64, "→", size=15, fill=ACC, anchor="middle")
        x += 26
text(40, Y4 + 94, "每一环都有实测数据：里程 0.6% · 定位 ±1.5 cm · 直行 ≤5 cm · 识别 1.3~4.5 s",
     size=11.5, fill=MUTED)

add("</svg>")
io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(parts))
print("wrote", OUT)
