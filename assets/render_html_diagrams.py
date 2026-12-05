# -*- coding: utf-8 -*-
"""Render 3 architecture plates in Anthropic Editorial & Claude Code Terminal aesthetics.

Alternating light/dark rhythm prevents reader visual fatigue:
  - diag1-hardware-topology.png  : Anthropic Warm Parchment (#FAF9F5 + #F0EEE6 + #D97757)
  - diag2-inspection-sequence.png: Claude Code Warm Charcoal (#191918 + #232321 + #D97757)
  - diag3-tf-tree.png            : Anthropic Warm Parchment (#FAF9F5 + #F0EEE6 + #D97757)

Typography:
  - Display Headings : Noto Serif SC + Georgia (editorial warmth)
  - UI Body          : Noto Sans SC + Microsoft YaHei (clean legibility)
  - Technical / Code : Cascadia Code + Consolas (Claude Code monospace)
"""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/img"
OUT.mkdir(parents=True, exist_ok=True)

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

COMMON_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  font-family: "Noto Sans SC", "Microsoft YaHei", "Segoe UI", system-ui, sans-serif;
  -webkit-font-smoothing: antialiased;
  overflow: hidden;
}
.serif { font-family: "Noto Serif SC", Georgia, "Times New Roman", serif; }
.mono  { font-family: "Cascadia Code", "JetBrains Mono", "Consolas", monospace; }
"""

# ---------------------------------------------------------------------------
# Diagram 1: Anthropic Warm Parchment Editorial Blueprint (1420 x 810 @2x)
# ---------------------------------------------------------------------------
HTML_DIAG1 = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>{COMMON_CSS}
html, body {{ background: #FAF9F5; color: #141413; }}
.canvas {{
  position: relative;
  width: 100%;
  height: 100%;
  background: #FAF9F5;
  padding: 28px 34px 26px;
}}
.header {{
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  padding-bottom: 14px;
  border-bottom: 1.5px solid #E5E2D8;
  margin-bottom: 20px;
}}
.header-left {{
  display: flex;
  align-items: center;
  gap: 14px;
}}
.accent-mark {{
  width: 5px;
  height: 46px;
  border-radius: 3px;
  background: #D97757;
}}
.header h1 {{
  font-size: 27px;
  font-weight: 700;
  color: #141413;
  letter-spacing: 0.3px;
  line-height: 1.18;
}}
.header p {{
  margin-top: 4px;
  font-size: 13.5px;
  color: #5E5D59;
}}
.header-tag {{
  font-size: 11.5px;
  font-weight: 600;
  color: #C15F3C;
  background: #F7ECE6;
  border: 1px solid #EBCBB9;
  padding: 5px 12px;
  border-radius: 99px;
}}

.grid-4 {{
  position: relative;
  display: grid;
  grid-template-columns: 256px 242px 444px 338px;
  gap: 24px;
  align-items: stretch;
  z-index: 2;
}}
.col-right {{
  display: flex;
  flex-direction: column;
  gap: 16px;
}}
.layer {{
  background: #F2F0E8;
  border: 1px solid #DFDCD1;
  border-radius: 14px;
  padding: 13px;
  display: flex;
  flex-direction: column;
  gap: 9px;
}}
.layer-title {{
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 10px;
  border-radius: 8px;
  font-size: 13.8px;
  font-weight: 700;
  color: #141413;
  background: #E9E6DC;
  border: 1px solid #DBD7CA;
  margin-bottom: 2px;
}}
.dot {{ width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }}
.d-clay  {{ background: #D97757; }}
.d-steel {{ background: #4A6B82; }}
.d-sage  {{ background: #4E7A66; }}
.d-plum  {{ background: #785E8A; }}
.d-ochre {{ background: #B8843B; }}

.node {{
  background: #FFFFFF;
  border: 1px solid #E2DFD5;
  border-radius: 10px;
  padding: 9px 11px;
  box-shadow: 0 1px 2px rgba(20, 20, 19, 0.04);
}}
.node.a-steel {{ border-left: 3.5px solid #4A6B82; }}
.node.a-sage  {{ border-left: 3.5px solid #4E7A66; }}
.node.a-plum  {{ border-left: 3.5px solid #785E8A; }}
.node.a-clay  {{ border-left: 3.5px solid #D97757; background: #FFFDFB; }}
.node.a-ochre {{ border-left: 3.5px solid #B8843B; }}

.node-top {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}}
.node-name {{
  font-size: 14.5px;
  font-weight: 700;
  color: #141413;
  white-space: nowrap;
}}
.badge {{
  font-size: 11.2px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 6px;
  background: #F4F2EB;
  border: 1px solid #DDD9CC;
  color: #4A6B82;
  white-space: nowrap;
}}
.b-sage  {{ color: #3D6654; background: #EEF5F1; border-color: #CCE0D6; }}
.b-plum  {{ color: #644C75; background: #F4F0F7; border-color: #DDD2E6; }}
.b-clay  {{ color: #B85230; background: #FBF0EB; border-color: #EED0C2; }}
.b-ochre {{ color: #9A6B27; background: #FAF4E8; border-color: #E8D7B5; }}

.node-sub {{
  margin-top: 3px;
  font-size: 12.2px;
  color: #5E5D59;
  line-height: 1.38;
}}
.pi-subgrid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 9px;
  flex: 1;
}}
.pi-col {{
  display: flex;
  flex-direction: column;
  gap: 9px;
}}
.bus-strip {{
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  padding-top: 8px;
  border-top: 1px dashed #D5D1C4;
}}
.chip {{
  font-size: 11px;
  font-weight: 600;
  padding: 3px 8px;
  border-radius: 99px;
  background: #FFFFFF;
  border: 1px solid #D8D4C7;
  color: #3D3C38;
}}
.chip.c-clay {{ color: #B85230; border-color: #E8C4B4; background: #FDF6F2; }}

svg#wires {{
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 5;
}}
</style></head>
<body>
<div class="canvas" id="root">
  <div class="header">
    <div class="header-left">
      <div class="accent-mark"></div>
      <div>
        <h1 class="serif">硬件互联与五层解耦控制拓扑</h1>
        <p>STM32F103 实时电控底层 · Raspberry Pi 5 边缘微服务集群 · Docker ROS 2 Jazzy · 车载 HDMI 交互</p>
      </div>
    </div>
    <div class="header-tag mono">LUNQU · ARCHITECTURE v2</div>
  </div>

  <div class="grid-4">
    <!-- Col 1 -->
    <div class="layer">
      <div class="layer-title"><span class="dot d-steel"></span>1 · 底盘传感与执行层</div>
      <div class="node a-steel" id="hw-motor">
        <div class="node-top"><span class="node-name">左右履带电机</span><span class="badge mono">18kHz</span></div>
        <div class="node-sub">TIM5 PWM · PC6–PC9 方向</div>
      </div>
      <div class="node a-steel" id="hw-enc">
        <div class="node-top"><span class="node-name">双路正交编码器</span><span class="badge mono">1804/圈</span></div>
        <div class="node-sub">左 TIM3 硬件 · 右 EXTI0/1 软件</div>
      </div>
      <div class="node a-steel" id="hw-sen">
        <div class="node-top"><span class="node-name">环境与测距阵列</span><span class="badge mono">10Hz</span></div>
        <div class="node-sub">热敏 / 光敏 / MQ-2 / 超声波</div>
      </div>
      <div class="node a-steel" id="hw-wifi">
        <div class="node-top"><span class="node-name">Wi-Fi 无线遥控</span><span class="badge mono">9600</span></div>
        <div class="node-sub">MT7620N · TCP :2001 透传</div>
      </div>
      <div class="node a-plum" id="hw-lidar">
        <div class="node-top"><span class="node-name">LD14P 激光雷达</span><span class="badge b-plum mono">6Hz</span></div>
        <div class="node-sub">CH9102 · udev /dev/ldlidar</div>
      </div>
      <div class="node a-sage" id="hw-csi">
        <div class="node-top"><span class="node-name">IMX219 CSI 顶摄</span><span class="badge b-sage mono">8MP</span></div>
        <div class="node-sub">3280×2464 · 1×–8× 数字变焦</div>
      </div>
      <div class="node a-sage" id="hw-usb">
        <div class="node-top"><span class="node-name">USB 侧视相机</span><span class="badge b-sage mono">30fps</span></div>
        <div class="node-sub">UVC MJPG 1280×720 侧壁监测</div>
      </div>
    </div>

    <!-- Col 2 -->
    <div class="layer">
      <div class="layer-title"><span class="dot d-clay"></span>2 · STM32F103 电控</div>
      <div class="node a-steel" id="mcu-pi">
        <div class="node-top"><span class="node-name">级联 PI 速度环</span><span class="badge mono">50ms</span></div>
        <div class="node-sub">真实 dt 测速 · 前馈 + 均速 + 差速同步，全速域误差 ≤3%</div>
      </div>
      <div class="node a-steel" id="mcu-uart">
        <div class="node-top"><span class="node-name">三路独立串口</span><span class="badge mono">3×UART</span></div>
        <div class="node-sub">USART1 树莓派 (115200)<br>USART3 Wi-Fi (9600)<br>UART4 K210 扩展 (115200)</div>
      </div>
      <div class="node a-clay" id="mcu-safe">
        <div class="node-top"><span class="node-name">失联安全兜底</span><span class="badge b-clay mono">600ms</span></div>
        <div class="node-sub">串口控制源超 600 ms 未收指令自动清零轮速目标</div>
      </div>
      <div class="bus-strip" style="margin-top:4px; margin-bottom:auto;">
        <span class="chip mono">USART1 ↔ Pi 115200</span>
        <span class="chip mono">USART3 ← Wi-Fi 9600</span>
        <span class="chip c-clay mono">独立 5V/5A 供电</span>
      </div>
    </div>

    <!-- Col 3 -->
    <div class="layer">
      <div class="layer-title"><span class="dot d-sage"></span>3 · Raspberry Pi 5 边缘微服务（Debian 13）</div>
      <div class="pi-subgrid">
        <div class="pi-col">
          <div class="node a-steel" id="pi-sr">
            <div class="node-top"><span class="node-name mono">sensor_reader</span><span class="badge mono">:8002</span></div>
            <div class="node-sub">10 Hz /data 遥测桥<br>/cmd 控速 · /tune 调参</div>
          </div>
          <div class="node a-sage" id="pi-voice">
            <div class="node-top"><span class="node-name mono">voice_service</span><span class="badge b-sage mono">:8009</span></div>
            <div class="node-sub">Vosk 离线中文指令<br>pw-dump 回声抑制 + 急停</div>
          </div>
          <div class="node a-steel" id="pi-calib">
            <div class="node-top"><span class="node-name mono">calib_server</span><span class="badge mono">:8005</span></div>
            <div class="node-sub">五步图形化里程计标定<br>CPM=8860 · W=0.245m</div>
          </div>
          <div class="node a-sage" id="pi-cam">
            <div class="node-top"><span class="node-name mono">cam_stream</span><span class="badge b-sage mono">:8001</span></div>
            <div class="node-sub">Picamera2 多播 MJPEG<br>/snap_full 全幅 + 6s 看守</div>
          </div>
          <div class="node a-sage" id="pi-mjpeg">
            <div class="node-top"><span class="node-name mono">mjpeg_relay</span><span class="badge b-sage mono">:8013</span></div>
            <div class="node-sub">FFmpeg 30fps 原样直通<br>4s 无流强杀重启</div>
          </div>
        </div>
        <div class="pi-col">
          <div class="node a-clay" id="pi-flow">
            <div class="node-top"><span class="node-name mono">manual_flow</span><span class="badge b-clay mono">:8010</span></div>
            <div class="node-sub">六步巡检大按钮引导<br>3s 防连点锁 · /api/estop</div>
          </div>
          <div class="node a-ochre" id="pi-kiosk">
            <div class="node-top"><span class="node-name mono">screen_ctl</span><span class="badge b-ochre mono">:8011</span></div>
            <div class="node-sub">1024×600 Kiosk 宿主页<br>iframe 1s 无白屏切页</div>
          </div>
          <div class="node a-sage" id="pi-defect" style="flex:1; display:flex; flex-direction:column; justify-content:center;">
            <div class="node-top"><span class="node-name mono">defect_service</span><span class="badge b-sage mono">:8003</span></div>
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
      <div class="bus-strip">
        <span class="chip mono">6× systemd 自启守护</span>
        <span class="chip mono">HTTP/1.1 Keep-Alive</span>
        <span class="chip c-clay mono">XDG_RUNTIME_DIR 注入</span>
      </div>
    </div>

    <!-- Col 4 & 5 -->
    <div class="col-right">
      <div class="layer">
        <div class="layer-title"><span class="dot d-plum"></span>4 · Docker ROS 2 Jazzy 容器</div>
        <div class="node a-plum" id="ros-odom">
          <div class="node-top"><span class="node-name mono">wheel_odom.py</span><span class="badge b-plum mono">10Hz</span></div>
          <div class="node-sub">按 /data ts 去重积分 → /odom &amp; TF</div>
        </div>
        <div class="node a-plum" id="ros-carto">
          <div class="node-top"><span class="node-name">Cartographer 2D</span><span class="badge b-plum mono">2cm/px</span></div>
          <div class="node-sub">3.0 m 匹配量程 · 建图 / .pbstream 纯定位</div>
        </div>
        <div class="node a-plum" id="ros-bridge">
          <div class="node-top"><span class="node-name mono">rosbridge</span><span class="badge b-plum mono">WS :9090</span></div>
          <div class="node-sub">实时推送 /map、/scan 与 /tf 位姿</div>
        </div>
      </div>

      <div class="layer" style="flex:1;">
        <div class="layer-title"><span class="dot d-ochre"></span>5 · 人机交互与输出终端</div>
        <div class="node a-clay" id="ui-kiosk">
          <div class="node-top"><span class="node-name">7 寸 1024×600 屏</span><span class="badge b-clay mono">HDMI-A-1</span></div>
          <div class="node-sub">Chromium Kiosk · 传感器/双摄/雷达/报告</div>
        </div>
        <div class="node a-ochre" id="ui-audio">
          <div class="node-top"><span class="node-name">HDMI 语音播报</span><span class="badge b-ochre mono">PipeWire</span></div>
          <div class="node-sub">pw-play 150% 增益 · EDID 重探自愈</div>
        </div>
        <div class="node a-ochre" id="ui-pdf">
          <div class="node-top"><span class="node-name">A4 报告 &amp; 手机端</span><span class="badge b-ochre mono">PDF/HTML</span></div>
          <div class="node-sub">按批次自动汇总 · 支持打印与现场导出</div>
        </div>
      </div>
    </div>
  </div>

  <svg id="wires">
    <defs>
      <marker id="arr-steel" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1.5 L9 5 L0 8.5z" fill="#4A6B82"/></marker>
      <marker id="arr-sage"  viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1.5 L9 5 L0 8.5z" fill="#4E7A66"/></marker>
      <marker id="arr-plum"  viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1.5 L9 5 L0 8.5z" fill="#785E8A"/></marker>
      <marker id="arr-clay"  viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1.5 L9 5 L0 8.5z" fill="#D97757"/></marker>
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
    p.setAttribute('d', d); p.setAttribute('fill', 'none');
    p.setAttribute('stroke', color); p.setAttribute('stroke-width', '1.8');
    p.setAttribute('stroke-linecap', 'round');
    if (dashed) p.setAttribute('stroke-dasharray', '5,4');
    if (markerEnd) p.setAttribute('marker-end', `url(#${{markerEnd}})`);
    if (markerStart) p.setAttribute('marker-start', `url(#${{markerStart}})`);
    svg.appendChild(p);
  }}
  function curve(a, b, color, marker, bi=false) {{
    const dx = Math.max(24, Math.abs(b.x - a.x) * 0.45);
    addPath(`M ${{a.x}} ${{a.y}} C ${{a.x+dx}} ${{a.y}}, ${{b.x-dx}} ${{b.y}}, ${{b.x}} ${{b.y}}`, color, marker, false, bi ? marker : null);
  }}

  const motor = box('hw-motor'), enc = box('hw-enc'), sen = box('hw-sen'), wifi = box('hw-wifi');
  const csi = box('hw-csi'), usb = box('hw-usb');
  const pi = box('mcu-pi'), uart = box('mcu-uart');
  const sr = box('pi-sr'), cam = box('pi-cam'), mjpeg = box('pi-mjpeg');
  const flow = box('pi-flow'), kiosk = box('pi-kiosk'), defect = box('pi-defect');
  const odom = box('ros-odom'), bridge = box('ros-bridge');
  const uiKiosk = box('ui-kiosk'), uiAudio = box('ui-audio'), uiPdf = box('ui-pdf');

  curve({{x: pi.l - 2, y: motor.cy}}, {{x: motor.r + 3, y: motor.cy}}, '#4A6B82', 'arr-steel');
  curve({{x: enc.r + 2, y: enc.cy}}, {{x: pi.l - 3, y: pi.cy + 10}}, '#4A6B82', 'arr-steel');
  curve({{x: sen.r + 2, y: sen.cy}}, {{x: uart.l - 3, y: uart.cy - 10}}, '#4A6B82', 'arr-steel');
  curve({{x: wifi.r + 2, y: wifi.cy}}, {{x: uart.l - 3, y: uart.cy + 14}}, '#4A6B82', 'arr-steel');
  curve({{x: uart.r + 4, y: uart.cy - 12}}, {{x: sr.l - 4, y: sr.cy}}, '#D97757', 'arr-clay', true);

  addPath(`M ${{csi.r + 2}} ${{csi.cy}} C ${{csi.r + 140}} ${{csi.cy}}, ${{cam.l - 120}} ${{cam.cy}}, ${{cam.l - 3}} ${{cam.cy}}`, '#4E7A66', 'arr-sage');
  addPath(`M ${{usb.r + 2}} ${{usb.cy}} C ${{usb.r + 140}} ${{usb.cy}}, ${{mjpeg.l - 120}} ${{mjpeg.cy}}, ${{mjpeg.l - 3}} ${{mjpeg.cy}}`, '#4E7A66', 'arr-sage');

  const yTop = Math.min(sr.t, flow.t) - 7;
  addPath(`M ${{sr.cx + 45}} ${{sr.t - 1}} L ${{sr.cx + 45}} ${{yTop}} L ${{odom.l - 38}} ${{yTop}} C ${{odom.l - 18}} ${{yTop}}, ${{odom.l - 18}} ${{odom.cy}}, ${{odom.l - 3}} ${{odom.cy}}`, '#785E8A', 'arr-plum');

  curve({{x: kiosk.r + 2, y: kiosk.cy}}, {{x: uiKiosk.l - 3, y: uiKiosk.cy - 8}}, '#D97757', 'arr-clay');
  curve({{x: defect.r + 2, y: defect.cy - 12}}, {{x: uiAudio.l - 3, y: uiAudio.cy}}, '#D97757', 'arr-clay');
  curve({{x: defect.r + 2, y: defect.cy + 26}}, {{x: uiPdf.l - 3, y: uiPdf.cy}}, '#D97757', 'arr-clay');
  addPath(`M ${{bridge.cx}} ${{bridge.b + 2}} L ${{bridge.cx}} ${{uiKiosk.t - 4}}`, '#785E8A', 'arr-plum', true);
}});
</script>
</body></html>
"""

