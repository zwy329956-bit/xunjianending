#!/usr/bin/env python3
"""抓一帧 /scan 存成 CSV（给"图对不对"做诊断用）。

容器内用法：
    python3 /ws/scan_dump.py /maps/scan_now.csv 15
产出：每行  angle_deg,range_m   （角度是雷达坐标系，0=正前，逆时针为正）
"""
import sys
import math

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
from sensor_msgs.msg import LaserScan

OUT = sys.argv[1] if len(sys.argv) > 1 else "/maps/scan_now.csv"
TIMEOUT = float(sys.argv[2]) if len(sys.argv) > 2 else 15.0


class Dump(Node):
    def __init__(self):
        super().__init__("scan_dump")
        qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT,
                         durability=DurabilityPolicy.VOLATILE)
        self.msg = None
        self.create_subscription(LaserScan, "/scan", self.cb, qos)

    def cb(self, m):
        self.msg = m


def main():
    rclpy.init()
    n = Dump()
    t0 = n.get_clock().now()
    while rclpy.ok() and n.msg is None:
        rclpy.spin_once(n, timeout_sec=0.2)
        if (n.get_clock().now() - t0).nanoseconds > TIMEOUT * 1e9:
            print("ERROR: no /scan", file=sys.stderr)
            return 2
    m = n.msg
    with open(OUT, "w") as f:
        f.write("# range_min=%.3f range_max=%.3f inc=%.5f n=%d\n"
                % (m.range_min, m.range_max, m.angle_increment, len(m.ranges)))
        n_ok = 0
        for i, r in enumerate(m.ranges):
            if not math.isfinite(r) or r < m.range_min or r > m.range_max:
                continue
            ang = math.degrees(m.angle_min + i * m.angle_increment)
            f.write("%.2f,%.3f\n" % (ang, r))
            n_ok += 1
    print("OK %s points=%d range_min=%.2f range_max=%.2f"
          % (OUT, n_ok, m.range_min, m.range_max))
    rclpy.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
