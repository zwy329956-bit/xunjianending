# -*- coding: utf-8 -*-
"""Generate 3 publication-grade vector diagrams (PNG 300 DPI + editable SVG)
replacing default GitHub Mermaid blocks with Nature-portfolio visual quality.

Outputs:
  - docs/img/diag1-hardware-topology.{png,svg}
  - docs/img/diag2-inspection-sequence.{png,svg}
  - docs/img/diag3-tf-tree.{png,svg}
"""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/img"
OUT.mkdir(parents=True, exist_ok=True)

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Microsoft YaHei", "Arial", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "svg.fonttype": "none",
    "figure.facecolor": "white",
})

# Nature / Okabe-Ito restrained semantic palette
C_INK = "#111827"
C_SUB = "#4B5563"
C_LINE = "#64748B"

C_BLUE = "#0072B2"
C_BLUE_BG = "#F0F7FC"
C_BLUE_BD = "#93C5E8"

C_GREEN = "#009E73"
C_GREEN_BG = "#EFFAF6"
C_GREEN_BD = "#86D9BE"

C_AMBER = "#D97706"
C_AMBER_BG = "#FFFBEB"
C_AMBER_BD = "#F6C973"

C_VERM = "#D55E00"
C_VERM_BG = "#FFF5EE"
C_VERM_BD = "#F3B084"

C_SLATE = "#334155"
C_SLATE_BG = "#F8FAFC"
C_SLATE_BD = "#CBD5E1"


def rbox(ax, x, y, w, h, fc="white", ec=C_SLATE_BD, lw=1.0, r=0.12, z=2, ls="-"):
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=z,
    )
    ax.add_patch(p)
    return p


def node_card(ax, x, y, w, h, title, sub="", accent=C_BLUE, fc="white", ec=C_SLATE_BD,
              title_fs=7.6, sub_fs=6.4, z=3):
    rbox(ax, x, y, w, h, fc=fc, ec=ec, lw=0.9, r=0.10, z=z)
    # Left accent bar
    bar = FancyBboxPatch(
        (x, y + 0.04), 0.08, h - 0.08,
        boxstyle="round,pad=0.0,rounding_size=0.04",
        facecolor=accent, edgecolor="none", zorder=z + 1,
    )
    ax.add_patch(bar)
    if sub:
        ax.text(x + 0.16, y + h * 0.65, title, fontsize=title_fs, fontweight="bold",
                color=C_INK, va="center", ha="left", zorder=z + 2)
        ax.text(x + 0.16, y + h * 0.28, sub, fontsize=sub_fs,
                color=C_SUB, va="center", ha="left", zorder=z + 2)
    else:
        ax.text(x + 0.16, y + h * 0.50, title, fontsize=title_fs, fontweight="bold",
                color=C_INK, va="center", ha="left", zorder=z + 2)


def arrow(ax, p1, p2, color=C_LINE, lw=1.1, ls="-", rad=0.0, style="-|>", ms=8, z=4):
    a = FancyArrowPatch(
        p1, p2,
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle=style, mutation_scale=ms,
        color=color, linewidth=lw, linestyle=ls, zorder=z,
    )
    ax.add_patch(a)
    return a


def pill(ax, x, y, text, fc="white", ec=C_SLATE_BD, tc=C_SLATE, fs=6.2, z=6):
    ax.text(
        x, y, text, fontsize=fs, fontweight="bold", color=tc,
        va="center", ha="center", zorder=z,
        bbox=dict(boxstyle="round,pad=0.22", fc=fc, ec=ec, lw=0.7),
    )


