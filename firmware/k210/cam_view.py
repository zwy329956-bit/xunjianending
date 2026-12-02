#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# cam_view.py —— 帧率优先的取景器：主循环里只做 snapshot + display，别的都不做
# 镜像默认关（H_MIRROR = 0），想照镜子效果改成 1
import sensor
import lcd
import time

# ===== 本机实测帧率（cam_bench.py / cam_tune2.py 测出来的）=====
#   QVGA 彩色   12.9 fps   自动曝光/白平衡开，画面会自己适应光线（推荐）
#   QVGA 彩色   14.0 fps   三项全关，只快 1.1 帧，但暗处不会自动提亮
#   QQVGA 灰度  19.9 fps   最快，但 160x120 只占屏幕左上角四分之一
# 结论：这台机的传感器锁在 15fps 档，14 帧就是天花板上限。
MODE = "QVGA_RGB"            # QVGA_RGB / QVGA_GRAY / QQVGA_RGB / QQVGA_GRAY
H_MIRROR = 0                 # 0=正常，1=左右镜像
AUTO_LOCK = False            # True = 关自动曝光/增益/白平衡，多约 1fps
# ============================================================

sensor.reset()
if MODE.startswith("QQVGA"):
    sensor.set_framesize(sensor.QQVGA)      # 160x120
else:
    sensor.set_framesize(sensor.QVGA)       # 320x240
if MODE.endswith("GRAY"):
    sensor.set_pixformat(sensor.GRAYSCALE)
else:
    sensor.set_pixformat(sensor.RGB565)

if AUTO_LOCK:
    # 关掉每帧都要算的三项，约多 1 帧；代价：光线变了不会自动适应
    for _n, _f in (("gain", lambda: sensor.set_auto_gain(False)),
                   ("whitebal", lambda: sensor.set_auto_whitebal(False)),
                   ("exposure", lambda: sensor.set_auto_exposure(False))):
        try:
            _f()
        except Exception as e:
            print("set_auto_%s 不支持:" % _n, e)

sensor.set_hmirror(H_MIRROR) # 0=正常，1=镜像
sensor.set_vflip(0)          # 上下不翻
sensor.run(1)
sensor.skip_frames(20)

lcd.init()
print("MODE=%s  采集 %dx%d  屏 %dx%d" %
      (MODE, sensor.width(), sensor.height(), lcd.width(), lcd.height()))

clock = time.clock()
n = 0
while True:
    clock.tick()
    lcd.display(sensor.snapshot())   # 主循环只干这一件事
    n += 1
    if n % 60 == 0:
        print("fps=%.1f" % clock.fps())
