#!/usr/bin/env python3
# lap4.py — 地图坐标闭环跑巷道路线（主机侧，读容器 /tmp/pose.log）
# 用法: lap4.py fwd 1.25 2.50 3.00 | lap4.py turn 180 | lap4.py home | lap4.py lap
import math, subprocess, sys, time, urllib.request

CMD = "http://127.0.0.1:8002/cmd?l=%d&r=%d"
SPEED = 900          # 直行 counts/s
TURN  = 1000         # 原地转 counts/s
TOL   = 0.04
TURN_SLOW = 1000      # 原地转用慢速：6 Hz 雷达下转速太快会把匹配带崩
RATE  = 0.12         # 指令心跳周期（固件 600 ms 无指令就停）

def http(url, t=0.4):
    try:
        with urllib.request.urlopen(url, timeout=t) as r:
            return r.read().decode()
    except Exception:
        return None

def cmd(l, r):
    http(CMD % (int(l), int(r)))

def stop():
    for _ in range(2):
        cmd(0, 0); time.sleep(0.05)

def pose():
    try:
        out = subprocess.run(["docker", "exec", "lidar_carto", "tail", "-1", "/tmp/pose.log"],
                             capture_output=True, text=True, timeout=5).stdout.split()
        return float(out[1]), float(out[2]), float(out[3])
    except Exception:
        return None

def wrap(a):
    while a > math.pi:  a -= 2*math.pi
    while a < -math.pi: a += 2*math.pi
    return a

def say(s):
    print(s, flush=True)

def goto(x, y, tol=TOL, tmax=45.0, tag="goto", vmax=SPEED, steer_max=260):
    t0 = time.time(); lastp = None; n = 0
    hold_t = 0.0; hold_p = None
    while time.time() - t0 < tmax:
        p = pose()
        if p is None:
            stop(); say("[%s] 读到位姿失败，停车" % tag); return False
        lastp = p
        if abs(p[0]) > 6.0 or abs(p[1]) > 5.0:
            stop(); say("[%s] 位姿异常 (%.1f,%.1f,%.0f°)，立刻停车" % (tag, p[0], p[1], math.degrees(p[2]))); return False
        dx, dy = x - p[0], y - p[1]
        d = math.hypot(dx, dy)
        if d < tol:
            stop(); time.sleep(0.4)
            q = pose() or p
            say("[%s] 到 (%.2f,%.2f) 实际 (%.2f,%.2f) 偏差 %.1fcm" %
                (tag, x, y, q[0], q[1], math.hypot(q[0]-x, q[1]-y)*100))
            return True
        if hold_p is None or math.hypot(p[0]-hold_p[0], p[1]-hold_p[1]) > 0.006:
            hold_p = (p[0], p[1]); hold_t = time.time()
        elif time.time() - hold_t > 1.6:
            stop(); say("[%s] 卡住：1.6 秒没位移，停车" % tag); return False
        want = math.atan2(dy, dx)
        err = wrap(want - p[2])
        if abs(err) > 0.5:
            s = 1 if err > 0 else -1
            cmd(-spd*s, spd*s)      # err>0(逆时针) → l 反向、r 正向
        else:
            v = int(min(vmax, max(400, d * 700)))
            steer = int(max(-steer_max, min(steer_max, err * 800)))
            cmd(v - steer, v + steer)
        n += 1
        if n % 15 == 0:
            q = pose() or p
            say("[%s] 在 (%.2f,%.2f,%.0f°) 剩 %.2fm" % (tag, q[0], q[1], math.degrees(q[2]), d))
        time.sleep(0.12)
    stop(); say("[%s] 超时未到" % tag); return False

def turn_to(deg, tol=3.0, tmax=40.0, tag="turn", spd=TURN_SLOW):
    """先冲刺到目标前，再小脉冲收尾。"""
    target = math.radians(deg)
    p0 = pose()
    if p0 is not None and abs(wrap(target - p0[2])) > 1.0:
        # 大角度转向先倒 8cm 脱开墙面/台阶，原地转才转得动
        say("[%s] 先退 8cm 再转" % tag)
        for _ in range(7):
            cmd(-800, -800); time.sleep(0.12)
        stop(); time.sleep(0.6)
    t0 = time.time(); rate = 0.0; prev = None; phase = 1
    say("[%s] 目标 %.0f°" % (tag, deg))
    while time.time() - t0 < tmax:
        p = pose()
        if p is None:
            stop(); return False
        err = wrap(target - p[2])
        if prev is not None:
            dt = p[3] if len(p) > 3 else 0
        if abs(p[0]) > 6.0 or abs(p[1]) > 5.0:
            stop(); say("[%s] 位姿异常 (%.1f,%.1f)，停车" % (tag, p[0], p[1])); return False
        if abs(math.degrees(err)) < tol:
            stop(); time.sleep(0.6)
            q = pose() or p
            err2 = wrap(target - q[2])
            if abs(math.degrees(err2)) < max(tol, 3.0):
                say("[%s] 到位 %.1f°(误差 %.1f°)" % (tag, math.degrees(q[2]), math.degrees(err2)))
                return True
            continue
        s = 1 if err > 0 else -1
        if phase == 1:
            cmd(-spd*s, spd*s)
            a = time.time()
            time.sleep(0.25)
            p2 = pose()
            if p2:
                rate = abs(wrap(p2[2] - p[2])) / max(1e-3, time.time() - a)
            if rate > 0.2 and abs(err) < rate * 0.45:
                phase = 2
        else:
            dur = max(0.10, min(0.30, abs(err) / max(rate, 0.6)))
            a = time.time()
            while time.time() - a < dur:
                cmd(-spd*s, spd*s); time.sleep(0.10)
            stop(); time.sleep(0.9)
    stop(); say("[%s] 超时" % tag); return False

