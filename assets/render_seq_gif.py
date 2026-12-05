# -*- coding: utf-8 -*-
"""Render a crisp, white-canvas, 4-stage logical workflow animation (GIF + static PNG).

Design principles:
  - Pure clean white canvas (#FFFFFF) with subtle warm stone borders (#E5E4DF)
  - High visual hierarchy: 5 large readable system nodes (not 17 cramped arrows)
  - Clear 4-stage narrative logic with animated packet dot + dynamic Spotlight Card
  - Editorial bottom timeline progress bar inspired by clean interactive data stories
"""
from pathlib import Path
import subprocess
import tempfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/img"
OUT.mkdir(parents=True, exist_ok=True)
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

STAGES = [
    {
        "idx": 1,
        "tag": "STAGE 01 / 04",
        "title": "启程自检 · 车载语音播报",
        "cmd": "POST /speak  →  PipeWire pw-play (150% 增益)",
        "desc": "点击「开始巡检」后触发 <b>3 s 防连点锁</b>；播报前自动检测 HDMI 音频 sink，缺失即调 <b>hdmi-audio-fix.sh</b> 自愈。",
        "metric": "3 s 防误触 · 掉声自愈",
        "active_nodes": [0, 1, 4],
        "edges": [(0, 1), (1, 4)],
        "color": "#D97757",
        "soft": "#FDF3EE",
        "border": "#EBC4B3",
    },
    {
        "idx": 2,
        "tag": "STAGE 02 / 04",
        "title": "遥控入巷 · STM32 50 ms 级联闭环",
        "cmd": "USART1 115200  ·  $C,1500,1500  ↔  10 Hz #TH/VL/VR",
        "desc": "底层以 <b>18 kHz 无啸叫 PWM</b> + 真实 dt 级联 PI 驱动双履带；串口超 <b>600 ms</b> 失联自动清零轮速兜底。",
        "metric": "稳态误差 0.15% · 全速 ≤3%",
        "active_nodes": [0, 2],
        "edges": [(0, 2)],
        "color": "#2563EB",
        "soft": "#EFF6FF",
        "border": "#BFDBFE",
    },
    {
        "idx": 3,
        "tag": "STAGE 03 / 04",
        "title": "到点停车 · 双摄全幅裂缝取证",
        "cmd": "GET /capture?cam=top|side  →  TinyU-Net + SQLite",
        "desc": "顶板 IMX219（<b>3280×2464</b>）与侧壁 USB 异步抓拍，<b>95 ms</b> 推理分割 + 吊顶结构守卫（误报 <b>8–11 → ≤2 条/帧</b>）并入库。",
        "metric": "推理 95 ms · 误报 ≤2 条/帧",
        "active_nodes": [1, 3],
        "edges": [(1, 3)],
        "color": "#0F766E",
        "soft": "#F0FDFA",
        "border": "#99F6E4",
    },
    {
        "idx": 4,
        "tag": "STAGE 04 / 04",
        "title": "返航收尾 · 一键导出 A4 PDF 报告",
        "cmd": "GET /report.pdf?since=<start_ts>  →  无头 Chromium",
        "desc": "按本次起始时间过滤记录、每 <b>0.3 m</b> 里程分档统计检查站，语音播报结论并 <b>2–8 s</b> 导出可打印 A4 PDF。",
        "metric": "2–8 s 出报告 · 4/4 双图归档",
        "active_nodes": [3, 4, 0],
        "edges": [(3, 4)],
        "color": "#B45309",
        "soft": "#FFFBEB",
        "border": "#FDE68A",
    },
]

