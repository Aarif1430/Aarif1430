"""Draws the name at the top of the profile, once for light and once for dark pages.

    python3 make_name.py

The square after the name is the sign that ends a mathematical proof.
"""

from base64 import b64encode
from pathlib import Path

HERE = Path(__file__).parent
THEMES = {"light": ("#1b1d29", "#676b7d", "#2a3fc9"), "dark": ("#e3e5ee", "#9296a9", "#98a6ff")}

font = b64encode((HERE / "instrument-sans.woff2").read_bytes()).decode()
for theme, (text, muted, ink) in THEMES.items():
    (HERE / f"name-{theme}.svg").write_text(
        f"""<svg xmlns="http://www.w3.org/2000/svg" width="520" height="150" viewBox="0 0 520 150" role="img">
<title>Aarif Malik. Data solutions architect, London.</title>
<style>
@font-face{{font-family:Instrument;src:url(data:font/woff2;base64,{font});font-weight:400 700}}
text{{font-family:Instrument,system-ui,sans-serif}}
.square{{animation:hidden 1s}}
@keyframes hidden{{from,to{{opacity:0}}}}
@media(prefers-reduced-motion:reduce){{.square{{animation:none}}}}
</style>
<text x="0" y="78" font-size="84" font-weight="700" letter-spacing="-2.4" fill="{text}">Aarif Malik</text>
<rect class="square" x="424" y="42" width="36" height="36" fill="{ink}"/>
<text x="3" y="128" font-size="27" fill="{muted}">Data solutions architect, London</text>
</svg>
""",
        encoding="utf-8",
    )
