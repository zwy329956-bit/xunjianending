#!/usr/bin/env python3
"""2 Hz 把 map->base_link 位姿写到 /tmp/pose.log（直接订阅 /tf，自己拼链，不依赖 tf2 Buffer）。"""
import math
import time

import rclpy
from rclpy.node import Node
from tf2_msgs.msg import TFMessage


def compose(a, b):
    """A ∘ B，元素为 (x, y, yaw)。"""
    xa, ya, ta = a
    xb, yb, tb = b
    c, s = math.cos(ta), math.sin(ta)
    return (xa + xb * c - yb * s, ya + xb * s + yb * c, ta + tb)


class PoseLog(Node):
    def __init__(self):
        super().__init__('pose_log')
        self.tfs = {}  # child -> (parent, x, y, yaw)
        self.create_subscription(TFMessage, '/tf', self.on_tf, 100)
        self.create_subscription(TFMessage, '/tf_static', self.on_tf, 100)
        self.create_timer(0.5, self.tick)
        self.f = open('/tmp/pose.log', 'a', buffering=1)

    def on_tf(self, msg):
        for t in msg.transforms:
            q = t.transform.rotation
            yaw = math.atan2(2.0 * q.w * q.z, 1.0 - 2.0 * q.z * q.z)
            tr = t.transform.translation
            self.tfs[t.child_frame_id] = (t.header.frame_id, tr.x, tr.y, yaw)

    def chain(self, target, source):
        """返回 source 在 target 下的位姿，取不到返回 None。"""
        cur, out, seen = source, (0.0, 0.0, 0.0), set()
        while cur != target:
            if cur in seen or cur not in self.tfs:
                return None
            seen.add(cur)
            parent, x, y, yaw = self.tfs[cur]
            out = compose((x, y, yaw), out)
            cur = parent
            if len(seen) > 12:
                return None
        return out

    def tick(self):
        p = self.chain('map', 'base_link')
        if p is None:
            self.f.write(f"{time.time():.2f} none frames={len(self.tfs)}\n")
            return
        self.f.write(f"{time.time():.2f} {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n")


rclpy.init()
n = PoseLog()
rclpy.spin(n)
