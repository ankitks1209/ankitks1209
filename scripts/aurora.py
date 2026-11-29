"""Self-contained aurora sky, neural globe and project illustrations."""
import base64
import math
import random
from pathlib import Path

MOTION = """
.curtain{animation:fold 21s ease-in-out infinite alternate;transform-origin:62% 67%}
.stars{animation:drift 53s ease-in-out infinite alternate}
.near{animation:drift 29s ease-in-out -8s infinite alternate-reverse}
.spark{animation:twinkle 8s ease-in-out infinite alternate}
.meteor{animation:shoot 23s linear -4s infinite}
.orbit{transform-origin:0px 0px;animation:spin 100s linear infinite}
.signal{stroke-dasharray:4 96;animation:signal 13s linear infinite}
@keyframes fold{to{transform:scale(1.045,1.09) skewX(-2deg);opacity:.85}}
@keyframes drift{to{transform:translate(10px,-5px)}}
@keyframes twinkle{to{opacity:.32}}
@keyframes shoot{0%,23%,31%,100%{opacity:0}23%{transform:translate(0,0)}
24%{opacity:.88}31%,100%{transform:translate(-170px,61px)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes signal{to{stroke-dashoffset:-100}}
"""


def sky(card, animated):
    texture = Path(__file__).resolve().parents[1] / "assets" / "midnight-aurora.jpg"
    image = base64.b64encode(texture.read_bytes()).decode()
    card.add(f'<defs><image id="plate" href="data:image/jpeg;base64,{image}" '
             'x="-12" y="-4" width="924" height="308"/>')
    card.add("""<linearGradient id="horizon" x2="0" y2="1"><stop offset=".58" stop-color="white"/>
    <stop offset=".94" stop-color="black"/></linearGradient>
    <mask id="fold"><rect width="900" height="300" fill="url(#horizon)"/></mask>
    <linearGradient id="shade"><stop stop-color="#080E1C" stop-opacity=".76"/>
    <stop offset=".52" stop-color="#080E1C" stop-opacity=".14"/>
    <stop offset="1" stop-color="#080E1C" stop-opacity=".18"/></linearGradient>
    <linearGradient id="trail"><stop stop-color="#EDF6FF"/><stop offset=".17" stop-color="#38BDF8"/>
    <stop offset=".54" stop-color="#A78BFA" stop-opacity=".6"/><stop offset="1" stop-color="#A78BFA" stop-opacity="0"/></linearGradient></defs>
    <use href="#plate"/>""")
    if animated:
        # Distort only the translucent sky layer. The horizon and lettering stay fixed.
        card.add("""<defs><filter id="ripple" x="-5%" y="-10%" width="110%" height="120%">
        <feTurbulence type="fractalNoise" baseFrequency=".006 .012" numOctaves="2" seed="7"/>
        <feDisplacementMap in="SourceGraphic" scale="3" xChannelSelector="R" yChannelSelector="G">
        <animate attributeName="scale" values="3;12;3" dur="27s" repeatCount="indefinite"/>
        </feDisplacementMap></filter></defs><g class="mo" mask="url(#fold)">
        <use class="curtain" href="#plate" opacity=".68" filter="url(#ripple)"/></g>""")
    card.add('<rect width="900" height="300" fill="url(#shade)"/>')
    rng = random.Random(19)
    for layer, count in (("stars", 78), ("near", 33)):
        card.add(f'<g class="{layer}" fill="#EDF6FF">')
        for i in range(count):
            card.add(f'<circle class="{"spark" if i % 3 == 0 else ""}" cx="{rng.randrange(900)}" '
                     f'cy="{rng.randrange(266)}" r="{rng.uniform(.4,1.35):.1f}" opacity="{rng.uniform(.28,.8):.2f}"/>')
        card.add('</g>')
    card.add("""<g class="meteor" opacity="0"><path d="M545 56l96 -35 -94 37Z" fill="url(#trail)"/>
    <circle cx="546" cy="56" r="4" fill="#38BDF8" opacity=".24"/><circle cx="546" cy="56" r="1.8" fill="#EDF6FF"/></g>""")


def neural_path(card, path, color):
    card.add(f'<path d="{path}" fill="none" stroke="{color}" stroke-width=".8" opacity=".55"/>'
             f'<path class="signal" pathLength="100" stroke-dasharray="4 96" d="{path}" '
             f'fill="none" stroke="{color}" stroke-width="1.5"/>')


