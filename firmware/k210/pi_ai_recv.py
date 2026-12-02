#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pi_ai_recv.py —— 树莓派接收 K210 的 AI 结果（JSON 行），并驱动舵机/小车

用法：
    python3 pi_ai_recv.py                       # 默认 /dev/ttyUSB0 115200
    python3 pi_ai_recv.py -p /dev/ttyACM0        # 板载 USB 口（K210 走 UART1 时）
    python3 pi_ai_recv.py -p /dev/ttyUSB0 -c /dev/ttyUSB1   # 额外转发舵机指令给 Arduino
    python3 pi_ai_recv.py --log run.csv          # 顺便存 CSV
    python3 pi_ai_recv.py --demo                 # 没有硬件，用假数据自测控制逻辑

收到的每一行形如：
    {"ts":12345,"fps":11.8,"n":1,"o":[{"x":120,"y":60,"w":80,"h":96,"s":0.93}]}
"""
import argparse
import json
import sys
import time

try:
    import serial
except ImportError:
    print("缺 pyserial：sudo apt install python3-serial  或  pip3 install pyserial")
    sys.exit(1)

# ================= 控制参数（按你的车改这里）=================
FRAME_W = 320          # K210 图像宽
ANGLE_CENTER = 90      # 舵机中位角
ANGLE_RANGE = 30       # 左右最大偏转（±度）
DEAD_ZONE = 20         # 人脸中心离画面中心多少像素内不动作
LOST_TIMEOUT = 1.5     # 多少秒没收到目标就停车
# ============================================================


def face_to_angle(fx, frame_w=FRAME_W):
    """人脸中心 x → 舵机角度（人脸在左就左转，在右就右转）"""
    err = fx - frame_w / 2.0
    if abs(err) < DEAD_ZONE:
        return ANGLE_CENTER
    norm = max(-1.0, min(1.0, err / (frame_w / 2.0)))
    return int(round(ANGLE_CENTER + norm * ANGLE_RANGE))


class Car:
    """把指令发给下位机（Arduino/STM32）。没有 -c 参数时只打印。"""

    def __init__(self, port=None, baud=115200):
        self.ser = None
        if port:
            self.ser = serial.Serial(port, baud, timeout=0.1)
            time.sleep(0.5)          # 等 Arduino 复位完
        self.angle = ANGLE_CENTER

    def steer(self, angle):
        if angle == self.angle:
            return
        self.angle = angle
        self._send("S%03d" % angle)

    def stop(self):
        self._send("X")

    def _send(self, line):
        if self.ser:
            self.ser.write((line + "\n").encode())
        print("  -> 下发:", line)


def handle_line(raw, car, stats):
    """解析一行，返回解析出的 dict（失败返回 None）"""
    try:
        text = raw.decode("utf-8", "ignore").strip()
    except Exception:
        return None
    if not text.startswith("{"):
        return None                      # REPL 噪声/版本信息，直接跳过
    try:
        msg = json.loads(text)
    except ValueError:
        return None

    stats["frames"] += 1
    objs = msg.get("o", [])
    if objs:
        stats["hits"] += 1
        # 取面积最大的那个目标当主目标
        best = max(objs, key=lambda o: o["w"] * o["h"])
        cx = best["x"] + best["w"] / 2.0
        cy = best["y"] + best["h"] / 2.0
        angle = face_to_angle(cx)
        car.steer(angle)
        stats["last_see"] = time.time()
        print("  目标 (%d,%d) %dx%d 置信度%.2f  中心(%.0f,%.0f) → 舵机 %d°"
              % (best["x"], best["y"], best["w"], best["h"], best["s"], cx, cy, angle))
    return msg


def run_real(args, car):
    ser = serial.Serial(args.port, args.baud, timeout=0.05)
    print("串口已打开:", args.port, args.baud)
    buf = b""
    stats = {"frames": 0, "hits": 0, "last_see": 0.0}
    t_stat = time.time()
    logf = open(args.log, "w") if args.log else None
    if logf:
        logf.write("t,ts,fps,n,x,y,w,h,s\n")

    try:
        while True:
            chunk = ser.read(256)
            if chunk:
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    line = line.strip(b"\r")
                    if not line:
                        continue
                    msg = handle_line(line, car, stats)
                    if msg is None:
                        continue
                    if logf:
                        for o in msg.get("o", []) or [{}]:
                            logf.write("%.3f,%s,%s,%s,%s,%s,%s,%s,%s\n" % (
                                time.time(), msg.get("ts"), msg.get("fps"),
                                msg.get("n"), o.get("x", ""), o.get("y", ""),
                                o.get("w", ""), o.get("h", ""), o.get("s", "")))
            else:
                # 串口安静：检查目标是否丢失 / 链路是否断了
                now = time.time()
                if stats["last_see"] and now - stats["last_see"] > LOST_TIMEOUT:
                    car.stop()
                    stats["last_see"] = 0.0
            if time.time() - t_stat >= 2.0:
                print("[%.1fs] 收到 %d 帧，有目标 %d 帧"
                      % (time.time() - t_stat, stats["frames"], stats["hits"]))
                stats["frames"] = stats["hits"] = 0
                t_stat = time.time()
    except KeyboardInterrupt:
        print("\n退出")
    finally:
        car.stop()
        if logf:
            logf.close()
        ser.close()


def run_demo(car):
    """假数据自测：人脸从左边走到右边"""
    stats = {"frames": 0, "hits": 0, "last_see": 0.0}
    for i in range(200):
        cx = 40 + (i % 200) * 1.2
        line = json.dumps({"ts": i, "fps": 12.0, "n": 1,
                           "o": [{"x": int(cx - 40), "y": 60, "w": 80, "h": 96, "s": 0.9}]})
        handle_line(line.encode(), car, stats)
        time.sleep(0.08)
        if i % 5 == 4:                   # 中间穿插"没人"的帧
            handle_line(json.dumps({"ts": i, "n": 0}).encode(), car, stats)
    car.stop()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-p", "--port", default="/dev/ttyUSB0")
    ap.add_argument("-b", "--baud", type=int, default=115200)
    ap.add_argument("-c", "--ctrl", help="下位机串口，如 /dev/ttyUSB1")
    ap.add_argument("--log", help="把结果存成 CSV")
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()

    car = Car(args.ctrl)
    if args.demo:
        run_demo(car)
    else:
        run_real(args, car)


if __name__ == "__main__":
    main()
