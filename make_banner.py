"""Draws the banner at the top of the profile, once for light and once for dark pages.

    python3 make_banner.py

The figure is real. A 100 kg block slides into a 1 kg block next to a wall. The two speeds, scaled by the square roots of
the masses, are always a point on one circle, and each collision jumps to another point. There are 31 collisions:
the first digits of pi. See https://github.com/Aarif1430/Elatic-Collision-Simulator
"""

from base64 import b64encode
from math import dist, sqrt
from pathlib import Path

NAME = "Aarif Malik"
TITLE = "Data solutions architect, London"
THEMES = {
    "light": {"text": "#1b1d29", "muted": "#676b7d", "line": "#d5d8e3", "ink": "#2a3fc9", "other": "#d9622b"},
    "dark": {"text": "#e3e5ee", "muted": "#9296a9", "line": "#3a3d4d", "ink": "#98a6ff", "other": "#ff9a66"},
}
WIDTH, HEIGHT = 840, 300
CENTRE, RADIUS = (690, 150), 126
START, SECONDS = 0.6, 9

HERE = Path(__file__).parent


def corners(heavy: float = 100) -> list[tuple[float, float]]:
    """Every pair of speeds, as points on a circle of radius 1, from the first moment to after the last collision."""
    light_speed, heavy_speed = 0.0, -1.0
    points = [(heavy_speed, light_speed / sqrt(heavy))]
    while not heavy_speed >= light_speed >= 0:
        if light_speed > heavy_speed:  # the blocks meet
            together = (light_speed + heavy * heavy_speed) / (1 + heavy)
            light_speed, heavy_speed = 2 * together - light_speed, 2 * together - heavy_speed
        else:  # the light block bounces off the wall
            light_speed = -light_speed
        points.append((heavy_speed, light_speed / sqrt(heavy)))
    return points


def banner(colours: dict[str, str], font: str) -> str:
    points = [(CENTRE[0] + x * RADIUS, CENTRE[1] - y * RADIUS) for x, y in corners()]
    reached = [0.0]
    for a, b in zip(points, points[1:]):
        reached.append(reached[-1] + dist(a, b))
    times = [START + SECONDS * length / reached[-1] for length in reached]

    path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" style="animation:hidden {at:.2f}s"/>' for (x, y), at in zip(points, times)
    )
    counts = "".join(
        f'<text class="count" x="{WIDTH - 2}" y="{HEIGHT - 6}" style="opacity:0;animation:shown {b - a:.2f}s {a:.2f}s">{i}</text>'
        for i, (a, b) in enumerate(zip(times, times[1:]))
    )
    last = len(points) - 1
    # Everything is drawn in its final state; the animations only delay it. So it is complete without them, too.
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img">
<title>{NAME}. {TITLE}. A circle with {last} lines, one for each collision of two blocks: the first digits of pi.</title>
<style>
@font-face{{font-family:Instrument;src:url(data:font/woff2;base64,{font});font-weight:400 700}}
text{{font-family:Instrument,system-ui,sans-serif}}
.name{{font-size:62px;font-weight:700;letter-spacing:-1.6px;fill:{colours["text"]}}}
.title{{font-size:25px;fill:{colours["muted"]}}}
.count{{font-size:22px;font-weight:600;text-anchor:end;fill:{colours["other"]}}}
.lines{{fill:none;stroke:{colours["ink"]};stroke-width:1.5;stroke-linejoin:round;stroke-dasharray:1;animation:draw {SECONDS}s linear {START}s backwards}}
@keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@keyframes hidden{{from,to{{opacity:0}}}}
@keyframes shown{{from,to{{opacity:1}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<text class="name" x="0" y="148">{NAME}</text>
<text class="title" x="2" y="192">{TITLE}</text>
<circle cx="{CENTRE[0]}" cy="{CENTRE[1]}" r="{RADIUS}" fill="none" stroke="{colours["line"]}"/>
<path class="lines" pathLength="1" d="{path}"/>
<g fill="{colours["ink"]}">{dots}</g>
{counts}<text class="count" x="{WIDTH - 2}" y="{HEIGHT - 6}" style="animation:hidden {times[-1]:.2f}s">{last}</text>
</svg>
"""


if __name__ == "__main__":
    font = b64encode((HERE / "instrument-sans.woff2").read_bytes()).decode()
    for theme, colours in THEMES.items():
        (HERE / f"banner-{theme}.svg").write_text(banner(colours, font), encoding="utf-8")
    print(f"{len(corners()) - 1} collisions")
