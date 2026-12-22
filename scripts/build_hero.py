"""Build the credential card shown at the top of the profile.

Usage: python3 scripts/build_hero.py
"""
from html import escape
from math import pi, sin
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
W, H, PAD = 1000, 484, 56
VALUE_X = 262
LOOP = 12  # seconds

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

PALETTES = {
    "light": dict(paper="#E9F1EB", ink="#12382B", muted="#4C6B5E", line="#12382B",
                  bar="#12382B", seal="#B83A26", seal_text="#FFFFFF"),
    "dark": dict(paper="#0E2620", ink="#E4F2EA", muted="#93B5A6", line="#7FC4A6",
                 bar="#C5DDD1", seal="#F0765F", seal_text="#1D0D09"),
}

CLAIMS = [
    ("focus", "Digital identity · wallets · credentials"),
]


def guilloche(color):
    """Fine interleaved waves, like the security print on an ID document."""
    lines = []
    for i in range(16):
        phase = i * pi / 8
        points = []
        for x in range(0, W + 1, 10):
            envelope = 34 + 26 * sin(x / W * 2 * pi)
            y = 262 + envelope * sin(x / 88 + phase)
            points.append(f"{x},{y:.1f}")
        lines.append(f'<polyline points="{" ".join(points)}"/>')
    return (f'<g fill="none" stroke="{color}" stroke-width="1" opacity=".13">'
            + "".join(lines) + "</g>")


def reveal_css():
    rules = []
    for i in range(len(CLAIMS)):
        start = 10 + i * 11
        rules.append(
            f"@keyframes bar{i}{{0%,{start}%{{transform:scaleX(1)}}"
            f"{start + 6}%,95%{{transform:scaleX(0)}}100%{{transform:scaleX(1)}}}}"
            f"@keyframes tick{i}{{0%,{start + 5}%{{opacity:0}}"
            f"{start + 8}%,95%{{opacity:1}}99%,100%{{opacity:0}}}}"
            f".bar{i}{{animation-name:bar{i}}}.tick{i}{{animation-name:tick{i}}}"
        )
    return "".join(rules)


def build(p):
    rows = []
    for i, (label, value) in enumerate(CLAIMS):
        y = 368 + i * 58
        rows.append(
            f'<text class="label" x="{PAD}" y="{y}">{escape(label)}</text>'
            f'<text class="value" x="{VALUE_X}" y="{y}">{escape(value)}</text>'
            f'<rect class="bar anim bar{i}" x="{VALUE_X}" y="{y - 31}" width="616" height="42" rx="4"/>'
            f'<path class="tick anim tick{i}" d="M912 {y - 11}l10 10 20-22"/>'
        )
    y = 368 + len(CLAIMS) * 58
    rows.append(
        f'<text class="label" x="{PAD}" y="{y}">phone</text>'
        f'<rect class="bar kept" x="{VALUE_X}" y="{y - 31}" width="236" height="42" rx="4"/>'
        f'<text class="label" x="{VALUE_X + 256}" y="{y}">withheld by holder</text>'
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">Ronak Thacker, Solution Architect at smartSense Solutions</title>
<desc id="d">An illustrated verifiable credential. The focus claim is disclosed: digital identity, wallets and credentials. The phone number stays withheld.</desc>
<style>
text{{font-family:{SANS};fill:{p['ink']}}}
.mono{{font:600 22px {MONO};fill:{p['muted']};letter-spacing:.5px}}
.name{{font-size:104px;font-weight:800;letter-spacing:-3px}}
.role{{font-size:35px;font-weight:600}}
.label{{font-size:27px;fill:{p['muted']}}}
.value{{font-size:31px;font-weight:600}}
.bar{{fill:{p['bar']};transform-box:fill-box;transform-origin:right;transform:scaleX(0)}}
.kept{{transform:none}}
.tick{{fill:none;stroke:{p['seal']};stroke-width:5;stroke-linecap:round;stroke-linejoin:round}}
.seal{{transform-box:fill-box;transform-origin:center;animation-name:seal}}
.seal rect{{fill:{p['seal']}}}
.seal text{{font-size:23px;font-weight:700;fill:{p['seal_text']}}}
.anim{{animation-duration:{LOOP}s;animation-timing-function:ease-in-out;animation-iteration-count:infinite}}
{reveal_css()}
@keyframes seal{{0%,24%{{opacity:0;transform:scale(1.25)}}28%,95%{{opacity:1;transform:scale(1)}}99%,100%{{opacity:0;transform:scale(1)}}}}
@media (prefers-reduced-motion:reduce){{.anim{{animation:none}}}}
</style>
<clipPath id="card"><rect width="{W}" height="{H}" rx="26"/></clipPath>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{p['paper']}"/>
{guilloche(p['line'])}
</g>
<text class="mono" x="{PAD}" y="76">VERIFIABLE CREDENTIAL · dc+sd-jwt</text>
<g class="seal anim"><rect x="648" y="42" width="296" height="52" rx="26"/><text x="796" y="76" text-anchor="middle">Presentation verified</text></g>
<text class="name" x="{PAD - 5}" y="204">Ronak Thacker</text>
<text class="role" x="{PAD}" y="264">Solution Architect at smartSense Solutions</text>
<path d="M{PAD} 306H{W - PAD}" stroke="{p['line']}" stroke-opacity=".35" stroke-width="2"/>
{"".join(rows)}
</svg>
"""


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    for name, palette in PALETTES.items():
        path = ASSETS / f"hero-{name}.svg"
        path.write_text(build(palette), encoding="utf-8")
        print(path.relative_to(ASSETS.parent), f"{path.stat().st_size / 1024:.1f} KB")
