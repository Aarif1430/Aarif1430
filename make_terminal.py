"""Draws terminal.svg, the animated terminal at the top of the profile.

    python3 make_terminal.py

Change the text in SESSION and run it again. No packages needed.
"""

from html import escape
from math import sqrt
from pathlib import Path

NAME = "aarif@orbivita"
SESSION = [
    ("whoami", ["Aarif Malik, data solutions architect in London.", "Data engineering for foreign exchange trading."]),
    ("cat interests.txt", ["AI agents that write code you can trust.", "Formal verification: proving it, not just testing it."]),
    ("cat stack.txt", ["Python  SQL  Airflow  Spark  Kafka  Docker  Terraform"]),
]
EXPERIMENT = "./collide --heavy 100kg --light 1kg"
RESULT = "31 collisions. The first digits of π: 3.1"

WIDTH, LEFT, LINE, LETTER = 640, 24, 25, 8.7
KEY = 0.055  # seconds per typed letter
GREEN, BLUE, ORANGE, TEXT, MUTED, BACK = "#7ee787", "#98a6ff", "#ff9a66", "#e3e5ee", "#8b90a5", "#12131a"

shapes: list[str] = []
styles: list[str] = []


def text(x: float, y: float, words: str, colour: str, extra: str = "") -> str:
    return f'<text x="{x:g}" y="{y:g}" fill="{colour}" textLength="{len(words) * LETTER:.1f}" {extra}>{escape(words)}</text>'


def appear(at: float) -> str:
    """Hidden until `at`. Without animations everything is simply visible."""
    return f'style="animation:hidden {at:.2f}s"'


def prompt(y: float, at: float, command: str = "") -> float:
    """Draws the prompt and types the command. Returns when it is done."""
    start = LEFT + (len(NAME) + 5) * LETTER
    shapes.append(f"<g {appear(at)}>{text(LEFT, y, NAME, GREEN)}{text(LEFT + (len(NAME) + 1) * LETTER, y, '~ %', MUTED)}</g>")
    if not command:
        shapes.append(f'<g {appear(at)}><rect class="cursor" x="{start:g}" y="{y - 14}" width="9" height="18" fill="{TEXT}"/></g>')
        return at
    length, seconds = len(command) * LETTER, len(command) * KEY
    begin = at + 0.5
    # A cover in the background colour slides off the command, one letter at a time, with the cursor on its edge.
    styles.append(f"@keyframes t{len(styles)}{{from{{transform:translateX(0)}}to{{transform:translateX({length:.1f}px)}}}}")
    move = f"animation:t{len(styles) - 1} {seconds:.2f}s steps({len(command)}) {begin:.2f}s backwards"
    shapes.append(f"<g {appear(at)}>{text(start, y, command, TEXT)}")
    shapes.append(
        f'<g style="opacity:0;animation:shown {begin + seconds + 0.2 - at:.2f}s {at:.2f}s"><g style="{move}">'
        f'<rect x="{start:g}" y="{y - 16}" width="{length + 12:.1f}" height="22" fill="{BACK}"/>'
        f'<rect x="{start:g}" y="{y - 14}" width="9" height="18" fill="{TEXT}"/></g></g></g>'
    )
    return begin + seconds + 0.25


def collide(heavy: float = 100, start: float = 5, speed: float = 2) -> tuple[list, list]:
    """Two blocks and a wall, every collision exact. Returns the film (time, light, heavy) and the collision times."""
    light, big, v, w = 1.0, start, 0.0, -speed
    clock, film, hits = 0.0, [(0.0, light, big)], []
    while not (w >= v >= 0 and big >= start):
        # Slow the film down near the wall, where most collisions happen.
        slower = max(1, speed / sqrt(heavy) / (big**2 + light**2 / heavy) / 0.9)
        left = 0.001 / slower
        while True:
            wall = -light / v if v < 0 else float("inf")
            block = (big - light) / (v - w) if v > w else float("inf")
            step = min(wall, block)
            if step > left:
                break
            light, big, left = light + v * step, big + w * step, left - step
            if wall < block:
                light, v = 0.0, -v
            else:
                together = (v + heavy * w) / (1 + heavy)
                light, v, w = big, 2 * together - v, 2 * together - w
            hits.append(clock)
            film.append((clock, light, big))
        light, big, clock = light + v * left, big + w * left, clock + 0.001
        if clock - film[-1][0] >= 0.06:
            film.append((clock, light, big))
    film.append((clock, light, big))
    return film, hits


