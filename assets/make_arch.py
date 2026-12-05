# -*- coding: utf-8 -*-
"""生成架构图 docs/img/arch.svg（纯文本，GitHub 能直接内联显示、可放大不糊）。

配色沿用 xunjian-main 视觉语言：深色面板 + 琥珀强调 + 在线绿。
坐标按固定网格与留白排布，确保框体不重叠、不溢出且箭头方向与数据流一致。
"""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "docs", "img", "arch.svg")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

W, H = 1180, 776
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


def text(x, y, s, size=13, fill=INK, weight="400", anchor="start",
         family="'Noto Sans SC','Microsoft YaHei',sans-serif"):
    add('<text x="%d" y="%d" font-family="%s" font-size="%s" font-weight="%s" fill="%s" '
        'text-anchor="%s">%s</text>' % (x, y, family, size, weight, fill, anchor, s))


def box(x, y, w, h, fill=PANEL, stroke=LINE, rx=10, sw=1.4):
    add('<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="%s" stroke="%s" '
        'stroke-width="%s"/>' % (x, y, w, h, rx, fill, stroke, sw))


def bar(x, y, w=4, h=14, fill=ACC):
    add('<rect x="%d" y="%d" width="%d" height="%d" rx="2" fill="%s"/>' % (x, y, w, h, fill))


def arrow(x1, y1, x2, y2, color=MUTED, dash="", marker="ah"):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    add('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2"%s '
        'marker-end="url(#%s)"/>' % (x1, y1, x2, y2, color, d, marker))


