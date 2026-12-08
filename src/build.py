"""Builds the map SVG for the Location section from geo.json and injects it into index.tpl.html."""
import json, math, sys
g = json.load(open(sys.argv[1]))
tpl = open(sys.argv[2]).read()
W, H = g['W'], g['H']

def pts(d):
    out = []
    for seg in d.replace('Z', '').lstrip('M').split(' L'):
        x, y = seg.split()
        out.append((float(x), float(y)))
    return out

def smooth(p, t=0.5):
    """Catmull-Rom through points -> cubic bezier path."""
    s = f'M{p[0][0]:.1f} {p[0][1]:.1f}'
    for i in range(len(p) - 1):
        p0 = p[i - 1] if i else p[i]
        p1, p2 = p[i], p[i + 1]
        p3 = p[i + 2] if i + 2 < len(p) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) * t / 3, p1[1] + (p2[1] - p0[1]) * t / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * t / 3, p2[1] - (p3[1] - p1[1]) * t / 3)
        s += f'C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}'
    return s

coast = pts(g['coast'])
coast_d = smooth(coast)
land_d = coast_d + f'L{W} {coast[-1][1]:.1f}L{W} 0L0 0L0 {coast[0][1]:.1f}Z'
fwys = ''.join(f'<path class="fwy" pathLength="1" d="{smooth(pts(d))}"/>' for d in g['fwys'].values())

P = g['places']
tx, ty = P['Torrance']
ppm = g['px_per_mile']
rings = ''.join(
    f'<circle class="ring" cx="{tx}" cy="{ty}" r="{r * ppm:.0f}"/>'
    f'<text class="ring-l" x="{tx}" y="{ty - r * ppm - 6:.0f}" text-anchor="middle">{r} mi</text>'
    for r in (5, 10))

# (name, dx, dy, anchor, extra class)
LABELS = [
    ('Downtown LA', -12, 5, 'end', ''), ('Hollywood', 12, 5, 'start', 'minor'),
    ('Santa Monica', 12, -6, 'start', ''), ('Culver City', 12, 5, 'start', 'minor'),
    ('Inglewood', 12, 5, 'start', 'minor'), ('Manhattan Beach', -12, 5, 'end', ''),
    ('Redondo Beach', -22, 5, 'end', ''), ('Gardena', 12, 5, 'start', 'm-hide'),
    ('Long Beach', -12, -8, 'end', ''), ('Palos Verdes', 0, 24, 'middle', ''),
    ('Malibu', 0, -14, 'middle', 'minor'),
]
places = ''
for i, (n, dx, dy, a, cls) in enumerate(LABELS):
    x, y = P[n]
    places += (f'<g class="pl {cls}" style="--d:{i}"><circle cx="{x}" cy="{y}" r="4.5"/>'
               f'<text x="{x + dx}" y="{y + dy}" text-anchor="{a}">{n}</text></g>')
lx, ly = P['LAX']
places += (f'<g class="pl" style="--d:{len(LABELS)}"><g transform="translate({lx - 11} {ly - 11})">'
           f'<rect class="lax" width="22" height="22" rx="6"/><use href="#i-plane" x="4" y="4" width="14" height="14"/></g>'
           f'<text x="{lx + 18}" y="{ly + 5}">LAX</text></g>')

svg = f'''<svg class="map__svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" role="img" aria-labelledby="map-t">
          <title id="map-t">Map of the Los Angeles coast with Torrance highlighted in the South Bay</title>
          <defs>
            <linearGradient id="ocean" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#070910"/></linearGradient>
            <linearGradient id="landg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#121725"/><stop offset="1" stop-color="#0f131f"/></linearGradient>
            <pattern id="ldots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#1f2638"/></pattern>
            <linearGradient id="coastg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffb06e"/><stop offset=".55" stop-color="#f97316"/><stop offset="1" stop-color="#c2410c"/></linearGradient>
            <radialGradient id="homeg"><stop offset="0" stop-color="#f97316" stop-opacity=".32"/><stop offset="1" stop-color="#f97316" stop-opacity="0"/></radialGradient>
          </defs>
          <rect width="{W}" height="{H}" fill="url(#ocean)"/>
          <text class="ocean" x="240" y="528">PACIFIC OCEAN</text>
          <text class="ocean ocean--sm" x="262" y="300">Santa Monica Bay</text>
          <path class="land" d="{land_d}"/>
          <path class="land-dots" d="{land_d}"/>
          <circle cx="{tx}" cy="{ty}" r="240" fill="url(#homeg)"/>
          <g class="fwys">{fwys}</g>
          <g class="rings">{rings}</g>
          <path class="coast" pathLength="1" d="{coast_d}"/>
          {places}
          <g class="home" transform="translate({tx} {ty})">
            <circle class="pulse" r="12"/><circle class="pulse pulse--2" r="12"/>
            <g class="pin"><path d="M0 0c-3-7-13-12-13-22a13 13 0 0 1 26 0c0 10-10 15-13 22Z"/><circle cy="-22" r="5"/></g>
            <g class="home-l"><rect x="20" y="-44" width="150" height="34" rx="17"/><text x="36" y="-21.5"><tspan class="b">Torrance</tspan> · Home</text></g>
          </g>
        </svg>'''
out = tpl.replace('%%MAP%%', svg)
for k, v in g['dist_mi'].items():
    out = out.replace('%%MI:' + k + '%%', str(round(v)))
out = out.replace('%%KM%%', f"{g['blumenau_km']:,}").replace('%%MILES%%', f"{g['blumenau_mi']:,}")
assert '%%' not in out, out[out.index('%%') - 40: out.index('%%') + 40]
open(sys.argv[3], 'w').write(out)
print('built', len(out), 'bytes; map', len(svg))