# ---------------------------------------------------------------------------
# Diagram 2: Claude Code Warm Charcoal Terminal Sequence (1420 x 845 @2x)
# ---------------------------------------------------------------------------
HTML_DIAG2 = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>{COMMON_CSS}
html, body {{ background: #191918; color: #EEEDE8; }}
.canvas {{
  position: relative;
  width: 100%;
  height: 100%;
  background: #191918;
  padding: 26px 34px 24px;
}}
.header {{
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  padding-bottom: 14px;
  border-bottom: 1px solid #302F2C;
  margin-bottom: 18px;
}}
.header-left {{
  display: flex;
  align-items: center;
  gap: 14px;
}}
.prompt-glyph {{
  font-size: 26px;
  font-weight: 700;
  color: #D97757;
  line-height: 1;
}}
.header h1 {{
  font-size: 26px;
  font-weight: 700;
  color: #F4F3EE;
  letter-spacing: 0.3px;
}}
.header p {{
  margin-top: 4px;
  font-size: 13.5px;
  color: #A8A69E;
}}
.term-dots {{
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 6px 12px;
  border-radius: 99px;
  background: #232321;
  border: 1px solid #353430;
  font-size: 11.5px;
  color: #A8A69E;
}}
.td {{ width: 8px; height: 8px; border-radius: 50%; }}

.seq-wrap {{
  position: relative;
  height: 705px;
}}
.lanes-head {{
  display: grid;
  grid-template-columns: 94px repeat(7, 1fr);
  gap: 12px;
  align-items: center;
  position: relative;
  z-index: 3;
}}
.lane-card {{
  background: #232321;
  border: 1px solid #383733;
  border-radius: 10px;
  padding: 9px 6px;
  text-align: center;
}}
.lane-card .t {{ font-size: 14px; font-weight: 700; color: #F4F3EE; }}
.lane-card .s {{ font-size: 12px; color: #A8A69E; margin-top: 2px; }}
.lc-clay  {{ border-top: 3px solid #D97757; }}
.lc-steel {{ border-top: 3px solid #7DA6C7; }}
.lc-sage  {{ border-top: 3px solid #7EB89E; }}
.lc-sand  {{ border-top: 3px solid #DFB56A; }}
.lc-stone {{ border-top: 3px solid #9B988F; }}

.phase-band {{
  position: absolute;
  left: 0; right: 0;
  border-radius: 10px;
  border: 1px solid #2C2B28;
  display: flex;
  align-items: center;
  padding-left: 10px;
  z-index: 1;
}}
.phase-lbl {{
  width: 80px;
  font-size: 12px;
  font-weight: 700;
  line-height: 1.4;
  text-align: center;
  padding: 6px 4px;
  border-radius: 7px;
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
  <div class="header">
    <div class="header-left">
      <div class="prompt-glyph mono">❯</div>
      <div>
        <h1 class="serif">六步巡检端到端业务交互时序</h1>
        <p>人工遥控 · STM32 50 ms 级联闭环 · 到点双摄全幅取证 · PipeWire HDMI 语音播报 · 自动导出 A4 PDF</p>
      </div>
    </div>
    <div class="term-dots mono">
      <span class="td" style="background:#D97757"></span>
      <span class="td" style="background:#DFB56A"></span>
      <span class="td" style="background:#7EB89E"></span>
      <span style="margin-left:4px;">inspection-trace</span>
    </div>
  </div>

  <div class="seq-wrap" id="seq-wrap">
    <div class="lanes-head">
      <div></div>
      <div class="lane-card lc-stone"><div class="t">巡检操作员</div><div class="s">车屏 / 手机</div></div>
      <div class="lane-card lc-clay"><div class="t mono">manual_flow</div><div class="s mono">:8010</div></div>
      <div class="lane-card lc-steel"><div class="t mono">sensor_reader</div><div class="s mono">:8002</div></div>
      <div class="lane-card lc-steel"><div class="t mono">STM32F103</div><div class="s">实时电控</div></div>
      <div class="lane-card lc-sage"><div class="t">双摄推流</div><div class="s mono">:8001 / :8013</div></div>
      <div class="lane-card lc-sage"><div class="t mono">defect_service</div><div class="s mono">:8003</div></div>
      <div class="lane-card lc-sand"><div class="t mono">PipeWire</div><div class="s">HDMI 音频</div></div>
    </div>

    <div class="phase-band" style="top:74px; height:126px; background:#201F1D;">
      <div class="phase-lbl" style="color:#E88D6D; background:#2D2522;">阶段 ①<br>启程播报</div>
    </div>
    <div class="phase-band" style="top:210px; height:152px; background:#1E2022;">
      <div class="phase-lbl" style="color:#8FB5D4; background:#242A30;">阶段 ②<br>遥控闭环</div>
    </div>
    <div class="phase-band" style="top:372px; height:216px; background:#1D211F;">
      <div class="phase-lbl" style="color:#8BC4AA; background:#232C28;">阶段 ③④<br>到点双摄<br>取证播报</div>
    </div>
    <div class="phase-band" style="top:598px; height:104px; background:#21201C;">
      <div class="phase-lbl" style="color:#E5C27D; background:#2E2A21;">阶段 ⑤⑥<br>返航报告</div>
    </div>

    <svg id="seq-svg">
      <defs>
        <marker id="m-clay"  viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#D97757"/></marker>
        <marker id="m-steel" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#7DA6C7"/></marker>
        <marker id="m-sage"  viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#7EB89E"/></marker>
        <marker id="m-sand"  viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#DFB56A"/></marker>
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
    l.setAttribute('x2', cx); l.setAttribute('y2', 704);
    l.setAttribute('stroke', '#363531');
    l.setAttribute('stroke-width', '1.2');
    l.setAttribute('stroke-dasharray', '4,4');
    svg.appendChild(l);
  }});

  const COL = {{ clay:'#D97757', steel:'#7DA6C7', sage:'#7EB89E', sand:'#DFB56A' }};

  function msg(num, from, to, y, text, tone, dashed=false) {{
    const x1 = xs[from], x2 = xs[to], c = COL[tone];
    const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
    line.setAttribute('x1', x1); line.setAttribute('y1', y);
    line.setAttribute('x2', x2 + (x2 > x1 ? -5 : 5)); line.setAttribute('y2', y);
    line.setAttribute('stroke', c); line.setAttribute('stroke-width', '1.8');
    if (dashed) line.setAttribute('stroke-dasharray', '5,4');
    line.setAttribute('marker-end', `url(#m-${{tone}})`);
    svg.appendChild(line);

    const bx = x1 + (x2 > x1 ? 18 : -18);
    const cir = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    cir.setAttribute('cx', bx); cir.setAttribute('cy', y); cir.setAttribute('r', '10');
    cir.setAttribute('fill', c); cir.setAttribute('stroke', '#191918'); cir.setAttribute('stroke-width', '2');
    svg.appendChild(cir);
    const nt = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    nt.setAttribute('x', bx); nt.setAttribute('y', y + 3.8);
    nt.setAttribute('text-anchor', 'middle'); nt.setAttribute('font-size', '10');
    nt.setAttribute('font-weight', '700'); nt.setAttribute('fill', '#191918');
    nt.textContent = num;
    svg.appendChild(nt);

    const xm = (x1 + x2) / 2;
    const tx = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    tx.setAttribute('x', xm); tx.setAttribute('y', y - 7);
    tx.setAttribute('text-anchor', 'middle'); tx.setAttribute('font-size', '13.4');
    tx.setAttribute('fill', '#EEEDE8'); tx.setAttribute('font-weight', '600');
    tx.textContent = text;
    svg.appendChild(tx);
  }}

  function selfMsg(num, idx, y, text, tone) {{
    const x = xs[idx], c = COL[tone];
    const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    p.setAttribute('d', `M ${{x}} ${{y-8}} L ${{x+42}} ${{y-8}} L ${{x+42}} ${{y+10}} L ${{x+5}} ${{y+10}}`);
    p.setAttribute('fill', 'none'); p.setAttribute('stroke', c); p.setAttribute('stroke-width', '1.8');
    p.setAttribute('marker-end', `url(#m-${{tone}})`);
    svg.appendChild(p);

    const cir = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    cir.setAttribute('cx', x); cir.setAttribute('cy', y - 8); cir.setAttribute('r', '10');
    cir.setAttribute('fill', c); cir.setAttribute('stroke', '#191918'); cir.setAttribute('stroke-width', '2');
    svg.appendChild(cir);
    const nt = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    nt.setAttribute('x', x); nt.setAttribute('y', y - 4.2);
    nt.setAttribute('text-anchor', 'middle'); nt.setAttribute('font-size', '10');
    nt.setAttribute('font-weight', '700'); nt.setAttribute('fill', '#191918');
    nt.textContent = num;
    svg.appendChild(nt);

    const tx = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    tx.setAttribute('x', x + 50); tx.setAttribute('y', y + 4);
    tx.setAttribute('font-size', '13'); tx.setAttribute('fill', '#EEEDE8'); tx.setAttribute('font-weight', '600');
    tx.textContent = text;
    svg.appendChild(tx);
  }}

  msg(1, 0, 1, 106, '点击「开始巡检」', 'clay');
  msg(2, 1, 5, 142, 'POST /speak（开场语音播报）', 'clay');
  msg(3, 5, 6, 178, '检测 sink / 自愈 → pw-play', 'sand');

  msg(4, 0, 2, 238, '遥控行进（/cmd 或 Wi-Fi FF 帧）', 'steel');
  msg(5, 2, 3, 274, 'USART1 下发 $C,vL,vR (115200)', 'steel');
  selfMsg(6, 3, 310, '50 ms 级联 PI 闭环 + 18 kHz PWM', 'steel');
  msg(7, 3, 2, 346, '10 Hz 上报 #TH=...,DIST=...,VL/VR', 'steel', true);

  msg(8, 0, 1, 400, '到达检查点，点击「拍照取证」', 'sage');
  msg(9, 1, 5, 432, 'GET /capture?cam=top&quiet=1 & side', 'sage');
  msg(10, 5, 4, 464, '拉取顶板 /snap_full (3280×2464) & 侧壁帧', 'sage');
  msg(11, 4, 5, 494, '返回原始高清图像', 'sage', true);
  selfMsg(12, 5, 524, 'TinyU-Net / 形态学分割 + SQLite', 'sage');
  msg(13, 5, 1, 554, '返回缺陷统计（count / width_mm / annot）', 'sage', true);
  msg(14, 5, 6, 578, '播报站点结论（p1_ok / p1_crack）', 'sand');

  msg(15, 0, 1, 624, '返回起点，点击「结束并生成报告」', 'clay');
  msg(16, 1, 5, 654, 'GET /report.pdf?since=<start_ts>', 'clay');
  msg(17, 5, 0, 686, '无头 Chromium 渲染输出单趟 A4 PDF 巡检报告', 'sand', true);
}});
</script>
</body></html>
"""

# ---------------------------------------------------------------------------
# Diagram 3: Anthropic Warm Parchment Horizontal TF Tree (1340 x 330 @2x)
# ---------------------------------------------------------------------------
HTML_DIAG3 = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>{COMMON_CSS}
html, body {{ background: #FAF9F5; color: #141413; }}
.canvas {{
  position: relative;
  width: 100%;
  height: 100%;
  background: #FAF9F5;
  padding: 24px 34px 22px;
}}
.header {{
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 12px;
  border-bottom: 1.5px solid #E5E2D8;
  margin-bottom: 24px;
}}
.accent-mark {{
  width: 5px;
  height: 38px;
  border-radius: 3px;
  background: #D97757;
}}
.header h1 {{ font-size: 22px; font-weight: 700; color: #141413; }}
.header p  {{ margin-top: 3px; font-size: 12.8px; color: #5E5D59; }}

.tf-row {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}}
.tf-node {{
  width: 228px;
  background: #FFFFFF;
  border: 1px solid #DFDCD1;
  border-radius: 12px;
  padding: 16px 18px;
  box-shadow: 0 2px 6px rgba(20, 20, 19, 0.04);
}}
.tf-node.t-clay  {{ border-left: 4px solid #D97757; }}
.tf-node.t-steel {{ border-left: 4px solid #4A6B82; }}
.tf-node.t-sage  {{ border-left: 4px solid #4E7A66; }}
.tf-node.t-plum  {{ border-left: 4px solid #785E8A; }}
.tf-frame {{ font-size: 22px; font-weight: 700; color: #141413; }}
.tf-desc  {{ margin-top: 6px; font-size: 14px; color: #5E5D59; }}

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
  white-space: nowrap;
}}
.ep-clay  {{ color: #B85230; background: #FBF0EB; border: 1px solid #EBCBB9; }}
.ep-steel {{ color: #3A586E; background: #EEF4F8; border: 1px solid #C8DAE6; }}
.ep-sage  {{ color: #3D6654; background: #EEF5F1; border: 1px solid #C9DFD4; }}
.edge-arrow {{ width: 100%; height: 16px; }}
.edge-note {{
  font-size: 12.6px;
  color: #5E5D59;
  text-align: center;
  line-height: 1.48;
  white-space: nowrap;
}}
</style></head>
<body>
<div class="canvas">
  <div class="header">
    <div class="accent-mark"></div>
    <div>
      <h1 class="serif">ROS 2 TF 坐标系树与建图 / 纯定位模式分工</h1>
      <p>Docker ROS 2 Jazzy 坐标变换链路 · 全局地图原点 → 连续轮速里程 → 底盘几何中心 → 激光雷达中心</p>
    </div>
  </div>

  <div class="tf-row">
    <div class="tf-node t-clay">
      <div class="tf-frame mono">map</div>
      <div class="tf-desc">全局固定地图原点</div>
    </div>

    <div class="tf-edge">
      <div class="edge-pill ep-clay mono">Cartographer 2D</div>
      <svg class="edge-arrow" viewBox="0 0 140 16" preserveAspectRatio="none">
        <defs><marker id="tc1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#D97757"/></marker></defs>
        <line x1="4" y1="8" x2="132" y2="8" stroke="#D97757" stroke-width="2.2" marker-end="url(#tc1)"/>
      </svg>
      <div class="edge-note">建图：实时闭环修正<br>纯定位：加载冻结 .pbstream</div>
    </div>

    <div class="tf-node t-steel">
      <div class="tf-frame mono">odom</div>
      <div class="tf-desc">连续轮速里程计原点</div>
    </div>

    <div class="tf-edge">
      <div class="edge-pill ep-steel mono">wheel_odom.py · 10Hz</div>
      <svg class="edge-arrow" viewBox="0 0 140 16" preserveAspectRatio="none">
        <defs><marker id="tc2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#4A6B82"/></marker></defs>
        <line x1="4" y1="8" x2="132" y2="8" stroke="#4A6B82" stroke-width="2.2" marker-end="url(#tc2)"/>
      </svg>
      <div class="edge-note">时间戳去重积分<br>CPM=8860 · W_eff=0.245 m</div>
    </div>

    <div class="tf-node t-sage">
      <div class="tf-frame mono">base_link</div>
      <div class="tf-desc">履带底盘几何中心</div>
    </div>

    <div class="tf-edge">
      <div class="edge-pill ep-sage mono">static_tf_pub</div>
      <svg class="edge-arrow" viewBox="0 0 140 16" preserveAspectRatio="none">
        <defs><marker id="tc3" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#4E7A66"/></marker></defs>
        <line x1="4" y1="8" x2="132" y2="8" stroke="#4E7A66" stroke-width="2.2" marker-end="url(#tc3)"/>
      </svg>
      <div class="edge-note">静态外参标定<br>雷达刚性安装偏置</div>
    </div>

    <div class="tf-node t-plum">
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
        cmd = [
            EDGE,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={w},{h}",
            "--force-device-scale-factor=2",
            f"--screenshot={str(out_png)}",
            hp.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0:
            raise RuntimeError(f"Edge failed: {res.stderr}")
        print(f"Rendered {out_png.name} ({w}x{h} @2x)")


if __name__ == "__main__":
    render(HTML_DIAG1, OUT / "diag1-hardware-topology.png", 1420, 810)
    render(HTML_DIAG2, OUT / "diag2-inspection-sequence.png", 1420, 845)
    render(HTML_DIAG3, OUT / "diag3-tf-tree.png", 1340, 330)
