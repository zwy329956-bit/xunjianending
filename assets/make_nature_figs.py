# -*- coding: utf-8 -*-
"""Generate publication-ready Nature-portfolio multi-panel figures from real project data.

Aligned with Alto-R/nature-figure-craft & NPG (Nature Publishing Group) standards:
- High-legibility sans-serif typography (10-14 pt) optimized for both print & GitHub viewing
- NPG semantic color-blind-safe palette (#3C5488, #E64B35, #00A087, #4DBBD5, #F39B7F)
- Raw trace (low alpha) + rolling-mean smoothed curve on synchronized stacked axes (zero clutter)
- L-shaped axes (top/right spines removed), outward ticks, strict horizontal panel alignment
"""
from pathlib import Path
import csv
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.colors import ListedColormap

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "docs/evidence/metrics/原始数据"
OUT = ROOT / "docs/img"
OUT.mkdir(parents=True, exist_ok=True)

# --- Nature-portfolio global rcParams (larger screen-friendly typography) ---
mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Microsoft YaHei", "Arial", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
    "figure.facecolor": "#FAF9F5",
    "axes.facecolor": "#FAF9F5",
    "axes.edgecolor": "#3D3C38",
    "axes.linewidth": 0.9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titlesize": 11.4,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.2,
    "xtick.labelsize": 9.2,
    "ytick.labelsize": 9.2,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "xtick.major.size": 4.0,
    "ytick.major.size": 4.0,
    "xtick.major.width": 0.85,
    "ytick.major.width": 0.85,
    "legend.fontsize": 8.6,
    "legend.frameon": False,
    "grid.color": "#DDD9CE",
    "grid.linewidth": 0.65,
    "grid.linestyle": "--",
})

# Anthropic Editorial / Claude Terracotta + Harmonized Nature Palette
NPG_BLUE  = "#4A6B82"   # Editorial Steel Blue
NPG_RED   = "#D97757"   # Iconic Claude Terracotta
NPG_TEAL  = "#4E7A66"   # Sage Olive Green
NPG_SKY   = "#8FB1C7"   # Soft Dusty Sky
NPG_AMBER = "#C68B3A"   # Warm Ochre
NPG_GRAY  = "#73726C"   # Warm Stone Gray
NPG_INK   = "#141413"   # Warm Charcoal Ink


def smooth(y, win=9):
    """Edge-padded moving average for clean Nature-style trend curve."""
    pad = win // 2
    yp = np.pad(y, (pad, pad), mode="edge")
    kernel = np.ones(win) / win
    return np.convolve(yp, kernel, mode="valid")


def load_odom(path):
    pts = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            try:
                t = float(row["t"])
                pts[t] = (float(row["x"]), float(row["y"]), float(row["yaw"]), float(row["vx"]))
            except (KeyError, TypeError, ValueError):
                continue
    ts = np.array(sorted(pts))
    xs = np.array([pts[t][0] for t in ts])
    ys = np.array([pts[t][1] for t in ts])
    yaws = np.array([pts[t][2] for t in ts])
    vxs = np.array([pts[t][3] for t in ts])
    t0 = ts - ts[0]
    yaw_deg = np.degrees(np.unwrap(yaws) - yaws[0])
    return t0, xs, ys, yaw_deg, vxs


def load_pgm(path):
    with open(path, "rb") as f:
        assert f.readline().strip() == b"P5"
        line = f.readline()
        while line.startswith(b"#"):
            line = f.readline()
        w, h = map(int, line.split())
        f.readline()
        data = np.frombuffer(f.read(w * h), dtype=np.uint8).reshape((h, w))
    return data


def load_scan(path):
    ang, dist = [], []
    with open(path, encoding="utf-8", errors="replace") as f:
        f.readline()
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.replace(";", ",").split(",")
            if len(parts) < 2:
                continue
            try:
                a, d = float(parts[0]), float(parts[1])
            except ValueError:
                continue
            if d > 0:
                ang.append(a)
                dist.append(d)
    return np.radians(ang), np.array(dist)