def core(card):
    """A lit sphere of nodes, with three sky connections terminating on its shell."""
    card.add("""<defs><radialGradient id="halo"><stop stop-color="#91f5ff" stop-opacity=".8"/>
    <stop offset=".26" stop-color="#38BDF8" stop-opacity=".5"/><stop offset=".7" stop-color="#716be0" stop-opacity=".16"/>
    <stop offset="1" stop-color="#A78BFA" stop-opacity="0"/></radialGradient></defs>
    <circle r="80" fill="url(#halo)"/>""")
    for x, y, path in [(-127, -45, "M-127 -45l36 21 30 -7L-32 -15"),
                       (105, -55, "M105 -55l-19 25 -35 7L26 -10"),
                       (113, 58, "M113 58l-32 -4 -27 -23L27 17")]:
        neural_path(card, path, "#b4deff")
        card.add(f'<circle cx="{x}" cy="{y}" r="2.2" fill="#EDF6FF"/>')
    card.add('<g class="orbit">')
    for angle, color in [(-28, "#38BDF8"), (35, "#A78BFA"), (80, "#acffe6")]:
        card.add(f'<g transform="rotate({angle})"><ellipse rx="74" ry="24" fill="none" stroke="{color}" '
                 f'stroke-width=".9"/><circle cx="74" r="5" fill="{color}" opacity=".2"/>'
                 f'<circle cx="74" r="2" fill="#EDF6FF"/></g>')
    card.add('</g><circle r="34" fill="#0d2342" fill-opacity=".76" stroke="#88d8fd"/>')
    # Interleaved latitude rings form triangles projected onto the visible hemisphere.
    rings = []
    for i, lat in enumerate((-65, -35, 0, 35, 65)):
        row = []
        for j in range(6):
            lon = math.radians(-87 + j * 32 + (i % 2) * 8)
            row.append((33 * math.cos(math.radians(lat)) * math.sin(lon),
                        33 * math.sin(math.radians(lat)) - 4 * math.cos(lon)))
        rings.append(row)
    for i, row in enumerate(rings):
        for j, (x, y) in enumerate(row):
            neighbors = row[j+1:j+2] + (rings[i-1][max(0,j-1):j+1] if i else [])
            for a, b in neighbors:
                card.add(f'<path d="M{x:.1f} {y:.1f}L{a:.1f} {b:.1f}" stroke="#8ce6ff" opacity=".55" fill="none"/>')
            card.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.5" fill="#edf6ff"/>')
    card.add('<circle r="18" fill="url(#halo)"/><circle r="3" fill="#EDF6FF"/>')


def project_art(card, kind, color):
    """One drawing per project, rendered as nodes and illuminated paths."""
    shapes = {
        "recovery": ["M-27 0a27 27 0 1 1 9 20", "M-27 -13v14l13 -4", "M-12 3l8 8 17 -20"],
        "shield": ["M0 -31l26 10 -4 26Q15 19 0 30Q-19 18 -23 4l-3 -25Z", "M-18 1h9l5 -11 7 23 5 -12h11"],
        "audit": ["M-21 16a24 24 0 1 1 36 -5L34 29l-5 5 -17 -18Q-6 27 -21 16Z",
                  "M-17 -9h22m-22 8h16m-16 8h10"],
        "guard": ["M-30 15l15 -18 14 7 24 -31", "M10 -27h14v14", "M-27 24h54"],
    }
    card.add(f'<defs><radialGradient id="mist"><stop stop-color="{color}" stop-opacity=".27"/>'
             f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient></defs>'
             '<circle cx="267" cy="52" r="95" fill="url(#mist)"/><g transform="translate(264 52)">')
    card.add(f'<circle r="42" fill="none" stroke="{color}" opacity=".35" stroke-dasharray="1 5"/>')
    rng = random.Random(kind)
    for _ in range(18):
        x, y = rng.randrange(-58, 50), rng.randrange(-43, 43)
        card.add(f'<circle cx="{x}" cy="{y}" r=".8" fill="{color}" opacity=".7"/>')
    for path in shapes.get(kind, shapes["guard"]):
        neural_path(card, path, color)
    card.add('</g>')
