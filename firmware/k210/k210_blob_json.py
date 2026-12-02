#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
k210_blob_json.py —— 没有 kmodel 时的替代方案：用颜色块当"目标"

输出格式和 k210_ai_json.py 完全一样，树莓派那边一行都不用改。
拿个红色物体（红纸、红瓶子、红积木）在镜头前晃，就能验证整条链路。

跑法：CanMV IDE 打开 → ▶ 运行。屏幕上有框、终端里刷 JSON 就对了。
之后拿到 kmodel，换成 k210_ai_json.py 即可，树莓派侧不用动。
"""
import sensor
import image
import time
import lcd
import ujson
from machine import UART

# ================= 配置 =================
BAUD = 115200
USE_UART1 = True      # True: 板载 Type-C；False: 外接 UART2(IO6=TX / IO7=RX)
COLOR = "red"         # red / green / blue
MIN_PIXELS = 800      # 最小像素数，太小的是噪点
SHOW_LCD = True
H_MIRROR = 0
# =======================================

THRESHOLDS = {
    "red":   (30, 100, 15, 127, 15, 127),
    "green": (30, 100, -64, -8, -32, 32),
    "blue":  (0, 40, 0, 90, -128, -20),
}
TH = THRESHOLDS.get(COLOR, THRESHOLDS["red"])

# ---- 串口 ----
def _uart2():
    from fpioa_manager import fm
    fm.register(6, fm.fpioa.UART2_TX, force=True)
    fm.register(7, fm.fpioa.UART2_RX, force=True)
    return UART(UART.UART2, BAUD, 8, None, 1, timeout=1000)

uart = None
if USE_UART1:
    try:
        uart = UART(UART.UART1, BAUD, 8, None, 1, timeout=1000)
        print("UART1(USB) ok")
    except Exception as e:
        print("UART1 不可用，退回 UART2:", e)
if uart is None:
    uart = _uart2()
    print("UART2(IO6/IO7) ok")

# ---- 摄像头 ----
sensor.reset()
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QVGA)
try:
    sensor.set_hmirror(H_MIRROR)
except Exception as e:
    print("set_hmirror 不可用:", e)
sensor.skip_frames(time=1000)

if SHOW_LCD:
    lcd.init()

clock = time.clock()
print("颜色模式: %s  lab 阈值 %r" % (COLOR, TH))
print("开始发送 JSON，波特率 %d" % BAUD)

_last = [0]
while True:
    clock.tick()
    img = sensor.snapshot()

    blobs = img.find_blobs([TH], pixels_threshold=MIN_PIXELS,
                           area_threshold=MIN_PIXELS, merge=True)
    objs = []
    if blobs:
        # 取面积最大的那个
        b = max(blobs, key=lambda z: z.pixels())
        x, y, w, h = b.rect()
        conf = round(min(1.0, b.pixels() / 30000.0), 2)
        objs.append({"x": x, "y": y, "w": w, "h": h, "s": conf})
        if SHOW_LCD:
            img.draw_rectangle(x, y, w, h, color=(0, 255, 0))
            img.draw_cross(b.cx(), b.cy(), color=(0, 255, 0), size=8)

    msg = {"ts": time.ticks_ms(), "n": len(objs), "o": objs,
           "fps": round(clock.fps(), 1)}
    _line = ujson.dumps(msg)
    uart.write(_line + "\r\n")
    if time.ticks_diff(time.ticks_ms(), _last[0]) > 1000:
        _last[0] = time.ticks_ms()
        print(_line)

    if SHOW_LCD:
        img.draw_string(0, 0, "%2.1ffps n=%d" % (clock.fps(), len(objs)),
                        color=(0, 255, 0), scale=1.5)
        lcd.display(img)