def lane(x1, vmax=620, tmax=60.0, tag="lane"):
    """沿 y=0 直穿，横向误差小修正，卡住即停。"""
    t0 = time.time(); hold_p = None; hold_t = time.time(); n = 0
    while time.time() - t0 < tmax:
        p = pose()
        if p is None:
            stop(); say("[%s] 无位姿，停" % tag); return False
        if abs(p[0]) > 6.0 or abs(p[1]) > 5.0:
            stop(); say("[%s] 位姿异常 (%.1f,%.1f,%.0f°)，立刻停车" % (tag, p[0], p[1], math.degrees(p[2]))); return False
        ex = x1 - p[0]
        ey = 0.0 - p[1]
        if ex < TOL:
            stop(); time.sleep(0.4)
            q = pose() or p
            say("[%s] 到 x=%.2f 实际 (%.2f,%.2f,%.0f°) 横向偏差 %.1fcm" %
                (tag, x1, q[0], q[1], math.degrees(q[2]), abs(q[1])*100))
            return True
        if hold_p is None or math.hypot(p[0]-hold_p[0], p[1]-hold_p[1]) > 0.006:
            hold_p = (p[0], p[1]); hold_t = time.time()
        elif time.time() - hold_t > 1.6:
            stop(); say("[%s] 卡住：1.6 秒没位移，停车" % tag); return False
        # 横向：想偏 → 给一点航向偏置；航向本身也要回 0
        yaw_err = wrap(0.0 - p[2]) + max(-0.25, min(0.25, -ey * 3.0))
        steer = int(max(-200, min(200, yaw_err * 700)))
        v = vmax
        cmd(v - steer, v + steer)
        n += 1
        if n % 20 == 0:
            say("[%s] (%.2f,%.2f,%.0f°) 剩 %.2fm 横向 %+.1fcm" %
                (tag, p[0], p[1], math.degrees(p[2]), ex, p[1]*100))
        time.sleep(0.12)
    stop(); say("[%s] 超时" % tag); return False

def climb(v=2000, sec=1.0, tag="climb"):
    """直冲上坎：不看位姿，只按时间冲，冲完停稳再读位姿。"""
    p0 = pose()
    say("[%s] 冲坎 %d counts/s %.1fs" % (tag, v, sec))
    t0 = time.time()
    while time.time() - t0 < sec:
        cmd(v, v); time.sleep(0.12)
    stop(); time.sleep(1.2)
    p1 = pose()
    if p0 and p1:
        ok = abs(p1[0]) < 6 and abs(p1[1]) < 5
        say("[%s] 位姿 (%.2f,%.2f,%.0f°) 前进 %.2fm %s" %
            (tag, p1[0], p1[1], math.degrees(p1[2]), p1[0]-p0[0], "位姿正常" if ok else "位姿可疑"))
        return ok
    say("[%s] 读不到位姿" % tag)
    return False

def lane_hold(x1, v=620, seg=0.60, look=0.60):
    """分段直行 + 每段先原地转正（履带车差速转向权限太小，必须点停转向）"""
    while True:
        p = pose()
        if abs(p[0]) > 6.0 or abs(p[1]) > 5.0:
            stop(); say("[hold] 位姿异常 (%.1f,%.1f)，停车" % (p[0], p[1])); return False
        if abs(x1 - p[0]) <= TOL:
            break
        sign = 1.0 if x1 >= p[0] else -1.0
        aim = math.atan2(0.0 - p[1], sign * look)
        if not turn_to(math.degrees(aim), tol=1.2):
            return False
        target = p[0] + sign * min(seg, abs(x1 - p[0]))
        t0 = time.time(); hold_t = time.time(); last = p
        while True:
            q = pose()
            if q is None:
                stop(); return False
            if abs(q[0]) > 6.0 or abs(q[1]) > 5.0:
                stop(); say("[hold] 位姿异常 (%.1f,%.1f)，停车" % (q[0], q[1])); return False
            if (q[0] - target) * sign >= -0.02:
                break
            if math.hypot(q[0] - last[0], q[1] - last[1]) > 0.006:
                last = q; hold_t = time.time()
            elif time.time() - hold_t > 1.8:
                stop(); say("[hold] 卡住：1.8 秒没位移，停车"); return False
            if time.time() - t0 > 25:
                stop(); return False
            cmd(v, v); time.sleep(0.12)
        stop(); time.sleep(0.5)
    stop()
    p = pose()
    say("[hold] x=%.2f y=%.2f yaw=%.0f° 横向偏差 %.1fcm" % (p[0], p[1], math.degrees(p[2]), p[1] * 100))
    return True