TEMPLATE = """<!doctype html>
<html><head><meta charset="utf-8"><style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 1120px;
  height: 600px;
  background: #FFFFFF;
  color: #141413;
  font-family: "Noto Sans SC", "Microsoft YaHei", "Segoe UI", system-ui, sans-serif;
  -webkit-font-smoothing: antialiased;
  overflow: hidden;
}}
.serif {{ font-family: "Noto Serif SC", Georgia, serif; }}
.mono  {{ font-family: "Cascadia Code", "JetBrains Mono", "Consolas", monospace; }}

.frame {{
  width: 1120px;
  height: 600px;
  background: #FFFFFF;
  padding: 26px 34px 22px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}}

/* Header */
.head {{
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  padding-bottom: 14px;
  border-bottom: 1.5px solid #ECEAE4;
}}
.head h1 {{
  font-size: 29px;
  font-weight: 700;
  color: #141413;
  letter-spacing: 0.2px;
}}
.head p {{
  margin-top: 4px;
  font-size: 15px;
  color: #5E5D59;
}}
.stage-badge {{
  font-size: 15.5px;
  font-weight: 700;
  color: {color};
  background: {soft};
  border: 2px solid {border};
  padding: 7px 16px;
  border-radius: 99px;
}}

/* 5-Node Horizontal Pipeline */
.flow-area {{
  position: relative;
  height: 175px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 0;
}}
.node {{
  position: relative;
  z-index: 3;
  width: 192px;
  height: 118px;
  border-radius: 14px;
  background: #F7F6F2;
  border: 1.5px solid #E5E3DC;
  padding: 14px 14px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  opacity: 0.45;
}}
.node.active {{
  opacity: 1.0;
  background: #FFFFFF;
  border: 2px solid {color};
  box-shadow: 0 8px 24px rgba(20, 20, 19, 0.08);
}}
.node-num {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border-radius: 7px;
  font-size: 12px;
  font-weight: 700;
  background: #EAE8E0;
  color: #5E5D59;
}}
.node.active .node-num {{
  background: {color};
  color: #FFFFFF;
}}
.node-head {{
  display: flex;
  align-items: center;
  justify-content: space-between;
}}
.node-port {{
  font-size: 12.8px;
  font-weight: 700;
  color: #73726C;
}}
.node.active .node-port {{
  color: {color};
}}
.node-title {{
  font-size: 19px;
  font-weight: 700;
  color: #141413;
  margin-top: 4px;
}}
.node-sub {{
  font-size: 13.2px;
  color: #5E5D59;
}}

svg#flow-svg {{
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  z-index: 2;
  pointer-events: none;
}}

/* Spotlight Logic Card */
.spotlight {{
  background: {soft};
  border: 1.5px solid {border};
  border-left: 5px solid {color};
  border-radius: 14px;
  padding: 18px 22px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}}
.spot-top {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}}
.spot-title {{
  font-size: 22px;
  font-weight: 700;
  color: #141413;
}}
.spot-metric {{
  font-size: 14.5px;
  font-weight: 700;
  color: #FFFFFF;
  background: {color};
  border: 1px solid {color};
  padding: 5px 14px;
  border-radius: 99px;
  white-space: nowrap;
}}
.spot-cmd {{
  display: inline-block;
  align-self: flex-start;
  font-size: 14.5px;
  font-weight: 700;
  color: #141413;
  background: #FFFFFF;
  border: 1.5px solid {border};
  padding: 5px 12px;
  border-radius: 8px;
}}
.spot-desc {{
  font-size: 15.8px;
  color: #2C2B28;
  line-height: 1.55;
}}
.spot-desc b {{
  color: {color};
  font-weight: 700;
}}

/* Clean Editorial Timeline Scrubber */
.timeline {{
  background: #FAF9F5;
  border: 1.5px solid #E5E3DC;
  border-radius: 12px;
  padding: 12px 20px 10px;
}}
.bar-track {{
  position: relative;
  height: 7px;
  border-radius: 99px;
  background: #E7E5DD;
}}
.bar-fill {{
  position: absolute;
  left: 0; top: 0; bottom: 0;
  border-radius: 99px;
  background: {color};
  width: {pct:.1f}%;
}}
.bar-knob {{
  position: absolute;
  top: 50%;
  left: {pct:.1f}%;
  transform: translate(-50%, -50%);
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: {color};
  border: 3px solid #FFFFFF;
  box-shadow: 0 1px 4px rgba(0,0,0,0.25);
}}
.ticks {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  margin-top: 9px;
  font-size: 14px;
  color: #8A8881;
}}
.ticks span {{ text-align: center; }}
.ticks span:first-child {{ text-align: left; }}
.ticks span:last-child {{ text-align: right; }}
.ticks .on {{ color: {color}; font-weight: 700; }}
</style></head>
<body>
<div class="frame">
  <div class="head">
    <div>
      <h1 class="serif">六步巡检端到端工作流 · 动态逻辑演示</h1>
      <p>聚焦 4 大核心阶段：启程自检播报 → 遥控速度闭环 → 到点双摄取证 → 批次汇总与 A4 PDF 报告</p>
    </div>
    <div class="stage-badge mono">{tag}</div>
  </div>

  <div class="flow-area" id="flow-area">
    <div class="node {n0}" id="n0">
      <div class="node-head"><span class="node-num mono">1</span><span class="node-port mono">Web / 车屏</span></div>
      <div><div class="node-title">巡检操作员</div><div class="node-sub">手机遥控 / 车载触控</div></div>
    </div>
    <div class="node {n1}" id="n1">
      <div class="node-head"><span class="node-num mono">2</span><span class="node-port mono">:8010</span></div>
      <div><div class="node-title">流程调度页</div><div class="node-sub">manual_flow · 急停锁</div></div>
    </div>
    <div class="node {n2}" id="n2">
      <div class="node-head"><span class="node-num mono">3</span><span class="node-port mono">:8002 / UART</span></div>
      <div><div class="node-title">STM32 闭环</div><div class="node-sub">50 ms PI · 18 kHz PWM</div></div>
    </div>
    <div class="node {n3}" id="n3">
      <div class="node-head"><span class="node-num mono">4</span><span class="node-port mono">:8001 / :8003</span></div>
      <div><div class="node-title">双摄裂缝取证</div><div class="node-sub">IMX219 + USB · SQLite</div></div>
    </div>
    <div class="node {n4}" id="n4">
      <div class="node-head"><span class="node-num mono">5</span><span class="node-port mono">HDMI / PDF</span></div>
      <div><div class="node-title">语音与报告</div><div class="node-sub">PipeWire + A4 PDF</div></div>
    </div>

    <svg id="flow-svg">
      <defs>
        <marker id="arr-gray" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="#D4D1C7"/></marker>
        <marker id="arr-act"  viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 1.5 L9 5 L0 8.5z" fill="{color}"/></marker>
      </defs>
    </svg>
  </div>

  <div class="spotlight">
    <div class="spot-top">
      <div class="spot-title">{title}</div>
      <div class="spot-metric">{metric}</div>
    </div>
    <div class="spot-cmd mono">{cmd}</div>
    <div class="spot-desc">{desc}</div>
  </div>

  <div class="timeline">
    <div class="bar-track">
      <div class="bar-fill"></div>
      <div class="bar-knob"></div>
    </div>
    <div class="ticks">
      <span class="{t1}">① 启程语音播报</span>
      <span class="{t2}">② 遥控与 50 ms 闭环</span>
      <span class="{t3}">③ 到点双摄取证</span>
      <span class="{t4}">④ 返航与 A4 PDF</span>
    </div>
  </div>
</div>

<script>
const EDGES = {edges_js};
const PACKET_T = {packet_t};
const ACT_COLOR = "{color}";

window.addEventListener('load', () => {{
  const area = document.getElementById('flow-area').getBoundingClientRect();
  const svg = document.getElementById('flow-svg');
  const box = i => {{
    const r = document.getElementById('n' + i).getBoundingClientRect();
    return {{
      l: r.left - area.left, r: r.right - area.left,
      t: r.top - area.top, b: r.bottom - area.top,
      cx: (r.left + r.right)/2 - area.left,
      cy: (r.top + r.bottom)/2 - area.top
    }};
  }};

  // Faint backbone connectors between adjacent nodes
  for (let i = 0; i < 4; i++) {{
    const a = box(i), b = box(i + 1);
    const l = document.createElementNS('http://www.w3.org/2000/svg', 'line');
    l.setAttribute('x1', a.r + 2); l.setAttribute('y1', a.cy);
    l.setAttribute('x2', b.l - 5); l.setAttribute('y2', b.cy);
    l.setAttribute('stroke', '#E2DFD5'); l.setAttribute('stroke-width', '2');
    l.setAttribute('marker-end', 'url(#arr-gray)');
    svg.appendChild(l);
  }}

  // Active stage connectors + animated moving packet dot
  EDGES.forEach(([u, v]) => {{
    const a = box(u), b = box(v);
    let pathEl = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    if (Math.abs(v - u) === 1) {{
      pathEl.setAttribute('d', `M ${{a.r + 2}} ${{a.cy}} L ${{b.l - 5}} ${{b.cy}}`);
    }} else {{
      // Clean overhead arc for non-adjacent jumps (e.g. 1->4 or 0->2)
      const yArc = Math.min(a.t, b.t) - 22;
      pathEl.setAttribute('d', `M ${{a.cx}} ${{a.t - 2}} Q ${{(a.cx + b.cx)/2}} ${{yArc - 16}}, ${{b.cx}} ${{b.t - 5}}`);
    }}
    pathEl.setAttribute('fill', 'none');
    pathEl.setAttribute('stroke', ACT_COLOR);
    pathEl.setAttribute('stroke-width', '2.8');
    pathEl.setAttribute('marker-end', 'url(#arr-act)');
    svg.appendChild(pathEl);

    // Moving signal packet dot along the active path
    const len = pathEl.getTotalLength();
    const pt = pathEl.getPointAtLength(len * PACKET_T);
    const halo = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    halo.setAttribute('cx', pt.x); halo.setAttribute('cy', pt.y); halo.setAttribute('r', '9');
    halo.setAttribute('fill', ACT_COLOR); halo.setAttribute('opacity', '0.22');
    svg.appendChild(halo);

    const dot = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    dot.setAttribute('cx', pt.x); dot.setAttribute('cy', pt.y); dot.setAttribute('r', '5');
    dot.setAttribute('fill', ACT_COLOR); dot.setAttribute('stroke', '#FFFFFF'); dot.setAttribute('stroke-width', '2');
    svg.appendChild(dot);
  }});
}});
</script>
</body></html>
"""