def make_diag1():
    """Diagram 1: Hardware Interconnect & Layered Control Topology."""
    fig, ax = plt.subplots(figsize=(11.8, 6.2), dpi=300)
    ax.set_xlim(0, 16.0)
    ax.set_ylim(0, 8.6)
    ax.axis("off")

    # Title banner
    ax.text(0.25, 8.32, "硬件互联与五层解耦控制拓扑", fontsize=12.5, fontweight="bold", color=C_INK, va="center")
    ax.text(0.25, 7.98, "STM32F103 实时电控底层  ×  Raspberry Pi 5 边缘微服务集群  ×  Docker ROS 2 Jazzy  ×  车载 HDMI 交互",
            fontsize=8.0, color=C_SUB, va="center")

    # 5 Layer container panels
    layers = [
        (0.20, 0.35, 2.85, 7.30, "1 · 底盘传感与执行层", C_SLATE_BG, C_SLATE_BD, C_SLATE),
        (3.45, 2.75, 2.65, 4.90, "2 · STM32F103 实时电控", C_BLUE_BG, C_BLUE_BD, C_BLUE),
        (6.55, 0.35, 4.95, 7.30, "3 · Raspberry Pi 5 边缘微服务层", C_GREEN_BG, C_GREEN_BD, C_GREEN),
        (11.90, 4.15, 3.90, 3.50, "4 · Docker ROS 2 Jazzy", C_AMBER_BG, C_AMBER_BD, C_AMBER),
        (11.90, 0.35, 3.90, 3.45, "5 · 人机交互与输出层", C_VERM_BG, C_VERM_BD, C_VERM),
    ]
    for x, y, w, h, title, fc, ec, tc in layers:
        rbox(ax, x, y, w, h, fc=fc, ec=ec, lw=1.1, r=0.16, z=1)
        ax.text(x + 0.16, y + h - 0.28, title, fontsize=8.4, fontweight="bold", color=tc, va="center", zorder=2)

    # --- Col 1: Hardware nodes ---
    hw_nodes = [
        (6.35, "左右履带电机", "TIM5 18kHz PWM · PC6-9", C_BLUE),
        (5.40, "双路 4 倍频编码器", "TIM3 + EXTI0/1 · 1804/圈", C_BLUE),
        (4.45, "环境传感阵列", "热敏/光敏/MQ2/超声", C_BLUE),
        (3.50, "Wi-Fi 遥控模块", "MT7620N · TCP :2001", C_BLUE),
        (2.45, "LD14P 2D 激光雷达", "6 Hz · /dev/ldlidar", C_AMBER),
        (1.50, "IMX219 CSI 顶摄", "3280×2464 · ScalerCrop", C_GREEN),
        (0.55, "USB 侧视相机", "1280×720@30 MJPG", C_GREEN),
    ]
    for y, t, s, acc in hw_nodes:
        node_card(ax, 0.36, y, 2.53, 0.78, t, s, accent=acc)

    # --- Col 2: STM32 nodes ---
    node_card(ax, 3.62, 6.05, 2.31, 1.00, "50ms 级联 PI 速度环", "前馈 + 均速 + 差速同步", accent=C_BLUE)
    node_card(ax, 3.62, 4.60, 2.31, 1.00, "三路独立串口路由", "USART1 / USART3 / UART4", accent=C_BLUE)
    node_card(ax, 3.62, 3.10, 2.31, 1.00, "600ms 失联安全兜底", "串口超时自动清零轮速", accent=C_VERM, fc="#FFF9F5", ec=C_VERM_BD)

    # --- Col 3: Pi 5 Microservices (2 sub-columns) ---
    # Left sub-col
    node_card(ax, 6.72, 6.05, 2.22, 0.96, "sensor_reader :8002", "10Hz 遥测 & 速度控制桥", accent=C_BLUE)
    node_card(ax, 6.72, 4.75, 2.22, 0.96, "voice_service :8009", "Vosk 离线语音 + 回声抑制", accent=C_GREEN)
    node_card(ax, 6.72, 3.45, 2.22, 0.96, "calib_server :8005", "五步里程计图形化标定", accent=C_SLATE)
    node_card(ax, 6.72, 1.85, 2.22, 0.96, "cam_stream :8001", "MJPEG 流 & 全幅抓拍", accent=C_GREEN)
    node_card(ax, 6.72, 0.60, 2.22, 0.96, "mjpeg_relay :8013", "FFmpeg 30fps 直通看守", accent=C_GREEN)

    # Right sub-col
    node_card(ax, 9.16, 5.45, 2.18, 1.05, "manual_flow :8010", "六步巡检引导 & 急停", accent=C_VERM)
    node_card(ax, 9.16, 3.90, 2.18, 1.05, "screen_ctl :8011", "Kiosk 宿主页 + 1s 切页", accent=C_SLATE)
    node_card(ax, 9.16, 1.25, 2.18, 1.50, "defect_service :8003", "双摄裂缝分割 / SQLite\nA4 PDF 报告 / 播报自愈", accent=C_GREEN)

    # --- Col 4: Docker ROS 2 ---
    node_card(ax, 12.10, 6.20, 3.50, 0.90, "wheel_odom.py", "10 Hz 时间戳去重积分 → /odom & TF", accent=C_AMBER)
    node_card(ax, 12.10, 5.18, 3.50, 0.85, "Cartographer 2D SLAM", "2 cm 建图 / 加载 .pbstream 纯定位", accent=C_AMBER)
    node_card(ax, 12.10, 4.28, 3.50, 0.74, "rosbridge_server :9090", "WebSocket 实时推送 /map & /scan", accent=C_AMBER)

    # --- Col 5: UI & Output ---
    node_card(ax, 12.10, 2.55, 3.50, 0.76, "7 寸 1024×600 车载屏", "Chromium Kiosk 暗色四页仪表", accent=C_VERM)
    node_card(ax, 12.10, 1.55, 3.50, 0.76, "HDMI 喇叭 · PipeWire", "pw-play 播报 + EDID 掉声自愈", accent=C_VERM)
    node_card(ax, 12.10, 0.55, 3.50, 0.76, "A4 巡检报告 PDF & 手机端", "按批次自动汇总 · 无头渲染导出", accent=C_VERM)

    # --- Clean Connections ---
    # Hardware <-> STM32
    arrow(ax, (3.62, 6.72), (2.89, 6.72), color=C_BLUE, lw=1.2)           # PI -> Motor
    arrow(ax, (2.89, 5.82), (3.62, 6.35), color=C_BLUE, lw=1.1)           # Enc -> PI
    arrow(ax, (2.89, 4.88), (3.62, 5.10), color=C_BLUE, lw=1.1)           # Sen -> UART
    arrow(ax, (2.89, 3.90), (3.62, 4.85), color=C_BLUE, lw=1.1)           # WiFi -> UART
    pill(ax, 3.24, 4.22, "USART3\n9600", fc="white", ec=C_BLUE_BD, tc=C_BLUE, fs=5.5)

    # STM32 internal
    arrow(ax, (4.77, 5.60), (4.77, 6.05), color=C_BLUE, lw=1.0, style="<|-|>", ms=7)
    arrow(ax, (4.77, 4.10), (4.77, 4.60), color=C_VERM, lw=1.0)

    # STM32 <-> Pi 5 (USART1 115200)
    arrow(ax, (5.93, 5.25), (6.72, 6.45), color=C_BLUE, lw=1.5, style="<|-|>", ms=9)
    pill(ax, 6.30, 5.90, "USART1\n115200", fc=C_BLUE_BG, ec=C_BLUE_BD, tc=C_BLUE, fs=5.8)

    # Cameras -> Pi 5
    arrow(ax, (2.89, 1.90), (6.72, 2.30), color=C_GREEN, lw=1.2)          # IMX219 -> cam_stream
    arrow(ax, (2.89, 0.94), (6.72, 1.05), color=C_GREEN, lw=1.2)          # USB -> mjpeg_relay

    # LD14P -> ROS 2 (routed cleanly along y=3.08 corridor, zero card crossings)
    ax.plot([2.89, 11.68, 11.68], [2.98, 2.98, 5.60], color=C_AMBER, lw=1.2, ls="-", zorder=3)
    arrow(ax, (11.68, 5.60), (12.10, 5.60), color=C_AMBER, lw=1.2)
    pill(ax, 4.77, 2.58, "USB CH9102 · /dev/ldlidar (6 Hz)", fc=C_AMBER_BG, ec=C_AMBER_BD, tc=C_AMBER, fs=5.8)

    # Pi 5 internal (routed along inter-column gutter x=9.05 so zero lines cross cards)
    arrow(ax, (7.83, 5.71), (7.83, 6.05), color=C_VERM, lw=1.0)           # voice -> sensor_reader (estop)
    arrow(ax, (9.16, 6.10), (8.94, 6.42), color=C_SLATE, lw=1.0)          # manual_flow -> sensor_reader
    ax.plot([9.16, 9.05, 9.05], [5.70, 5.70, 2.55], color=C_GREEN, lw=1.1, ls="--", zorder=3)
    arrow(ax, (9.05, 2.55), (9.16, 2.55), color=C_GREEN, lw=1.1, ls="--")  # manual_flow -> defect
    arrow(ax, (8.94, 2.25), (9.16, 2.15), color=C_GREEN, lw=1.1)          # cam_stream -> defect
    arrow(ax, (8.94, 1.15), (9.16, 1.55), color=C_GREEN, lw=1.1)          # mjpeg_relay -> defect

    # Pi 5 -> ROS 2
    ax.plot([8.94, 11.68], [6.80, 6.80], color=C_AMBER, lw=1.3, zorder=3)
    arrow(ax, (11.68, 6.80), (12.10, 6.70), color=C_AMBER, lw=1.3)
    pill(ax, 10.45, 7.05, "HTTP /data (10Hz)", fc=C_AMBER_BG, ec=C_AMBER_BD, tc=C_AMBER, fs=5.8)

    # ROS 2 internal
    arrow(ax, (13.85, 6.20), (13.85, 6.03), color=C_AMBER, lw=1.1)
    arrow(ax, (13.85, 5.18), (13.85, 5.02), color=C_AMBER, lw=1.1)

    # ROS 2 -> Kiosk
    arrow(ax, (13.85, 4.28), (13.85, 3.31), color=C_AMBER, lw=1.1, ls="--")
    pill(ax, 14.62, 3.92, "WS :9090", fc="white", ec=C_AMBER_BD, tc=C_AMBER, fs=5.7)

    # Pi 5 -> UI / Audio / PDF
    arrow(ax, (11.34, 4.35), (12.10, 3.05), color=C_SLATE, lw=1.1)        # screen_ctl -> Kiosk
    arrow(ax, (11.34, 2.00), (12.10, 1.93), color=C_VERM, lw=1.2)         # defect -> HDMI audio
    arrow(ax, (11.34, 1.50), (12.10, 0.95), color=C_VERM, lw=1.2)         # defect -> PDF

    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(OUT / "diag1-hardware-topology.png", dpi=300)
    fig.savefig(OUT / "diag1-hardware-topology.svg")
    plt.close(fig)
    print("Saved diag1-hardware-topology.png / .svg")


