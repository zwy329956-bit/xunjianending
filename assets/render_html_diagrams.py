# -*- coding: utf-8 -*-
"""Render 3 sleek dark-tech architecture plates via HTML/CSS + SVG + Headless Edge (2x Retina).

Visual language matches docs/img/program-data-flow-desktop.png:
  - Deep midnight navy canvas (#0B1220) with subtle radial glow & dot-grid motif
  - Glassmorphic layered cards (#111C30 / #17253D) with crisp 1px borders (#263B59)
  - Refined semantic accents: Sky (#38BDF8), Mint (#34D399), Violet (#A78BFA), Amber (#F5BD59)
  - Rendered at 2x device scale factor via local Microsoft Edge headless
"""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/img"
OUT.mkdir(parents=True, exist_ok=True)

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

BASE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  background: #0B1220;
  color: #F1F5F9;
  font-family: "Microsoft YaHei", "PingFang SC", "Segoe UI", system-ui, sans-serif;
  -webkit-font-smoothing: antialiased;
  overflow: hidden;
}
.canvas {
  position: relative;
  width: 100%;
  height: 100%;
  background:
    radial-gradient(900px 420px at 14% 0%, rgba(56, 189, 248, 0.08), transparent 65%),
    radial-gradient(760px 400px at 88% 100%, rgba(167, 139, 250, 0.08), transparent 65%),
    #0B1220;
  padding: 28px 34px 26px;
}
.dot-grid {
  position: absolute;
  top: 18px;
  right: 34px;
  width: 260px;
  height: 62px;
  background-image: radial-gradient(rgba(148, 163, 184, 0.28) 1.2px, transparent 1.2px);
  background-size: 14px 14px;
  pointer-events: none;
}
.header {
  display: flex;
  align-items: center;
  gap: 14px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(148, 163, 184, 0.16);
  margin-bottom: 20px;
}
.header-bar {
  width: 5px;
  height: 44px;
  border-radius: 99px;
  background: linear-gradient(180deg, #34D399, #38BDF8);
  box-shadow: 0 0 14px rgba(52, 211, 153, 0.45);
}
.header h1 {
  font-size: 25px;
  font-weight: 700;
  letter-spacing: 0.4px;
  color: #F8FAFC;
  line-height: 1.2;
}
.header p {
  margin-top: 4px;
  font-size: 13px;
  color: #94A3B8;
}
.mono {
  font-family: "Cascadia Code", "JetBrains Mono", "Consolas", monospace;
}
"""

# ---------------------------------------------------------------------------
# Diagram 1: Hardware Interconnect & 5-Layer Decoupled Topology (1440 x 800)
# ---------------------------------------------------------------------------
HTML_DIAG1 = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.grid-5 {{
  position: relative;
  display: grid;
  grid-template-columns: 248px 236px 432px 326px;
  gap: 24px;
  align-items: stretch;
  z-index: 2;
}}
.col-right {{
  display: flex;
  flex-direction: column;
  gap: 18px;
}}
.layer {{
  background: linear-gradient(180deg, rgba(17, 28, 48, 0.94), rgba(13, 22, 38, 0.94));
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 16px;
  padding: 14px;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255,255,255,0.04);
  display: flex;
  flex-direction: column;
  gap: 10px;
}}
.layer-title {{
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 7px 11px;
  border-radius: 10px;
  font-size: 13.5px;
  font-weight: 700;
  letter-spacing: 0.3px;
  margin-bottom: 2px;
}}
.lt-slate {{ background: rgba(51, 65, 85, 0.45); color: #E2E8F0; border: 1px solid rgba(148,163,184,0.22); }}
.lt-blue  {{ background: rgba(14, 116, 144, 0.24); color: #7DD3FC; border: 1px solid rgba(56,189,248,0.28); }}
.lt-green {{ background: rgba(6, 95, 70, 0.28); color: #6EE7B7; border: 1px solid rgba(52,211,153,0.28); }}
.lt-violet{{ background: rgba(91, 33, 182, 0.28); color: #C4B5FD; border: 1px solid rgba(167,139,250,0.30); }}
.lt-amber {{ background: rgba(146, 64, 14, 0.28); color: #FCD34D; border: 1px solid rgba(245,189,89,0.30); }}

.dot {{ width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }}
.d-slate {{ background: #94A3B8; }}
.d-blue  {{ background: #38BDF8; box-shadow: 0 0 8px #38BDF8; }}
.d-green {{ background: #34D399; box-shadow: 0 0 8px #34D399; }}
.d-violet{{ background: #A78BFA; box-shadow: 0 0 8px #A78BFA; }}
.d-amber {{ background: #F5BD59; box-shadow: 0 0 8px #F5BD59; }}

.node {{
  position: relative;
  background: linear-gradient(180deg, rgba(25, 39, 64, 0.92), rgba(20, 32, 54, 0.92));
  border: 1px solid rgba(148, 163, 184, 0.17);
  border-radius: 11px;
  padding: 9px 11px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.22);
}}
.node.acc-blue   {{ border-left: 3px solid #38BDF8; }}
.node.acc-green  {{ border-left: 3px solid #34D399; }}
.node.acc-violet {{ border-left: 3px solid #A78BFA; }}
.node.acc-amber  {{ border-left: 3px solid #F5BD59; }}
.node.acc-rose   {{ border-left: 3px solid #FB7185; background: linear-gradient(180deg, rgba(60, 24, 38, 0.65), rgba(32, 22, 38, 0.85)); }}

.node-top {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}}
.node-name {{
  font-size: 14.5px;
  font-weight: 700;
  color: #F8FAFC;
}}
.badge {{
  font-size: 11.5px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 6px;
  background: rgba(15, 23, 42, 0.85);
  border: 1px solid rgba(148, 163, 184, 0.22);
  color: #93C5FD;
}}
.b-green  {{ color: #6EE7B7; border-color: rgba(52,211,153,0.3); }}
.b-violet {{ color: #C4B5FD; border-color: rgba(167,139,250,0.3); }}
.b-amber  {{ color: #FCD34D; border-color: rgba(245,189,89,0.3); }}
.b-rose   {{ color: #FDA4AF; border-color: rgba(251,113,133,0.35); }}

.node-sub {{
  margin-top: 3px;
  font-size: 12.2px;
  color: #CBD5E1;
  line-height: 1.38;
}}
.pi-subgrid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  flex: 1;
}}
.pi-col {{
  display: flex;
  flex-direction: column;
  gap: 10px;
}}
.bus-strip {{
  margin-top: auto;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  padding-top: 8px;
  border-top: 1px dashed rgba(148, 163, 184, 0.18);
}}
.chip {{
  font-size: 10.5px;
  padding: 3px 8px;
  border-radius: 99px;
  background: rgba(15, 23, 42, 0.85);
  border: 1px solid rgba(56, 189, 248, 0.28);
  color: #7DD3FC;
}}
.chip.c-amber {{ border-color: rgba(245, 189, 89, 0.35); color: #FCD34D; }}
.chip.c-green {{ border-color: rgba(52, 211, 153, 0.35); color: #6EE7B7; }}
.chip.c-violet{{ border-color: rgba(167, 139, 250, 0.35); color: #C4B5FD; }}

svg#wires {{
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 5;
}}
.wire-label {{
  position: absolute;
  transform: translate(-50%, -50%);
  font-size: 10px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 99px;
  background: #0F172A;
  border: 1px solid rgba(148, 163, 184, 0.32);
  color: #E2E8F0;
  white-space: nowrap;
  z-index: 6;
  box-shadow: 0 2px 8px rgba(0,0,0,0.45);
}}
</style></head>
<body>
<div class="canvas" id="root">
  <div class="dot-grid"></div>
  <div class="header">
    <div class="header-bar"></div>
    <div>
      <h1>硬件互联与五层解耦控制拓扑</h1>
      <p>STM32F103 实时电控底层 × Raspberry Pi 5 边缘微服务集群 × Docker ROS 2 Jazzy × 车载 HDMI 交互终端</p>
    </div>
  </div>

  <div class="grid-5">
    <!-- Col 1: Hardware -->
    <div class="layer">
      <div class="layer-title lt-slate"><span class="dot d-slate"></span>1 · 底盘传感与执行层</div>
      <div class="node acc-blue" id="hw-motor">
        <div class="node-top"><span class="node-name">左右履带电机</span><span class="badge mono">18kHz</span></div>
        <div class="node-sub">TIM5 PWM · PC6–PC9 方向</div>
      </div>
      <div class="node acc-blue" id="hw-enc">
        <div class="node-top"><span class="node-name">双路正交编码器</span><span class="badge mono">1804/圈</span></div>
        <div class="node-sub">左 TIM3 硬件 · 右 EXTI0/1 软件</div>
      </div>
      <div class="node acc-blue" id="hw-sen">
        <div class="node-top"><span class="node-name">环境与测距传感阵列</span><span class="badge mono">10Hz</span></div>
        <div class="node-sub">热敏 / 光敏 / MQ-2 / 超声波</div>
      </div>
      <div class="node acc-blue" id="hw-wifi">
        <div class="node-top"><span class="node-name">Wi-Fi 无线遥控</span><span class="badge mono">9600</span></div>
        <div class="node-sub">MT7620N · TCP :2001 透传</div>
      </div>
      <div class="node acc-violet" id="hw-lidar">
        <div class="node-top"><span class="node-name">LD14P 2D 激光雷达</span><span class="badge b-violet mono">6Hz</span></div>
        <div class="node-sub">CH9102 · udev /dev/ldlidar</div>
      </div>
      <div class="node acc-green" id="hw-csi">
        <div class="node-top"><span class="node-name">IMX219 CSI 顶摄</span><span class="badge b-green mono">8MP</span></div>
        <div class="node-sub">3280×2464 · 1×–8× 数字变焦</div>
      </div>
      <div class="node acc-green" id="hw-usb">
        <div class="node-top"><span class="node-name">USB 侧视相机</span><span class="badge b-green mono">30fps</span></div>
        <div class="node-sub">UVC MJPG 1280×720 侧壁监测</div>
      </div>
    </div>

    <!-- Col 2: STM32 -->
    <div class="layer">
      <div class="layer-title lt-blue"><span class="dot d-blue"></span>2 · STM32F103 电控</div>
      <div class="node acc-blue" id="mcu-pi">
        <div class="node-top"><span class="node-name">级联 PI 速度闭环</span><span class="badge mono">50ms</span></div>
        <div class="node-sub">真实 dt 测速 · 前馈 + 均速 + 差速同步，全速域误差 ≤3%</div>
      </div>
      <div class="node acc-blue" id="mcu-uart">
        <div class="node-top"><span class="node-name">三路独立串口路由</span><span class="badge mono">3×UART</span></div>
        <div class="node-sub">USART1 树莓派 (115200)<br>USART3 Wi-Fi (9600)<br>UART4 K210 扩展 (115200)</div>
      </div>
      <div class="node acc-rose" id="mcu-safe">
        <div class="node-top"><span class="node-name">失联安全兜底</span><span class="badge b-rose mono">600ms</span></div>
        <div class="node-sub">串口控制源超 600 ms 未收指令自动清零轮速目标</div>
      </div>
      <div class="bus-strip" style="margin-top: 4px; margin-bottom: auto;">
        <span class="chip mono">USART1 ↔ Pi 115200</span>
        <span class="chip mono">USART3 ← Wi-Fi 9600</span>
        <span class="chip c-amber mono">独立 5V/5A 供电</span>
      </div>
    </div>

    <!-- Col 3: Pi 5 Microservices -->
    <div class="layer">
      <div class="layer-title lt-green"><span class="dot d-green"></span>3 · Raspberry Pi 5 边缘微服务集群（Debian 13）</div>
      <div class="pi-subgrid">
        <div class="pi-col">
          <div class="node acc-blue" id="pi-sr">
            <div class="node-top"><span class="node-name">sensor_reader</span><span class="badge mono">:8002</span></div>
            <div class="node-sub">10 Hz /data 遥测桥<br>/cmd 控速 · /tune 调参</div>
          </div>
          <div class="node acc-green" id="pi-voice">
            <div class="node-top"><span class="node-name">voice_service</span><span class="badge b-green mono">:8009</span></div>
            <div class="node-sub">Vosk 离线中文指令<br>pw-dump 回声抑制 + 急停</div>
          </div>
          <div class="node acc-blue" id="pi-calib">
            <div class="node-top"><span class="node-name">calib_server</span><span class="badge mono">:8005</span></div>
            <div class="node-sub">五步图形化里程计标定<br>CPM=8860 · W=0.245m</div>
          </div>
          <div class="node acc-green" id="pi-cam">
            <div class="node-top"><span class="node-name">cam_stream</span><span class="badge b-green mono">:8001</span></div>
            <div class="node-sub">Picamera2 多播 MJPEG<br>/snap_full 全幅 + 6s 看守</div>
          </div>
          <div class="node acc-green" id="pi-mjpeg">
            <div class="node-top"><span class="node-name">mjpeg_relay</span><span class="badge b-green mono">:8013</span></div>
            <div class="node-sub">FFmpeg 30fps 原样直通<br>4s 无流强杀重启</div>
          </div>
        </div>
        <div class="pi-col">
          <div class="node acc-amber" id="pi-flow">
            <div class="node-top"><span class="node-name">manual_flow</span><span class="badge b-amber mono">:8010</span></div>
            <div class="node-sub">六步巡检大按钮引导<br>3s 防连点锁 · /api/estop</div>
          </div>
          <div class="node acc-amber" id="pi-kiosk">
            <div class="node-top"><span class="node-name">screen_ctl</span><span class="badge b-amber mono">:8011</span></div>
            <div class="node-sub">1024×600 Kiosk 宿主页<br>iframe 1s 无白屏切页</div>
          </div>
          <div class="node acc-green" id="pi-defect" style="flex:1; display:flex; flex-direction:column; justify-content:center;">
            <div class="node-top"><span class="node-name">defect_service</span><span class="badge b-green mono">:8003</span></div>
            <div class="node-sub" style="margin-top:6px;">
              • 双摄异步抓拍与裂缝分割<br>
              • TinyU-Net 95ms / 形态守卫<br>
              • SQLite 缺陷库 + 图墙<br>
              • 无头 Chromium A4 PDF<br>
              • PipeWire /speak 掉声自愈
            </div>
          </div>
        </div>
      </div>
      <div class="bus-strip" style="margin-top: 4px; margin-bottom: auto;">
        <span class="chip c-green mono">6× systemd 自启守护</span>
        <span class="chip c-violet mono">HTTP/1.1 Keep-Alive</span>
        <span class="chip c-amber mono">XDG_RUNTIME_DIR 音频注入</span>
      </div>
    </div>

    <!-- Col 4 & 5 stacked -->
    <div class="col-right">
      <div class="layer">
        <div class="layer-title lt-violet"><span class="dot d-violet"></span>4 · Docker ROS 2 Jazzy 容器</div>
        <div class="node acc-violet" id="ros-odom">
          <div class="node-top"><span class="node-name">wheel_odom.py</span><span class="badge b-violet mono">10Hz</span></div>
          <div class="node-sub">按 /data ts 去重积分 → /odom &amp; TF</div>
        </div>
        <div class="node acc-violet" id="ros-carto">
          <div class="node-top"><span class="node-name">Cartographer 2D SLAM</span><span class="badge b-violet mono">2cm/px</span></div>
          <div class="node-sub">3.0 m 匹配量程 · 建图 / .pbstream 纯定位</div>
        </div>
        <div class="node acc-violet" id="ros-bridge">
          <div class="node-top"><span class="node-name">rosbridge_server</span><span class="badge b-violet mono">WS :9090</span></div>
          <div class="node-sub">实时推送 /map、/scan 与 /tf 位姿</div>
        </div>
      </div>

      <div class="layer" style="flex:1;">
        <div class="layer-title lt-amber"><span class="dot d-amber"></span>5 · 人机交互与输出终端</div>
        <div class="node acc-amber" id="ui-kiosk">
          <div class="node-top"><span class="node-name">7 寸 1024×600 车载屏</span><span class="badge b-amber mono">HDMI-A-1</span></div>
          <div class="node-sub">Chromium Kiosk · 传感器/双摄/雷达/报告四页</div>
        </div>
        <div class="node acc-amber" id="ui-audio">
          <div class="node-top"><span class="node-name">HDMI 车载语音播报</span><span class="badge b-amber mono">PipeWire</span></div>
          <div class="node-sub">pw-play 150% 增益 · EDID 重探自愈</div>
        </div>
        <div class="node acc-amber" id="ui-pdf">
          <div class="node-top"><span class="node-name">A4 巡检报告 &amp; 手机 Web</span><span class="badge b-amber mono">PDF/HTML</span></div>
          <div class="node-sub">按批次自动汇总 · 支持打印与现场导出</div>
        </div>
      </div>
    </div>
  </div>

  <svg id="wires">
    <defs>
      <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#38BDF8"/>
      </marker>
      <marker id="arr-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#34D399"/>
      </marker>
      <marker id="arr-violet" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#A78BFA"/>
      </marker>
      <marker id="arr-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#F5BD59"/>
      </marker>
    </defs>
  </svg>
</div>

<script>
window.addEventListener('load', () => {{
  const root = document.getElementById('root').getBoundingClientRect();
  const svg = document.getElementById('wires');
  const box = id => {{
    const r = document.getElementById(id).getBoundingClientRect();
    return {{
      l: r.left - root.left, r: r.right - root.left,
      t: r.top - root.top, b: r.bottom - root.top,
      cx: (r.left + r.right)/2 - root.left,
      cy: (r.top + r.bottom)/2 - root.top
    }};
  }};
  function addPath(d, color, markerEnd, dashed=false, markerStart=null) {{
    const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    p.setAttribute('d', d);
    p.setAttribute('fill', 'none');
    p.setAttribute('stroke', color);
    p.setAttribute('stroke-width', '1.8');
    p.setAttribute('stroke-linecap', 'round');
    if (dashed) p.setAttribute('stroke-dasharray', '5,4');
    if (markerEnd) p.setAttribute('marker-end', `url(#${{markerEnd}})`);
    if (markerStart) p.setAttribute('marker-start', `url(#${{markerStart}})`);
    svg.appendChild(p);
  }}
  function curve(a, b, color, marker, dashed=false, bi=false) {{
    const dx = Math.max(24, Math.abs(b.x - a.x) * 0.45);
    const d = `M ${{a.x}} ${{a.y}} C ${{a.x + dx}} ${{a.y}}, ${{b.x - dx}} ${{b.y}}, ${{b.x}} ${{b.y}}`;
    addPath(d, color, marker, dashed, bi ? marker : null);
  }}

  const motor = box('hw-motor'), enc = box('hw-enc'), sen = box('hw-sen'), wifi = box('hw-wifi');
  const lidar = box('hw-lidar'), csi = box('hw-csi'), usb = box('hw-usb');
  const pi = box('mcu-pi'), uart = box('mcu-uart'), safe = box('mcu-safe');
  const sr = box('pi-sr'), cam = box('pi-cam'), mjpeg = box('pi-mjpeg');
  const flow = box('pi-flow'), kiosk = box('pi-kiosk'), defect = box('pi-defect');
  const odom = box('ros-odom'), carto = box('ros-carto'), bridge = box('ros-bridge');
  const uiKiosk = box('ui-kiosk'), uiAudio = box('ui-audio'), uiPdf = box('ui-pdf');

  // Col 1 <-> Col 2
  curve({{x: pi.l - 2, y: motor.cy}}, {{x: motor.r + 3, y: motor.cy}}, '#38BDF8', 'arr-blue');
  curve({{x: enc.r + 2, y: enc.cy}}, {{x: pi.l - 3, y: pi.cy + 10}}, '#38BDF8', 'arr-blue');
  curve({{x: sen.r + 2, y: sen.cy}}, {{x: uart.l - 3, y: uart.cy - 10}}, '#38BDF8', 'arr-blue');
  curve({{x: wifi.r + 2, y: wifi.cy}}, {{x: uart.l - 3, y: uart.cy + 14}}, '#38BDF8', 'arr-blue');

  // Col 2 <-> Col 3 (USART1 bidirectional)
  curve({{x: uart.r + 4, y: uart.cy - 12}}, {{x: sr.l - 4, y: sr.cy}}, '#38BDF8', 'arr-blue', false, true);

  // Cameras -> Pi 5 (routed cleanly through lower empty space of Col 2)
  addPath(`M ${{csi.r + 2}} ${{csi.cy}} C ${{csi.r + 140}} ${{csi.cy}}, ${{cam.l - 120}} ${{cam.cy}}, ${{cam.l - 3}} ${{cam.cy}}`, '#34D399', 'arr-green');
  addPath(`M ${{usb.r + 2}} ${{usb.cy}} C ${{usb.r + 140}} ${{usb.cy}}, ${{mjpeg.l - 120}} ${{mjpeg.cy}}, ${{mjpeg.l - 3}} ${{mjpeg.cy}}`, '#34D399', 'arr-green');

  // Pi 5 -> ROS 2 (HTTP /data routed cleanly above manual_flow)
  const yTop = Math.min(sr.t, flow.t) - 7;
  addPath(`M ${{sr.cx + 45}} ${{sr.t - 1}} L ${{sr.cx + 45}} ${{yTop}} L ${{odom.l - 38}} ${{yTop}} C ${{odom.l - 18}} ${{yTop}}, ${{odom.l - 18}} ${{odom.cy}}, ${{odom.l - 3}} ${{odom.cy}}`, '#A78BFA', 'arr-violet');

  // Pi 5 -> UI / Audio / PDF
  curve({{x: kiosk.r + 2, y: kiosk.cy}}, {{x: uiKiosk.l - 3, y: uiKiosk.cy - 8}}, '#F5BD59', 'arr-amber');
  curve({{x: defect.r + 2, y: defect.cy - 12}}, {{x: uiAudio.l - 3, y: uiAudio.cy}}, '#F5BD59', 'arr-amber');
  curve({{x: defect.r + 2, y: defect.cy + 26}}, {{x: uiPdf.l - 3, y: uiPdf.cy}}, '#F5BD59', 'arr-amber');

  // ROS 2 -> Kiosk (WS :9090)
  addPath(`M ${{bridge.cx}} ${{bridge.b + 2}} L ${{bridge.cx}} ${{uiKiosk.t - 4}}`, '#A78BFA', 'arr-violet', true);
}});
</script>
</body></html>
"""

# ---------------------------------------------------------------------------
# Diagram 2: Six-Step Inspection End-to-End Sequence Diagram (1420 x 830)
# ---------------------------------------------------------------------------
HTML_DIAG2 = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.seq-wrap {{
  position: relative;
  height: 690px;
}}
.lanes-head {{
  display: grid;
  grid-template-columns: 92px repeat(7, 1fr);
  gap: 12px;
  align-items: center;
  position: relative;
  z-index: 3;
}}
.lane-card {{
  background: linear-gradient(180deg, rgba(24, 38, 63, 0.96), rgba(17, 28, 48, 0.96));
  border: 1px solid rgba(148, 163, 184, 0.22);
  border-radius: 11px;
  padding: 9px 6px;
  text-align: center;
  box-shadow: 0 6px 16px rgba(0,0,0,0.3);
}}
.lane-card .t {{ font-size: 14px; font-weight: 700; color: #F8FAFC; }}
.lane-card .s {{ font-size: 12px; color: #CBD5E1; margin-top: 2px; }}
.lc-slate {{ border-top: 3px solid #94A3B8; }}
.lc-amber {{ border-top: 3px solid #F5BD59; }}
.lc-blue  {{ border-top: 3px solid #38BDF8; }}
.lc-green {{ border-top: 3px solid #34D399; }}
.lc-violet{{ border-top: 3px solid #A78BFA; }}

.phase-band {{
  position: absolute;
  left: 0; right: 0;
  border-radius: 12px;
  border: 1px solid rgba(148, 163, 184, 0.12);
  display: flex;
  align-items: center;
  padding-left: 12px;
  z-index: 1;
}}
.phase-lbl {{
  width: 78px;
  font-size: 11.5px;
  font-weight: 700;
  line-height: 1.4;
  text-align: center;
  padding: 6px 4px;
  border-radius: 8px;
}}
svg#seq-svg {{
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  z-index: 4;
  pointer-events: none;
}}
</style></head>
<body>
<div class="canvas">
  <div class="dot-grid"></div>
  <div class="header">
    <div class="header-bar"></div>
    <div>
      <h1>六步巡检端到端业务交互时序</h1>
      <p>人工遥控 + STM32 50 ms 速度闭环 + 到点双摄全幅取证 + PipeWire HDMI 语音播报 + 自动导出 A4 PDF 报告</p>
    </div>
  </div>

  <div class="seq-wrap" id="seq-wrap">
    <div class="lanes-head" id="lanes-head">
      <div></div>
      <div class="lane-card lc-slate" data-lane="0"><div class="t">巡检操作员</div><div class="s">车屏 / 手机</div></div>
      <div class="lane-card lc-amber" data-lane="1"><div class="t mono">manual_flow</div><div class="s mono">:8010</div></div>
      <div class="lane-card lc-blue"  data-lane="2"><div class="t mono">sensor_reader</div><div class="s mono">:8002</div></div>
      <div class="lane-card lc-blue"  data-lane="3"><div class="t mono">STM32F103</div><div class="s">实时电控</div></div>
      <div class="lane-card lc-green" data-lane="4"><div class="t">双摄推流</div><div class="s mono">:8001 / :8013</div></div>
      <div class="lane-card lc-green" data-lane="5"><div class="t mono">defect_service</div><div class="s mono">:8003</div></div>
      <div class="lane-card lc-violet" data-lane="6"><div class="t mono">PipeWire</div><div class="s">HDMI 音频</div></div>
    </div>

    <div class="phase-band" style="top:72px; height:124px; background:rgba(245,189,89,0.05);">
      <div class="phase-lbl" style="color:#FCD34D; background:rgba(245,189,89,0.12);">阶段 ①<br>启程播报</div>
    </div>
    <div class="phase-band" style="top:206px; height:150px; background:rgba(56,189,248,0.05);">
      <div class="phase-lbl" style="color:#7DD3FC; background:rgba(56,189,248,0.12);">阶段 ②<br>遥控闭环</div>
    </div>
    <div class="phase-band" style="top:366px; height:214px; background:rgba(52,211,153,0.05);">
      <div class="phase-lbl" style="color:#6EE7B7; background:rgba(52,211,153,0.12);">阶段 ③④<br>到点双摄<br>取证播报</div>
    </div>
    <div class="phase-band" style="top:590px; height:102px; background:rgba(167,139,250,0.05);">
      <div class="phase-lbl" style="color:#C4B5FD; background:rgba(167,139,250,0.12);">阶段 ⑤⑥<br>返航报告</div>
    </div>

    <svg id="seq-svg">
      <defs>
        <marker id="m-amber"  viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#F5BD59"/></marker>
        <marker id="m-blue"   viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#38BDF8"/></marker>
        <marker id="m-green"  viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#34D399"/></marker>
        <marker id="m-violet" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#A78BFA"/></marker>
      </defs>
    </svg>
  </div>
</div>

<script>
window.addEventListener('load', () => {{
  const wrap = document.getElementById('seq-wrap').getBoundingClientRect();
  const svg = document.getElementById('seq-svg');
  const xs = [];
  document.querySelectorAll('.lane-card').forEach(el => {{
    const r = el.getBoundingClientRect();
    const cx = (r.left + r.right)/2 - wrap.left;
    xs.push(cx);
    const l = document.createElementNS('http://www.w3.org/2000/svg', 'line');
    l.setAttribute('x1', cx); l.setAttribute('y1', r.bottom - wrap.top + 4);
    l.setAttribute('x2', cx); l.setAttribute('y2', 692);
    l.setAttribute('stroke', 'rgba(148,163,184,0.20)');
    l.setAttribute('stroke-width', '1.2');
    l.setAttribute('stroke-dasharray', '4,4');
    svg.appendChild(l);
  }});

  const COL = {{ amber:'#F5BD59', blue:'#38BDF8', green:'#34D399', violet:'#A78BFA' }};

  function msg(num, from, to, y, text, tone, dashed=false) {{
    const x1 = xs[from], x2 = xs[to], c = COL[tone];
    const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
    line.setAttribute('x1', x1); line.setAttribute('y1', y);
    line.setAttribute('x2', x2 + (x2 > x1 ? -5 : 5)); line.setAttribute('y2', y);
    line.setAttribute('stroke', c); line.setAttribute('stroke-width', '1.8');
    if (dashed) line.setAttribute('stroke-dasharray', '5,4');
    line.setAttribute('marker-end', `url(#m-${{tone}})`);
    svg.appendChild(line);

    // Number badge
    const bx = x1 + (x2 > x1 ? 18 : -18);
    const cir = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    cir.setAttribute('cx', bx); cir.setAttribute('cy', y); cir.setAttribute('r', '9.5');
    cir.setAttribute('fill', c); cir.setAttribute('stroke', '#0B1220'); cir.setAttribute('stroke-width', '1.8');
    svg.appendChild(cir);
    const nt = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    nt.setAttribute('x', bx); nt.setAttribute('y', y + 3.5);
    nt.setAttribute('text-anchor', 'middle'); nt.setAttribute('font-size', '9.5');
    nt.setAttribute('font-weight', '700'); nt.setAttribute('fill', '#0B1220');
    nt.textContent = num;
    svg.appendChild(nt);

    // Label
    const xm = (x1 + x2) / 2;
    const tx = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    tx.setAttribute('x', xm); tx.setAttribute('y', y - 7);
    tx.setAttribute('text-anchor', 'middle'); tx.setAttribute('font-size', '13.2');
    tx.setAttribute('fill', '#F1F5F9'); tx.setAttribute('font-weight', '600');
    tx.textContent = text;
    svg.appendChild(tx);
  }}

  function selfMsg(num, idx, y, text, tone) {{
    const x = xs[idx], c = COL[tone];
    const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    p.setAttribute('d', `M ${{x}} ${{y-8}} L ${{x+42}} ${{y-8}} L ${{x+42}} ${{y+10}} L ${{x+5}} ${{y+10}}`);
    p.setAttribute('fill', 'none'); p.setAttribute('stroke', c); p.setAttribute('stroke-width', '1.7');
    p.setAttribute('marker-end', `url(#m-${{tone}})`);
    svg.appendChild(p);

    const cir = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    cir.setAttribute('cx', x); cir.setAttribute('cy', y - 8); cir.setAttribute('r', '9.5');
    cir.setAttribute('fill', c); cir.setAttribute('stroke', '#0B1220'); cir.setAttribute('stroke-width', '1.8');
    svg.appendChild(cir);
    const nt = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    nt.setAttribute('x', x); nt.setAttribute('y', y - 4.5);
    nt.setAttribute('text-anchor', 'middle'); nt.setAttribute('font-size', '9.5');
    nt.setAttribute('font-weight', '700'); nt.setAttribute('fill', '#0B1220');
    nt.textContent = num;
    svg.appendChild(nt);

    const tx = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    tx.setAttribute('x', x + 50); tx.setAttribute('y', y + 4);
    tx.setAttribute('font-size', '12.8'); tx.setAttribute('fill', '#F1F5F9'); tx.setAttribute('font-weight', '600');
    tx.textContent = text;
    svg.appendChild(tx);
  }}

  // Phase 1
  msg(1, 0, 1, 102, '点击「开始巡检」', 'amber');
  msg(2, 1, 5, 138, 'POST /speak（开场语音播报）', 'amber');
  msg(3, 5, 6, 174, '检测 sink / 自愈 → pw-play', 'violet');

  // Phase 2
  msg(4, 0, 2, 234, '遥控行进（/cmd 或 Wi-Fi FF 帧）', 'blue');
  msg(5, 2, 3, 270, 'USART1 下发 $C,vL,vR (115200)', 'blue');
  selfMsg(6, 3, 306, '50 ms 级联 PI 闭环 + 18 kHz PWM', 'blue');
  msg(7, 3, 2, 342, '10 Hz 上报 #TH=...,DIST=...,VL/VR', 'blue', true);

  // Phase 3
  msg(8, 0, 1, 394, '到达检查点，点击「拍照取证」', 'green');
  msg(9, 1, 5, 426, 'GET /capture?cam=top&quiet=1 & side', 'green');
  msg(10, 5, 4, 458, '拉取顶板 /snap_full (3280×2464) & 侧壁帧', 'green');
  msg(11, 4, 5, 488, '返回原始高清图像', 'green', true);
  selfMsg(12, 5, 518, 'TinyU-Net/形态学分割 + SQLite', 'green');
  msg(13, 5, 1, 548, '返回缺陷统计（count / width_mm / annot）', 'green', true);
  msg(14, 5, 6, 570, '播报站点结论（p1_ok / p1_crack）', 'violet');

  // Phase 4
  msg(15, 0, 1, 616, '返回起点，点击「结束并生成报告」', 'violet');
  msg(16, 1, 5, 646, 'GET /report.pdf?since=<start_ts>', 'violet');
  msg(17, 5, 0, 678, '无头 Chromium 渲染输出单趟 A4 PDF 巡检报告', 'amber', true);
}});
</script>
</body></html>
"""

# ---------------------------------------------------------------------------
# Diagram 3: Horizontal ROS 2 TF Tree (1320 x 320)
# ---------------------------------------------------------------------------
HTML_DIAG3 = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.tf-row {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-top: 22px;
}}
.tf-node {{
  width: 225px;
  background: linear-gradient(180deg, rgba(25, 39, 64, 0.96), rgba(17, 28, 48, 0.96));
  border: 1px solid rgba(148, 163, 184, 0.22);
  border-radius: 14px;
  padding: 16px 18px;
  box-shadow: 0 10px 26px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.05);
}}
.tf-node.t-amber  {{ border-left: 4px solid #F5BD59; }}
.tf-node.t-blue   {{ border-left: 4px solid #38BDF8; }}
.tf-node.t-green  {{ border-left: 4px solid #34D399; }}
.tf-node.t-violet {{ border-left: 4px solid #A78BFA; }}
.tf-frame {{
  font-size: 22px;
  font-weight: 700;
  color: #F8FAFC;
  letter-spacing: 0.3px;
}}
.tf-desc {{
  margin-top: 6px;
  font-size: 14px;
  color: #CBD5E1;
}}
.tf-edge {{
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}}
.edge-pill {{
  font-size: 12.8px;
  font-weight: 700;
  padding: 4px 12px;
  border-radius: 99px;
  background: rgba(15, 23, 42, 0.9);
  border: 1px solid rgba(148,163,184,0.28);
  white-space: nowrap;
}}
.ep-amber {{ color: #FCD34D; border-color: rgba(245,189,89,0.4); }}
.ep-blue  {{ color: #7DD3FC; border-color: rgba(56,189,248,0.4); }}
.ep-green {{ color: #6EE7B7; border-color: rgba(52,211,153,0.4); }}
.edge-arrow {{
  width: 100%;
  height: 16px;
}}
.edge-note {{
  font-size: 12.5px;
  color: #CBD5E1;
  text-align: center;
  line-height: 1.48;
  white-space: nowrap;
}}
</style></head>
<body>
<div class="canvas">
  <div class="dot-grid"></div>
  <div class="header" style="margin-bottom: 12px; padding-bottom: 12px;">
    <div class="header-bar" style="height: 36px;"></div>
    <div>
      <h1 style="font-size: 21px;">ROS 2 TF 坐标系树与建图 / 纯定位模式分工</h1>
      <p style="font-size: 12px;">Docker ROS 2 Jazzy 坐标变换链路 · 全局地图原点 → 连续轮速里程 → 底盘几何中心 → 激光雷达中心</p>
    </div>
  </div>

  <div class="tf-row">
    <div class="tf-node t-amber">
      <div class="tf-frame mono">map</div>
      <div class="tf-desc">全局固定地图原点</div>
    </div>

    <div class="tf-edge">
      <div class="edge-pill ep-amber mono">Cartographer 2D</div>
      <svg class="edge-arrow" viewBox="0 0 140 16" preserveAspectRatio="none">
        <defs><marker id="ta" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#F5BD59"/></marker></defs>
        <line x1="4" y1="8" x2="132" y2="8" stroke="#F5BD59" stroke-width="2.2" marker-end="url(#ta)"/>
      </svg>
      <div class="edge-note">建图：实时闭环修正<br>纯定位：加载冻结 .pbstream</div>
    </div>

    <div class="tf-node t-blue">
      <div class="tf-frame mono">odom</div>
      <div class="tf-desc">连续轮速里程计原点</div>
    </div>

    <div class="tf-edge">
      <div class="edge-pill ep-blue mono">wheel_odom.py · 10Hz</div>
      <svg class="edge-arrow" viewBox="0 0 140 16" preserveAspectRatio="none">
        <defs><marker id="tb" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#38BDF8"/></marker></defs>
        <line x1="4" y1="8" x2="132" y2="8" stroke="#38BDF8" stroke-width="2.2" marker-end="url(#tb)"/>
      </svg>
      <div class="edge-note">时间戳去重积分<br>CPM=8860 · W_eff=0.245 m</div>
    </div>

    <div class="tf-node t-green">
      <div class="tf-frame mono">base_link</div>
      <div class="tf-desc">履带底盘几何中心</div>
    </div>

    <div class="tf-edge">
      <div class="edge-pill ep-green mono">static_tf_pub</div>
      <svg class="edge-arrow" viewBox="0 0 140 16" preserveAspectRatio="none">
        <defs><marker id="tc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#34D399"/></marker></defs>
        <line x1="4" y1="8" x2="132" y2="8" stroke="#34D399" stroke-width="2.2" marker-end="url(#tc)"/>
      </svg>
      <div class="edge-note">静态外参标定<br>雷达刚性安装偏置</div>
    </div>

    <div class="tf-node t-violet">
      <div class="tf-frame mono">laser</div>
      <div class="tf-desc">LD14P 激光雷达中心</div>
    </div>
  </div>
</div>
</body></html>
"""


def render(html: str, out_png: Path, w: int, h: int):
    with tempfile.TemporaryDirectory() as td:
        hp = Path(td) / "page.html"
        hp.write_text(html, encoding="utf-8")
        url = hp.as_uri()
        cmd = [
            EDGE,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={w},{h}",
            "--force-device-scale-factor=2",
            f"--screenshot={str(out_png)}",
            url,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0:
            raise RuntimeError(f"Edge failed: {res.stderr}")
        print(f"Rendered {out_png.name} ({w}x{h} @2x)")


if __name__ == "__main__":
    render(HTML_DIAG1, OUT / "diag1-hardware-topology.png", 1380, 790)
    render(HTML_DIAG2, OUT / "diag2-inspection-sequence.png", 1380, 825)
    render(HTML_DIAG3, OUT / "diag3-tf-tree.png", 1300, 315)
