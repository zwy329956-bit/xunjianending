#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================
#  k210_ai_json.py —— K210 人脸检测，把结果以 JSON 行发给树莓派
#
#  数据方向：K210 --UART--> 树莓派
#  协议：一行一个 JSON，以 \r\n 结尾（文本行，不是二进制帧）
#     {"ts":12345,"fps":11.8,"n":1,"o":[{"x":120,"y":60,"w":80,"h":96,"s":0.93}]}
#     n=0 表示这一帧没检测到目标（树莓派据此判断"人走了"）
#
#  跑之前确认模型在板子上：
#     import uos; print(uos.listdir('/sd'))
#  没有 kmodel 就把 资料/模型文件/yolo_face_detect.kmodel 放到板子 /sd 下。
# ============================================================
import sensor
import image
import time
import lcd
import gc
import ujson
from machine import UART
from maix import KPU

# ================= 配置 =================
BAUD = 115200
USE_UART1 = True     # True: 走板载 Type-C（UART1，即 CanMV IDE 用的那个口，无需接线）
                     # False: 走外接 UART2（IO6=TX / IO7=RX，需要 USB-TTL 接树莓派）
SHOW_LCD = True      # 屏上画框 + 显示帧率
SEND_FPS = True      # JSON 里带帧率字段
# =======================================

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
if uart is None:                     # 外接方案，或 UART1 被占用
    uart = _uart2()
    print("UART2(IO6/IO7) ok")

# ---- 摄像头 ----
# 镜像开关：0=正常（默认，朝前看的车用这个），1=左右镜像（自拍/照镜子效果）
H_MIRROR = 0
V_MIRROR = 0
sensor.reset()
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QVGA)      # 320x240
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

_apply_mirror(H_MIRROR, V_MIRROR)
sensor.skip_frames(time=1000)

if SHOW_LCD:
    lcd.init()

clock = time.clock()

# ---- 人脸检测模型（YOLO，和官方 48 号例程同一套参数）----
od_img = image.Image(size=(320, 256))   # 模型要 320x256 输入
anchor = (0.893, 1.463, 0.245, 0.389, 1.55, 2.58, 0.375, 0.594,
          3.099, 5.038, 0.057, 0.090, 0.567, 0.904, 0.101, 0.160, 0.159, 0.255)

kpu = KPU()
loaded = None
# 1) 先找板子文件系统里的模型文件
for path in ("/sd/yolo_face_detect.kmodel", "/flash/yolo_face_detect.kmodel",
             "/sd/face_detect.kmodel", "/flash/face_detect.kmodel"):
    try:
        kpu.load_kmodel(path)
        loaded = path
        break
    except Exception as e:
        print("load fail:", path, e)

# 2) 文件都没有，就试创乐博固件里烧在 0x300000 的那份（厂商例程里注释掉的写法）
if loaded is None:
    try:
        kpu.load_kmodel(0x300000, 278440)   # yolo_face_detect.kmodel 大小 278440 字节
        loaded = "flash@0x300000"
    except Exception as e:
        print("flash load fail:", e)

if loaded is None:
    raise Exception("没有找到 kmodel：插 TF 卡放 /sd/yolo_face_detect.kmodel，或确认固件里烧了模型")
print("model loaded:", loaded)

kpu.init_yolo2(anchor, anchor_num=9, img_w=320, img_h=240,
               net_w=320, net_h=256, layer_w=10, layer_h=8,
               threshold=0.7, nms_value=0.3, classes=1)

print("开始发送 JSON，波特率 %d" % BAUD)

n_sent = 0
t_report = time.ticks_ms()

_last = [0]
while True:
    clock.tick()
    img = sensor.snapshot()

    # 缩放到模型输入尺寸并转 AI 格式
    od_img.draw_image(img, 0, 0)
    od_img.pix_to_ai()
    kpu.run_with_output(od_img)
    dect = kpu.regionlayer_yolo2()

    objs = []
    for d in dect:
        x, y, w, h, cls, prob = d[0], d[1], d[2], d[3], d[4], d[5]
        objs.append({"x": x, "y": y, "w": w, "h": h, "s": round(prob, 2)})
        if SHOW_LCD:
            img.draw_rectangle(x, y, w, h, color=(0, 255, 0))

    msg = {"ts": time.ticks_ms(), "n": len(objs), "o": objs}
    if SEND_FPS:
        msg["fps"] = round(clock.fps(), 1)
    _line = ujson.dumps(msg)
    uart.write(_line + "\r\n")
    if time.ticks_diff(time.ticks_ms(), _last[0]) > 1000:
        _last[0] = time.ticks_ms()
        print(_line)

    if SHOW_LCD:
        img.draw_string(0, 0, "%2.1ffps n=%d" % (clock.fps(), len(objs)),
                        color=(0, 255, 0), scale=1.5)
        lcd.display(img)

    n_sent += 1
    if time.ticks_ms() - t_report > 5000:
        print("sent %d frames, mem_free %d" % (n_sent, gc.mem_free()))
        n_sent = 0
        t_report = time.ticks_ms()
    gc.collect()