def make_diag2():
    """Diagram 2: Six-Step Inspection End-to-End Sequence Diagram."""
    fig, ax = plt.subplots(figsize=(11.6, 6.8), dpi=300)
    ax.set_xlim(0, 15.6)
    ax.set_ylim(0, 9.6)
    ax.axis("off")

    ax.text(0.25, 9.32, "六步巡检端到端业务交互时序", fontsize=12.2, fontweight="bold", color=C_INK, va="center")
    ax.text(0.25, 8.98, "人工遥控 + 50 ms 底层速度闭环 + 到点双摄全幅取证 + PipeWire HDMI 语音播报 + 自动 A4 PDF 报告",
            fontsize=7.8, color=C_SUB, va="center")

    # 7 Swimlanes
    lanes = [
        (1.65, "操作员\n车屏 / 手机", C_SLATE, C_SLATE_BG, C_SLATE_BD),
        (3.80, "manual_flow\n:8010", C_VERM, C_VERM_BG, C_VERM_BD),
        (5.95, "sensor_reader\n:8002", C_BLUE, C_BLUE_BG, C_BLUE_BD),
        (8.10, "STM32F103\n实时电控", C_BLUE, C_BLUE_BG, C_BLUE_BD),
        (10.25, "双摄服务\n:8001 / :8013", C_GREEN, C_GREEN_BG, C_GREEN_BD),
        (12.40, "defect_service\n:8003", C_GREEN, C_GREEN_BG, C_GREEN_BD),
        (14.55, "PipeWire\nHDMI 音频", C_AMBER, C_AMBER_BG, C_AMBER_BD),
    ]

    # Phase background bands
    phases = [
        (6.72, 7.98, "阶段 ①\n启程播报", C_SLATE_BG),
        (4.82, 6.56, "阶段 ②\n遥控闭环", C_BLUE_BG),
        (1.92, 4.66, "阶段 ③④\n到点双摄\n取证播报", C_GREEN_BG),
        (0.45, 1.76, "阶段 ⑤⑥\n返航报告", C_AMBER_BG),
    ]
    for y0, y1, lbl, fc in phases:
        rbox(ax, 0.18, y0, 15.22, y1 - y0, fc=fc, ec="#E5E7EB", lw=0.7, r=0.10, z=0)
        ax.text(0.58, (y0 + y1) / 2, lbl, fontsize=7.0, fontweight="bold", color=C_SUB,
                va="center", ha="center", zorder=1)

    # Header boxes & vertical lifelines
    y_head = 8.15
    y_bot = 0.35
    for x, label, acc, fc, ec in lanes:
        rbox(ax, x - 0.84, y_head, 1.68, 0.62, fc=fc, ec=ec, lw=1.0, r=0.09, z=3)
        ax.text(x, y_head + 0.31, label, fontsize=7.2, fontweight="bold", color=C_INK,
                va="center", ha="center", zorder=4)
        ax.plot([x, x], [y_bot, y_head], color="#CBD5E1", lw=1.0, ls="--", zorder=1)

    xs = [l[0] for l in lanes]

    def step_arrow(num, i_from, i_to, y, text, color=C_INK, ls="-", above=0.14):
        x1, x2 = xs[i_from], xs[i_to]
        arrow(ax, (x1, y), (x2, y), color=color, lw=1.25, ls=ls, ms=8, z=4)
        # Number badge near origin
        bx = x1 + (0.22 if x2 > x1 else -0.22)
        c = Circle((bx, y), 0.13, facecolor=color, edgecolor="white", lw=0.8, zorder=6)
        ax.add_patch(c)
        ax.text(bx, y, str(num), fontsize=5.8, fontweight="bold", color="white",
                va="center", ha="center", zorder=7)
        xm = (x1 + x2) / 2
        ax.text(xm, y + above, text, fontsize=6.8, color=C_INK, va="bottom", ha="center", zorder=5,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))

    def self_loop(num, idx, y, text, color=C_BLUE):
        x = xs[idx]
        ax.plot([x, x + 0.55, x + 0.55], [y + 0.10, y + 0.10, y - 0.14], color=color, lw=1.2, zorder=4)
        arrow(ax, (x + 0.55, y - 0.14), (x, y - 0.14), color=color, lw=1.2, ms=8, z=4)
        c = Circle((x, y + 0.10), 0.13, facecolor=color, edgecolor="white", lw=0.8, zorder=6)
        ax.add_patch(c)
        ax.text(x, y + 0.10, str(num), fontsize=5.8, fontweight="bold", color="white",
                va="center", ha="center", zorder=7)
        ax.text(x + 0.64, y - 0.02, text, fontsize=6.6, color=C_INK, va="center", ha="left", zorder=5,
                bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="#E5E7EB", lw=0.5, alpha=0.92))

    # Phase 1
    step_arrow(1, 0, 1, 7.66, "点击「开始巡检」", C_VERM)
    step_arrow(2, 1, 5, 7.26, "POST /speak (开场语音)", C_VERM)
    step_arrow(3, 5, 6, 6.90, "检测 sink / 自愈 → pw-play", C_AMBER)

    # Phase 2
    step_arrow(4, 0, 2, 6.24, "遥控行进 (/cmd 或 Wi-Fi FF 帧)", C_BLUE)
    step_arrow(5, 2, 3, 5.84, "USART1 下发 $C,vL,vR (115200)", C_BLUE)
    self_loop(6, 3, 5.44, "50ms 级联 PI 闭环 + 18kHz PWM", C_BLUE)
    step_arrow(7, 3, 2, 4.98, "10Hz 上报 #TH=...,DIST=...,VL/VR", C_BLUE, ls="--")

    # Phase 3
    step_arrow(8, 0, 1, 4.34, "到达检测点，点击「拍照取证」", C_GREEN)
    step_arrow(9, 1, 5, 3.94, "GET /capture?cam=top&quiet=1 & side", C_GREEN)
    step_arrow(10, 5, 4, 3.54, "拉取顶板 /snap_full (3280×2464) & 侧壁帧", C_GREEN)
    step_arrow(11, 4, 5, 3.16, "返回原始图像", C_GREEN, ls="--")
    self_loop(12, 5, 2.74, "TinyU-Net/形态学分割 + SQLite", C_GREEN)
    step_arrow(13, 5, 1, 2.34, "返回缺陷统计 (count, width_mm, annot)", C_GREEN, ls="--")
    step_arrow(14, 5, 6, 2.04, "播报站点结论 (p1_ok / p1_crack)", C_AMBER)

    # Phase 4
    step_arrow(15, 0, 1, 1.44, "返回起点，点击「结束并生成报告」", C_AMBER)
    step_arrow(16, 1, 5, 1.06, "GET /report.pdf?since=<start_ts>", C_AMBER)
    step_arrow(17, 5, 0, 0.64, "无头 Chromium 渲染输出单趟 A4 PDF 报告", C_VERM, ls="--")

    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(OUT / "diag2-inspection-sequence.png", dpi=300)
    fig.savefig(OUT / "diag2-inspection-sequence.svg")
    plt.close(fig)
    print("Saved diag2-inspection-sequence.png / .svg")