def _seg_drive(target, sign, v, seg_max=25.0):
    """沿 x 走一段，卡住/超时就停"""
    t0 = time.time(); hold_t = time.time(); last = pose()
    while True:
        q = pose()
        if q is None:
            stop(); return False
        if abs(q[0]) > 6.0 or abs(q[1]) > 5.0:
            stop(); say("[drive] 位姿异常 (%.1f,%.1f)，停车" % (q[0], q[1])); return False
        if (q[0] - target) * sign >= -0.02:
            break
        if math.hypot(q[0] - last[0], q[1] - last[1]) > 0.006:
            last = q; hold_t = time.time()
        elif time.time() - hold_t > 1.8:
            stop(); say("[drive] 卡住：1.8 秒没位移，停车"); return False
        if time.time() - t0 > seg_max:
            stop(); return False
        cmd(v, v); time.sleep(0.12)
    stop(); time.sleep(0.5)
    return True


def lane_line(x1, y0=0.0, slope=0.034, v=700, seg=0.55, look=0.55):
    """沿斜率为 slope 的直线走（平行于墙），每段先原地转正"""
    while True:
        p = pose()
        if abs(p[0]) > 6.0 or abs(p[1]) > 5.0:
            stop(); say("[line] 位姿异常 (%.1f,%.1f)，停车" % (p[0], p[1])); return False
        if abs(x1 - p[0]) <= TOL:
            break
        sign = 1.0 if x1 >= p[0] else -1.0
        xl = p[0] + sign * look
        yl = y0 + slope * xl
        aim = math.atan2(yl - p[1], xl - p[0])
        if not turn_to(math.degrees(aim), tol=1.2):
            return False
        target = p[0] + sign * min(seg, abs(x1 - p[0]))
        if not _seg_drive(target, sign, v):
            return False
    stop()
    p = pose()
    ey = p[1] - (y0 + slope * p[0])
    say("[line] 到 x=%.2f 实际 (%.2f,%.2f,%.0f°) 距车道线 %.1fcm" % (x1, p[0], p[1], math.degrees(p[2]), ey * 100))
    return True


def trip(x_end, y0=0.0, slope=0.034, v=700):
    """一个来回：去 -> 掉头 -> 回原点 -> 转正"""
    say("[trip] 出发去 x=%.2f" % x_end)
    if not lane_line(x_end, y0, slope, v):
        return False
    stop(); time.sleep(1.0)
    p = pose()
    say("[trip] 到终点 (%.2f,%.2f)，掉头" % (p[0], p[1]))
    if not turn_to(math.degrees(p[2]) + 180.0, tol=1.5):
        return False
    say("[trip] 回程")
    if not lane_line(0.0, y0, slope, v):
        return False
    stop(); time.sleep(0.8)
    p = pose()
    say("[trip] 回程到 (%.2f,%.2f)，转正" % (p[0], p[1]))
    if not turn_to(0.0, tol=1.5):
        return False
    p = pose()
    say("[trip] 完成 x=%.2f y=%.2f yaw=%.1f°" % (p[0], p[1], math.degrees(p[2])))
    return abs(p[0]) < 0.15 and abs(p[1]) < 0.15


def main():
    if len(sys.argv) < 2:
        print(__doc__); return 1
    op = sys.argv[1]
    if op == "fwd":
        pts = [float(v) for v in sys.argv[2:]]
        for i, x in enumerate(pts):
            if not goto(x, 0.0, tag="fwd%d" % (i+1)):
                return 1
        return 0
    if op == "climb":
        v = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
        sec = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
        return 0 if climb(v, sec) else 1
    if op == "lane":
        return 0 if lane(float(sys.argv[2])) else 1
    if op == "turn":
        return 0 if turn_to(float(sys.argv[2])) else 1
    if op == "home":
        if not goto(0.0, 0.0, tol=0.05, tag="home"):
            return 1
        return 0 if turn_to(0.0) else 1
    if op == "lap":
        if not turn_to(0.0):
            return 1
        if not goto(1.15, 0.0, tag="fwd1"):
            return 1
        if not turn_to(0.0, tol=1.0):
            return 1
        if not lane(2.45, tag="tunnel"):
            return 1
        if not lane(3.00, tag="exit"):
            return 1
        if not turn_to(180.0):
            return 1
        if not goto(0.0, 0.0, tol=0.05, tag="home"):
            return 1
        return 0 if turn_to(0.0) else 1
    if op == "line":
        return 0 if lane_line(float(sys.argv[2])) else 1
    if op == "trip":
        return 0 if trip(float(sys.argv[2])) else 1
    if op == "hold":
        return 0 if lane_hold(float(sys.argv[2])) else 1
    print("unknown op"); return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        stop(); print("中止"); sys.exit(0)
