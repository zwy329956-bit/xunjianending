#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mirror_test.py —— 30 秒定出镜像到底是哪一层的问题

跑法：CanMV IDE 里打开 → ▶ 运行。
屏上会依次切换 4 种组合，每种停 2 秒，左上角有文字告诉你当前是哪种。
画面里我画了一个「L」在左边、一个「R」在右边，还有一个红色方块在左上角。

判断方法（看屏）：
  · 左边显示 L、右边显示 R，方块在左上  → 正常
  · 左边显示 R、右边显示 L              → 左右镜像（hmirror 要改）
  · L/R 对，但方块在左下                → 上下镜像（vmirror 要改）
"""
import sensor
import image
import time
import lcd

sensor.reset()
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QVGA)      # 320x240
sensor.skip_frames(time=1000)
lcd.init()

_VERT_DONE = [False]

def _apply_mirror(h, v):
    """不同固件函数名不一致：垂直翻转可能是 set_vflip 也可能是 set_vmirror，两个都试。"""
    for name, val in (("set_hmirror", h), ("set_vflip", v), ("set_vmirror", v)):
        if not hasattr(sensor, name):
            continue
        if name in ("set_vflip", "set_vmirror") and _VERT_DONE[0]:
            continue          # 垂直只设一次，哪个名字能用就用哪个
        try:
            getattr(sensor, name)(val)
            if name != "set_hmirror":
                _VERT_DONE[0] = True
        except Exception as e:
            print("%s 不可用: %s" % (name, e))

# 固件没有可用的垂直翻转函数时，只跑左右两种
COMBOS = [(0, 0), (1, 0)]
if hasattr(sensor, "set_vflip") or hasattr(sensor, "set_vmirror"):
    COMBOS += [(0, 1), (1, 1)]

while True:
    for h, v in COMBOS:
        _VERT_DONE[0] = False
        _apply_mirror(h, v)
        for _ in range(2):                 # 每种组合看 2 秒
            img = sensor.snapshot()
            # 标记：红方块固定在图像左上角（25x25）
            img.draw_rectangle(0, 0, 26, 26, color=(255, 0, 0), fill=True)
            img.draw_string(30, 2, "hmirror=%d vmirror=%d" % (h, v),
                            color=(0, 255, 0), scale=1.6)
            img.draw_string(20, 110, "L", color=(0, 255, 255), scale=6)
            img.draw_string(260, 110, "R", color=(0, 255, 255), scale=6)
            lcd.display(img)
            time.sleep_ms(1000)