def make_fig1():
    """Fig 1: Chassis Closed-Loop Control & Odometry Calibration (4 panels, large typography)."""
    t, xs, ys, yaw_deg, vxs = load_odom(RAW / "odom_run1.csv")
    vx_s = smooth(vxs, win=9)
    yaw_s = smooth(yaw_deg, win=9)

    fig = plt.figure(figsize=(9.60, 7.00), dpi=300)
    gs = GridSpec(2, 2, figure=fig, left=0.10, right=0.96, top=0.92, bottom=0.09,
                  wspace=0.30, hspace=0.40)

    # --- Panel a: Cascade PI Speed Tracking (DRIVE21 real bench data) ---
    ax_a = fig.add_subplot(gs[0, 0])
    tgt = np.array([1000, 1500, 2000, 2500, 3000, 3500, 4300], dtype=float)
    meas_l = np.array([1000, 1500, 2000, 2500, 3000, 3600, 4300], dtype=float)
    meas_r = np.array([1000, 1500, 2000, 2550, 3100, 3600, 4350], dtype=float)

    ref = np.linspace(800, 4550, 120)
    ax_a.fill_between(ref, ref * 0.97, ref * 1.03, color=NPG_SKY, alpha=0.18, label="±3% 容差带")
    ax_a.plot(ref, ref, color=NPG_GRAY, lw=1.1, ls="--", label="理想 y = x")
    ax_a.plot(tgt, meas_l, "o-", color=NPG_BLUE, ms=5.8, lw=2.0, label="左轮实测 (VL)")
    ax_a.plot(tgt, meas_r, "s--", color=NPG_RED, ms=5.2, lw=1.6, mfc="white", mew=1.4, label="右轮实测 (VR)")

    ax_a.annotate(
        "1500 档 8 s 累计\n误差 0.15%",
        xy=(1500, 1502), xytext=(2300, 1280),
        fontsize=8.6, fontweight="bold", color=NPG_INK,
        bbox=dict(boxstyle="round,pad=0.32", fc="#F8FAFC", ec="#CBD5E1", lw=0.8),
        arrowprops=dict(arrowstyle="->", color=NPG_INK, lw=1.1, shrinkA=3, shrinkB=5),
    )
    ax_a.set_xlim(800, 4550)
    ax_a.set_ylim(800, 4550)
    ax_a.set_xlabel("目标轮速 (counts/s)")
    ax_a.set_ylabel("实测轮速 (counts/s)")
    ax_a.set_title("级联 PI 全速域跟踪 (DRIVE21)", pad=8)
    ax_a.grid(True, alpha=0.45)
    ax_a.legend(loc="upper left", handlelength=1.8, borderaxespad=0.25)

    # --- Panel b: Synchronized Stacked Velocity + Yaw (Raw alpha + Smoothed trend) ---
    sub_b = gs[0, 1].subgridspec(2, 1, hspace=0.16, height_ratios=[1.15, 1.0])
    ax_b1 = fig.add_subplot(sub_b[0])
    ax_b2 = fig.add_subplot(sub_b[1], sharex=ax_b1)

    # Top: Velocity
    ax_b1.axhline(0, color=NPG_GRAY, lw=0.7, ls=":")
    ax_b1.plot(t, vxs, color=NPG_BLUE, lw=0.8, alpha=0.28, label="原始采样")
    ax_b1.plot(t, vx_s, color=NPG_BLUE, lw=2.0, label="平滑趋势")
    ax_b1.fill_between(t, 0, vx_s, color=NPG_BLUE, alpha=0.11)
    ax_b1.set_ylim(-0.26, 0.28)
    ax_b1.set_yticks([-0.2, 0.0, 0.2])
    ax_b1.set_ylabel("$v_x$ (m/s)", color=NPG_BLUE, labelpad=4)
    ax_b1.tick_params(axis="x", labelbottom=False)
    ax_b1.set_title("29.6 s 往返速度与航向漂移 (n = 592)", pad=8)
    ax_b1.grid(True, alpha=0.4)
    ax_b1.legend(loc="upper right", ncol=2, fontsize=8.0, columnspacing=0.8, handlelength=1.4)

    # Bottom: Yaw
    ax_b2.axhline(0, color=NPG_GRAY, lw=0.7, ls=":")
    ax_b2.plot(t, yaw_deg, color=NPG_RED, lw=0.8, alpha=0.30)
    ax_b2.plot(t, yaw_s, color=NPG_RED, lw=2.0)
    ax_b2.fill_between(t, 0, yaw_s, color=NPG_RED, alpha=0.10)
    ax_b2.set_xlim(0, 30.0)
    ax_b2.set_ylim(-1.8, 4.0)
    ax_b2.set_yticks([-1, 1, 3])
    ax_b2.set_xlabel("采样时间 (s)")
    ax_b2.set_ylabel("Δyaw (°)", color=NPG_RED, labelpad=4)
    ax_b2.grid(True, alpha=0.4)
    ax_b2.text(0.98, 0.88, "净漂移 +1.02° · 零断流",
               transform=ax_b2.transAxes, ha="right", va="top", fontsize=8.2,
               fontweight="bold", color=NPG_INK,
               bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#E5E7EB", lw=0.7))

    # --- Panel c: Planar Trajectory (smoothed + directional callouts) ---
    ax_c = fig.add_subplot(gs[1, 0])
    imax = int(np.argmax(xs))
    ax_c.plot(xs[:imax + 1], ys[:imax + 1], color=NPG_BLUE, lw=2.4, label="去程阶段")
    ax_c.plot(xs[imax:], ys[imax:], color=NPG_TEAL, lw=2.2, ls="--", label="回程阶段")
    ax_c.scatter([xs[0]], [ys[0]], color=NPG_INK, s=46, zorder=5, label=f"起点 ({xs[0]:.2f}, {ys[0]:.2f})")
    ax_c.scatter([xs[imax]], [ys[imax]], color=NPG_AMBER, marker="^", s=64, zorder=6,
                 label=f"折返 (x={xs[imax]:.2f} m)")
    ax_c.scatter([xs[-1]], [ys[-1]], color=NPG_RED, marker="s", s=46, zorder=6,
                 label=f"终点 (x={xs[-1]:.2f} m)")

    x_pad = (xs.max() - xs.min()) * 0.10
    y_span = max(ys.max() - ys.min(), 0.12)
    ax_c.set_xlim(xs.min() - x_pad, xs.max() + x_pad)
    ax_c.set_ylim(ys.min() - y_span * 0.25, ys.max() + y_span * 0.72)
    ax_c.set_xlabel("里程计 X (m)")
    ax_c.set_ylabel("里程计 Y (m)")
    ax_c.set_title("往返平面里程轨迹 (路径 2.004 m)", pad=8)
    ax_c.grid(True, alpha=0.45)
    ax_c.legend(loc="upper right", ncol=2, columnspacing=0.7, handletextpad=0.35,
                fontsize=8.0, borderaxespad=0.2)

    # --- Panel d: Odometry Check & Effective Track Calibration ---
    sub_d = gs[1, 1].subgridspec(2, 1, hspace=0.58)
    ax_d1 = fig.add_subplot(sub_d[0])
    ax_d2 = fig.add_subplot(sub_d[1])

    b1 = ax_d1.barh(["里程计", "卷尺基准"], [2.047, 2.030], height=0.54,
                    color=[NPG_BLUE, NPG_TEAL], edgecolor="none")
    ax_d1.set_xlim(0, 2.95)
    ax_d1.set_title("直线复核 (+0.8%) 与有效轨距 (+32%)", pad=8)
    ax_d1.grid(True, axis="x", alpha=0.4)
    for bar, v in zip(b1, [2.047, 2.030]):
        ax_d1.text(v + 0.06, bar.get_y() + bar.get_height() / 2, f"{v:.3f} m",
                   va="center", ha="left", fontsize=9.0, fontweight="bold", color=NPG_INK)
    ax_d1.text(2.92, 0.5, "Δ=+1.7 cm", va="center", ha="right", fontsize=8.4,
               color=NPG_RED, fontweight="bold")

    b2 = ax_d2.barh(["有效轨距", "几何轮距"], [0.245, 0.185], height=0.54,
                    color=[NPG_AMBER, NPG_GRAY], edgecolor="none")
    ax_d2.set_xlim(0, 0.39)
    ax_d2.set_xlabel("实测距离 / 轨距 (m)")
    ax_d2.grid(True, axis="x", alpha=0.4)
    for bar, v in zip(b2, [0.245, 0.185]):
        ax_d2.text(v + 0.008, bar.get_y() + bar.get_height() / 2, f"{v:.3f} m",
                   va="center", ha="left", fontsize=9.0, fontweight="bold", color=NPG_INK)
    ax_d2.text(0.386, 0.5, "履带刮地+32%", va="center", ha="right", fontsize=8.4,
               color=NPG_RED, fontweight="bold")

    # Strict horizontal alignment of bold panel labels
    fig.text(0.015, 0.952, "a", fontsize=14, fontweight="bold", color=NPG_INK)
    fig.text(0.505, 0.952, "b", fontsize=14, fontweight="bold", color=NPG_INK)
    fig.text(0.015, 0.460, "c", fontsize=14, fontweight="bold", color=NPG_INK)
    fig.text(0.505, 0.460, "d", fontsize=14, fontweight="bold", color=NPG_INK)

    fig.savefig(OUT / "fig1-control-odom.png", dpi=300)
    fig.savefig(OUT / "fig1-control-odom.svg")
    plt.close(fig)
    print("Saved fig1-control-odom.png / .svg")


def make_fig2():
    """Fig 2: LD14P Polar Scan, Tight-Cropped Tunnel Grid & Vision Latency/Guard (3 panels)."""
    angles, dists = load_scan(RAW / "scan_now.csv")
    pgm = load_pgm(RAW / "tunnel_1131.pgm")

    fig = plt.figure(figsize=(9.80, 4.30), dpi=300)
    gs = GridSpec(1, 3, figure=fig, width_ratios=[1.05, 1.38, 1.25],
                  left=0.04, right=0.98, top=0.83, bottom=0.19, wspace=0.38)

    # --- Panel a: LD14P 360° Polar Scan ---
    ax_a = fig.add_subplot(gs[0, 0], projection="polar")
    in_range = dists <= 3.0
    out_range = dists > 3.0
    ax_a.scatter(angles[out_range], np.minimum(dists[out_range], 4.2),
                 s=5.5, color="#9CA3AF", alpha=0.55, label=">3m 截断")
    ax_a.scatter(angles[in_range], dists[in_range],
                 s=8.0, color=NPG_BLUE, alpha=0.90, label="有效点")
    theta_ring = np.linspace(0, 2 * np.pi, 180)
    ax_a.plot(theta_ring, np.full_like(theta_ring, 3.0), color=NPG_RED, lw=1.4, ls="--", label="3m 边界")
    ax_a.set_ylim(0, 4.3)
    ax_a.set_yticks([1, 2, 3, 4])
    ax_a.set_yticklabels(["1m", "2m", "3m", "4m"], fontsize=8.0, color=NPG_GRAY)
    ax_a.set_rlabel_position(45)
    ax_a.set_xticks(np.radians([0, 90, 180, 270]))
    ax_a.set_xticklabels(["0°", "90°", "180°", "270°"], fontsize=8.5)
    ax_a.tick_params(axis="x", pad=2.5)
    ax_a.grid(True, color="#D1D5DB", lw=0.6, ls="--")
    ax_a.set_title("LD14P 单圈扫描点云", pad=14)
    ax_a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3,
                fontsize=7.8, handletextpad=0.2, columnspacing=0.55)

    # --- Panel b: Tight-Cropped Tunnel Occupancy Grid ---
    ax_b = fig.add_subplot(gs[0, 1])
    occ_mask = pgm < 89
    ys_occ, xs_occ = np.where(occ_mask)
    pad = 8
    y0, y1 = max(0, ys_occ.min() - pad), min(pgm.shape[0], ys_occ.max() + pad)
    x0, x1 = max(0, xs_occ.min() - pad), min(pgm.shape[1], xs_occ.max() + pad)
    crop = pgm[y0:y1, x0:x1]

    vis = np.ones_like(crop, dtype=np.uint8)
    vis[crop < 89] = 0
    vis[crop > 205] = 2
    cmap = ListedColormap(["#111827", "#E5E7EB", "#FFFFFF"])

    res = 0.02
    extent = [0, crop.shape[1] * res, 0, crop.shape[0] * res]
    ax_b.imshow(vis, cmap=cmap, origin="lower", extent=extent, interpolation="nearest", aspect="equal")
    ax_b.spines["top"].set_visible(True)
    ax_b.spines["right"].set_visible(True)
    ax_b.spines["top"].set_color("#9CA3AF")
    ax_b.spines["right"].set_color("#9CA3AF")
    ax_b.set_xlabel("X (m) · 分辨率 0.02 m/px")
    ax_b.set_ylabel("Y (m)", labelpad=3)
    ax_b.set_title("模拟巷道冻结栅格 (tunnel_1131)", pad=10)
    ax_b.text(0.03, 0.95, "壁中心距 0.61 m · 内净宽 0.52 m",
              transform=ax_b.transAxes, va="top", ha="left", fontsize=8.2,
              color=NPG_INK, fontweight="bold",
              bbox=dict(boxstyle="round,pad=0.26", fc="white", ec="#CBD5E1", alpha=0.95, lw=0.7))

    # --- Panel c: Vision Pipeline Latency & False-Positive Guard ---
    ax_c = fig.add_subplot(gs[0, 2])
    labels = ["TinyU-Net\n纯推理", "8003 全链路\n(首次实测)", "8003 单条\ncapture", "侧壁现场\n抓拍观测", "顶板全幅\n抓拍观测"]
    lat_ms = [95, 684, 1242, 1300, 4500]
    colors = [NPG_TEAL, NPG_BLUE, NPG_BLUE, NPG_AMBER, NPG_RED]
    y_idx = np.arange(len(labels))
    bars = ax_c.barh(y_idx, lat_ms, height=0.58, color=colors)
    ax_c.set_yticks(y_idx)
    ax_c.set_yticklabels(labels, fontsize=8.4)
    ax_c.invert_yaxis()
    ax_c.set_xscale("log")
    ax_c.set_xlim(40, 42000)
    ax_c.set_xlabel("单次耗时 (ms, 对数刻度)")
    ax_c.set_title("视觉取证耗时与误报守卫", pad=10)
    ax_c.grid(True, axis="x", alpha=0.45)

    for bar, v in zip(bars, lat_ms):
        txt = f"{v} ms" if v < 1000 else f"{v/1000:.2f} s"
        ax_c.text(v * 1.18, bar.get_y() + bar.get_height() / 2, txt,
                  va="center", ha="left", fontsize=8.4, fontweight="bold", color=NPG_INK)

    ax_c.text(
        0.97, 0.96,
        "吊顶结构守卫:\n误报 8–11 → ≤2 条/帧\n2.2 px 分块召回 4/4",
        transform=ax_c.transAxes, va="top", ha="right", fontsize=7.8,
        color=NPG_INK, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.30", fc="#F8FAFC", ec="#CBD5E1", lw=0.7),
    )

    fig.text(0.015, 0.915, "a", fontsize=14, fontweight="bold", color=NPG_INK)
    fig.text(0.320, 0.915, "b", fontsize=14, fontweight="bold", color=NPG_INK)
    fig.text(0.672, 0.915, "c", fontsize=14, fontweight="bold", color=NPG_INK)

    fig.savefig(OUT / "fig2-slam-vision.png", dpi=300)
    fig.savefig(OUT / "fig2-slam-vision.svg")
    plt.close(fig)
    print("Saved fig2-slam-vision.png / .svg")


if __name__ == "__main__":
    make_fig1()
    make_fig2()