add('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H))
add('<defs>'
    '<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
    '<path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>'
    '<marker id="ah-acc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
    '<path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>'
    '<marker id="ah-grn" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
    '<path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>'
    '</defs>' % (MUTED, ACC, GREEN))
add('<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG))

# ── 顶栏 ────────────────────────────────────────────────────────────────
add('<rect x="24" y="20" width="44" height="44" rx="10" fill="%s" stroke="%s"/>' % (ACCBG, ACC))
text(46, 49, "轮", size=20, fill=ACC, weight="700", anchor="middle")
text(82, 40, "巷道巡检小车 · 系统架构", size=20, weight="700")
text(82, 58, "STM32 底盘闭环控制 · 树莓派 5 建图定位、双摄取证与报告", size=12, fill=MUTED)
add('<circle cx="944" cy="38" r="4" fill="%s"/>' % GREEN)
text(956, 42, "分层解耦 · 每层可独立验证", size=12, fill=GREEN)

# ── 第一层：感知层 ───────────────────────────────────────────────────────
Y1 = 86
box(24, Y1, W - 48, 104, fill=PANEL)
bar(40, Y1 + 15)
text(52, Y1 + 26, "感知层", size=14, weight="600")
text(110, Y1 + 26, "传感器 → 统一数据接口", size=12, fill=MUTED)

sensors = [
    ("LD14P 激光雷达", "6 Hz · 667 束/圈 · 2 cm 栅格", 40),
    ("USB 侧视相机", "车头左侧 45° · 侧壁裂缝抓拍", 322),
    ("IMX219 顶板相机", "CSI · 720p 预览 / 全幅抓拍", 604),
    ("环境与测距传感器", "温度 · 光照 · MQ2 · 超声波", 886),
]
for name, sub, x in sensors:
    box(x, Y1 + 38, 254, 52, fill=SURF, rx=8)
    text(x + 14, Y1 + 60, name, size=13, weight="600")
    text(x + 14, Y1 + 78, sub, size=11, fill=MUTED)

# ── 层间箭头（感知层 → 计算层）──────────────────────────────────────────
Y2 = 226
arrow(167, Y1 + 104, 167, Y2 - 4, color=ACC, marker="ah-acc")
text(177, Y1 + 126, "/scan（6 Hz）", size=11, fill=MUTED)

arrow(731, Y1 + 104, 731, Y2 - 4, color=MUTED, marker="ah")
text(741, Y1 + 126, "双摄视频流 / 全幅抓拍", size=11, fill=MUTED)

# ── 第二层：计算层（左：定位与导航；右：识别与交互）──────────────────────
LW = 680
box(24, Y2, LW, 248, fill=PANEL)
bar(40, Y2 + 15)
text(52, Y2 + 26, "定位与导航层", size=14, weight="600", fill=ACC)
text(158, Y2 + 26, "树莓派 5 · ROS 2 Jazzy（Docker）", size=12, fill=MUTED)

# 定位链（x=40..688，严格落在左面板 x=24..704 内）
chips = [
    ("/scan", "雷达扫描输入", 40, 140, LINE, INK),
    ("Cartographer 纯定位", "扫描匹配 → map→odom", 212, 230, ACC, ACC),
    ("TF 位姿链", "map→odom→base→laser", 474, 214, LINE, INK),
]
for a, b, x, w, sc, fc in chips:
    box(x, Y2 + 44, w, 52, fill=SURF, rx=8, stroke=sc)
    text(x + 12, Y2 + 66, a, size=12, weight="600", fill=fc)
    text(x + 12, Y2 + 84, b, size=10.5, fill=MUTED)

arrow(182, Y2 + 70, 208, Y2 + 70, color=ACC, marker="ah-acc")
arrow(444, Y2 + 70, 470, Y2 + 70, color=ACC, marker="ah-acc")

# 导航与里程计链（x=40..688）
navs = [
    ("轮速里程计标定", "8860 counts/m · 轨距 0.245 m", 40, 212, GREEN),
    ("地图坐标闭环", "分段直行 / 原地转正 / 位姿护栏", 282, 206, INK),
    ("速度指令下发", "$C,&lt;vL&gt;,&lt;vR&gt; · 10 Hz", 518, 170, INK),
]
for name, sub, x, w, c in navs:
    box(x, Y2 + 120, w, 56, fill=SURF, rx=8)
    text(x + 12, Y2 + 142, name, size=12, weight="600", fill=c)
    text(x + 12, Y2 + 160, sub, size=10.5, fill=MUTED)

# 里程计 → Cartographer（向上喂 /odom）& 里程计 → 地图坐标闭环 → 速度指令
arrow(232, Y2 + 120, 232, Y2 + 98, color=GREEN, marker="ah-grn")
text(240, Y2 + 113, "/odom", size=10.5, fill=GREEN)
arrow(254, Y2 + 148, 278, Y2 + 148, color=ACC, marker="ah-acc")
arrow(490, Y2 + 148, 514, Y2 + 148, color=MUTED, marker="ah")

text(40, Y2 + 204, "验证记录", size=12, weight="600", fill=GREEN)
text(104, Y2 + 204, "静止定位 ±1.5 cm / ±0.6°；单次去程 2.94 m（距拟合车道线约 1 cm）", size=11.5, fill=MUTED)
text(40, Y2 + 228, "验证边界", size=12, weight="600", fill=ACC)
text(104, Y2 + 228, "全自主往返未验收；建图、纯定位与短距离坐标闭环为独立验证项", size=11.5, fill=MUTED)

# 右侧：识别与交互层（x=720..1156）
RX = 720
RW = W - 24 - RX
box(RX, Y2, RW, 248, fill=PANEL)
bar(RX + 16, Y2 + 15)
text(RX + 28, Y2 + 26, "识别与交互层", size=14, weight="600")
rows = [
    ("裂缝识别", "TinyU-Net / 形态学标注 + 宽度估计（拍照触发）", GREEN),
    ("缺陷与报告服务 (:8003)", "/capture · /speak · /gallery · /report (PDF)", INK),
    ("车载屏 kiosk (:8010 / :8011)", "六步流程页 + 传感器 / 双摄 / 图墙 / 地图", INK),
    ("语音播报 (PipeWire HDMI)", "六步流程提示与预警（自动检测恢复 sink）", INK),
]
yy = Y2 + 44
for name, sub, c in rows:
    box(RX + 16, yy, RW - 32, 44, fill=SURF, rx=8)
    text(RX + 28, yy + 20, name, size=12, weight="600", fill=c)
    text(RX + 28, yy + 36, sub, size=10.5, fill=MUTED)
    yy += 50

# ── 层间箭头（计算层 ↔ 执行层）──────────────────────────────────────────
Y3 = 512
# STM32 → 定位层（轮速遥测向上）
arrow(146, Y3, 146, Y2 + 252, color=GREEN, marker="ah-grn")
text(156, Y3 - 15, "遥测 10 Hz（VL / VR）", size=11, fill=GREEN)

# 定位层 → STM32（$C 速度指令向下）
arrow(603, Y2 + 248, 603, Y3 - 4, color=ACC, marker="ah-acc")
text(593, Y3 - 15, "$C 速度指令（10 Hz）", size=11, fill=ACC, anchor="end")

# STM32 → 交互层（环境遥测向上）
arrow(938, Y3, 938, Y2 + 252, color=MUTED, marker="ah")
text(948, Y3 - 15, "环境遥测（温湿度/光照/气敏/声呐）", size=11, fill=MUTED)

# ── 第三层：执行层 ───────────────────────────────────────────────────────
box(24, Y3, W - 48, 114, fill=PANEL)
bar(40, Y3 + 15, fill=BLUE)
text(52, Y3 + 26, "执行层", size=14, weight="600", fill=BLUE)
text(110, Y3 + 26, "STM32F103（以实物丝印为准）· 72 MHz · 双轮速度闭环", size=12, fill=MUTED)

ex = [
    ("电机速度环 (20 Hz)", "真实 dt PI · 18 kHz PWM · 稳态 ≤3%", 40),
    ("编码器 4 倍频计数", "1804 counts/轮圈 · 10 ms 采样", 322),
    ("双向串口协议 (USART1)", "115200 8N1 · $C 指令 / 10 Hz 遥测", 604),
    ("安全保护逻辑", "失联 600 ms 自动停车 · WiFi 独立串口", 886),
]
for name, sub, x in ex:
    box(x, Y3 + 38, 254, 56, fill=SURF, rx=8)
    text(x + 14, Y3 + 61, name, size=13, weight="600")
    text(x + 14, Y3 + 80, sub, size=11, fill=MUTED)

# ── 底部：现场演示作业闭环 ───────────────────────────────────────────────
Y4 = 646
box(24, Y4, W - 48, 108, fill=ACCBG, stroke=ACC, rx=12)
bar(40, Y4 + 15)
text(52, Y4 + 26, "作业闭环", size=14, weight="600", fill=ACC)
flow = ["人工遥控", "到点停车", "按键拍照", "识别与播报", "导出报告"]
x = 52
for i, s in enumerate(flow):
    wpx = 28 + len(s) * 14
    add('<rect x="%d" y="%d" width="%d" height="34" rx="17" fill="%s"/>' %
        (x, Y4 + 40, wpx, SURF))
    text(x + wpx // 2, Y4 + 62, s, size=13, fill=INK, anchor="middle")
    x += wpx
    if i < len(flow) - 1:
        text(x + 13, Y4 + 62, "→", size=15, fill=ACC, anchor="middle")
        x += 26
text(40, Y4 + 94, "现场演示流程（约 5 分钟）；建图、纯定位与短距离坐标闭环单独验证",
     size=11.5, fill=MUTED)

add("</svg>")
io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(parts) + "\n")
print("wrote", OUT)
