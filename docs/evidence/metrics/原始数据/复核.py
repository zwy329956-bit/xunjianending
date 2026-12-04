# -*- coding: utf-8 -*-
"""复核《测评数据整理/原始数据》里的关键数字（只用标准库，不改文件）。

用法：
    python 测评数据整理/原始数据/复核.py

输出应与此目录下《来源说明.md》的“复核结果”一致：
    odom_run1.csv : 592 个样本、29.588 s、19.97 Hz、路径 2.004 m、净位移 0.891 m
    tunnel_1131.pgm: 369x228 @0.02、占用 5,171、外接框 6.40x4.26 m、壁中心距 0.61 m、净宽 0.52 m
"""
import csv
import json
import math
import os
import re
import statistics
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))


def med(values):
    return statistics.median(values) if values else float("nan")


def odom_stats(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    pts = {}
    for row in rows:
        try:
            t = float(row["t"])
            pts[t] = (float(row["x"]), float(row["y"]), float(row["yaw"]), float(row["vx"]))
        except (KeyError, TypeError, ValueError):
            continue

    ts = sorted(pts)
    xs = [pts[t][0] for t in ts]
    ys = [pts[t][1] for t in ts]
    yaws = [pts[t][2] for t in ts]
    vxs = [pts[t][3] for t in ts]
    dts = [b - a for a, b in zip(ts, ts[1:])]

    path_len = sum(math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(len(ts) - 1))
    net = math.hypot(xs[-1] - xs[0], ys[-1] - ys[0])
    dyaw = (math.degrees(yaws[-1] - yaws[0]) + 180.0) % 360.0 - 180.0
    imax = max(range(len(xs)), key=lambda i: xs[i])

    print("=== odom_run1.csv ===")
    print(f"原始行数        : {len(rows)}")
    print(f"唯一样本        : {len(ts)}（重复时间戳 {len(rows) - len(ts)} 个）")
    print(f"时长            : {ts[-1] - ts[0]:.3f} s")
    print(f"频率            : {(len(ts) - 1) / (ts[-1] - ts[0]):.2f} Hz")
    print(f"dt 中位 / 最大  : {med(dts) * 1000:.0f} ms / {max(dts) * 1000:.0f} ms；>100 ms 断流 {sum(d > 0.1 for d in dts)} 次")
    print(f"路径长          : {path_len:.3f} m")
    print(f"净位移          : {net:.3f} m")
    print(f"起点 -> 终点    : ({xs[0]:.3f}, {ys[0]:.3f}) -> ({xs[-1]:.3f}, {ys[-1]:.3f})")
    print(f"x 最大          : {xs[imax]:.3f} m @ {ts[imax] - ts[0]:.2f} s")
    print(f"航向净变化      : {dyaw:+.2f}°")
    print(f"vx 中位         : {med([v for v in vxs if v > 0.02]):+.4f} / {med([v for v in vxs if v < -0.02]):+.4f} m/s")


def read_pgm(path):
    with open(path, "rb") as f:
        if f.readline().strip() != b"P5":
            raise ValueError("不是二进制 PGM (P5)")
        line = f.readline()
        while line.startswith(b"#"):
            line = f.readline()
        width, height = map(int, line.split())
        f.readline()  # maxval
        data = f.read(width * height)
    return width, height, data


def wall_stats(width, height, data, x0=205, x1=265, gap_min=21, gap_max=35):
    tops, bots, gaps = [], [], []
    for x in range(x0, x1 + 1):
        runs = []
        y = 0
        while y < height:
            if data[y * width + x] < 89:
                y0 = y
                while y < height and data[y * width + x] < 89:
                    y += 1
                runs.append((y0, y - 1))
            else:
                y += 1
        if len(runs) >= 2:
            (a0, a1), (b0, b1) = runs[0], runs[1]
            gap = b0 - a1 - 1
            if gap_min <= gap <= gap_max:
                tops.append((a0 + a1) / 2.0)
                bots.append((b0 + b1) / 2.0)
                gaps.append(gap)
    return tops, bots, gaps


def map_stats(path):
    width, height, data = read_pgm(path)
    occ = [i for i, v in enumerate(data) if v < 89]
    free = [i for i, v in enumerate(data) if v > 205]
    ox = [i % width for i in occ]
    oy = [i // width for i in occ]
    tops, bots, gaps = wall_stats(width, height, data)

    print("\n=== tunnel_1131.pgm ===")
    print(f"尺寸            : {width}x{height} px @0.02 = {width * 0.02:.2f}x{height * 0.02:.2f} m")
    print(f"占用/空闲/未知  : {len(occ):,} / {len(free):,} / {width * height - len(occ) - len(free):,}")
    print(f"占用外接框      : x {min(ox)}-{max(ox)}, y {min(oy)}-{max(oy)} -> "
          f"{(max(ox) - min(ox) + 1) * 0.02:.2f}x{(max(oy) - min(oy) + 1) * 0.02:.2f} m")
    print(f"上/下墙中心     : y = {med(tops):.1f} / {med(bots):.1f}（n={len(tops)}）")
    print(f"壁中心距        : {med([b - a for a, b in zip(tops, bots)]):.1f} 格 = "
          f"{med([b - a for a, b in zip(tops, bots)]) * 0.02:.2f} m")
    print(f"内净宽          : {med(gaps):.1f} 格 = {med(gaps) * 0.02:.2f} m")


def scan_stats(path):
    declared = None
    rows = 0
    amin, amax = float("inf"), float("-inf")
    with open(path, encoding="utf-8", errors="replace") as f:
        first = f.readline()
        match = re.search(r"(?:^|\s)n=(\d+)", first)
        if match:
            declared = int(match.group(1))
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.replace(";", ",").split(",")
            if len(parts) < 2:
                continue
            try:
                angle, distance = float(parts[0]), float(parts[1])
            except ValueError:
                continue
            if distance <= 0:
                continue
            rows += 1
            amin, amax = min(amin, angle), max(amax, angle)

    print("\n=== scan_now.csv ===")
    print(f"声明/有效       : n={declared} / {rows} 行")
    print(f"角度范围        : {amin:.2f}° – {amax:.2f}°")
    print("说明            : 单圈无时间戳，不能算帧率；range_max=12 m 是原始 dump，运行时为 3 m")


def meta(path):
    with open(path, encoding="utf-8") as f:
        obj = json.load(f)
    print(f"\n{os.path.basename(path)}: {obj}")


def main():
    odom_stats(os.path.join(HERE, "odom_run1.csv"))
    map_stats(os.path.join(HERE, "tunnel_1131.pgm"))
    scan_stats(os.path.join(HERE, "scan_now.csv"))
    for name in ("demo_map.json", "map_1128.json", "align.json"):
        meta(os.path.join(HERE, name))


if __name__ == "__main__":
    main()