def experiment(top: float, at: float) -> float:
    """The blocks, played once the command has been typed. Returns when they are done."""
    film, hits = collide()
    metre, floor, small, large = 62, top + 92, 40, 66
    length = film[-1][0]
    for name, index in (("light", 1), ("heavy", 2)):
        # Positions are relative to the last picture, so without animations the blocks rest there.
        frames = "".join(
            f"{100 * frame[0] / length:.2f}%{{transform:translateX({(frame[index] - film[-1][index]) * metre:.1f}px)}}" for frame in film
        )
        styles.append(f"@keyframes {name}{{{frames}}}")
    x_light = LEFT + film[-1][1] * metre
    x_heavy = LEFT + small + film[-1][2] * metre
    play = f"{length:.2f}s linear {at:.2f}s backwards"
    shapes.append(
        f'<g {appear(at)}><path d="M{LEFT - 1} {top + 12}V{floor + 1}H{WIDTH - LEFT}" fill="none" stroke="{MUTED}" stroke-width="2"/>'
        f'<rect x="{x_light:.1f}" y="{floor - small}" width="{small}" height="{small}" fill="{ORANGE}" style="animation:light {play}"/>'
        f'<rect x="{x_heavy:.1f}" y="{floor - large}" width="{large}" height="{large}" fill="{BLUE}" style="animation:heavy {play}"/></g>'
    )
    times = [at, *(at + hit for hit in hits)]
    right = f'text-anchor="end" class="count"'
    for count, (begin, end) in enumerate(zip(times, times[1:])):
        shapes.append(f'<text x="{WIDTH - LEFT}" y="{top + 32}" fill="{TEXT}" {right} style="opacity:0;animation:shown {end - begin:.3f}s {begin:.3f}s">{count}</text>')
    shapes.append(f'<text x="{WIDTH - LEFT}" y="{top + 32}" fill="{TEXT}" {right} {appear(times[-1])}>{len(hits)}</text>')
    return at + length


def main() -> None:
    y, clock = 72, 0.4
    for command, answer in SESSION:
        clock = prompt(y, clock, command)
        for line in answer:
            y += LINE
            shapes.append(f"<g {appear(clock)}>{text(LEFT, y, line, TEXT)}</g>")
        y += LINE + 12
        clock += 0.5
    clock = prompt(y, clock, EXPERIMENT)
    clock = experiment(y + 8, clock)
    y += 128
    shapes.append(f"<g {appear(clock)}>{text(LEFT, y, RESULT, GREEN)}</g>")
    y += LINE + 12
    prompt(y, clock + 0.5)
    height = y + 24

    dots = "".join(f'<circle cx="{26 + 20 * i}" cy="22" r="6" fill="{c}"/>' for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")))
    label = " ".join(line for _, answer in SESSION for line in answer) + f" Two blocks collide: {RESULT}"
    css = (
        "text{font:14.5px ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace;white-space:pre}"
        ".count{font-size:26px;font-weight:700}"
        "@keyframes hidden{from,to{opacity:0}}@keyframes shown{from,to{opacity:1}}"
        "@keyframes blink{50%{opacity:0}}.cursor{animation:blink 1.1s step-end infinite}"
        + "".join(styles)
        + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    )
    Path(__file__).with_name("terminal.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" role="img"><title>{escape(label)}</title><style>{css}</style>'
        f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="{height - 1}" rx="10" fill="{BACK}" stroke="#3a3d4d"/>{dots}{"".join(shapes)}</svg>\n',
        encoding="utf-8",
    )
    print(f"terminal.svg: {clock + 0.5:.0f} seconds, {WIDTH}×{height}")


if __name__ == "__main__":
    main()
