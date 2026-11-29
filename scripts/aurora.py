"""Self-contained SVG sky and constellation artwork for the profile renderer."""
import math
import random

MOTION = """
.curtain{animation:breathe 24s ease-in-out infinite alternate}
.stars{animation:drift 35s ease-in-out infinite alternate}
.spark{animation:twinkle 7s ease-in-out infinite alternate}
.meteor{opacity:0;animation:shoot 26s linear infinite}
.orbit{transform-origin:770px 140px;animation:spin 110s linear infinite}
.signal{stroke-dasharray:3 85;animation:signal 16s linear infinite}
@keyframes breathe{to{transform:translate(12px,-5px) scaleY(1.045)}}
@keyframes drift{to{transform:translate(7px,3px)}}
@keyframes twinkle{to{opacity:.35}}
@keyframes shoot{0%,74%,81%,100%{opacity:0}75%{opacity:.75;transform:translate(0,0)}
80%,100%{transform:translate(-165px,58px);opacity:0}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes signal{to{stroke-dashoffset:-176}}
"""

def sky(card):
    rng = random.Random(31)
    card.add("""<defs>
    <clipPath id="sky"><rect width="900" height="280" rx="16"/></clipPath>
    <linearGradient id="night" x2=".85" y2="1"><stop stop-color="#080E1C"/>
    <stop offset=".62" stop-color="#102439"/><stop offset="1" stop-color="#221c42"/></linearGradient>
    <linearGradient id="veil" x2="0" y2="1"><stop stop-color="#A78BFA" stop-opacity="0"/>
    <stop offset=".48" stop-color="#38BDF8" stop-opacity=".16"/>
    <stop offset=".86" stop-color="#50ecac" stop-opacity=".64"/>
    <stop offset="1" stop-color="#91ffca" stop-opacity=".08"/></linearGradient>
    <linearGradient id="shade"><stop stop-color="#080E1C" stop-opacity=".92"/>
    <stop offset=".56" stop-color="#080E1C" stop-opacity=".45"/>
    <stop offset="1" stop-color="#080E1C" stop-opacity="0"/></linearGradient>
    <linearGradient id="trail"><stop stop-color="#EDF6FF"/>
    <stop offset="1" stop-color="#EDF6FF" stop-opacity="0"/></linearGradient></defs>
    <g clip-path="url(#sky)"><rect width="900" height="280" fill="url(#night)"/>
    <g class="stars" fill="#EDF6FF">""")
    for i in range(90):
        card.add(f'<circle class="{"spark" if i % 4 == 0 else ""}" cx="{rng.randrange(900)}" '
                 f'cy="{rng.randrange(250)}" r="{rng.uniform(.4,1.4):.1f}" opacity="{rng.uniform(.3,.85):.2f}"/>')
    card.add('</g><g class="curtain" fill="url(#veil)">')
    # Overlapping slanted rays follow two folded lower edges of the light curtain.
    for layer in range(2):
        for x in range(-40, 960, 3):
            phase = x / 96 + 1.35 * math.sin(x / 124 + layer * .75)
            y = 135 + layer * 28 + 48 * math.sin(phase + layer) + 20 * math.sin(2 * phase + .6)
            h = 75 + 42 * math.cos(phase * .7) + rng.randrange(18)
            card.add(f'<path opacity="{rng.uniform(.18,.75):.2f}" '
                     f'd="M{x} {y:.0f}l5 -1 23 {-h:.0f} -9 0Z"/>')
    card.add("""</g><path d="M0 256l90 -18 72 10 88 -27 64 14 113 -20 75 12 71 -25
    48 5 65 -26 53 19 71 -15 90 21v74H0Z" fill="#101c30"/>
    <path d="M0 252q115 -21 211 4t190 -1t162 -10t145 2t192 -15v48H0Z" fill="#0b1424"/>
    <rect width="900" height="280" fill="url(#shade)"/>
    <path class="meteor" opacity="0" d="M588 58l81 -29 -79 31Z" fill="url(#trail)"/></g>""")


def orbits(card):
    card.add('<g class="orbit" fill="none" stroke="#A78BFA" stroke-width=".9">')
    for angle, color in ((-32, "#38BDF8"), (39, "#A78BFA")):
        card.add(f'<g transform="rotate({angle} 770 140)"><ellipse cx="770" cy="140" rx="116" ry="66" '
                 f'stroke-opacity=".65"/><circle cx="886" cy="140" r="7" fill="{color}" opacity=".17"/>'
                 f'<circle cx="886" cy="140" r="2.6" fill="{color}"/></g>')
    card.add('</g>')


def constellation(card, x, y, selected, count):
    """Each node follows the featured project order, highlighting this card's project."""
    positions = [(0, 25), (28, 5), (55, 32), (81, 13)][:count]
    points = " ".join(f"{a},{b}" for a, b in positions)
    card.add(f'<g transform="translate({x} {y})"><polyline points="{points}" fill="none" stroke="#7184A4"/>'
             f'<polyline class="signal" stroke-dasharray="3 85" points="{points}" fill="none" stroke="#38BDF8"/>')
    for i, (a, b) in enumerate(positions):
        color = "#A78BFA" if i == selected else "#38BDF8"
        if i == selected:
            card.add(f'<circle cx="{a}" cy="{b}" r="9" fill="{color}" opacity=".22"/>')
        card.add(f'<circle cx="{a}" cy="{b}" r="3" fill="{color}"/>')
    card.add('</g>')
