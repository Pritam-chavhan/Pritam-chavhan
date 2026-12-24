"""Draws every picture on the profile, in a wide and a phone version. Needs numpy.
Run: python3 scripts/draw.py [names]"""
import base64, math, os, sys
import numpy as np
from svgkit import text, lines, width, svg

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets")
COB, NAVY, YEL, WHITE, SOFT = "#1A4BD8", "#0A1A52", "#FFCC2E", "#FFFFFF", "#CFDCFF"
PURPLE, GREEN, RED, SKY = "#5B3DF5", "#0B6A57", "#B3213F", "#E1EAFF"
def mix(a, b, k): return "#" + "".join(f"{round(int(a[i:i+2],16)*(1-k)+int(b[i:i+2],16)*k):02x}" for i in (1, 3, 5))
def save(name, ph, W, H, title, desc, body, css="", bg=COB, still=False):
    p = os.path.join(OUT, name + ("-phone" if ph else "") + ("-still" if still else "") + ".svg"); os.makedirs(os.path.dirname(p), exist_ok=True)
    s = svg(W, H, title, desc, f'<defs><clipPath id="page"><rect width="{W}" height="{H}" rx="20"/></clipPath></defs><g clip-path="url(#page)"><rect width="{W}" height="{H}" fill="{bg}"/>{body}</g>', css)
    open(p, "w").write(s); print(os.path.relpath(p, OUT), len(s) // 1024, "KB")
def pic(name, x, y, w, h, extra=""):
    b = base64.b64encode(open(os.path.join(HERE, "shots", name), "rb").read()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMin slice" href="data:image/jpeg;base64,{b}" {extra}/>'
def pill(s, x, y, size, fill, ink, anchor="start"):
    w = width(s, size, "600") + size * 1.5; h = size * 1.9; x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    return f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" fill="{fill}"/>' + text(s, x + size * .75, y + h * .67, size, fill=ink, w="600")
def seal(x, y, r, fill, ink): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/><path fill="none" stroke="{ink}" stroke-width="{r*.24:.1f}" stroke-linecap="round" stroke-linejoin="round" d="M{x-r*.42:.1f} {y+r*.04:.1f}l{r*.3:.1f} {r*.32:.1f} {r*.56:.1f} {-r*.66:.1f}"/>'
def waves(W, y, H, a, b):
    d = lambda y, s: f"M{-s} {y}" + "".join("q20 -11 40 0t40 0" for _ in range(W // 80 + 3)) + f"V{H}H{-s}z"
    return f'<path class="wa" fill="{a}" d="{d(y, 80)}"/><path class="wb" fill="{b}" d="{d(y + 13, 120)}"/>'
WAVE = "@keyframes wa{to{transform:translateX(80px)}}.wa{animation:wa 7s linear infinite}.wb{animation:wa 5s linear infinite}"

# ---------- a truss, solved with the direct stiffness method ----------
def warren(n=6, h=1.15):
    N = [(i, 0) for i in range(n + 1)] + [(i + .5, h) for i in range(n)]; T = lambda i: n + 1 + i
    M = [(i, i + 1) for i in range(n)] + [(T(i), T(i + 1)) for i in range(n - 1)] + [(i, T(i)) for i in range(n)] + [(T(i), i + 1) for i in range(n)]
    return np.array(N, float), M
def solve(N, M, x):
    k = len(N); K = np.zeros((2 * k, 2 * k)); D = []
    for i, j in M:
        d = N[j] - N[i]; L = np.hypot(*d); c = d / L; D.append((c, L)); q = [2*i, 2*i+1, 2*j, 2*j+1]; v = np.r_[-c, c]; K[np.ix_(q, q)] += np.outer(v, v) / L
    n = int(max(p[0] for p in N if p[1] == 0)); f = np.zeros(2 * k)
    if x is not None and 0 < x < n: a = min(int(x), n - 1); f[2*a+1] -= 1 - (x - a); f[2*a+3] -= x - a
    free = [i for i in range(2 * k) if i not in (0, 1, 2*n+1)]; u = np.zeros(2 * k); u[free] = np.linalg.solve(K[np.ix_(free, free)], f[free]); u = u.reshape(-1, 2)
    return u, [float(c @ (u[j] - u[i]) / L) for (i, j), (c, L) in zip(M, D)]

def load(r): return f'<circle cy="{-r-3}" r="{r*2.5:.0f}" fill="url(#halo)"/><circle cy="{-r-3}" r="{r}" fill="{YEL}"/>'

STORY = [("Unread campus email", "KNOT", NAVY), ("A wall of sticky notes", "Mirro", NAVY), ("A dense building rulebook", "Clause Finder", NAVY), ("616 pages of guidelines", "MedRAG", NAVY)]

def bridge(x0, deck, pan, T, still, F=17, cross=.5, want_sag=False):
    """The bridge and its moving colours. The load is on the span between 3% and `cross` of each T seconds."""
    N, M = warren(); hgt = 1.0; fr = [solve(N, M, None)] + [solve(N, M, 6 * i / (F - 1)) for i in range(F)] + [solve(N, M, None)] * 2
    kt = [0] + [.10 + (cross - .10) * i / (F - 1) for i in range(F)] + [cross + .03, 1]; KT = ";".join(f"{t:.3f}" for t in kt); top = max(abs(q) for _, Q in fr for q in Q); k = .021
    P = lambda f, i: (x0 + (N[i][0] + fr[f][0][i][0] * k) * pan, deck - (N[i][1] * hgt + fr[f][0][i][1] * k) * pan); s = ""
    path = lambda f, m: "M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*P(f, M[m][0]), *P(f, M[m][1])); rest = "#A9C0FF"
    col = lambda q: rest if abs(q) < .04 * top else (YEL if q > 0 else WHITE); wd = lambda q: 3.2 + 6.3 * abs(q) / top
    for m in range(len(M)):
        if still: q = fr[9][1][m]; s += f'<path stroke="{col(q)}" stroke-width="{wd(q):.1f}" d="{path(9, m)}"/>'; continue
        a = lambda n, v: f'<animate attributeName="{n}" dur="{T}s" repeatCount="indefinite" keyTimes="{KT}" values="{";".join(v)}"/>'
        s += f'<path stroke="{rest}" stroke-width="3.2" d="{path(0, m)}">{a("d", [path(f, m) for f in range(len(fr))])}{a("stroke", [col(Q[m]) for _, Q in fr])}{a("stroke-width", [f"{wd(Q[m]):.1f}" for _, Q in fr])}</path>'
    J = lambda i, z: f'<animate attributeName="{"cx" if z == 0 else "cy"}" dur="{T}s" repeatCount="indefinite" keyTimes="{KT}" values="{";".join(f"{P(f, i)[z]:.1f}" for f in range(len(fr)))}"/>'
    joints = "".join(f'<circle cx="{P(0,i)[0]:.1f}" cy="{P(0,i)[1]:.1f}" r="5" fill="{COB}" stroke="#fff" stroke-width="2.4">{J(i, 0)}{J(i, 1)}</circle>' for i in range(len(N))) if not still else ""
    sag = [deck - np.interp(6 * i / (F - 1), range(7), [P(1 + i, j)[1] for j in range(7)]) for i in range(F)]
    if want_sag: return sag
    return f'<g stroke-linecap="round" fill="none">{s}</g>{joints}'

def hero(ph, still=False):
    W, H = (480, 960) if ph else (840, 560); C = 6.4; T = C * 4; m = 30 if ph else 44; css = WAVE
    s = f'<defs><radialGradient id="sun" cx="{.5 if ph else .82}" cy="{.52 if ph else .5}" r=".75"><stop stop-color="#3B73FF"/><stop offset="1" stop-color="{COB}" stop-opacity="0"/></radialGradient></defs><rect width="{W}" height="{H}" fill="url(#sun)"/>'
    s += f'<path stroke="#fff" stroke-opacity=".07" d="' + "".join(f"M{x} 0V{H}" for x in range(20, W, 40)) + "".join(f"M0 {y}H{W}" for y in range(20, H, 40)) + '"/>'
    if ph:
        s += lines(["Pritam", "Chavhan"], m - 4, 108, 104, 94, w="800") + lines(["Heavy problems go in.", "Working AI products come out."], m, 254, 28, 36, w="600") + lines(["AI engineer and product builder.", "Civil engineer by training. Studying", "at IIT Gandhinagar."], m, 334, 21, 28, fill=SOFT)
        x0, deck, pan = 36, 858, 66; wl = 904
    else:
        s += text("Pritam Chavhan", m - 3, 100, 84, w="800") + text("Heavy problems go in. Working AI products come out.", m, 144, 26.5, w="600") + text("AI engineer and product builder. Civil engineer by training. Studying at IIT Gandhinagar.", m, 176, 17, fill=SOFT)
        x0, deck, pan = 46, 440, 72; wl = 492
    x1 = x0 + 6 * pan; truckk = 0
    # the network: layers run left to right, or upwards on a phone
    lay = [3, 5, 5, 4, 1]; L = []
    for q, c in enumerate(lay):
        if ph: y = 736 - q * 62 - (6 if q == 4 else 0); L.append([(240 + (r - (c - 1) / 2) * (84 if c > 3 else 100), y) for r in range(c)])
        else: x = 566 + q * 53 + (4 if q == 4 else 0); L.append([(x, 346 + (r - (c - 1) / 2) * (46 if c > 3 else 54)) for r in range(c)])
    gate = (x1, deck); E = [[(gate, b) for b in L[0]]] + [[(a, b) for a in L[q] for b in L[q + 1]] for q in range(4)]
    ln = lambda a, b: f"M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}"
    s += '<path fill="none" stroke="#fff" stroke-opacity=".38" stroke-width="1.5" d="' + "".join(ln(*e) for es in E for e in es) + '"/>'
    go = 52  # percent of the cycle when the load reaches the network
    if not still:
        for q, es in enumerate(E):
            t = go + q * 4.2; css += f"@keyframes e{q}{{0%,{t:.1f}%{{stroke-dashoffset:1.02;opacity:1}}{t+6:.1f}%{{stroke-dashoffset:-1;opacity:1}}{t+6.1:.1f}%,100%{{stroke-dashoffset:-1;opacity:0}}}}.e{q}{{stroke-dasharray:1 3;stroke-dashoffset:1.02;animation:e{q} {C}s linear infinite}}"
            css += f"@keyframes n{q}{{0%,{t+2.6:.1f}%{{fill:{COB};transform:none}}{t+4.4:.1f}%{{fill:{YEL};transform:scale(1.35)}}{(97 if q == 4 else t+4.5):.1f}%{{fill:{YEL};transform:scale(1.35)}}{(99 if q == 4 else t+13):.1f}%,100%{{fill:{COB};transform:none}}}}.n{q}{{transform-box:fill-box;transform-origin:center;animation:n{q} {C}s infinite}}"
            s += f'<g fill="none" stroke="{YEL}" stroke-width="3" stroke-linecap="round">' + "".join(f'<path class="e{q}" pathLength="1" d="{ln(*e)}"/>' for e in es) + "</g>"
    for q, l in enumerate(L):
        for x, y in l: s += f'<circle class="n{q}" cx="{x:.0f}" cy="{y:.0f}" r="{(17 if ph else 16) if q == 4 else 8.5}" fill="{COB}" stroke="#fff" stroke-width="{3.4 if q == 4 else 2.6}"/>'
    # ground, water, piers
    s += waves(W, wl, H, "#2C5BEA", "#0F2F9E")
    pier = lambda x: f'<path fill="#C9D8FF" d="M{x-10} {deck+8}h20l7 {wl-deck+14}h-34z"/>'
    s += pier(x0) + pier(x1)
    s += f'<path stroke="#C9D8FF" stroke-width="9" d="M-4 {deck+3}H{x0}"/>'
    # the truck, cut off where it enters the gate
    sag = bridge(x0, deck, pan, C, still, want_sag=True); n = len(sag); lead = 34 * truckk
    ride = f'<animateTransform attributeName="transform" type="translate" dur="{C}s" repeatCount="indefinite" keyTimes="0;{";".join(f"{.10+.40*i/(n-1):.3f}" for i in range(n))};.501;1" values="-20 0;{";".join(f"{x0+6*pan*i/(n-1)+lead:.1f} {-v:.1f}" for i, v in enumerate(sag))};-60 0;-60 0"/>' if not still else ""
    css += f"@keyframes tg{{0%{{transform:translateX(-160px)}}10%{{transform:translateX({x0-40}px)}}46%{{transform:translateX({x1-(150 if ph else 44)}px);opacity:1}}51%,100%{{transform:translateX({x1-(140 if ph else 34)}px);opacity:0}}}}#tg{{animation:tg {C}s linear infinite}}"
    s += bridge(x0, deck, pan, C, still)
    tx = f'transform="translate({x0+3.6*pan:.0f} 12)"' if still else 'transform="translate(-200 0)"' if False else ""
    s += f'<radialGradient id="halo"><stop stop-color="{YEL}" stop-opacity=".7"/><stop offset="1" stop-color="{YEL}" stop-opacity="0"/></radialGradient><g transform="translate(0 {deck})"><g {tx}>{ride}{load(13 if ph else 14)}</g></g>'
    # problems over the truck, products over the last node
    ox, oy = L[4][0]; fs, ps = (21, 30) if ph else (18.5, 29); ty = deck - pan * 1.15 - (62 if ph else 58)
    tags = outs = ""
    for i, (a, b, c) in enumerate(STORY):
        on = "" if i or not still else 'style="opacity:1"'
        css += f"@keyframes t{i}{{0%,{i*25}%{{opacity:0}}{i*25+.01}%,{i*25+24.9}%{{opacity:1}}{i*25+25 if i < 3 else 100}%,100%{{opacity:{0 if i < 3 else 1}}}}}.t{i}{{opacity:{0 if i else 1};animation:t{i} {T}s linear infinite}}"
        w = width(a, fs, "600") + fs * 1.5; tags += f'<g class="t{i}">{pill(a, 0, ty, fs, WHITE, NAVY)}<path fill="#fff" d="M30 {ty+fs*1.9-2:.0f}h18l-9 12z"/></g>'
        o = pill(b, ox if ph else W - 30, oy - (92 if ph else 142), ps, c, WHITE, "middle" if ph else "end"); w = width(b, ps, "600") + ps * 1.5; X = ox - w / 2 if ph else W - 30 - w; h = ps * 1.9
        outs += f'<g class="t{i}"><rect x="{X-4:.1f}" y="{oy-(96 if ph else 146)}" width="{w+8:.1f}" height="{h+8:.1f}" rx="{h/2+4:.1f}" fill="#fff"/>{o}<path fill="#fff" d="M{ox-10:.0f} {oy-(96 if ph else 146)+h+7:.0f}h20l-10 {13 if ph else 48}z"/></g>'
    css += f"@keyframes po{{0%,{go+20}%{{transform:scale(0)}}{go+25}%{{transform:scale(1.12)}}{go+28}%,97%{{transform:scale(1)}}100%{{transform:scale(0)}}}}#po{{transform-origin:{ox:.0f}px {oy-16:.0f}px;animation:po {C}s ease-out infinite}}"
    s += f'<g id="tg" {f"transform=\"translate({x0+1.6*pan:.0f} 0)\"" if still else ""}>{tags}</g><g id="po">{outs}</g>'
    if still: css = ""; css = WAVE + "".join(f".t{i}{{opacity:{0 if i else 1}}}" for i in range(4))
    s += text("The forces are solved, not drawn: yellow is pulled, white is pushed.", m, H - (18 if ph else 22), 13.6 if ph else 15.5, fill="#B9CBFF")
    save("hero", ph, W, H, "Pritam Chavhan", "Heavy problems go in, working AI products come out. A load, labelled with a problem, travels across a truss bridge whose members change colour with the real forces in them. It reaches the far side, a signal runs through a neural network, and a product pops out: unread campus email becomes KNOT, a wall of sticky notes becomes Mirro, a dense building rulebook becomes Clause Finder, and 616 pages of guidelines become MedRAG.", s, css, still=still)



# ---------- case-study cards: one layout, real screens, results to scale ----------
PAPER, TINT, MUTE, LINE_ = "#F8FAFF", "#E3EBFF", "#4B5B8C", "#C9D5F5"
def card(name, kind, title, claim, pclaim, stats, visual, desc, ph, vh, H=420):
    W = 480 if ph else 840; m = 30 if ph else 40; css = ""
    if ph: H = 0
    y = 58; zt = min(50 if ph else 48, 48 * (410 if ph else 350) / width(title, 48, "800")); rows = pclaim if ph else claim; zc, lc = (25, 33) if ph else (22.5, 30)
    s = text(kind, m, y, 19 if ph else 16.5, fill=COB, w="600") + text(title, m - 2, y + (58 if ph else 54), zt, fill=NAVY, w="800") + lines(rows, m, y + (104 if ph else 96), zc, lc, fill=NAVY)
    yb = y + (104 if ph else 96) + (len(rows) - 1) * lc
    if ph: vy = yb + 34; v, css = visual(m, vy, W - 2 * m, vh, ph); sy = vy + vh + 66; H = sy + 58 + (0 if max(len(l) for _, l in stats) < 2 else 24)
    else: v, css = visual(424, 0, 416, H, ph); sy = H - 74
    x = m
    for n, lab in stats:
        s += text(n, x - 1, sy, 40 if ph else 36, fill=COB, w="800") + lines(lab, x, sy + (28 if ph else 25), 17 if ph else 14.8, 22 if ph else 19, fill=MUTE)
        x += (W - 2 * m) / len(stats) if ph else max([width(n, 36, "800")] + [width(l, 14.8) for l in lab]) + 30
    save(name, ph, W, H, title, desc, v + s, css, PAPER)

def framed(i, name, x, y, w, h, r_=12, crop=None): return f'<clipPath id="fr{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r_}"/></clipPath><rect x="{x-1}" y="{y-1}" width="{w+2}" height="{h+2}" rx="{r_+1}" fill="{LINE_}"/><g clip-path="url(#fr{i})">{pic(name, *(crop or (x, y, w, h)))}</g>'

def v_knot(x, y, w, h, ph):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{TINT}"/>' if not ph else f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{TINT}"/>'
    s += f'<clipPath id="kv"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{16 if ph else 0}"/></clipPath><g clip-path="url(#kv)">'; pw = 122 if ph else 116
    for i, (k, dy) in enumerate(((1, 60), (2, 30), (4, 60))): px = x + (w - 3 * pw - 28) / 2 + i * (pw + 14); s += f'<rect x="{px-4}" y="{y+dy-4}" width="{pw+8}" height="{pw*2.16+8:.0f}" rx="19" fill="{NAVY}"/>' + framed(i, f"knot{k}.jpg", px, y + dy, pw, round(pw * 2.16), 15)
    return s + "</g>", ""

FROM = [(218, 134), (518, 146), (76, 166), (665, 168), (370, 172), (244, 260), (538, 270), (96, 290), (678, 294), (388, 296)]
TO = [(94, 276), (95, 384), (95, 170), (470, 168), (284, 169), (96, 492), (660, 276), (660, 169), (284, 278), (284, 384)]
THEMES = [(74, 135, 163, 470), (263, 135, 162, 362), (452, 135, 162, 149), (639, 135, 162, 256)]
def v_mirro(x, y, w, h, ph):  # the same ten notes, cut from one real board, move to where the AI put them
    k = (w if ph else 396) / 852; X, Y = (x, y) if ph else (424, 46); css = "@keyframes th{0%,26%{opacity:0}34%,90%{opacity:1}96%,100%{opacity:0}}.th{animation:th 12s infinite}"
    s = f'<g transform="translate({X} {Y}) scale({k:.4f})"><rect x="-3" y="-3" width="858" height="702" rx="26" fill="{LINE_}"/><clipPath id="m"><rect width="852" height="696" rx="24"/></clipPath><g clip-path="url(#m)">{pic("board.jpg", 0, 0, 852, 696)}'
    s += "".join(pic(f"theme{i}.jpg", *q, 'class="th"') for i, q in enumerate(THEMES))
    for i, ((a, b), (c, d)) in enumerate(zip(FROM, TO)):
        t = 24 + i * .9; css += f"@keyframes n{i}{{0%,{t:.1f}%{{transform:translate({a-c}px,{b-d}px);animation-timing-function:cubic-bezier(.5,0,.1,1)}}{t+8:.1f}%,90%{{transform:none;animation-timing-function:ease-in-out}}96%,100%{{transform:translate({a-c}px,{b-d}px)}}}}#n{i}{{animation:n{i} 12s infinite}}"
        s += f'<g id="n{i}">{pic(f"note{i}.jpg", c, d, 120, 94)}</g>'
    return s + "</g></g>", css

def v_clause(x, y, w, h, ph):  # a real answer from the live app, with the checked quote marked
    k = w / 820 if ph else .56; X, Y, W_, H_ = (x, y, w, h) if ph else (424, 46, 459, 291); s = framed(0, "clause.jpg", X, Y, W_ if ph else 456, H_, 12, (X, Y, round(820 * k), round(520 * k)))
    css = "@keyframes hl{0%,14%{transform:scaleX(0)}34%,94%{transform:none;opacity:.9}100%{transform:none;opacity:0}}#hl{transform-box:fill-box;transform-origin:0 0;animation:hl 8s ease-in-out infinite}"
    return s + f'<rect id="hl" x="{X+44*k:.1f}" y="{Y+306*k:.1f}" width="{572*k:.1f}" height="{36*k:.1f}" fill="{YEL}" opacity=".9" style="mix-blend-mode:multiply"/>', css

def v_medrag(x, y, w, h, ph):
    cx, cy, k = (x + w / 2, y + h / 2, 7.4) if ph else (640, 210, 7.4); GA = math.pi * (3 - 5 ** .5); pt = lambda i: (cx + k * math.sqrt(i) * math.cos(i * GA), cy + k * math.sqrt(i) * math.sin(i * GA))
    s = "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{2.1 + i/616*.9:.1f}" fill="{"#8FA9F5" if i <= 478 else "#B9C8F2"}"/>' for i in range(1, 617) for a, b in [pt(i)])
    css = "@keyframes q{0%{opacity:0}3%,30%{opacity:1}33.3%,100%{opacity:0}}.q{opacity:0;animation:q 18s infinite both}@keyframes dr{0%,12%{stroke-dashoffset:1}28%,100%{stroke-dashoffset:0}}.dr{stroke-dasharray:1;animation:dr 6s infinite}@media (prefers-reduced-motion:reduce){.q1{opacity:1}}"
    for j, (qn, ps, a) in enumerate([("What is the malaria vaccine schedule?", [15, 154, 155, 156], "Pages 15 and 154 to 156"), ("How is malaria diagnosed?", [164, 166], "Pages 164 and 166"), ("When should ARNI be used?", [512], "Heart failure guideline, page 34")]):
        s += f'<g class="q q{j+1}" style="animation-delay:{-18+j*6}s">' + "".join(f'<path class="dr" pathLength="1" stroke="{COB}" stroke-width="2.4" d="M{cx} {cy}L{pt(p)[0]:.0f} {pt(p)[1]:.0f}"/><circle cx="{pt(p)[0]:.1f}" cy="{pt(p)[1]:.1f}" r="13" fill="{YEL}"/>{text(str(p if p < 479 else p - 478), pt(p)[0], pt(p)[1] + 4.2, 12, fill=NAVY, w="800", anchor="middle")}' for p in ps)
        bw = 330; by = (cy + 7.4 * 25 + 14) if ph else 0; z = 16.5
        if ph: s += text(qn, cx, by + 12, 18.5, fill=NAVY, w="600", anchor="middle") + text(a, cx, by + 38, 18.5, fill=COB, w="600", anchor="middle")
        s += "</g>"
    return s + f'<circle cx="{cx}" cy="{cy}" r="5" fill="{COB}"/>', css

GROW = "@keyframes gr{0%{transform:scaleX(0)}16%,100%{transform:none}}.gr{transform-box:fill-box;transform-origin:0 0;animation:gr 10s cubic-bezier(.2,.7,.2,1) infinite}"
def bars(title, rows, foot):
    def v(x, y, w, h, ph):
        X, W_ = (x, w) if ph else (440, 360); Y = y + (6 if ph else 58); s = text(title, X, Y + 10, 18 if ph else 16.5, fill=NAVY, w="600"); top = max(v_ for _, v_, _, _ in rows); st = 78 if ph else 82
        for i, (l, v_, lab, hot) in enumerate(rows):
            Yb = Y + 34 + i * st; bw = v_ / top * W_; s += text(l, X, Yb + 14, 17.5 if ph else 16, fill=NAVY if hot else MUTE, w="600" if hot else "400") + f'<rect x="{X}" y="{Yb+24}" width="{W_}" height="30" rx="4" fill="{TINT}"/><rect class="gr" x="{X}" y="{Yb+24}" width="{bw:.1f}" height="30" rx="4" fill="{YEL if hot else COB if i == 0 else "#7C98EE"}"/>'
            ins = bw > width(lab, 19, "800") + 26; s += text(lab, X + bw + (-12 if ins else 12), Yb + 46, 19, fill=WHITE if ins and not hot else NAVY, w="800", anchor="end" if ins else "start")
        return s + (lines(foot, X, Y + 34 + len(rows) * st + 14, 16.5 if ph else 14.8, 21, fill=MUTE)), GROW
    return v

def v_kalpa(x, y, w, h, ph):
    X, W_ = (x, w) if ph else (440, 360); Y = y + (6 if ph else 58); s = text("Why the gap: 57,738 fewer tests than planned", X, Y + 10, 18 if ph else 16.5, fill=NAVY, w="600"); a = W_ * .74
    s += f'<rect class="gr" x="{X}" y="{Y+34}" width="{a-2:.0f}" height="74" rx="4" fill="{COB}"/><rect class="gr" x="{X+a:.0f}" y="{Y+34}" width="{W_-a:.0f}" height="74" rx="4" fill="{YEL}"/>' + text("74%", X + 16, Y + 84, 36, w="800") + text("26%", X + a + 14, Y + 82, 27, fill=NAVY, w="800")
    s += lines(["The plan asked for more than", "even the healthy cities delivered"], X, Y + 136, 16.5 if ph else 15, 21, fill=NAVY) + lines(["Two cities stopped", "winning new patients"] if not ph else ["Two cities lost", "new patients"], X + W_, Y + 136, 16.5 if ph else 15, 21, fill=NAVY, anchor="end") if ph else lines(["The plan asked for more", "than healthy cities delivered"], X, Y + 134, 15, 20, fill=NAVY) + lines(["Two cities lost", "new patients"], X + W_, Y + 134, 15, 20, fill=NAVY, anchor="end")
    Y2 = Y + 200; s += text("New patients, change on last year", X, Y2, 17.5 if ph else 16, fill=NAVY, w="600"); mid = X + W_ * .6
    for i, (n, v_, lab) in enumerate((("Jaipur", -34, "-34%"), ("Chennai", -27, "-27%"), ("Other four cities", 17, "+15 to 19%"))):
        yy = Y2 + 16 + i * 30; bw = abs(v_) * W_ * .0088; s += f'<rect x="{mid - bw if v_ < 0 else mid:.0f}" y="{yy}" width="{bw:.0f}" height="22" rx="3" fill="{YEL if v_ < 0 else "#7C98EE"}"/>' + text(n, X, yy + 17, 16 if ph else 15, fill=MUTE) + text(lab, mid + (8 if v_ < 0 else bw + 8), yy + 17, 15.5, fill=NAVY, w="600")
    return s, GROW

def cards(ph):
    card("knot", "Founder. Live at IIT Gandhinagar", "KNOT", ["AI reads the campus inbox,", "publishes the events it’s sure", "of, and sends the rest to", "a person."], ["AI reads the campus inbox, publishes", "the events it’s sure of, and sends", "the rest to a person."], [("Live", ["used by students", "on campus"]), ("Solo", ["problem, PRD,", "design and build"])], v_knot, "KNOT, live at IIT Gandhinagar. Three real screens of the app with example people and events.", ph, 330)
    card("mirro", "Full-stack build. Live demo", "Mirro", ["A real-time whiteboard. Many", "people edit at once, even", "offline, and AI groups the", "notes into themes."], ["A real-time whiteboard. Many people", "edit at once, even offline, and AI", "groups the notes into themes."], [("0.6 s", ["to open a board of", "2,000 objects, warm"]), ("2", ["live servers", "kept in sync"])], v_mirro, "Mirro. On a real board, ten scattered sticky notes move into the four themes the AI chose.", ph, 344)
    card("clause-finder", "AI search. Live prototype", "Clause Finder", ["Plain answers from Gujarat’s", "building rules. If a quote isn’t", "in the law word for word, you", "don’t see the answer."], ["Plain answers from Gujarat’s building", "rules. If a quote isn’t in the law word", "for word, you don’t see the answer."], [("63% to 84%", ["right clause in the top five,", "19 held-out questions"])], v_clause, "Clause Finder. A real answer from the live app, with the checked quote from clause 6.7.3 highlighted.", ph, 266)
    card("medrag", "Retrieval pipeline. Command line", "MedRAG", ["Searches 616 pages of WHO", "and heart-failure guidelines,", "then cites the page, or says", "the evidence isn’t there."], ["Searches 616 pages of WHO and", "heart-failure guidelines, then cites the", "page, or says the evidence isn’t there."], [("13 of 13", ["test questions had a right", "page in the top five"])], v_medrag, "MedRAG. 616 dots, one per guideline page. Lines reach out to the pages that answer each question.", ph, 474)
    card("bank-triage", "Team project. I owned product and field tests", "Bank support triage", ["Sends each customer message", "to the right desk, or to a", "person when it isn’t sure."], ["Sends each customer message to the", "right desk, or to a person when it", "isn’t sure."], [("0 of 240", ["fraud messages", "missed"]), ("77%", ["routed without", "a person"])], bars("Cost per 1,000 messages", [("Bank’s keyword rules", 59593, "Rs 59,593", 0), ("Everything read by people", 12000, "Rs 12,000", 0), ("Our system", 3201, "Rs 3,201", 1)], ["3,380 unseen messages, scored once"]), "Bank support triage. Cost per 1,000 messages: keyword rules Rs 59,593, all human Rs 12,000, our system Rs 3,201. 0 of 240 fraud messages missed.", ph, 320)
    card("hotel-oversell", "Team project. I built the cost rule and models", "Hotel overselling", ["How many extra rooms can a", "hotel sell without turning a", "guest away?"], ["How many extra rooms can a hotel", "sell without turning a guest away?"], [("35%", ["cheaper than", "a flat rule"]), ("6.8", ["guests moved per 1,000,", "limit is 10"])], bars("Cost over 486 hotel nights", [("Sell no extra rooms", 4830633, "EUR 4.83 million", 0), ("Flat rule", 2017456, "EUR 2.02 million", 0), ("Our model", 1316070, "EUR 1.32 million", 1)], ["Tested on 2017 bookings it had never seen"]), "Hotel overselling. Cost over 486 hotel nights: no extra rooms EUR 4.83 million, flat rule 2.02 million, our model 1.32 million.", ph, 320)
    card("kalpa-health", "Team project. I led the business analysis", "Kalpa Health", ["Bookings grew 5% against an", "18% plan. We found why, and", "what to fix first."], ["Bookings grew 5% against an 18%", "plan. We found why, and what to", "fix first."], [("568,007", ["bookings", "analysed"]), ("6 cities", ["36 city-months,", "all below plan"])], v_kalpa, "Kalpa Health. Of a gap of 57,738 tests, 74% came from a plan above what healthy cities delivered, and 26% from two cities, Chennai and Jaipur, losing new patients.", ph, 330)

def button(n, label, main=False):
    w = width(label, 21, "600") + 48; p = os.path.join(OUT, "links", n + ".svg"); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(svg(round(w), 50, label, label, f'<rect x="1.5" y="1.5" width="{w-3:.0f}" height="47" rx="10" fill="{YEL if main else COB}"/>' + text(label, w / 2, 32.5, 21, fill=NAVY if main else WHITE, w="600", anchor="middle")))

if __name__ == "__main__":
    want = sys.argv[1:]; go = lambda n: not want or n in want
    for ph in (0, 1):
        if go("hero"): hero(ph); hero(ph, True)
        if go("cards"): cards(ph)
    if go("links"): button("portfolio", "Portfolio", True); button("linkedin", "LinkedIn"); button("email", "Email")
