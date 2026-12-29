"""Draw assets/title.svg, the typed greeting of the profile README.

Letters are drawn as outlines, so it looks the same everywhere and needs no outside service.
Change LINES below, then run:  python tools/make_title.py Modak-Regular.ttf
Needs fonttools and the font Modak: https://fonts.google.com/specimen/Modak (SIL Open Font License)
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

LINES = ["Hello, World! I'm Minsoo!", "Robot Learning Researcher"]
COLOR, SIZE, W, H, BASE = "#5FA9FF", 40, 540, 50, 38
OUT = Path(__file__).resolve().parent.parent / "assets" / "title.svg"
TYPE, ERASE, HOLD, PAUSE = 0.085, 0.035, 2.4, 0.35    # seconds per letter, and between lines


class Face:
    """Outlines of the font."""

    def __init__(self, path):
        self.font = TTFont(path)
        self.glyphs, self.cmap = self.font.getGlyphSet(), self.font.getBestCmap()
        self.upem = self.font["head"].unitsPerEm

    def draw(self, text, size, spacing=0.0):
        """Outline of text with its baseline start at 0,0, and the pen position after each letter."""
        scale, x, stops, parts = size / self.upem, 0.0, [0.0], []
        for ch in text:
            glyph = self.glyphs[self.cmap[ord(ch)]]
            pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
            glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, 0)))
            parts.append(pen.getCommands())
            x += glyph.width * scale + spacing
            stops.append(x)
        return "".join(parts), stops


def frames(lines):
    """(time, line, letters shown) for one full cycle, starting with the first line written out."""
    t, out = 0.0, []
    for i, stops in enumerate(lines):
        n = len(stops) - 1
        if i:
            for k in range(1, n + 1):
                out.append((t, i, k)); t += TYPE
        else:
            out.append((t, 0, n))
        t += HOLD
        for k in range(n - 1, -1, -1):
            out.append((t, i, k)); t += ERASE
        t += PAUSE
    for k in range(1, len(lines[0])):    # type the first line again so the loop has no jump
        out.append((t, 0, k)); t += TYPE
    return out, t


def animate(attr, values, times, total, tag="animate", extra=""):
    """Discrete animation, dropping repeats of the same value."""
    keep = [i for i in range(len(values)) if i == 0 or values[i] != values[i - 1]]
    return (f'<{tag} attributeName="{attr}" {extra}calcMode="discrete" dur="{total:.2f}s" repeatCount="indefinite" '
            f'values="{";".join(values[i] for i in keep)}" keyTimes="{";".join(f"{times[i] / total:.5f}" for i in keep)}"/>')


def build(face):
    drawn = [face.draw(line, SIZE) for line in LINES]
    steps, total = frames([stops for _, stops in drawn])
    times = [s[0] for s in steps]
    left = [f"{(W - drawn[i][1][k]) / 2:.1f} {BASE}" for _, i, k in steps]
    typed = []
    for n, (path, stops) in enumerate(drawn):
        width = [f"{stops[k]:.1f}" if i == n else "0" for _, i, k in steps]
        typed.append(f'<clipPath id="l{n}"><rect y="-{BASE}" height="{H}" width="{width[0]}">{animate("width", width, times, total)}</rect></clipPath><path clip-path="url(#l{n})" d="{path}"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{LINES[0]}">
<style>.still{{display:none}}@media (prefers-reduced-motion:reduce){{.moving{{display:none}}.still{{display:inline}}}}</style>
<g class="moving" fill="{COLOR}" transform="translate({left[0]})">{animate("transform", left, times, total, "animateTransform", 'type="translate" ')}
{"".join(typed)}</g>
<path class="still" fill="{COLOR}" transform="translate({left[0]})" d="{drawn[0][0]}"/>
</svg>
'''


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    OUT.write_text(build(Face(sys.argv[1])), encoding="utf-8", newline="\n")
    print(OUT.name, OUT.stat().st_size, "bytes")
