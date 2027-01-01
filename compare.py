"""Rebuild the README comparison from the first 29 samples of each trace."""
from pathlib import Path
from lab import ROOT, read_csv
from monitor import trace
from html import escape

T = 28


def panel(x, name, label):
    frames = trace(read_csv(ROOT / "examples" / f"{name}.csv"))[:T+1]
    row = frames[-1]
    mode = row['state'].value
    red = '#fb896e' if mode == 'LINE_STOP' else '#ffc26c'
    def series(key, color, width, dash):
        points = [(30 + f['second'] * 17, 222 - (f[key]-12465)*4.5)
                  for f in frames if f[key] is not None]
        path = ' '.join(f'{a},{b:g}' for a, b in points)
        u, v = points[-1]
        return (f'<polyline points="{path}" fill="none" stroke="{color}" '
                f'stroke-width="{width}" stroke-dasharray="{dash}"/>'
                f'<circle cx="{u}" cy="{v:g}" r="5" fill="{color}"/>')
    age = row['primary_age']
    secondary = f"{row['witness']:,}" if row['witness'] is not None else 'unknown'
    return f"""<g transform="translate({x},18)">
 <rect width="538" height="308" rx="14" fill="#192f39"/>
 <text x="29" y="39" font-size="21" font-weight="bold" fill="{red}">{escape(label)}</text>
 <text x="504" y="39" text-anchor="end" font-size="16" fill="#c6d9db">00:{T}</text>
 <text x="28" y="85" fill="white" font-size="36" font-weight="bold">{row['display']:,}</text>
 <text x="167" y="82" font-size="17" fill="#c6d9db">displayed</text>
 <path d="M30 116H506M30 155H506M30 194H506M30 233H506" stroke="#394e57" stroke-dasharray="4 5"/>
 <path d="M285 108V234" stroke="#adc2ca" stroke-dasharray="3 4"/>
 {series('witness','#59d9b8',6,'none')}
 {series('primary','#83a9ff',3.5,'7 5')}
 <g font-size="15" fill="#b9c9d2"><text x="28" y="250">0 s</text>
 <text x="285" y="250" text-anchor="middle">15 s</text><text x="507" y="250" text-anchor="end">{T} s</text></g>
 <text x="28" y="286" font-size="17" fill="white">Primary age: {age} s</text>
 <text x="507" y="286" font-size="17" text-anchor="end" fill="#59d9b8">Independent: {secondary}</text>
</g>"""


def render():
    return f"""<svg width="1140" height="374" viewBox="0 0 1140 374" fill="none" xmlns="http://www.w3.org/2000/svg">
<title>At 28 seconds the display shows 12,480 in both runs. Only the right run has a gap.</title>
<rect width="1140" height="374" fill="#10262e" rx="16"/>
<g font-family="Arial, Helvetica, sans-serif">
{panel(20, 'stop', 'Line stop')}
{panel(582, 'loss', 'Collector outage')}
<path d="M32 349h30" stroke="#83a9ff" stroke-width="4" stroke-dasharray="7 4"/>
<path d="M285 349h30" stroke="#59d9b8" stroke-width="5"/>
<g font-size="16" fill="#d0dde1">
<text x="74" y="355">Primary samples</text><text x="327" y="355">Independent samples</text>
<text x="1111" y="355" text-anchor="end">LINEWATCH   /   PACK 04   ·   SIMULATED</text>
</g></g></svg>
"""


if __name__ == "__main__":
    (ROOT / 'docs' / 'comparison.svg').write_text(render(), encoding='utf-8')
