"""Draws the profile artwork: one load, carried from the name at the top to the ground at the bottom.
Run: python3 scripts/studio.py [names] (needs numpy)."""
import base64, math, os, re, sys
import numpy as np
import truss
from svgkit import text, lines, width, svg

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets")
INK, STEEL, BLUE, CYAN, VIOLET, WHITE, SOFT = "#04060E", "#33457E", "#2E6BFF", "#4FE3FF", "#9A7BFF", "#FFFFFF", "#A9B8DE"
def save(name, kind, s):
    p = os.path.join(OUT, f"{name}{kind}.svg"); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(s); print(f"{name}{kind}.svg", len(s) // 1024, "KB")
def frame(w, h, inner, bg=INK): return f'<rect width="{w}" height="{h}" fill="{bg}"/>{inner}'
def hexmix(a, b, k): return "#" + "".join(f"{round(int(a[i:i+2],16)*(1-k)+int(b[i:i+2],16)*k):02x}" for i in (1, 3, 5))

def hero(ph, still=False):
    W, H = (480, 760) if ph else (840, 690); T = 18
    nodes, mem, heavy, tops, span = truss.build(); L = W - (44 if ph else 76); u = L / span; x0 = (W - L) / 2; base = 356 if ph else 372
    if ph: u_y = u * 1.55
    else: u_y = u * 1.12
    F = 15; act = .56  # frames of the crossing, and the share of the loop it takes
    xs = [None] + list(np.linspace(.2, span - .2, F)) + [None]; U, Q = truss.solve(nodes, mem, tops, xs); k = .02
    pos = lambda f, i: (x0 + (nodes[i][0] + U[f][i][0] * k) * u, base - (nodes[i][1] + U[f][i][1] * k) * u_y)
    # the network: same members, new places
    lay = [5, 8, 9, 8, 5, 1]; ny0, ny1 = base - 6 * u_y - (34 if ph else 60), base + (10 if ph else 36); N = []
    for q, c in enumerate(lay):
        hgt = (ny1 - ny0) * (.62 + .38 * c / 9 if c > 1 else 0); X = x0 + 10 + q * (L - 20) / 5
        N.append([(X, (ny0 + ny1) / 2 + (r - (c - 1) / 2) * (hgt / max(c - 1, 1))) for r in range(c)])
    edges = [(q, a, b) for q in range(5) for a in range(lay[q]) for b in range(lay[q + 1])]
    order = sorted(range(len(mem)), key=lambda m: nodes[mem[m][0]][0] + nodes[mem[m][1]][0]); E = {}
    for r, m in enumerate(order): E[m] = edges[min(int(r * len(edges) / len(order)), len(edges) - 1)]
    kt = [0] + [.03 + act * i / (F - 1) for i in range(F)] + [.03 + act + .03, .69, .76, .91, .985, 1]
    KT = ";".join(f"{t:.3f}".lstrip("0") or "0" for t in kt); qm = np.percentile(np.abs(Q), 97)
    p = lambda a, b: f"M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}"
    def tone(v, z):
        s = min(1, abs(v) / qm * 1.5) ** .6; return hexmix(z, "#19D3FF" if v > 0 else "#8A5CFF", s) if s > .2 else z
    body = ""
    for m, (i, j) in enumerate(mem):
        q, a, b = E[m]; A, B = N[q][a], N[q + 1][b]
        if nodes[i][0] > nodes[j][0]: A, B = B, A
        rest = p(pos(0, i), pos(0, j)); net = p(A, B); big = heavy[m]; B0 = "#DCE6FF" if big else "#4A66C2"; sw = (3.2 if big else 1.2) if ph else (4.6 if big else 1.7)
        d = [rest] + [p(pos(f, i), pos(f, j)) for f in range(1, F + 1)] + [rest, rest, net, net, rest, rest]
        c = [B0] + [tone(Q[f][m], B0) for f in range(1, F + 1)] + [B0, B0, "#3350B0", "#3350B0", B0, B0]; sws = f"{sw};{sw};1.3;1.3;{sw};{sw}"
        if still: body += f'<path stroke-width="{sw}" stroke="{tone(Q[8][m], B0)}" d="{p(pos(8, i), pos(8, j))}"/>'; continue
        body += f'<path stroke-width="{sw}" stroke="{B0}" d="{rest}"><animate attributeName="d" dur="{T}s" repeatCount="indefinite" keyTimes="{KT}" values="{";".join(d)}"/><animate attributeName="stroke" dur="{T}s" repeatCount="indefinite" keyTimes="{KT}" values="{";".join(c)}"/><animate attributeName="stroke-width" dur="{T}s" repeatCount="indefinite" keyTimes="0;.69;.76;.91;.985;1" values="{sws}"/></path>'
    # joints of the network, and the signal that runs through it
    css = ""; sig = ""
    if not still:
        for q in range(5):
            s = 76 + q * 2.4
            css += f"@keyframes e{q}{{0%,{s}%{{stroke-dashoffset:1.05;opacity:1}}{s+3.4}%{{stroke-dashoffset:-1.05;opacity:1}}{s+3.5}%,100%{{opacity:0;stroke-dashoffset:-1.05}}}}.e{q}{{stroke-dasharray:1 3;stroke-dashoffset:1.05;opacity:0;animation:e{q} {T}s linear infinite}}"
        sig = "".join(f'<path class="e{q}" pathLength="1" d="{p(N[q][a], N[q+1][b])}"/>' for q in range(5) for a in range(lay[q]) for b in range(lay[q+1]) if (a * 3 + b * 5 + q) % 4 == 0)
        css += f"@keyframes nd{{0%,73%{{opacity:0}}77%,90%{{opacity:1}}93%,100%{{opacity:0}}}}#nd{{animation:nd {T}s infinite;opacity:0}}"
    dots = "".join(f'<circle cx="{a:.0f}" cy="{b:.0f}" r="{(9 if q == 5 else 4.5) * (.85 if ph else 1)}" fill="{CYAN if q in (0, 5) else WHITE}"/>' for q, l in enumerate(N) for a, b in l) if not still else ""
    # the load itself
    by = [base - (6 + np.interp(x, nodes[tops][:, 0], U[f + 1][tops][:, 1]) * k) * u_y for f, x in enumerate(xs[1:-1])]; r = 9 if ph else 12; bx = [x0 + x * u for x in xs[1:-1]]
    pts = [(bx[0] - 60, by[0] - r - 2)] + [(a, b - r - 2) for a, b in zip(bx, by)] + [(W + 40, by[-1] + 6)] + [(W + 40, by[-1])] * 5
    if still: ball = f'<g transform="translate({bx[7]:.0f} {by[7]-r-2:.0f})"><circle r="{r*2.6}" fill="url(#hal)"/><circle r="{r}" fill="#fff"/></g>'
    else: ball = f'<g transform="translate(-60 0)"><circle r="{r*2.8:.0f}" fill="url(#hal)"/><circle r="{r}" fill="#fff"/><animateTransform attributeName="transform" type="translate" dur="{T}s" repeatCount="indefinite" keyTimes="{KT}" values="{";".join(f"{a:.0f} {b:.0f}" for a, b in pts)}"/></g>'
    top = base - 6 * u_y; wl = base + (12 if ph else 16)
    defs = (f'<radialGradient id="hal"><stop stop-color="{CYAN}" stop-opacity=".75"/><stop offset=".4" stop-color="{CYAN}" stop-opacity=".22"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="sky" cx=".5" cy=".5" r=".5"><stop stop-color="#16308F" stop-opacity=".75"/><stop offset=".55" stop-color="#121A55" stop-opacity=".35"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="fade" x1="0" x2="0" y1="{wl}" y2="{wl + (100 if ph else 130)}" gradientUnits="userSpaceOnUse"><stop stop-color="#fff" stop-opacity=".34"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="mr" maskUnits="userSpaceOnUse" x="0" y="{wl}" width="{W}" height="160"><rect x="0" y="{wl}" width="{W}" height="160" fill="url(#fade)"/></mask>')
    art = f'<g id="nm" fill="none" stroke-linecap="round">{body}</g>'
    s = f'<defs>{defs}</defs><ellipse cx="{W/2}" cy="{base-3*u_y:.0f}" rx="{W*.62:.0f}" ry="{250 if ph else 270}" fill="url(#sky)"/>'
    s += f'<use href="#nm" transform="translate({9 if ph else 15} {-7 if ph else -11})" opacity=".2"/>{art}'   # the far side of the bridge
    s += f'<g mask="url(#mr)"><use href="#nm" transform="translate(0 {2*wl-8}) scale(1 -1)"/></g>'
    wave = lambda y, a: f"M-80 {y}" + f"q10 {-a} 20 0t20 0" * 3 + "".join(f"q10 {-a} 20 0t20 0" for _ in range(W // 40 + 1))
    s += "".join(f'<path class="wv" style="animation-duration:{5+i*2}s" fill="none" stroke="{BLUE}" stroke-width="1.5" opacity="{o}" d="{wave(wl + 2 + i * (17 if ph else 22), 3 - i * .5)}"/>' for i, o in enumerate((.9, .5, .3, .16)))
    css += "@keyframes wv{to{transform:translateX(40px)}}.wv{animation:wv 6s linear infinite}"
    s += f'<g stroke="{CYAN}" stroke-width="2.4" fill="none">{sig}</g><g id="nd">{dots}</g>{ball}'
    m = 28 if ph else 38
    if ph:
        s += text("Pritam Chavhan", m, 50, 23, w="600") + text("AI Engineer", m, 80, 20, fill=SOFT)
        s += lines(["Engineering", "intelligence.", "Building", "what’s next."], m - 1, 530, 44, 47, w="800") + text("AI-ML and Agentic AI, IIT Gandhinagar", m, 716, 20, fill=SOFT)
    else:
        s += text("Pritam Chavhan", m, 54, 20, w="600") + text("AI Engineer, GenAI developer, technical product builder", W - m, 54, 16, fill=SOFT, anchor="end")
        s += lines(["Engineering intelligence.", "Building what’s next."], m - 2, 566, 46, 50, w="800") + text("AI-ML and Agentic AI, IIT Gandhinagar", m, 656, 17, fill=SOFT)
        for i, (c, t) in enumerate(((CYAN, "pulled"), (VIOLET, "pushed"))): s += f'<path stroke="{c}" stroke-width="3.5" stroke-linecap="round" d="M{W-m-190+i*100} 652h20"/>' + text(t, W - m - 162 + i * 100, 658, 16, fill=SOFT)
    save("hero", ("-phone" if ph else "") + ("-still" if still else ""), svg(W, H, "PRITAM, intelligence in motion", "The name PRITAM built as a steel truss bridge over water. A glowing load rolls across the top; each member turns cyan when it is pulled and violet when it is pushed, from solved forces. Then the same members rearrange into a neural network and a signal runs through it.", frame(W, H, s), css))


def pic(name, x, y, w, h, extra=""):
    b = base64.b64encode(open(os.path.join(HERE, "shots", name), "rb").read()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMin slice" href="data:image/jpeg;base64,{b}" {extra}/>'
K = lambda ph: "-phone" if ph else ""
HALO = f'<radialGradient id="hal"><stop stop-color="{CYAN}" stop-opacity=".8"/><stop offset=".4" stop-color="{CYAN}" stop-opacity=".22"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>'
def load(r=10): return f'<circle r="{r*2.8}" fill="url(#hal)"/><circle r="{r}" fill="#fff"/>'

# ---------- a cable strip that announces the work ----------
def rule(ph):
    W, H = (480, 190) if ph else (840, 210); y = 60; sag = 46; d = f"M0 {y}Q{W/2} {y+sag*2} {W} {y}"
    hang = "".join(f'<path d="M{x} {y + 4*sag*(x/W)*(1-x/W):.0f}V{H}"/>' for x in range(20, W, 40))
    s = f'<defs>{HALO}<linearGradient id="v" x2="0" y2="1"><stop stop-color="{BLUE}" stop-opacity=".9"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient></defs><g stroke="{BLUE}" stroke-width="1.2" opacity=".5">{hang}</g><path d="{d}" fill="none" stroke="{WHITE}" stroke-width="3.5"/><g>{load(8)}<animateMotion dur="7s" repeatCount="indefinite" path="{d}" calcMode="spline" keyTimes="0;1" keySplines=".45 0 .55 1"/></g>'
    t = "Selected work"; z = 52 if ph else 84; w = width(t, z, "800")
    s += f'<rect x="{(W-w)/2-22:.0f}" y="{H-z*1.02:.0f}" width="{w+44:.0f}" height="{z*1.1:.0f}" fill="{INK}"/>' + text(t, W / 2, H - z * .24, z, w="800", anchor="middle")
    save("selected-work", K(ph), svg(W, H, "Selected work", "A suspension cable carrying a moving load.", frame(W, H, s)))

# ---------- KNOT: the O is a real trefoil ----------
def knot_cover(ph):
    W, H = (480, 700) if ph else (840, 720); T = 14; F = 14; n = 64; S_ = 8
    # K N [knot] T: the knot is the letter O
    z = 172 if ph else 318; by = 262 if ph else 318; kw, nw, tw = (width(c, z, "800") for c in "KNT"); m = 12 if ph else 18; R = (34 if ph else 58); ow = W - 2 * m - kw - nw - tw; cx = m + kw + nw + ow / 2; cy = by - z * .35 + (6 if ph else 10)
    R = (ow / 2) / 2.62; tube = R * .62; n = 144
    at = lambda t: (math.sin(t) + 2 * math.sin(2 * t), math.cos(t) - 2 * math.cos(2 * t), -math.sin(3 * t))
    s = f'<defs>{HALO}<radialGradient id="b"><stop stop-color="#5A37F0" stop-opacity=".62"/><stop offset="1" stop-color="#5A37F0" stop-opacity="0"/></radialGradient></defs><ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{R*7}" ry="{R*6}" fill="url(#b)"/>'
    s += text("K", m - z * .05, by, z, w="800") + text("N", m + kw - z * .05, by, z, w="800") + text("T", W - m - tw + z * .03, by, z, w="800")
    seg = []
    for i in range(n):
        t = 2 * math.pi * i / n; P_ = [at(t + q * 2 * math.pi / n) for q in (-.15, .5, 1.15)]; z_ = P_[1][2]; h = (1 + math.sin(3 * t + .6)) / 2
        d = "M" + "L".join(f"{x*R:.1f} {-y*R:.1f}" for x, y, _ in P_); c = hexmix("#4B22E8", "#8FE3FF", h ** 1.4 * .9)
        o = f'<path stroke="#07051A" stroke-width="{tube*1.42:.1f}" d="{d}"/><path stroke="{hexmix("#07051A", c, .62 + .38 * (z_ + 1) / 2)}" stroke-width="{tube:.1f}" d="{d}"/><path stroke="#fff" stroke-opacity="{.10 + .22*h:.2f}" stroke-width="{tube*.2:.1f}" transform="translate({-tube*.16:.1f} {-tube*.18:.1f})" d="{d}"/>'
        if i % 12 == 0: o += f'<circle cx="{P_[1][0]*R:.1f}" cy="{-P_[1][1]*R:.1f}" r="{tube*.24:.1f}" fill="{WHITE if i % 24 else "#FFC53D"}"/>'
        seg.append((z_, o))
    s += f'<g transform="translate({cx:.0f} {cy:.0f})"><g id="kn" fill="none">{"".join(o for _, o in sorted(seg))}</g></g>'
    tx = 28 if ph else 38
    s += lines(["Campus email goes in.", "Who’s going comes out."], tx, by + (72 if ph else 78), 27 if ph else 33, 34 if ph else 42, w="600")
    s += text("Live at IIT Gandhinagar", tx, by + (142 if ph else 158), 19 if ph else 18, fill="#C3B0FF")
    # real screens, rising from the bottom edge
    ps = [(1, 26, 460), (2, 172, 436), (4, 318, 474)] if ph else [(1, 432, 420), (2, 562, 384), (4, 692, 440)]; w = 136 if ph else 122
    css = "@keyframes kn{to{transform:rotate(120deg)}}#kn{animation:kn 12s linear infinite}@keyframes ri{50%{transform:translateY(-9px)}}.ri{animation:ri 7s ease-in-out infinite}"
    for i, (k, x, y) in enumerate(ps):
        h = round(w * 2.16); s += f'<clipPath id="p{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="17"/></clipPath><g class="ri" style="animation-delay:-{i*2.3}s"><rect x="{x-5}" y="{y-5}" width="{w+10}" height="{h+10}" rx="22" fill="#000" stroke="#7B5CFF" stroke-width="1.5"/><g clip-path="url(#p{i})">{pic(f"knot{k}.jpg", x, y, w, h)}</g></g>'
    save("work/knot", K(ph), svg(W, H, "KNOT", "The word KNOT, where the O is a turning trefoil knot. Below are three screens of the app with example people and events.", frame(W, H, s, "#07051A"), css))

# ---------- Mirro: the real board, in space ----------
FROM = [(218, 134), (518, 146), (76, 166), (665, 168), (370, 172), (244, 260), (538, 270), (96, 290), (678, 294), (388, 296)]
TO = [(94, 276), (95, 384), (95, 170), (470, 168), (284, 169), (96, 492), (660, 276), (660, 169), (284, 278), (284, 384)]
THEMES = [(74, 135, 163, 470), (263, 135, 162, 362), (452, 135, 162, 149), (639, 135, 162, 256)]
def mirro(ph):
    W, H = (480, 640) if ph else (840, 812); k = .4 if ph else .7
    a, b, c, d = .82 * k, .25 * k, -.48 * k, .56 * k; ox, oy = (172, 236) if ph else (290, 262); det = a * d - b * c
    up = lambda dy: (-c * dy / det, a * dy / det)  # a vertical move on screen, in board units
    lx, ly = up(-46 if ph else -84); css = "@keyframes th{0%,22%{opacity:0}30%,88%{opacity:1}94%,100%{opacity:0}}.th{animation:th 11s infinite}@keyframes cu{0%,100%{transform:none}25%{transform:translate(90px,34px)}55%{transform:translate(-40px,70px)}80%{transform:translate(-70px,-10px)}}.cu{animation:cu 11s ease-in-out infinite}"
    s = "".join(f'<path stroke="#fff" stroke-width="1" opacity=".13" d="M{x} 0V{H}"/>' for x in range(20, W, 40)) + "".join(f'<path stroke="#fff" stroke-width="1" opacity=".13" d="M0 {y}H{W}"/>' for y in range(20, H, 40))
    s += text("Mirro", (14 if ph else 24), 152 if ph else 226, 168 if ph else 268, w="800")
    mat = f"matrix({a:.4f} {b:.4f} {c:.4f} {d:.4f} {ox} {oy})"
    s += f'<g transform="translate(0 {26 if ph else 44})"><g transform="{mat}"><rect width="852" height="696" rx="24" fill="#0B1E5C" opacity=".5"/></g></g><g transform="translate(0 {8 if ph else 14})"><g transform="{mat}"><rect width="852" height="696" rx="24" fill="#B9C9F5"/></g></g>'
    s += f'<g transform="{mat}"><clipPath id="m"><rect width="852" height="696" rx="24"/></clipPath><g clip-path="url(#m)">{pic("board.jpg", 0, 0, 852, 696)}'
    for i, q in enumerate(THEMES): s += pic(f"theme{i}.jpg", *q, f'class="th" style="animation-delay:{i*.12:.2f}s"')
    sh = nt = ""
    for i, ((x, y), (X, Y)) in enumerate(zip(FROM, TO)):
        t = 20 + i * 1.4; e1, e2 = "animation-timing-function:cubic-bezier(.4,0,.2,1)", "animation-timing-function:cubic-bezier(.5,0,.3,1)"
        A, M_ = (x - X, y - Y), ((x - X) * .4, (y - Y) * .4)
        css += (f"@keyframes n{i}{{0%,{t:.1f}%{{transform:translate({A[0]}px,{A[1]}px);{e1}}}{t+4:.1f}%{{transform:translate({A[0]+lx:.0f}px,{A[1]+ly:.0f}px);{e2}}}{t+10:.1f}%{{transform:translate({lx:.0f}px,{ly:.0f}px);{e1}}}{t+14:.1f}%,88%{{transform:none;{e2}}}95%,100%{{transform:translate({A[0]}px,{A[1]}px)}}}}#n{i}{{animation:n{i} 11s infinite}}"
                f"@keyframes h{i}{{0%,{t+4:.1f}%{{transform:translate({A[0]}px,{A[1]}px);{e2}}}{t+10:.1f}%,88%{{transform:none;{e2}}}95%,100%{{transform:translate({A[0]}px,{A[1]}px)}}}}#h{i}{{animation:h{i} 11s infinite}}")
        sh += f'<rect id="h{i}" x="{X+3}" y="{Y+5}" width="120" height="94" fill="#0B1E5C" opacity=".22"/>'; nt += f'<g id="n{i}">{pic(f"note{i}.jpg", X, Y, 120, 94)}</g>'
    s += f"{sh}</g>{nt}</g>"
    cur = lambda x, y, c_, n, dl: f'<g class="cu" style="animation-delay:-{dl}s"><g transform="translate({x} {y})"><path fill="{c_}" stroke="#fff" stroke-width="2" d="M0 0l7 24 6-10 11-3z"/><rect x="16" y="18" width="{width(n, 16, "600")+18:.0f}" height="27" rx="6" fill="{c_}"/>{text(n, 25, 37, 16, w="600")}</g></g>'
    s += cur(*((110, 330) if ph else (250, 420)), "#E5480B", "Asha", 0) + cur(*((360, 370) if ph else (590, 500)), "#0A1A5C", "Ravi", 5)
    s += lines(["Everyone moves at once.", "AI sorts the mess."], 28 if ph else 38, H - (62 if ph else 80), 27 if ph else 33, 34 if ph else 42, w="600")
    save("work/mirro", K(ph), svg(W, H, "Mirro", "A real Mirro board tilted in space on electric blue. Ten sticky notes lift off the board and land in the four themes the AI chose, while two people's cursors move around. Names are examples.", frame(W, H, s, BLUE), css))

# ---------- Clause Finder: the quote is the picture ----------
def clause(ph):
    W, H = (480, 690) if ph else (840, 780); P = "#F3F6FF"; m = 28 if ph else 38; z, ld = (47, 54) if ph else (71, 78)
    rows = [["No", "rainwater"], ["from", "the", "roof"], ["shall", "be", "drained"], ["in", "the", "adjoining"], ["property."]]; y0 = 178 if ph else 204
    s = text("“", (m - 14 if ph else m - 18), 250 if ph else 330, 330 if ph else 460, fill="#DCE5FF", w="800"); css = "@keyframes st{0%,66%{opacity:0;transform:translateY(16px)}71%,94%{opacity:1;transform:none}98%,100%{opacity:0}}#st{animation:st 10s infinite}"
    s += text("Can my roof drain onto my neighbour’s plot?", m, 56, 19.5 if ph else 21, fill="#4A5A8A") + text("The rule, word for word:", m, 86 if ph else 90, 19.5 if ph else 21, fill=BLUE, w="600"); n = 0
    for r, ws in enumerate(rows):
        x = m
        for w_ in ws:
            w = width(w_, z, "800"); y = y0 + r * ld; t = 8 + n * 4.4
            css += f"@keyframes w{n}{{0%,{t:.1f}%{{transform:scaleX(0);opacity:1}}{t+4:.1f}%,94%{{transform:none;opacity:1}}98%,100%{{transform:none;opacity:0}}}}#w{n}{{transform-origin:{x-5:.0f}px 0;animation:w{n} 10s cubic-bezier(.3,0,.2,1) infinite}}"
            s += f'<rect id="w{n}" x="{x-5:.0f}" y="{y - z*.78:.0f}" width="{w+10:.0f}" height="{z*1.0:.0f}" fill="#7FE9FF"/>' + text(w_, x, y, z, fill=INK, w="800"); x += w + z * .24; n += 1
    ty = y0 + 5 * ld - (6 if ph else 24)
    s += f'<g id="st"><rect x="{m}" y="{ty}" width="{300 if ph else 330}" height="{46 if ph else 48}" rx="{23 if ph else 24}" fill="{BLUE}"/><path fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" d="M{m+20} {ty+24}l7 7 13-15"/>{text(f"{n} of {n} words match", m+54, ty+(31 if ph else 32), 21 if ph else 23, w="600")}</g>'
    s += f'<rect y="{H-(140 if ph else 130)}" width="{W}" height="{140 if ph else 130}" fill="{INK}"/>'
    if ph: s += text("Clause Finder", m - 2, H - 78, 58, w="800") + text("Checked in code before you see it.", m, H - 34, 21, fill=SOFT)
    else: s += text("Clause Finder", m - 2, H - 44, 74, w="800") + lines(["Every quote is checked", "in code before you see it."], W - m - 226, H - 72, 19.5, 27, fill=SOFT)
    save("work/clause-finder", K(ph), svg(W, H, "Clause Finder", "A building rule set in huge type: No rainwater from the roof shall be drained in the adjoining property. A highlighter checks it word by word, then a stamp says 12 of 12 words match.", frame(W, H, s, P), css))

# ---------- MedRAG: 616 pages as one sunflower ----------
ASKS = [("What is the malaria vaccine schedule?", [15, 154, 155, 156], "pages 15 and 154 to 156"), ("How is malaria diagnosed?", [164, 166], "pages 164 and 166"), ("When should ARNI be used?", [512], "heart failure guideline, page 34")]
def medrag(ph):
    W, H = (480, 780) if ph else (840, 850); cx, cy, k = (240, 356, 8.7) if ph else (490, 400, 13.1); GA = math.pi * (3 - 5 ** .5)
    pt = lambda i: (cx + k * math.sqrt(i) * math.cos(i * GA), cy + k * math.sqrt(i) * math.sin(i * GA)); rg = 14; g = [""] * rg
    for i in range(1, 617):
        x, y = pt(i); r = (2.6 if ph else 3.7) + i / 616 * (1.1 if ph else 1.9); g[min(rg - 1, int(math.sqrt(i / 616) * rg))] += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{"#2F5BE0" if i <= 478 else "#7B5CFF"}"/>'
    css = "@keyframes wv{0%{opacity:.5}7%{opacity:1}16%,100%{opacity:.5}}.r{opacity:.5;animation:wv 6s linear infinite}@keyframes q{0%{opacity:0}4%,30%{opacity:1}33.3%,100%{opacity:0}}.q{opacity:0;animation:q 18s infinite both}@keyframes dr{0%,22%{stroke-dashoffset:1}36%,100%{stroke-dashoffset:0}}.dr{stroke-dasharray:1;animation:dr 6s infinite}@keyframes po{0%,32%{transform:scale(0)}40%{transform:scale(1.5)}46%,100%{transform:none}}.po{transform-box:fill-box;transform-origin:center;animation:po 6s infinite}@media (prefers-reduced-motion:reduce){.q1{opacity:1}}"
    s = f'<defs>{HALO}<radialGradient id="b"><stop stop-color="#0E3FC4" stop-opacity=".5"/><stop offset="1" stop-color="#0E3FC4" stop-opacity="0"/></radialGradient></defs><circle cx="{cx}" cy="{cy}" r="{k*31:.0f}" fill="url(#b)"/>'
    s += "".join(f'<g class="r" style="animation-delay:{i*.1:.1f}s">{c}</g>' for i, c in enumerate(g))
    m = 28 if ph else 38
    for j, (q, ps, a) in enumerate(ASKS):
        t = "".join(f'<path class="dr" pathLength="1" fill="none" stroke="{CYAN}" stroke-width="2" d="M{cx} {cy}L{pt(p)[0]:.0f} {pt(p)[1]:.0f}"/><g class="po"><circle cx="{pt(p)[0]:.1f}" cy="{pt(p)[1]:.1f}" r="{13 if ph else 19}" fill="{CYAN}"/>{text(str(p if p < 479 else p - 478), pt(p)[0], pt(p)[1] + (4 if ph else 5.5), 11.5 if ph else 15.5, fill=INK, w="800", anchor="middle")}</g>' for p in ps)
        s += f'<g class="q q{j+1}" style="animation-delay:{-18 + j*6}s">{t}{text(q, m, 60 if ph else 58, 21 if ph else 24, w="600")}{text("Found on " + a if j < 2 else "Found in the " + a, m, 92, 19 if ph else 20, fill=CYAN)}</g>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{7 if ph else 10}" fill="#fff"/>'
    if ph: s += text("MedRAG", m - 5, H - 106, 106, w="800") + lines(["616 guideline pages, one dot each.", "Malaria in blue, heart failure in violet."], m, H - 60, 21, 29, fill=SOFT)
    else: s += text("MedRAG", m - 8, H - 78, 192, w="800") + text("616 guideline pages, one dot each. Malaria in blue, heart failure in violet.", m, H - 34, 19.5, fill=SOFT)
    save("work/medrag", K(ph), svg(W, H, "MedRAG", "616 dots in a sunflower spiral, one for every page of two clinical guidelines. Malaria pages are blue and heart failure pages are violet. For each question, lines reach out to the pages that hold the answer.", frame(W, H, s), css))

# ---------- the stack, drawn as a building ----------
FLOORS = [("Agentic systems", ["Background AI workers", "Second-model review", "Undo and human review"], VIOLET), ("LLMs and RAG", ["Gemini, embeddings, BM25", "Rank fusion, reranking", "Citation checks"], CYAN), ("AI engineering", ["Python, scikit-learn, ONNX", "Sentence Transformers", "Evaluation sets"], BLUE), ("Development", ["TypeScript, React, Next.js", "Node.js, WebSockets", "Yjs"], "#6E8BFF"), ("Data and analytics", ["PostgreSQL, Supabase, Redis", "MySQL, Pandas", "Power BI"], "#C9D6FF")]
def stack(ph):
    W, H = (480, 980) if ph else (840, 960); hw, hh = (96, 43) if ph else (214, 88); cx = 112 if ph else 262; y0 = 262 if ph else 282; gap = 152 if ph else 142; th = 12 if ph else 18; T = 9; m = 28 if ph else 38
    s = f"<defs>{HALO}</defs>" + lines(["Five floors.", "One load path."], m - 2, 78 if ph else 92, 46 if ph else 66, 50 if ph else 70, w="800"); css = ""
    dia = lambda y, a=1: f"M{cx} {y-hh*a:.0f}L{cx+hw*a:.0f} {y}L{cx} {y+hh*a:.0f}L{cx-hw*a:.0f} {y}z"
    cols = [(cx - hw * .9, 0), (cx + hw * .9, 0), (cx, hh * .9)]; yb = y0 + 4 * gap
    s += f'<g stroke="#3B55A8" stroke-width="{1.5 if ph else 2}"><path d="M{cx} {y0-hh*.9:.0f}V{yb-hh*.9:.0f}"/></g>'
    for i in range(4, -1, -1):
        n, it, c = FLOORS[i]; y = y0 + i * gap; at = 8 + i * 15
        css += f"@keyframes f{i}{{0%,{at}%{{opacity:.14}}{at+3}%{{opacity:.95}}{at+16}%,100%{{opacity:.14}}}}.f{i}{{opacity:.14;animation:f{i} {T}s infinite}}"
        s += f'<path fill="#0B1230" stroke="#3B55A8" stroke-width="1.2" d="M{cx-hw} {y}L{cx} {y+hh}L{cx+hw} {y}V{y+th}L{cx} {y+hh+th}L{cx-hw} {y+th}z"/><path fill="#101A42" stroke="{c}" stroke-width="{1.8 if ph else 2.4}" d="{dia(y)}"/><path class="f{i}" fill="{c}" d="{dia(y)}"/>'
        G = lambda a, b: (cx + (a - b) * hw / 2, y + (a + b) * hh / 2)  # a, b run from -1 to 1
        if i == 0: s += "".join(f'<ellipse cx="{G(a,b)[0]:.0f}" cy="{G(a,b)[1]:.0f}" rx="{hw*.13:.0f}" ry="{hh*.13:.0f}" fill="none" stroke="#fff" stroke-width="1.6"/>' for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)))
        if i == 1: s += "".join(f'<ellipse cx="{G(a/4,b/4)[0]:.0f}" cy="{G(a/4,b/4)[1]:.0f}" rx="{hw*.03:.1f}" ry="{hh*.035:.1f}" fill="{WHITE if (a*b) % 3 == 1 else "#5E78CC"}"/>' for a in range(-3, 4) for b in range(-3, 4) if a or b)
        if i == 2: s += "".join(f'<path stroke="#8FB0FF" stroke-width="1.4" d="M{G(-.7,a)[0]:.0f} {G(-.7,a)[1]:.0f}L{G(0,b)[0]:.0f} {G(0,b)[1]:.0f}M{G(0,b)[0]:.0f} {G(0,b)[1]:.0f}L{G(.7,a)[0]:.0f} {G(.7,a)[1]:.0f}"/>' for a in (-.6, 0, .6) for b in (-.6, 0, .6))
        if i == 3: s += "".join(f'<path fill="none" stroke="#fff" stroke-width="1.4" opacity=".75" d="M{G(a,-.75)[0]:.0f} {G(a,-.75)[1]:.0f}L{G(a,.75)[0]:.0f} {G(a,.75)[1]:.0f}M{G(-.75,a)[0]:.0f} {G(-.75,a)[1]:.0f}L{G(.75,a)[0]:.0f} {G(.75,a)[1]:.0f}"/>' for a in (-.75, -.25, .25, .75))
        if i == 4:
            for a, v in ((-.6, .5), (-.2, .9), (.2, .65), (.6, 1.2)):
                (px, py), bw, h = G(a, 0), hw * .085, v * hh * .55; bh = bw * hh / hw
                s += f'<path fill="#8CA4F2" d="M{px-bw:.1f} {py-h:.1f}L{px:.1f} {py-h+bh:.1f}V{py+bh:.1f}L{px-bw:.1f} {py:.1f}z"/><path fill="#5E78CC" d="M{px+bw:.1f} {py-h:.1f}L{px:.1f} {py-h+bh:.1f}V{py+bh:.1f}L{px+bw:.1f} {py:.1f}z"/><path fill="#fff" d="M{px:.1f} {py-h-bh:.1f}L{px+bw:.1f} {py-h:.1f}L{px:.1f} {py-h+bh:.1f}L{px-bw:.1f} {py-h:.1f}z"/>'
        if i: s += "".join(f'<path stroke="#6E8BFF" stroke-width="{2 if ph else 3}" d="M{a:.0f} {y+b:.0f}V{y-gap+b+th:.0f}"/>' for a, b in cols)
        lx = cx + hw + (20 if ph else 34); s += f'<path stroke="{c}" stroke-width="1.6" d="M{cx+hw} {y}H{lx - 8}"/><circle cx="{cx+hw}" cy="{y}" r="4" fill="{c}"/>'
        s += text(n, lx, y - (22 if ph else 20), 22 if ph else 27, w="800") + lines(it, lx, y + (4 if ph else 9), 16.8 if ph else 17.5, 22 if ph else 25, fill=SOFT)
    ys = [y0 - (110 if ph else 130)] + [y0 + i * gap - 10 for i in range(5)] + [H + 40]; kt = [0] + [.08 + .15 * i for i in range(5)] + [.9]
    s += f'<g transform="translate({cx} -60)">{load(8 if ph else 12)}<animateTransform attributeName="transform" type="translate" dur="{T}s" repeatCount="indefinite" keyTimes="{";".join(f"{k:.2f}" for k in kt)};1" values="{";".join(f"{cx} {v:.0f}" for v in ys)};{cx} {H+40}"/></g>'
    save("stack", K(ph), svg(W, H, "The engineering stack, drawn as a five-floor building", ". ".join(f"{n}: {', '.join(it)}" for n, it, _ in FLOORS) + ". A load passes down through every floor.", frame(W, H, s), css))

# ---------- how I build: one bridge, five times ----------
STEPS = [("Start with", "the problem", "What has to cross?"), ("Design the", "structure", "Every load has a path."), ("Build it", "for real", "Something people can use."), ("Put a load", "on it", "Measure where it bends."), ("Strengthen,", "repeat", "Fix the weak member.")]
def method(ph):
    W, H = (480, 1010) if ph else (840, 490); m = 28 if ph else 38; s = f"<defs>{HALO}</defs>" + (lines(["Then I put", "a load on it."], m - 2, 78, 48, 52, w="800") if ph else text("Then I put a load on it.", m - 2, 98, 66, w="800"))
    css = "@keyframes sg{0%,100%{transform:scaleY(.25)}50%{transform:none}}.sg{animation:sg 4s ease-in-out infinite}@keyframes dq{to{stroke-dashoffset:-20}}.dq{stroke-dasharray:6 4;animation:dq 2s linear infinite}@keyframes ad{0%,30%{opacity:0}50%,100%{opacity:1}}.ad{animation:ad 4s infinite alternate}"
    cw = 153.5; w = 128 if not ph else 170; h = 34 if not ph else 40
    for i, (a, b, c) in enumerate(STEPS):
        x, y = (m, 218 + i * 160) if ph else (m + i * cw, 222); X = lambda t: x + t * w; n = 4
        bank = f'<path fill="#1B2A66" d="M{x-6} {y}h20v{52 if ph else 60}h-20zM{x+w-14} {y}h20v{52 if ph else 60}h-20z"/>'
        L_, R_ = x + 6, x + w - 6; sp = (R_ - L_) / n; sag = (lambda t: 4 * (12 if i == 3 else 0) * t * (1 - t)); B_ = [(L_ + k * sp, y + sag(k / n)) for k in range(n + 1)]; T_ = [(L_ + (k + .5) * sp, y - h + sag((k + .5) / n)) for k in range(n)]
        ln = lambda p, q, st: f'<path {st} d="M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}"/>'
        s += bank
        if i: 
            st = [None, 'stroke="#7FA0FF" stroke-width="1.8" class="dq"', f'stroke="{WHITE}" stroke-width="3.4"', "", f'stroke="{WHITE}" stroke-width="3.4"'][i]; o = ""
            seg = [(B_[k], B_[k+1], 1) for k in range(n)] + [(T_[k], T_[k+1], -1) for k in range(n-1)] + [(B_[k], T_[k], -1 if k < 2 else 1) for k in range(n)] + [(T_[k], B_[k+1], 1 if k < 2 else -1) for k in range(n)]
            for p, q, sg in seg: o += ln(p, q, st or f'stroke="{"#19D3FF" if sg > 0 else "#9A7BFF"}" stroke-width="3.8"')
            s += f'<g stroke-linecap="round">{o}</g>'
            if i == 4: s += "".join(ln(T_[k], (T_[k][0], y), f'class="ad" stroke="{CYAN}" stroke-width="3.4" stroke-linecap="round"') for k in range(n))
        mx = x + w / 2
        if i in (0, 3, 4): yy = y - (30 if i == 0 else h + 12 - (12 if i == 3 else 0)); s += f'<g transform="translate({mx} {yy:.0f})">{load(7 if ph else 8)}</g>'
        if i == 0: s += f'<path stroke="{CYAN}" stroke-width="2.4" fill="none" stroke-linecap="round" d="M{mx} {y-14}v34m-7-8l7 8 7-8"/>'
        if ph: tx = x + w + 30; s += lines([a, b], tx, y - 26, 26, 30, w="800") + text(c, tx, y + 34, 18.5, fill=SOFT)
        else: s += lines([a, b], x, y + 112, 21.5, 26, w="800") + lines({0: ["What has", "to cross?"], 1: ["Every load", "has a path."], 2: ["Something", "people can use."], 3: ["Measure where", "it bends."], 4: ["Fix the weak", "member."]}[i], x, y + 172, 16, 22, fill=SOFT)
    save("method", K(ph), svg(W, H, "How I build", "One bridge drawn five times. " + " ".join(f"{i+1}. {a} {b}: {c}" for i, (a, b, c) in enumerate(STEPS)), frame(W, H, s, "#070C22"), css))

# ---------- beyond code: a viaduct with one span still open ----------
YEARS = [("2021", ["Civil", "engineering,", "TCET Mumbai"]), ("2023", ["Growth and", "product ops,", "Team Innovation"]), ("2024", ["Product ops", "intern,", "Intervue"]), ("2025", ["7th in India,", "MeitY product", "hackathon"]), ("2026", ["AI at IIT", "Gandhinagar,", "founder of KNOT"])]
def journey(ph):
    W, H = (480, 1000) if ph else (840, 600); m = 28 if ph else 38; css = ""
    s = f'<defs>{HALO}<linearGradient id="g" x2="0" y2="1"><stop stop-color="{BLUE}"/><stop offset="1" stop-color="#12246B"/></linearGradient></defs>'
    s += lines(["From bridges", "to models."], m - 2, 78 if ph else 92, 50 if ph else 66, 54 if ph else 70, w="800")
    if ph:
        x = 74; y0 = 210; g = 138
        s += f'<path stroke="#5E78CC" stroke-width="3" d="M{x-22} {y0-20}V{y0+4*g+44}M{x+22} {y0-20}V{y0+4*g+44}"/>' + "".join(f'<path stroke="#33457E" stroke-width="2" d="M{x-22} {y0-20+k*30.8:.0f}L{x+22} {y0-20+(k+1)*30.8:.0f}M{x+22} {y0-20+k*30.8:.0f}L{x-22} {y0-20+(k+1)*30.8:.0f}"/>' for k in range(20))
        for i, (yr, t) in enumerate(YEARS): y = y0 + i * g; s += f'<path stroke="{WHITE}" stroke-width="7" stroke-linecap="round" d="M{x-34} {y}H{x+34}"/>' + text(yr, x + 62, y + 14, 42, w="800") + text(" ".join(t[:2]).replace("ops, ", "ops,"), x + 62, y + 46, 20, fill=SOFT) + text(t[2], x + 62, y + 72, 20, fill=SOFT)
        y = y0 + 4 * g + 44; s += f'<path stroke="{CYAN}" stroke-width="3" stroke-dasharray="7 7" d="M{x-22} {y}V{H}M{x+22} {y}V{H}"/>' + text("Next span: open", x + 62, y + 78, 24, fill=CYAN, w="600")
        s += f'<g>{load(8)}<animateMotion dur="8s" repeatCount="indefinite" path="M{x} {y0-20}V{y}" calcMode="spline" keyTimes="0;1" keySplines=".4 0 .3 1"/></g>'
    else:
        dk = 262; g = 146; x0 = 66; bot = 420; xs = [x0 + i * g for i in range(5)]
        for i, x in enumerate(xs):
            s += f'<path fill="url(#g)" d="M{x-11} {dk+8}h22l5 {bot-dk-8}h-32z"/>'
            if i < 4: s += f'<path fill="none" stroke="{BLUE}" stroke-width="7" d="M{x+9} {dk+96}C{x+14} {dk+14} {x+g-14} {dk+14} {x+g-9} {dk+96}"/>' + "".join(f'<path stroke="#6E8BFF" stroke-width="2" d="M{x+q} {dk+8}V{dk + 34 + abs(q-g/2)**2/72:.0f}"/>' for q in (24, 48, 73, 98, 122))
            yr, t = YEARS[i]; s += text(yr, x - 24, bot + 48, 34, w="800") + lines(t, x - 24, bot + 78, 16.5, 23, fill=SOFT)
        e = xs[-1] + 56; s += f'<path fill="#fff" d="M0 {dk}H{e}v9H0z"/><path stroke="{CYAN}" stroke-width="3" stroke-dasharray="8 7" d="M{e+6} {dk+4}H{W}"/>'
        # the crane, setting the next segment
        c = xs[-1]; css += "@keyframes hk{0%,100%{transform:translateY(-34px)}50%{transform:none}}#hk{animation:hk 7s ease-in-out infinite}@keyframes cb{0%,100%{transform:scaleY(.42)}50%{transform:none}}#cb{transform-origin:0 128px;animation:cb 7s ease-in-out infinite}"
        s += f'<g stroke="#AFC0F5" stroke-width="2.4" fill="none"><path d="M{c-7} {dk}V126M{c+7} {dk}V126M{c-52} 128H{W-14}M{c} 98L{c-52} 128M{c} 98L{W-14} 128M{c} 98V128"/>' + "".join(f'<path stroke-width="1.4" d="M{c-7} {dk-k*17}l14 -17M{c+7} {dk-k*17}l-14 -17"/>' for k in range(8)) + f'</g><path id="cb" stroke="{CYAN}" stroke-width="1.8" d="M{W-34} 128V226"/><g id="hk"><path fill="{CYAN}" d="M{W-60} 226h52v11h-52z"/></g>' + text("Next span: open", W - m + 14, bot - 96, 18, fill=CYAN, w="600", anchor="end")
        s += f'<g>{load(9)}<animateMotion dur="9s" repeatCount="indefinite" path="M-30 {dk-10}H{e-8}" calcMode="spline" keyTimes="0;1" keySplines=".4 0 .2 1"/></g>'
    save("journey", K(ph), svg(W, H, "From bridges to models", "A viaduct where every pier is a step. " + ". ".join(f"{y}: {' '.join(t)}" for y, t in YEARS) + ". A crane is setting the next span, which is still open.", frame(W, H, s), css))

# ---------- the ground ----------
def ground(ph):
    W, H = (480, 560) if ph else (840, 520); cx = 240 if ph else 600; gy = 262 if ph else 214; m = 28 if ph else 38
    css = "@keyframes bu{0%,18%{transform:scale(.1);opacity:0}26%{opacity:1}100%{transform:scale(1);opacity:0}}.bu{transform-origin:" + f"{cx}px {gy+34}px" + ";animation:bu 5s ease-out infinite}@keyframes dp{0%{transform:translateY(-260px)}20%,92%{transform:none;opacity:1}100%{transform:none;opacity:0}}#dp{animation:dp 5s cubic-bezier(.6,0,.9,.6) infinite}"
    s = f'<defs>{HALO}<linearGradient id="e" x2="0" y2="1"><stop stop-color="#13268A"/><stop offset="1" stop-color="{INK}"/></linearGradient><clipPath id="gr"><path d="M0 {gy}H{W}V{H}H0z"/></clipPath></defs><path fill="url(#e)" d="M0 {gy}H{W}V{H}H0z"/>'
    s += f'<g clip-path="url(#gr)" fill="none" stroke-width="2.4">' + "".join(f'<ellipse class="bu" style="animation-delay:{i*.45:.2f}s" cx="{cx}" cy="{gy+34+r*.5:.0f}" rx="{r}" ry="{r*.92:.0f}" stroke="{[CYAN, "#6E8BFF", VIOLET][i%3]}"/>' for i, r in enumerate((150, 210, 270, 330) if ph else (170, 240, 310, 390))) + "</g>"
    s += f'<g clip-path="url(#gr)" fill="none" stroke="#6E8BFF" stroke-width="1.4" opacity=".4">' + "".join(f'<ellipse cx="{cx}" cy="{gy+34+q*.5:.0f}" rx="{q}" ry="{q*.92:.0f}"/>' for q in ((80, 130, 180, 230) if ph else (90, 150, 210, 270, 330))) + "</g>"
    s += f'<path stroke="#fff" stroke-width="3" d="M0 {gy}H{W}"/><path fill="#fff" d="M{cx-12} {gy-(56 if ph else 90)}h24v{56 if ph else 90}h52v34h-128v-34h52z"/><g id="dp" ><g transform="translate({cx} {gy-(70 if ph else 104)})">{load(10 if ph else 13)}</g></g>'
    if ph: s += lines(["Bring me", "something heavy."], m - 2, 78, 48, 52, w="800")
    else: s += lines(["Bring me", "something heavy."], m - 3, 92, 62, 66, w="800")
    s += lines(["I build AI that shows its evidence,", "and says when it doesn’t know."], m, H - 62, 21 if ph else 24, 30 if ph else 33, w="600")
    save("ground", K(ph), svg(W, H, "Bring me something heavy", "A glowing load reaches the foundation and its pressure spreads into the ground. I build AI that shows its evidence, and says when it doesn't know.", frame(W, H, s), css))

def link(n, label, main=False):
    w = width(label, 21, "800") + 52; save("links/" + n, "", svg(round(w), 50, label, label, f'<rect width="{w:.0f}" height="50" fill="{BLUE if main else INK}"/><rect x="1.5" y="1.5" width="{w-3:.0f}" height="47" fill="none" stroke="{BLUE}" stroke-width="3"/>' + text(label, w / 2, 33, 21, w="800", anchor="middle")))

if __name__ == "__main__":
    want = sys.argv[1:]; go = lambda n: not want or n in want
    for ph in (0, 1):
        if go("hero"): hero(ph); hero(ph, True)
        for n, f in dict(rule=rule, knot=knot_cover, mirro=mirro, clause=clause, medrag=medrag, stack=stack, method=method, journey=journey, ground=ground).items():
            if go(n): f(ph)
    if go("links"): link("portfolio", "Break my bridge", True); link("linkedin", "LinkedIn"); link("github", "All repositories"); link("email", "Email")