def render_all():
    w, h = 1120, 600
    frames = []
    durations = []

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        idx = 0
        for s_i, st in enumerate(STAGES):
            # 4 smooth packet-motion frames per stage (t = 0.15, 0.42, 0.70, 0.92)
            sub_ts = [0.15, 0.42, 0.70, 0.92]
            for sub_i, pt in enumerate(sub_ts):
                idx += 1
                pct = ((s_i + (sub_i + 1) / len(sub_ts)) / len(STAGES)) * 100.0
                nodes_cls = {f"n{k}": ("active" if k in st["active_nodes"] else "") for k in range(5)}
                ticks_cls = {f"t{k+1}": ("on" if k == s_i else "") for k in range(4)}

                html = TEMPLATE.format(
                    tag=st["tag"], title=st["title"], cmd=st["cmd"], desc=st["desc"],
                    metric=st["metric"], color=st["color"], soft=st["soft"], border=st["border"],
                    pct=pct, edges_js=str([list(e) for e in st["edges"]]), packet_t=pt,
                    **nodes_cls, **ticks_cls,
                )
                hp = td / f"f{idx:02d}.html"
                pp = td / f"f{idx:02d}.png"
                hp.write_text(html, encoding="utf-8")

                cmd = [
                    EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={w},{h}", "--force-device-scale-factor=1",
                    f"--screenshot={str(pp)}", hp.as_uri(),
                ]
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                if res.returncode != 0:
                    raise RuntimeError(res.stderr)

                im = Image.open(pp).convert("RGB")
                # Save Stage 3 last frame as clean static PNG fallback too
                if s_i == 2 and sub_i == 3:
                    im.save(OUT / "diag2-inspection-sequence.png", optimize=True)
                frames.append(im.quantize(colors=96, method=Image.Quantize.MEDIANCUT))
                # Pause longer on the final frame of each stage so reader reads the Spotlight Card effortlessly
                durations.append(1650 if sub_i == len(sub_ts) - 1 else 360)

    out_gif = OUT / "diag2-inspection-sequence.gif"
    frames[0].save(
        out_gif, save_all=True, append_images=frames[1:],
        duration=durations, loop=0, optimize=True,
    )
    print(f"Saved {out_gif.name}: {len(frames)} frames, {w}x{h}, {out_gif.stat().st_size/1024:.1f} KB")


if __name__ == "__main__":
    render_all()
