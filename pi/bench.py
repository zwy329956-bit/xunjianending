#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""台架测试：把车架空，逐个方向/逐档速度跑一遍，记录左右轮稳态 speed（counts/s）。

用法：python3 bench.py            # 全套
      python3 bench.py 1500       # 只跑 1500 这一档
"""
import json
import statistics
import sys
import time
import urllib.request

BASE = "http://127.0.0.1:8002"


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=3) as r:
        return json.loads(r.read().decode())


def cmd(l, r):
    try:
        get("/cmd?l=%d&r=%d" % (l, r))
    except Exception:
        pass


def sample(n=5, gap=0.12):
    out = []
    for _ in range(n):
        time.sleep(gap)
        try:
            out.append(get("/data"))
        except Exception:
            pass
    return out


def measure(l, r, warm=2.5, n=8):
    t_end = time.time() + warm
    while time.time() < t_end:      # 持续重发，避免 600ms 超时
        cmd(l, r)
        time.sleep(0.15)
    rows = []
    for _ in range(n):          # 采样期间也要重发，否则 600ms 超时会把目标清零
        cmd(l, r)
        time.sleep(0.12)
        try:
            rows.append(get("/data"))
        except Exception:
            pass
    cmd(0, 0)
    vl = [x["vl"] for x in rows if x.get("vl") is not None]
    vr = [x["vr"] for x in rows if x.get("vr") is not None]
    rd = rows[-1]["rd"] if rows else {}
    time.sleep(0.5)
    if not vl:
        return None
    return statistics.median(vl), statistics.median(vr), rd


def main():
    speeds = [700, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4300]
    if len(sys.argv) > 1:
        speeds = [int(sys.argv[1])]

    cases = [
        ("前进", lambda v: (v, v)),
        ("后退", lambda v: (-v, -v)),
        ("左转", lambda v: (-v, v)),
        ("右转", lambda v: (v, -v)),
    ]

    print("速度档  方向   L(counts/s)  R(counts/s)   pwm_l pwm_r")
    print("-" * 62)
    for v in speeds:
        for name, fn in cases:
            l, r = fn(v)
            got = measure(l, r)
            if not got:
                print("%6d  %s  读取失败" % (v, name))
                continue
            sl, sr, rd = got
            print("%6d  %-4s  %11.0f  %11.0f   %5d %5d"
                  % (v, name, sl, sr, rd.get("pl", 0), rd.get("pr", 0)))
        print("-" * 62)


if __name__ == "__main__":
    main()
