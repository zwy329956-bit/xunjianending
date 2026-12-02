"""Generate docs/img/metrics.svg for the single straight-line odometry check."""
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'docs/img/metrics.svg'
tape = 2.030
odom = 2.047
error = abs(odom - tape) / tape * 100
scale = 145  # px/m, common zero for both bars

OUT.write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="520" height="232" viewBox="0 0 520 232" role="img" aria-labelledby="title desc">
  <title id="title">一次直线里程复核</title>
  <desc id="desc">卷尺实测 {tape:.2f} 米，里程计 {odom:.3f} 米，误差约 {error:.1f}%。</desc>
  <rect x="1" y="1" width="518" height="230" rx="16" fill="#201e1b" stroke="#433d34"/>
  <g font-family="Noto Sans SC, Microsoft YaHei, sans-serif">
    <text x="24" y="38" fill="#f4f2ed" font-weight="700" font-size="23">直线里程 · 单次复核</text>
    <text x="24" y="76" fill="#adada6" font-size="18">卷尺实测</text>
    <rect x="24" y="86" width="{tape * scale:.1f}" height="12" rx="6" fill="#8dd5a9"/>
    <text x="496" y="97" text-anchor="end" fill="#f4f2ed" font-size="20">{tape:.2f} m</text>
    <text x="24" y="132" fill="#adada6" font-size="18">里程计</text>
    <rect x="24" y="142" width="{odom * scale:.1f}" height="12" rx="6" fill="#7fb6d9"/>
    <text x="496" y="153" text-anchor="end" fill="#f4f2ed" font-size="20">{odom:.3f} m</text>
    <path d="M24 173H496" stroke="#433d34"/>
    <text x="24" y="207" fill="#f5bd59" font-weight="700" font-size="20">相差 {abs(odom - tape) * 100:.1f} cm</text>
    <text x="496" y="207" text-anchor="end" fill="#f5bd59" font-weight="700" font-size="20">本次误差约 {error:.1f}%</text>
  </g>
</svg>
''', encoding='utf-8', newline='\n')
