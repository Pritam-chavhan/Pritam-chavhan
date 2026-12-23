"""Small helpers: text as outlines, so the graphics look the same everywhere."""
import json, os
from html import escape
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = json.load(open(os.path.join(HERE, "glyphs.json")))

def width(s, size, w="400"):
    f = FONT[w]
    return sum(f["g"].get(c, f["g"]["?"])[0] for c in s) * size / f["upm"]

USED = {}
def text(s, x, y, size, fill="#fff", w="400", anchor="start", extra=""):
    f = FONT[w]; k = size / f["upm"]
    if anchor == "middle": x -= width(s, size, w) / 2
    if anchor == "end": x -= width(s, size, w)
    out, pen = [], 0
    for c in s:
        adv, d = f["g"].get(c, f["g"]["?"])
        if d:
            gid = f"g{w[0]}{ord(c)}"; USED[gid] = d  # each letter shape is stored once per file
            out.append(f'<use href="#{gid}" x="{pen}"/>')
        pen += adv
    return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})" {extra}>{"".join(out)}</g>'

def lines(rows, x, y, size, lead, **k):
    return "".join(text(r, x, y + i * lead, size, **k) for i, r in enumerate(rows))

def svg(w, h, title, desc, body, css=""):
    glyphs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in USED.items()); USED.clear()
    css += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc><style>{css}</style><defs>{glyphs}</defs>{body}</svg>')