def make_diag3():
    """Diagram 3: Horizontal ROS 2 TF Frame Tree & Mode Split (zero clipped text)."""
    fig, ax = plt.subplots(figsize=(11.2, 2.65), dpi=300)
    ax.set_xlim(0, 15.0)
    ax.set_ylim(0, 3.5)
    ax.axis("off")

    ax.text(0.20, 3.22, "ROS 2 TF 坐标系树与建图 / 纯定位模式分工",
            fontsize=11.0, fontweight="bold", color=C_INK, va="center")

    frames = [
        (0.20, "map", "全局固定地图原点", C_AMBER, C_AMBER_BG, C_AMBER_BD),
        (4.35, "odom", "连续轮速里程计原点", C_BLUE, C_BLUE_BG, C_BLUE_BD),
        (8.50, "base_link", "履带底盘几何中心", C_GREEN, C_GREEN_BG, C_GREEN_BD),
        (12.35, "laser", "LD14P 雷达中心", C_SLATE, C_SLATE_BG, C_SLATE_BD),
    ]
    w_box, h_box, y_box = 2.45, 1.08, 1.15
    for x, name, desc, acc, fc, ec in frames:
        rbox(ax, x, y_box, w_box, h_box, fc=fc, ec=ec, lw=1.2, r=0.14, z=3)
        bar = FancyBboxPatch(
            (x, y_box + 0.08), 0.10, h_box - 0.16,
            boxstyle="round,pad=0.0,rounding_size=0.05",
            facecolor=acc, edgecolor="none", zorder=4,
        )
        ax.add_patch(bar)
        ax.text(x + 0.24, y_box + 0.72, name, fontsize=10.0, fontweight="bold",
                color=C_INK, va="center", ha="left", zorder=5)
        ax.text(x + 0.24, y_box + 0.30, desc, fontsize=7.2,
                color=C_SUB, va="center", ha="left", zorder=5)

    # Arrows + crisp upper/lower annotations (zero clipping!)
    links = [
        (0.20 + w_box, 4.35, C_AMBER,
         "Cartographer 2D",
         "建图: 实时闭环修正\n纯定位: 加载 .pbstream"),
        (4.35 + w_box, 8.50, C_BLUE,
         "wheel_odom.py (10 Hz)",
         "时间戳去重积分\nCPM=8860 · W_eff=0.245m"),
        (8.50 + w_box, 12.35, C_GREEN,
         "static_tf_pub",
         "静态外参标定\n刚性安装偏置"),
    ]
    y_mid = y_box + h_box / 2
    for x1, x2, col, top_lbl, bot_lbl in links:
        arrow(ax, (x1 + 0.04, y_mid), (x2 - 0.04, y_mid), color=col, lw=1.8, ms=10, z=4)
        xm = (x1 + x2) / 2
        pill(ax, xm, y_mid + 0.42, top_lbl, fc="white", ec=col, tc=col, fs=6.6)
        ax.text(xm, y_mid - 0.32, bot_lbl, fontsize=6.4, color=C_SUB,
                va="top", ha="center", linespacing=1.35, zorder=5)

    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(OUT / "diag3-tf-tree.png", dpi=300)
    fig.savefig(OUT / "diag3-tf-tree.svg")
    plt.close(fig)
    print("Saved diag3-tf-tree.png / .svg")


if __name__ == "__main__":
    make_diag1()
    make_diag2()
    make_diag3()
