#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_model.py —— 一条命令验完"这张卡到底能不能用"

跑法：CanMV IDE 打开 → ▶ 运行，看串行终端。
它会依次做五件事，最后给一句结论：

  1. 列出 / 和 /sd，看卡挂没挂上
  2. 读容量：卡被认出来就一定读得到
  3. 写入测试：真的写一个文件进去再读回来（SPIFFS 只读、exFAT 不认，都会在这一步暴露）
  4. 测写速度：顺便估一下 278KB 模型要传多久
  5. 找 kmodel：看在不在、大小对不对

全程不会崩，异常都吞掉打印。
"""
import uos
import time

TEST_FILE = "/sd/_k210_write_test.txt"
OK = "[ OK ]"
BAD = "[FAIL]"
WARN = "[WARN]"


def show(path):
    try:
        items = uos.listdir(path)
        print("  %-7s -> %r" % (path, items))
        return items
    except Exception as e:
        print("  %-7s -> 打不开 (%s)" % (path, e))
        return None


def capacity(path):
    try:
        s = uos.statvfs(path)
        total = s[2] * s[0] // 1024
        free = s[3] * s[0] // 1024
        print("  %-7s 总 %d KB / 空闲 %d KB  (块 %d B)" % (path, total, free, s[0]))
        return total, free
    except Exception as e:
        print("  %-7s 读容量失败 (%s)" % (path, e))
        return None


def write_test(path):
    """真写一个文件再读回来。返回 (能否写, 写速度KB/s)"""
    data = "K210-SD-WRITE-TEST-" + "x" * 100
    try:
        t0 = time.ticks_ms()
        with open(path, "w") as f:
            f.write(data)
        dt = time.ticks_diff(time.ticks_ms(), t0)
        with open(path, "r") as f:
            back = f.read()
        uos.remove(path)
        if back == data:
            print("  %s 可读写（%d 字节，%d ms）" % (OK, len(data), dt))
            return True, dt
        print("  %s 写进去了但读回来不一致" % BAD)
        return False, dt
    except Exception as e:
        print("  %s 写不进去：%s" % (BAD, e))
        return False, 0


def speed_test(path):
    """写 64KB，估大文件传输速度"""
    chunk = "y" * 1024
    n = 64
    try:
        t0 = time.ticks_ms()
        with open(path, "w") as f:
            for _ in range(n):
                f.write(chunk)
        dt = time.ticks_diff(time.ticks_ms(), t0)
        uos.remove(path)
        kb_s = (n * 1024 / 1024.0) / (dt / 1000.0) if dt > 0 else 0
        print("  %s 写 %d KB 用了 %d ms ≈ %.0f KB/s → 278KB 模型约 %.1f 秒"
              % (OK, n, dt, kb_s, 278.0 / kb_s if kb_s > 0 else 0))
    except Exception as e:
        print("  %s 速度测试失败：%s" % (BAD, e))


print("=" * 56)
print("1) 挂载情况")
print("=" * 56)
root = show("/")
sd = show("/sd")
show("/flash")

print()
print("=" * 56)
print("2) 容量")
print("=" * 56)
cap = capacity("/sd")
if cap is None:
    capacity("/")

print()
print("=" * 56)
print("3) 写入测试")
print("=" * 56)
can_write = False
if sd is None:
    print("  %s 跳过：/sd 都没挂上，肯定写不了" % BAD)
else:
    can_write, _ = write_test(TEST_FILE)

print()
print("=" * 56)
print("4) 写速度")
print("=" * 56)
if can_write:
    speed_test("/sd/_k210_speed_test.bin")
else:
    print("  %s 跳过：卡写不了" % BAD)

print()
print("=" * 56)
print("5) 模型查找")
print("=" * 56)
names = ("yolo_face_detect.kmodel", "face_detect.kmodel", "voc20_detect.kmodel",
         "detect_5.kmodel", "mb-0.25.kmodel", "uint8_mnist_cnn_model.kmodel")
found = []
for base in ("/sd/", "/flash/"):
    for nm in names:
        p = base + nm
        try:
            sz = uos.stat(p)[6]
            tag = ""
            if nm == "yolo_face_detect.kmodel" and sz != 278440:
                tag = "  <-- 大小不对，应该是 278440"
            print("  %s %-30s %d 字节%s" % (OK, p, sz, tag))
            found.append(p)
        except Exception:
            pass
if not found:
    print("  %s 一个 kmodel 都没有" % BAD)

print()
print("=" * 56)
print("结论")
print("=" * 56)
if found:
    # 只要能读到模型就能跑，写入能力只影响"用 IDE 传文件"这件事
    print("  【可以跑】：卡挂上了，模型也读到了，直接运行 k210_ai_json.py。")
    if not can_write:
        print("  （卡是只读挂载，不影响运行，只影响能不能用 IDE 往里传新文件）")
elif can_write:
    print("  这张卡【能用】：已挂载 + 可读写。")
    print("  只是还没有模型：把 yolo_face_detect.kmodel(278440字节) 拷到卡根目录，")
    print("  断电重上电后重跑本脚本。")
elif sd is None:
    print("  这张卡【没被识别】：/sd 打不开。")
    print("  依次排查：①卡插紧了没 ②格式是不是 FAT32（exFAT/NTFS 不认）")
    print("  ③64G以上要用第三方工具格 FAT32 ④断电重上电后才挂载")
else:
    print("  卡【挂上了但写不了】：多半是只读挂载 / 固件不支持写这张卡。")
    print("  先重新插拔 + 断电重启；还不行就换一张 16G 的卡。")
print("=" * 56)
