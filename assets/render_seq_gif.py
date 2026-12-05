# -*- coding: utf-8 -*-
"""Render an animated GIF of the Claude Code Warm Charcoal 6-step inspection sequence.

Features:
  - Step-by-step live trace animation (Steps 1 -> 17 + final complete overview hold)
  - Active step spotlight + active swimlane highlight + dim upcoming preview
  - Sleek bottom timeline progress bar inspired by editorial interactive scrollytelling
  - Optimized palette GIF (~300-600 KB) for instant GitHub README auto-playback
"""
from pathlib import Path
import subprocess
import tempfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/img"
OUT.mkdir(parents=True, exist_ok=True)
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

TEMPLATE = """<!doctype html>
<html><head><meta charset="utf-8"><style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 1220px;
  height: 760px;
  background: #191918;
  color: #EEEDE8;
  font-family: "Noto Sans SC", "Microsoft YaHei", "Segoe UI", system-ui, sans-serif;
  -webkit-font-smoothing: antialiased;
  overflow: hidden;
}}
.serif {{ font-family: "Noto Serif SC", Georgia, serif; }}
.mono  {{ font-family: "Cascadia Code", "JetBrains Mono", "Consolas", monospace; }}

.canvas {{
  position: relative;
  width: 100%;
  height: 100%;
  background: #191918;
  padding: 20px 28px 18px;
  display: flex;
  flex-direction: column;
}}
.header {{
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  padding-bottom: 11px;
  border-bottom: 1px solid #302F2C;
  margin-bottom: 13px;
}}
.header-left {{ display: flex; align-items: center; gap: 12px; }}
.prompt-glyph {{ font-size: 23px; font-weight: 700; color: #D97757; line-height: 1; }}
.header h1 {{ font-size: 22px; font-weight: 700; color: #F4F3EE; letter-spacing: 0.3px; }}
.header p  {{ margin-top: 3px; font-size: 12px; color: #A8A69E; }}
.step-pill {{
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 5px 12px;
  border-radius: 99px;
  background: #232321;
  border: 1px solid #3A3934;
  font-size: 12px;
  font-weight: 700;
  color: #E88D6D;
}}
.live-dot {{
  width: 8px; height: 8px; border-radius: 50%;
  background: #D97757;
  box-shadow: 0 0 8px #D97757;
}}

.seq-wrap {{
  position: relative;
  height: 596px;
  flex-shrink: 0;
}}
.lanes-head {{
  display: grid;
  grid-template-columns: 82px repeat(7, 1fr);
  gap: 10px;
  align-items: center;
  position: relative;
  z-index: 3;
}}
.lane-card {{
  background: #232321;
  border: 1px solid #383733;
  border-radius: 9px;
  padding: 7px 4px;
  text-align: center;
}}
.lane-card.active {{
  background: #2C2926;
  border-color: #D97757;
  box-shadow: 0 0 0 1px rgba(217,119,87,0.35);
}}
.lane-card .t {{ font-size: 12.5px; font-weight: 700; color: #F4F3EE; }}
.lane-card .s {{ font-size: 10.8px; color: #A8A69E; margin-top: 1px; }}
.lc-clay  {{ border-top: 3px solid #D97757; }}
.lc-steel {{ border-top: 3px solid #7DA6C7; }}
.lc-sage  {{ border-top: 3px solid #7EB89E; }}
.lc-sand  {{ border-top: 3px solid #DFB56A; }}
.lc-stone {{ border-top: 3px solid #9B988F; }}

.phase-band {{
  position: absolute;
  left: 0; right: 0;
  border-radius: 9px;
  border: 1px solid #2B2A27;
  display: flex;
  align-items: center;
  padding-left: 8px;
  z-index: 1;
}}
.phase-lbl {{
  width: 70px;
  font-size: 10.8px;
  font-weight: 700;
  line-height: 1.35;
  text-align: center;
  padding: 5px 3px;
  border-radius: 6px;
}}
svg#seq-svg {{
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  z-index: 4;
  pointer-events: none;
}}

/* Bottom editorial timeline scrubber */
.scrubber {{
  margin-top: 10px;
  background: #232321;
  border: 1px solid #353430;
  border-radius: 10px;
  padding: 9px 16px 8px;
}}
.track-row {{
  display: flex;
  align-items: center;
  gap: 12px;
}}
.track-bar {{
  position: relative;
  flex: 1;
  height: 6px;
  border-radius: 99px;
  background: #33322E;
}}
.track-fill {{
  position: absolute;
  left: 0; top: 0; bottom: 0;
  border-radius: 99px;
  background: linear-gradient(90deg, #D97757, #DFB56A);
  width: {pct:.1f}%;
}}
.track-knob {{
  position: absolute;
  top: 50%;
  left: {pct:.1f}%;
  transform: translate(-50%, -50%);
  width: 14px; height: 14px;
  border-radius: 50%;
  background: #D97757;
  border: 2.5px solid #F4F3EE;
}}
.track-ticks {{
  display: flex;
  justify-content: space-between;
  margin-top: 6px;
  font-size: 10.8px;
  color: #9B988F;
}}
.tick-on {{ color: #E88D6D; font-weight: 700; }}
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
    <div class="step-pill mono">
      <span class="live-dot"></span>
      <span>{pill_text}</span>
    </div>
  </div>

  <div class="seq-wrap" id="seq-wrap">
    <div class="lanes-head">
      <div></div>
      <div class="lane-card lc-stone" id="lane-0"><div class="t">巡检操作员</div><div class="s">车屏 / 手机</div></div>
      <div class="lane-card lc-clay"  id="lane-1"><div class="t mono">manual_flow</div><div class="s mono">:8010</div></div>
      <div class="lane-card lc-steel" id="lane-2"><div class="t mono">sensor_reader</div><div class="s mono">:8002</div></div>
      <div class="lane-card lc-steel" id="lane-3"><div class="t mono">STM32F103</div><div class="s">实时电控</div></div>
      <div class="lane-card lc-sage"  id="lane-4"><div class="t">双摄推流</div><div class="s mono">:8001 / :8013</div></div>
      <div class="lane-card lc-sage"  id="lane-5"><div class="t mono">defect_service</div><div class="s mono">:8003</div></div>
      <div class="lane-card lc-sand"  id="lane-6"><div class="t mono">PipeWire</div><div class="s">HDMI 音频</div></div>
    </div>

    <div class="phase-band" style="top:60px; height:106px; background:#201F1D;">
      <div class="phase-lbl" style="color:#E88D6D; background:#2D2522;">阶段 ①<br>启程播报</div>
    </div>
    <div class="phase-band" style="top:174px; height:128px; background:#1E2022;">
      <div class="phase-lbl" style="color:#8FB5D4; background:#242A30;">阶段 ②<br>遥控闭环</div>
    </div>
    <div class="phase-band" style="top:310px; height:186px; background:#1D211F;">
      <div class="phase-lbl" style="color:#8BC4AA; background:#232C28;">阶段 ③④<br>到点双摄<br>取证播报</div>
    </div>
    <div class="phase-band" style="top:504px; height:90px; background:#21201C;">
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

  <div class="scrubber">
    <div class="track-row">
      <span class="mono" style="font-size:11px; color:#D97757; font-weight:700;">TIMELINE</span>
      <div class="track-bar">
        <div class="track-fill"></div>
        <div class="track-knob"></div>
      </div>
      <span class="mono" style="font-size:11px; color:#A8A69E;">{active_label}</span>
    </div>
    <div class="track-ticks">
      <span class="{t1}">① 启程语音播报</span>
      <span class="{t2}">② 遥控与 50 ms 闭环</span>
      <span class="{t3}">③④ 到点双摄全幅取证</span>
      <span class="{t4}">⑤⑥ 返航与 A4 PDF 导出</span>
    </div>
  </div>
</div>

<script>
const ACTIVE_STEP = {step};
window.addEventListener('load', () => {{
  const wrap = document.getElementById('seq-wrap').getBoundingClientRect();
  const svg = document.getElementById('seq-svg');
  const xs = [];
  document.querySelectorAll('.lane-card').forEach(el => {{
    const r = el.getBoundingClientRect();
    const cx = (r.left + r.right)/2 - wrap.left;
    xs.push(cx);
    const l = document.createElementNS('http://www.w3.org/2000/svg', 'line');
    l.setAttribute('x1', cx); l.setAttribute('y1', r.bottom - wrap.top + 3);
    l.setAttribute('x2', cx); l.setAttribute('y2', 596);
    l.setAttribute('stroke', '#34332F'); l.setAttribute('stroke-width', '1.1');
    l.setAttribute('stroke-dasharray', '4,4');
    svg.appendChild(l);
  }});

  const COL = {{ clay:'#D97757', steel:'#7DA6C7', sage:'#7EB89E', sand:'#DFB56A' }};
  const STEPS = [
    [1, 0, 1, 86,  '点击「开始巡检」', 'clay', false],
    [2, 1, 5, 117, 'POST /speak（开场语音播报）', 'clay', false],
    [3, 5, 6, 148, '检测 sink / 自愈 → pw-play', 'sand', false],
    [4, 0, 2, 198, '遥控行进（/cmd 或 Wi-Fi FF 帧）', 'steel', false],
    [5, 2, 3, 228, 'USART1 下发 $C,vL,vR (115200)', 'steel', false],
    [6, 3, 3, 258, '50 ms 级联 PI 闭环 + 18 kHz PWM', 'steel', false],
    [7, 3, 2, 288, '10 Hz 上报 #TH=...,DIST=...,VL/VR', 'steel', true],
    [8, 0, 1, 332, '到达检查点，点击「拍照取证」', 'sage', false],
    [9, 1, 5, 359, 'GET /capture?cam=top&quiet=1 & side', 'sage', false],
    [10,5, 4, 386, '拉取顶板 /snap_full (3280×2464) & 侧壁帧', 'sage', false],
    [11,4, 5, 412, '返回原始高清图像', 'sage', true],
    [12,5, 5, 438, 'TinyU-Net / 形态学分割 + SQLite', 'sage', false],
    [13,5, 1, 464, '返回缺陷统计（count / width_mm / annot）', 'sage', true],
    [14,5, 6, 486, '播报站点结论（p1_ok / p1_crack）', 'sand', false],
    [15,0, 1, 526, '返回起点，点击「结束并生成报告」', 'clay', false],
    [16,1, 5, 552, 'GET /report.pdf?since=<start_ts>', 'clay', false],
    [17,5, 0, 580, '无头 Chromium 渲染输出单趟 A4 PDF 巡检报告', 'sand', true],
  ];

  // Highlight active swimlanes for current step
  if (ACTIVE_STEP >= 1 && ACTIVE_STEP <= 17) {{
    const cur = STEPS[ACTIVE_STEP - 1];
    document.getElementById('lane-' + cur[1]).classList.add('active');
    document.getElementById('lane-' + cur[2]).classList.add('active');
  }}

  STEPS.forEach(([num, from, to, y, text, tone, dashed]) => {{
    const isAll = ACTIVE_STEP === 18;
    const isCurrent = num === ACTIVE_STEP;
    const isPast = isAll || num < ACTIVE_STEP;
    const opacity = isCurrent ? 1.0 : (isPast ? 0.78 : 0.14);
    const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    g.setAttribute('opacity', opacity);
    const c = COL[tone];

    if (from === to) {{
      const x = xs[from];
      const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      p.setAttribute('d', `M ${{x}} ${{y-7}} L ${{x+36}} ${{y-7}} L ${{x+36}} ${{y+9}} L ${{x+5}} ${{y+9}}`);
      p.setAttribute('fill', 'none'); p.setAttribute('stroke', c);
      p.setAttribute('stroke-width', isCurrent ? '2.6' : '1.7');
      p.setAttribute('marker-end', `url(#m-${{tone}})`);
      g.appendChild(p);

      const cir = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      cir.setAttribute('cx', x); cir.setAttribute('cy', y - 7); cir.setAttribute('r', isCurrent ? '10.5' : '9');
      cir.setAttribute('fill', c); cir.setAttribute('stroke', isCurrent ? '#F4F3EE' : '#191918');
      cir.setAttribute('stroke-width', '1.8');
      g.appendChild(cir);

      const nt = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      nt.setAttribute('x', x); nt.setAttribute('y', y - 3.5);
      nt.setAttribute('text-anchor', 'middle'); nt.setAttribute('font-size', '9.5');
      nt.setAttribute('font-weight', '700'); nt.setAttribute('fill', '#191918');
      nt.textContent = num;
      g.appendChild(nt);

      const tx = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      tx.setAttribute('x', x + 44); tx.setAttribute('y', y + 4);
      tx.setAttribute('font-size', isCurrent ? '12.8' : '12.0');
      tx.setAttribute('fill', isCurrent ? '#FFFFFF' : '#EEEDE8');
      tx.setAttribute('font-weight', isCurrent ? '700' : '500');
      tx.textContent = text;
      g.appendChild(tx);
    }} else {{
      const x1 = xs[from], x2 = xs[to];
      const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
      line.setAttribute('x1', x1); line.setAttribute('y1', y);
      line.setAttribute('x2', x2 + (x2 > x1 ? -5 : 5)); line.setAttribute('y2', y);
      line.setAttribute('stroke', c);
      line.setAttribute('stroke-width', isCurrent ? '2.8' : '1.7');
      if (dashed) line.setAttribute('stroke-dasharray', '5,4');
      line.setAttribute('marker-end', `url(#m-${{tone}})`);
      g.appendChild(line);

      const bx = x1 + (x2 > x1 ? 16 : -16);
      const cir = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      cir.setAttribute('cx', bx); cir.setAttribute('cy', y); cir.setAttribute('r', isCurrent ? '10.5' : '9');
      cir.setAttribute('fill', c); cir.setAttribute('stroke', isCurrent ? '#F4F3EE' : '#191918');
      cir.setAttribute('stroke-width', '1.8');
      g.appendChild(cir);

      const nt = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      nt.setAttribute('x', bx); nt.setAttribute('y', y + 3.5);
      nt.setAttribute('text-anchor', 'middle'); nt.setAttribute('font-size', '9.5');
      nt.setAttribute('font-weight', '700'); nt.setAttribute('fill', '#191918');
      nt.textContent = num;
      g.appendChild(nt);

      const xm = (x1 + x2) / 2;
      const tx = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      tx.setAttribute('x', xm); tx.setAttribute('y', y - 6);
      tx.setAttribute('text-anchor', 'middle');
      tx.setAttribute('font-size', isCurrent ? '13.0' : '12.0');
      tx.setAttribute('fill', isCurrent ? '#FFFFFF' : '#EEEDE8');
      tx.setAttribute('font-weight', isCurrent ? '700' : '500');
      tx.textContent = text;
      g.appendChild(tx);
    }}
    svg.appendChild(g);
  }});
}});
</script>
</body></html>
"""


def render_gif():
    w, h = 1220, 760
    frames = []
    durations = []

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # Render steps 1..17 plus final complete hold (18)
        for step in range(1, 19):
            pct = min(100.0, (step / 17.0) * 100.0)
            if step <= 3:
                t1, t2, t3, t4, lbl = "tick-on", "", "", "", "Phase 1/4"
            elif step <= 7:
                t1, t2, t3, t4, lbl = "", "tick-on", "", "", "Phase 2/4"
            elif step <= 14:
                t1, t2, t3, t4, lbl = "", "", "tick-on", "", "Phase 3/4"
            else:
                t1, t2, t3, t4, lbl = "", "", "", "tick-on", "Phase 4/4"

            pill_text = f"STEP {step:02d} / 17" if step <= 17 else "COMPLETE · 17 / 17"
            if step == 18:
                t1 = t2 = t3 = t4 = "tick-on"
                lbl = "ALL DONE ✓"

            html = TEMPLATE.format(
                step=step, pct=pct, pill_text=pill_text, active_label=lbl,
                t1=t1, t2=t2, t3=t3, t4=t4,
            )
            hp = td / f"s{step:02d}.html"
            pp = td / f"s{step:02d}.png"
            hp.write_text(html, encoding="utf-8")

            cmd = [
                EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--window-size={w},{h}", "--force-device-scale-factor=1",
                f"--screenshot={str(pp)}", hp.as_uri(),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if res.returncode != 0:
                raise RuntimeError(f"Edge failed at step {step}: {res.stderr}")

            im = Image.open(pp).convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT)
            frames.append(im)
            durations.append(720 if step <= 17 else 2800)

    out_gif = OUT / "diag2-inspection-sequence.gif"
    frames[0].save(
        out_gif,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    size_kb = out_gif.stat().st_size / 1024
    print(f"Saved {out_gif.name}: {len(frames)} frames, {w}x{h}, {size_kb:.1f} KB")


if __name__ == "__main__":
    render_gif()
