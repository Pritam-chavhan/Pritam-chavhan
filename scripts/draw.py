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

def truck(crate=YEL, k=1.0):  # stands on y = 0, front to the right, 74 wide
    return (f'<g transform="scale({k})"><rect x="-76" y="-13" width="76" height="6" rx="2" fill="{NAVY}"/><rect x="-75" y="-45" width="48" height="33" rx="4" fill="{crate}"/><path stroke="{NAVY}" stroke-opacity=".25" stroke-width="3" d="M-63 -45v33M-51 -45v33M-39 -45v33"/>'
            f'<path fill="#fff" d="M-24 -11v-27a4 4 0 0 1 4-4h9a4 4 0 0 1 3.6 2.2L-1 -26V-11z"/><path fill="{COB}" d="M-15 -37h5l5 11h-10z"/><circle cx="-62" cy="-6" r="6.5" fill="{NAVY}"/><circle cx="-62" cy="-6" r="2.4" fill="#fff"/><circle cx="-12" cy="-6" r="6.5" fill="{NAVY}"/><circle cx="-12" cy="-6" r="2.4" fill="#fff"/></g>')

STORY = [("Unread campus email", "KNOT", PURPLE), ("A wall of sticky notes", "Mirro", "#F0487F"), ("A dense building rulebook", "Clause Finder", GREEN), ("616 pages of guidelines", "MedRAG", RED)]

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
    W, H = (480, 984) if ph else (840, 610); C = 6.4; T = C * 4; m = 30 if ph else 44; css = WAVE
    s = f'<defs><radialGradient id="sun" cx="{.5 if ph else .82}" cy="{.52 if ph else .5}" r=".75"><stop stop-color="#3B73FF"/><stop offset="1" stop-color="{COB}" stop-opacity="0"/></radialGradient></defs><rect width="{W}" height="{H}" fill="url(#sun)"/>'
    s += f'<path stroke="#fff" stroke-opacity=".07" d="' + "".join(f"M{x} 0V{H}" for x in range(20, W, 40)) + "".join(f"M0 {y}H{W}" for y in range(20, H, 40)) + '"/>'
    if ph:
        s += lines(["Pritam", "Chavhan"], m - 4, 108, 104, 94, w="800") + lines(["Heavy problems go in.", "Working AI products come out."], m, 254, 28, 36, w="600") + lines(["Civil engineer by training, now an", "AI engineer and product builder,", "studying at IIT Gandhinagar."], m, 334, 21, 28, fill=SOFT)
        x0, deck, pan = 26, 882, 60; wl = 928
    else:
        s += text("Pritam Chavhan", m - 4, 112, 98, w="800") + text("Heavy problems go in. Working AI products come out.", m, 164, 29.5, w="600") + text("Civil engineer by training, now an AI engineer and product builder. Studying at IIT Gandhinagar.", m, 200, 17.4, fill=SOFT)
        x0, deck, pan = 46, 478, 66; wl = 538
    x1 = x0 + 6 * pan; truckk = 1.02 if ph else 1.12
    # the network: layers run left to right, or upwards on a phone
    lay = [3, 5, 5, 4, 1]; L = []
    for q, c in enumerate(lay):
        if ph: y = 760 - q * 62 - (6 if q == 4 else 0); L.append([(240 + (r - (c - 1) / 2) * (84 if c > 3 else 100), y) for r in range(c)])
        else: x = 566 + q * 53 + (4 if q == 4 else 0); L.append([(x, 372 + (r - (c - 1) / 2) * (49 if c > 3 else 56)) for r in range(c)])
    gate = (x1 + 34, deck - 58) if not ph else (x1 + 16, deck - 66); E = [[(gate, b) for b in L[0]]] + [[(a, b) for a in L[q] for b in L[q + 1]] for q in range(4)]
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
    ride = f'<animateTransform attributeName="transform" type="translate" dur="{C}s" repeatCount="indefinite" keyTimes="0;{";".join(f"{.10+.40*i/(n-1):.3f}" for i in range(n))};.6;1" values="-20 0;{";".join(f"{x0+6*pan*i/(n-1)+lead:.1f} {-v:.1f}" for i, v in enumerate(sag))};{x1+lead+90:.0f} 0;{x1+lead+90:.0f} 0"/>' if not still else ""
    css += f"@keyframes tg{{0%{{transform:translateX(-160px)}}10%{{transform:translateX({x0-46}px)}}46%{{transform:translateX({x1-(130 if ph else 90)}px);opacity:1}}51%,100%{{transform:translateX({x1-(110 if ph else 50)}px);opacity:0}}}}#tg{{animation:tg {C}s linear infinite}}"
    s += bridge(x0, deck, pan, C, still)
    tx = f'transform="translate({x0+3.6*pan:.0f} 12)"' if still else 'transform="translate(-200 0)"' if False else ""
    s += f'<clipPath id="in"><path d="M-200 0H{x1+22}V{H}H-200z"/></clipPath><g clip-path="url(#in)"><g transform="translate(0 {deck-3})"><g {tx}>{ride}{truck(k=truckk)}</g></g></g>'
    gx, gy = x1 + 4, deck + 8
    s += f'<path fill="#fff" d="M{gx} {gy}v-52a34 34 0 0 1 68 0v52z"/><path fill="{NAVY}" d="M{gx+11} {gy}v-50a23 23 0 0 1 46 0v50z"/>' if not ph else f'<path fill="#fff" d="M{gx} {gy}v-56a32 32 0 0 1 64 0v56z"/><path fill="{NAVY}" d="M{gx+11} {gy}v-54a21 21 0 0 1 42 0v54z"/>'
    s += f'<path fill="#C9D8FF" d="M{gx-4} {gy}H{W+10 if ph else gx+72}v14H{gx-4}z"/>' + (f'<path fill="#C9D8FF" d="M{gx+50} {gy+14}h20l6 {wl-deck}h-32z"/>' if not ph else "")
    # problems over the truck, products over the last node
    ox, oy = L[4][0]; fs, ps = (21, 30) if ph else (18.5, 29); ty = deck - pan * 1.0 * 1.15 - (68 if ph else 62)
    tags = outs = ""
    for i, (a, b, c) in enumerate(STORY):
        on = "" if i or not still else 'style="opacity:1"'
        css += f"@keyframes t{i}{{0%,{i*25}%{{opacity:0}}{i*25+.01}%,{i*25+24.9}%{{opacity:1}}{i*25+25 if i < 3 else 100}%,100%{{opacity:{0 if i < 3 else 1}}}}}.t{i}{{opacity:{0 if i else 1};animation:t{i} {T}s linear infinite}}"
        w = width(a, fs, "600") + fs * 1.5; tags += f'<g class="t{i}">{pill(a, 0, ty, fs, WHITE, NAVY)}<path fill="#fff" d="M30 {ty+fs*1.9-2:.0f}h18l-9 12z"/></g>'
        o = pill(b, ox if ph else W - 30, oy - (92 if ph else 150), ps, c, WHITE, "middle" if ph else "end"); w = width(b, ps, "600") + ps * 1.5; X = ox - w / 2 if ph else W - 30 - w; h = ps * 1.9
        outs += f'<g class="t{i}"><rect x="{X-4:.1f}" y="{oy-(96 if ph else 154)}" width="{w+8:.1f}" height="{h+8:.1f}" rx="{h/2+4:.1f}" fill="#fff"/>{o}<path fill="#fff" d="M{ox-10:.0f} {oy-(96 if ph else 154)+h+7:.0f}h20l-10 {13 if ph else 56}z"/></g>'
    css += f"@keyframes po{{0%,{go+20}%{{transform:scale(0)}}{go+25}%{{transform:scale(1.12)}}{go+28}%,97%{{transform:scale(1)}}100%{{transform:scale(0)}}}}#po{{transform-origin:{ox:.0f}px {oy-16:.0f}px;animation:po {C}s ease-out infinite}}"
    s += f'<g id="tg" {f"transform=\"translate({x0+1.6*pan:.0f} 0)\"" if still else ""}>{tags}</g><g id="po">{outs}</g>'
    if still: css = ""; css = WAVE + "".join(f".t{i}{{opacity:{0 if i else 1}}}" for i in range(4))
    s += text("The forces are solved, not drawn: yellow is pulled, white is pushed.", m, H - (18 if ph else 22), 13.6 if ph else 15.5, fill="#B9CBFF")
    save("hero", ph, W, H, "Pritam Chavhan", "Heavy problems go in, working AI products come out. A truck carries a problem across a truss bridge whose members change colour with the real forces in them. It drives into a gate, a signal runs through a neural network, and a product pops out: unread campus email becomes KNOT, a wall of sticky notes becomes Mirro, a dense building rulebook becomes Clause Finder, and 616 pages of guidelines become MedRAG.", s, css, still=still)


# ---------- KNOT ----------
def trefoil(cx, cy, R, dark, lo, hi):
    at = lambda t: (math.sin(t) + 2 * math.sin(2 * t), math.cos(t) - 2 * math.cos(2 * t), -math.sin(3 * t)); w = R * .7
    P = lambda t0, t1, n: "M" + "L".join(f"{at(t)[0]*R:.1f} {-at(t)[1]*R:.1f}" for t in np.linspace(t0, t1, n))
    rope = lambda d, cap: f'<path stroke="{dark}" stroke-width="{w*1.5:.1f}" d="{d}"/><path stroke="{lo}" stroke-width="{w:.1f}" stroke-linecap="{cap}" d="{d}"/><path stroke="{hi}" stroke-width="{w*.3:.1f}" stroke-linecap="{cap}" transform="translate({-w*.13:.1f} {-w*.15:.1f})" d="{d}"/>'
    over = "".join(rope(P(math.pi / 2 + k * 2 * math.pi / 3 - .3, math.pi / 2 + k * 2 * math.pi / 3 + .3, 14), "butt") for k in range(3))  # the three places the rope passes on top
    return f'<g transform="translate({cx:.0f} {cy:.0f})"><g id="kn" fill="none" stroke-linejoin="round">{rope(P(0, 2 * math.pi, 120) + "z", "round")}{over}</g></g>'
KN = "@keyframes kn{to{transform:rotate(120deg)}}#kn{animation:kn 9s linear infinite}"
def knot(ph):
    W, H = (480, 840) if ph else (840, 600); m = 30 if ph else 44; z = 132 if ph else 150; by = 138 if ph else 156
    kw = width("KN", z, "800"); R = z * .118; cx = m - 6 + kw + R * 2.75; s = f'<circle cx="{W*.78:.0f}" cy="{H*.7:.0f}" r="{300 if ph else 330}" fill="#7257FF"/>'
    s += text("KN", m - 8, by, z, w="800") + trefoil(cx, by - z * .33, R, PURPLE, "#FFB000", "#FFE27A") + text("T", cx + R * 2.55, by, z, w="800")
    y = by + (58 if ph else 62); s += lines(["Event emails went unread.", "So I made AI read them."], m, y, 31 if ph else 30, 39 if ph else 40, w="800")
    s += lines(["It finds the events, asks a person when", "unsure, and shows who’s going."] if ph else ["It finds the events, asks a person", "when it isn’t sure, and shows", "students who’s going."], m, y + (80 if ph else 84), 21, 29, fill="#E2DAFF")
    s += pill("Live at IIT Gandhinagar", m, y + (128 if ph else 172), 19 if ph else 19, YEL, NAVY)
    if not ph: s += lines(["Founded, designed and coded by me"], m, y + 236, 17, 24, fill="#E2DAFF")
    ps = [(1, 34, 440, 196), (2, 250, 404, 196)] if ph else [(1, 474, 190, 168), (2, 660, 62, 168)]; css = KN + "@keyframes ri{50%{transform:translateY(-10px)}}.ri{animation:ri 7s ease-in-out infinite}@keyframes ml{0%{opacity:0;transform:none}12%,70%{opacity:1}100%{opacity:0;transform:translate(var(--x),var(--y)) scale(.45) rotate(24deg)}}.ml{transform-box:fill-box;transform-origin:center;opacity:0;animation:ml 4.5s cubic-bezier(.5,0,.7,1) infinite}"
    for i, (k, x, y_, w) in enumerate(ps): h = round(w * 2.16); s += f'<clipPath id="p{i}"><rect x="{x}" y="{y_}" width="{w}" height="{h}" rx="22"/></clipPath><g class="ri" style="animation-delay:-{i*3}s"><rect x="{x-7}" y="{y_-7}" width="{w+14}" height="{h+14}" rx="28" fill="{NAVY}"/><g clip-path="url(#p{i})">{pic(f"knot{k}.jpg", x, y_, w, h)}</g></g>'
    tx, ty = (132, 520) if ph else (546, 250)
    for i, (x, y_) in enumerate([(20, 404), (440, 388), (220, 412), (460, 520)] if ph else [(452, 60), (600, 40), (446, 420), (540, 110), (440, 520)]): s += f'<g class="ml" style="--x:{tx-x}px;--y:{ty-y_}px;animation-delay:{i*.9-5:.1f}s"><g transform="translate({x} {y_}) rotate(-10)"><rect x="-21" y="-14" width="42" height="29" rx="4" fill="{YEL}"/><path fill="none" stroke="{NAVY}" stroke-width="3" stroke-linejoin="round" d="M-19 -12l19 15 19-15"/></g></g>'
    save("knot", ph, W, H, "KNOT", "Event emails went unread, so I made AI read them. Live at IIT Gandhinagar. Envelopes fly into the app's real screens, which show example people and events. The O of KNOT is a turning trefoil knot.", s, css, PURPLE)

# ---------- Mirro ----------
FROM = [(218, 134), (518, 146), (76, 166), (665, 168), (370, 172), (244, 260), (538, 270), (96, 290), (678, 294), (388, 296)]
TO = [(94, 276), (95, 384), (95, 170), (470, 168), (284, 169), (96, 492), (660, 276), (660, 169), (284, 278), (284, 384)]
THEMES = [(74, 135, 163, 470), (263, 135, 162, 362), (452, 135, 162, 149), (639, 135, 162, 256)]
def mirro(ph):
    W, H = (480, 850) if ph else (840, 790); m = 30 if ph else 44; k = .47 if ph else .74; a, b, c, d = .82 * k, .25 * k, -.48 * k, .56 * k; ox, oy = (186, 432) if ph else (330, 268); det = a * d - b * c
    lx, ly = (lambda dy: (-c * dy / det, a * dy / det))(-52 if ph else -84)
    css = "@keyframes th{0%,22%{opacity:0}30%,88%{opacity:1}94%,100%{opacity:0}}.th{animation:th 11s infinite}@keyframes cu{0%,100%{transform:none}25%{transform:translate(70px,34px)}55%{transform:translate(-40px,60px)}80%{transform:translate(-60px,-10px)}}.cu{animation:cu 11s ease-in-out infinite}"
    s = f'<g fill="{NAVY}" opacity=".13">' + "".join(f'<circle cx="{x}" cy="{y}" r="1.8"/>' for x in range(18, W, 28) for y in range(18, H, 28)) + "</g>"
    T_ = dict(fill=NAVY); s += text("Mirro", m - 8, 138 if ph else 156, 132 if ph else 150, w="800", **T_)
    if ph: s += lines(["Brainstorms make a mess.", "AI sorts it while you watch."], m, 196, 30, 39, w="800", **T_) + lines(["One live board, even offline. The AI", "groups the notes. Anyone can undo it."], m, 276, 21, 29, **T_) + pill("2,000 objects open in 0.6 s, once warm", m, 330, 18.5, NAVY, WHITE)
    else: s += lines(["Brainstorms make a mess.", "AI sorts it while you watch."], m, 218, 32, 41, w="800", **T_) + lines(["Many people on one live board,", "even offline. The AI groups the", "notes, and anyone can undo it."], W - 296, 92, 18.5, 26, **T_) + pill("2,000 objects open in 0.6 s, once warm", m, H - 66, 18.5, NAVY, WHITE)
    mat = f"matrix({a:.4f} {b:.4f} {c:.4f} {d:.4f} {ox} {oy})"
    s += f'<g transform="translate(0 {30 if ph else 48})"><g transform="{mat}"><rect width="852" height="696" rx="24" fill="#B98200" opacity=".45"/></g></g><g transform="translate(0 {9 if ph else 14})"><g transform="{mat}"><rect width="852" height="696" rx="24" fill="#C7D3F3"/></g></g>'
    s += f'<g transform="{mat}"><clipPath id="m"><rect width="852" height="696" rx="24"/></clipPath><g clip-path="url(#m)">{pic("board.jpg", 0, 0, 852, 696)}'
    for i, q in enumerate(THEMES): s += pic(f"theme{i}.jpg", *q, f'class="th" style="animation-delay:{i*.12:.2f}s"')
    sh = nt = ""
    for i, ((x, y), (X, Y)) in enumerate(zip(FROM, TO)):
        t = 20 + i * 1.4; e1, e2 = "animation-timing-function:cubic-bezier(.4,0,.2,1)", "animation-timing-function:cubic-bezier(.5,0,.3,1)"; A = (x - X, y - Y)
        css += (f"@keyframes n{i}{{0%,{t:.1f}%{{transform:translate({A[0]}px,{A[1]}px);{e1}}}{t+4:.1f}%{{transform:translate({A[0]+lx:.0f}px,{A[1]+ly:.0f}px);{e2}}}{t+10:.1f}%{{transform:translate({lx:.0f}px,{ly:.0f}px);{e1}}}{t+14:.1f}%,88%{{transform:none;{e2}}}95%,100%{{transform:translate({A[0]}px,{A[1]}px)}}}}#n{i}{{animation:n{i} 11s infinite}}"
                f"@keyframes h{i}{{0%,{t+4:.1f}%{{transform:translate({A[0]}px,{A[1]}px);{e2}}}{t+10:.1f}%,88%{{transform:none;{e2}}}95%,100%{{transform:translate({A[0]}px,{A[1]}px)}}}}#h{i}{{animation:h{i} 11s infinite}}")
        sh += f'<rect id="h{i}" x="{X+3}" y="{Y+5}" width="120" height="94" fill="{NAVY}" opacity=".15"/>'; nt += f'<g id="n{i}">{pic(f"note{i}.jpg", X, Y, 120, 94)}</g>'
    s += f"{sh}</g>{nt}</g>"
    cur = lambda x, y, c_, n, dl: f'<g class="cu" style="animation-delay:-{dl}s"><g transform="translate({x} {y})"><path fill="{c_}" stroke="#fff" stroke-width="2" d="M0 0l7 24 6-10 11-3z"/><rect x="16" y="18" width="{width(n, 17, "600")+18:.0f}" height="28" rx="6" fill="{c_}"/>{text(n, 25, 38, 17, w="600")}</g></g>'
    s += cur(*((130, 560) if ph else (290, 440)), "#E0326B", "Asha", 0) + cur(*((340, 640) if ph else (620, 520)), COB, "Ravi", 5)
    save("mirro", ph, W, H, "Mirro", "Brainstorms make a mess. AI sorts it while you watch. A real Mirro board floats in space while ten sticky notes lift off and land in the four themes the AI chose. Names are examples.", s, css, YEL)

# ---------- Clause Finder ----------
def clause(ph):
    W, H = (480, 900) if ph else (840, 648); m = 30 if ph else 44; T = 9; css = "@keyframes se{0%,58%{transform:scale(0) rotate(-40deg)}64%{transform:scale(1.18) rotate(6deg)}68%,95%{transform:none}100%{transform:scale(0)}}#se{transform-box:fill-box;transform-origin:center;animation:se 9s infinite}@keyframes gr{0%{transform:scaleX(0)}20%,100%{transform:none}}.gr{transform-box:fill-box;transform-origin:0 0;animation:gr 9s cubic-bezier(.2,.7,.2,1) infinite}"
    s = f'<circle cx="{W*.86:.0f}" cy="{H*.62:.0f}" r="{280 if ph else 330}" fill="#107A65"/>' + lines(["Clause", "Finder"], m - 5, 100 if ph else 116, 98 if ph else 108, 88 if ph else 96, w="800"); y = 252 if ph else 278
    s += lines(["An AI that isn’t allowed", "to make up a rule."], m, y, 31 if ph else 32, 39 if ph else 41, w="800")
    s += lines(["Ask about Gujarat’s building rules in plain", "words. No matching quote, no answer."] if ph else ["Ask about Gujarat’s building rules in", "plain words. Code checks every quote", "against the law. No match, no answer."], m, y + (78 if ph else 84), 20 if ph else 20, 28, fill="#CBF3E6")
    # drawn to scale: how often the right clause is in the top five
    by, bw = (H - 150, 420) if ph else (H - 150, 350); s += text("Right clause in the top five, 19 test questions", m, by - 16, 17.5 if ph else 16, fill="#CBF3E6")
    for i, (l, v, c, ink) in enumerate((("Clause Finder", 84, YEL, NAVY), ("Keyword search", 63, "#3E9583", WHITE))): Y = by + i * 50; s += f'<rect class="gr" x="{m}" y="{Y}" width="{bw*v/100:.0f}" height="42" rx="7" fill="{c}"/>' + text(l, m + 14, Y + 28, 18, fill=ink, w="600") + text(f"{v}%", m + bw * v / 100 - 12, Y + 29, 22, fill=ink, w="800", anchor="end")
    px, py, pw, phh, z, ld = (54, 430, 372, 270, 27, 41) if ph else (440, 74, 344, 440, 31.5, 50); ms = 26 if ph else 30
    rows = [["No", "rainwater", "from"], ["the", "roof", "shall", "be"], ["drained", "in", "the"], ["adjoining"], ["property."]] if not ph else [["No", "rainwater", "from"], ["the", "roof", "shall", "be"], ["drained", "in", "the"], ["adjoining", "property."]]
    s += f'<g transform="rotate({-2.5 if ph else 3} {px+pw/2} {py+phh/2})"><rect x="{px+12}" y="{py+14}" width="{pw}" height="{phh}" rx="6" fill="#06443A"/><rect x="{px}" y="{py}" width="{pw}" height="{phh}" rx="6" fill="#FFFDF5"/>' + text("Clause 6.7.3", px + ms, py + 44, 20 if ph else 22, fill=GREEN, w="800") + text("CGDCR 2017", px + pw - ms, py + 44, 16, fill="#7D8AA8", anchor="end"); n = 0
    for r, ws in enumerate(rows):
        x = px + ms
        for w_ in ws:
            w = width(w_, z, "600"); Y = py + (96 if ph else 112) + r * ld; t = 8 + n * 3.8; css += f"@keyframes w{n}{{0%,{t:.1f}%{{transform:scaleX(0);opacity:1}}{t+3.6:.1f}%,95%{{transform:none;opacity:1}}100%{{transform:none;opacity:0}}}}#w{n}{{transform-box:fill-box;transform-origin:0 0;animation:w{n} {T}s infinite}}"
            s += f'<rect id="w{n}" x="{x-4:.0f}" y="{Y-z*.86:.0f}" width="{w+8:.0f}" height="{z*1.16:.0f}" fill="{YEL}"/>' + text(w_, x, Y, z, fill=NAVY, w="600"); x += w + z * .3; n += 1
    if not ph: s += "".join(f'<rect x="{px+ms}" y="{py+phh-62+i*18}" width="{q}" height="7" rx="3.5" fill="#DDE2EC"/>' for i, q in enumerate((270, 190)))
    s += f'</g><g id="se">{seal(px+pw-(6 if ph else 22), py+phh-(8 if ph else 20), 40 if ph else 52, COB, WHITE)}</g>'
    save("clause-finder", ph, W, H, "Clause Finder", "An AI that isn't allowed to make up a rule. A page of the regulation has clause 6.7.3 highlighted word by word: No rainwater from the roof shall be drained in the adjoining property. Then a check mark stamps it. Bars show the right clause in the top five for 84% of 19 test questions, against 63% for keyword search.", s, css, GREEN)

# ---------- MedRAG ----------
ASKS = [("What is the malaria vaccine schedule?", [15, 154, 155, 156], "Pages 15 and 154 to 156"), ("How is malaria diagnosed?", [164, 166], "Pages 164 and 166"), ("When should ARNI be used?", [512], "Heart failure guideline, page 34")]
def medrag(ph):
    W, H = (480, 940) if ph else (840, 640); m = 30 if ph else 44; cx, cy, k = (240, 640, 9.6) if ph else (606, 338, 11.6); GA = math.pi * (3 - 5 ** .5); g = [""] * 14; DK = "#7E1029"
    pt = lambda i: (cx + k * math.sqrt(i) * math.cos(i * GA), cy + k * math.sqrt(i) * math.sin(i * GA))
    for i in range(1, 617): x, y = pt(i); r = (3 if ph else 3.4) + i / 616 * 1.6; g[min(13, int(math.sqrt(i / 616) * 14))] += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{"#FFC4D0" if i <= 478 else "#FF7F9C"}"/>'
    css = "@keyframes wv{0%{opacity:.55}7%{opacity:1}18%,100%{opacity:.55}}.r{opacity:.55;animation:wv 6s linear infinite}@keyframes q{0%{opacity:0}4%,30%{opacity:1}33.3%,100%{opacity:0}}.q{opacity:0;animation:q 18s infinite both}@keyframes dr{0%,22%{stroke-dashoffset:1}36%,100%{stroke-dashoffset:0}}.dr{stroke-dasharray:1;animation:dr 6s infinite}@keyframes po{0%,32%{transform:scale(0)}40%{transform:scale(1.4)}46%,100%{transform:none}}.po{transform-box:fill-box;transform-origin:center;animation:po 6s infinite}@media (prefers-reduced-motion:reduce){.q1{opacity:1}}"
    s = f'<circle cx="{cx}" cy="{cy}" r="{k*26:.0f}" fill="{DK}"/>' + "".join(f'<g class="r" style="animation-delay:{i*.1:.1f}s">{c}</g>' for i, c in enumerate(g))
    s += text("MedRAG", m - 5, 118 if ph else 146, 102 if ph else 138, w="800"); y = 178 if ph else 210
    s += lines(["616 pages. It finds the", "one that answers you."], m, y, 31 if ph else 32, 39 if ph else 41, w="800")
    s += lines(["Searches two clinical guidelines, cites", "the page, or says it doesn’t know."] if ph else ["Searches two clinical", "guidelines, cites the page,", "or says it doesn’t know."], m, y + (78 if ph else 84), 20.5, 28, fill="#FFD9E1")
    for j, (q, ps, a) in enumerate(ASKS):
        t = "".join(f'<path class="dr" pathLength="1" fill="none" stroke="{YEL}" stroke-width="3" d="M{cx} {cy}L{pt(p)[0]:.0f} {pt(p)[1]:.0f}"/>' for p in ps) + "".join(f'<g class="po"><circle cx="{pt(p)[0]:.1f}" cy="{pt(p)[1]:.1f}" r="{17 if ph else 20}" fill="{YEL}"/>{text(str(p if p < 479 else p - 478), pt(p)[0], pt(p)[1] + 5.5, 15 if ph else 16.5, fill=NAVY, w="800", anchor="middle")}</g>' for p in ps)
        Y = 326 if ph else H - 142; bw = 420 if ph else 330; f1 = 20 if ph else 16.6
        s += f'<g class="q q{j+1}" style="animation-delay:{-18 + j*6}s">{t}<rect x="{m}" y="{Y}" width="{bw}" height="74" rx="14" fill="#fff"/>{text(q, m + 18, Y + 31, f1, fill=NAVY, w="600")}{text(a, m + 18, Y + 57, f1, fill=RED, w="600")}</g>'
    s += f'<circle cx="{cx}" cy="{cy}" r="9" fill="#fff"/>' + text("One dot per page. For learning, not medical advice.", m, H - 26, 16.5 if ph else 15.5, fill="#FFD9E1")
    save("medrag", ph, W, H, "MedRAG", "616 pages. It finds the one that answers you. A sunflower of 616 dots, one per guideline page. For each question, yellow lines reach out to the pages that hold the answer.", s, css, RED)

# ---------- results: 100 blocks a wall, drawn to scale ----------
def results(ph):
    W, H = (480, 1000) if ph else (840, 660); m = 30 if ph else 44; css = ""; I = dict(fill=NAVY)
    s = lines(["Before AI, I made", "work lighter."], m - 2, 78 if ph else 88, 50 if ph else 60, 54 if ph else 64, w="800", **I) + text("Product operations intern at Intervue. Each wall started as 100 blocks." if not ph else "Intervue, product operations intern.", m, 168 if ph else 190, 19.5, **I)
    if ph: s += text("Each wall started as 100 blocks.", m, 196, 19.5, **I)
    b = 17.4 if ph else 20.5; gap = 2.4
    for w_, (lost, l1, col, side) in enumerate(((66, "operational workload", COB, "#1237A6"), (40, "interview drop-offs", "#F0487F", "#C22A5D"))):
        x0 = (m if w_ == 0 else 258) if ph else (m if w_ == 0 else 436); y0 = (236 if ph else 226); keep = 100 - lost; nw = 10 * (b if not ph else b); css += f"@keyframes f{w_}{{0%,18%{{transform:none;opacity:1}}46%,92%{{transform:translateY({190 if ph else 230}px) rotate(50deg);opacity:0}}93%{{transform:translateY(-40px);opacity:0}}100%{{transform:none;opacity:1}}}}.f{w_}{{transform-box:fill-box;transform-origin:center;opacity:0;animation:f{w_} 9s cubic-bezier(.5,0,.9,.6) infinite}}"
        rng = np.random.default_rng(w_ + 3)
        for r in range(10):
            for c in range(10):
                i = (9 - r) * 10 + c; x, y = x0 + c * b, y0 + r * b; q = f'<rect x="{x:.1f}" y="{y:.1f}" width="{b-gap:.1f}" height="{b-gap:.1f}" rx="3"'
                s += f'{q} fill="none" stroke="{col}" stroke-opacity=".28"/>' + (f'{q} class="f{w_}" style="animation-delay:{(9-r-keep//10)*-.0 + (r*.09) + rng.random()*.35:.2f}s" fill="{col}"/>' if i >= keep else f'{q} fill="{col}"/>')
        tx, ty = (x0, y0 + 10 * b + 52) if ph else (x0 + 10 * b + 18, y0 + 10 * b - 34)
        s += text(f"{lost}%", tx - 3, ty, 60 if ph else 64, fill=col, w="800") + (lines(["less", l1.split()[0], l1.split()[1]] if 0 else ["less " + l1.split()[0], l1.split()[1]] if w_ == 0 else ["fewer interview", "drop-offs"], tx, ty + 30, 19 if ph else 19.5, 25, **I))
    y = 566 if ph else 506; rows = [("25,000+", ["customers reached", "at Team Innovation"]), ("7th", ["in India, MeitY", "product hackathon"]), ("15+", ["stakeholders interviewed", "for Meesho DICE"])]
    s += f'<rect x="{m}" y="{y-8}" width="{W-2*m}" height="3" fill="{NAVY}" opacity=".16"/>'
    for i, (n, t) in enumerate(rows):
        if ph: Y = y + 78 + i * 118; s += text(n, m - 2, Y, 58, w="800", **I) + lines([" ".join(t)], m, Y + 32, 20, 26, **I)
        else: X = m + (0, 290, 500)[i]; s += text(n, X - 2, y + 64, 58, w="800", **I) + lines(t, X, y + 96, 18, 24, **I)
    save("results", ph, W, H, "Before AI, I made work lighter", "At Intervue as a product operations intern: 66% less operational workload and 40% fewer interview drop-offs, drawn as two walls of 100 blocks losing 66 and 40. Also: 25,000+ customers reached at Team Innovation, 7th in India at the MeitY product hackathon, and 15+ stakeholders interviewed for the Meesho DICE Challenge.", s, css, SKY)

# ---------- skills as the ground a pile is driven into ----------
GROUND = [("Product sense", ["User research, PRDs, analytics"], "#7FE0BE", "dash"), ("Interfaces", ["React, Next.js, TypeScript, Streamlit"], YEL, "dot"), ("AI", ["RAG, embeddings, reranking, evaluation,", "Gemini, agent workflows with human review"], "#B9A8FF", "wave"), ("Live data", ["PostgreSQL, Supabase, Redis, WebSockets, Yjs"], "#7FA6FF", "brick"), ("Bedrock", ["Python, SQL, scikit-learn, Pandas, statistics"], "#22367F", "")]
PG = [["User research, PRDs, analytics"], ["React, Next.js, TypeScript,", "Streamlit"], ["RAG, embeddings, reranking,", "evaluation, Gemini, agent", "workflows with human review"], ["PostgreSQL, Supabase, Redis,", "WebSockets, Yjs"], ["Python, SQL, scikit-learn,", "Pandas, statistics"]]
def ground(ph):
    W, H = (480, 960) if ph else (840, 770); m = 30 if ph else 44; top = 196 if ph else 206; bh = (H - top) / 5; px = 424 if ph else 742; pw = 34 if ph else 46; css = "@keyframes ham{0%,100%{transform:translateY(-34px);animation-timing-function:cubic-bezier(.6,0,1,.5)}42%{transform:none;animation-timing-function:ease-out}}#ham{animation:ham 1.5s infinite}@keyframes ring{0%,42%{transform:scale(.3);opacity:0}48%{opacity:.8}100%{transform:scale(1.5);opacity:0}}.ring{transform-box:fill-box;transform-origin:center;animation:ring 1.5s infinite}"
    pats = f'<defs><pattern id="dot" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="6" cy="7" r="2.6"/><circle cx="19" cy="20" r="2.6"/></pattern><pattern id="dash" width="34" height="22" patternUnits="userSpaceOnUse"><path stroke="#000" stroke-width="3" stroke-linecap="round" d="M4 6h11M21 17h11"/></pattern><pattern id="wave" width="40" height="18" patternUnits="userSpaceOnUse"><path fill="none" stroke="#000" stroke-width="2.6" d="M0 9q10-9 20 0t20 0"/></pattern><pattern id="brick" width="44" height="28" patternUnits="userSpaceOnUse"><path fill="none" stroke="#000" stroke-width="2.4" d="M0 1h44M0 15h44M8 1v14M30 15v14"/></pattern></defs>'
    s = pats + lines(["What it all", "stands on"], m - 3, 82 if ph else 94, 60 if ph else 74, 62 if ph else 74, w="800", fill=NAVY)
    for i, (n, it, c, pt) in enumerate(GROUND):
        y = top + i * bh; ed = f"M0 {y:.0f}" + "".join(f"q{W/8:.0f} {(-9 if j % 2 else 9)} {W/4:.0f} 0" for j in range(4)) + f"V{H}H0z"; s += f'<path fill="{c}" d="{ed}"/>'
        if pt: s += f'<path fill="url(#{pt})" opacity=".12" d="{ed}"/>'
        rows = PG[i] if ph else it; ink = WHITE if i == 4 else NAVY; z = 32 if ph else 40; tot = z * .72 + 10 + len(rows) * (24 if ph else 25); Y = y + (bh - tot) / 2 + z * .74
        s += text(n, m, Y, z, fill=ink, w="800") + lines(rows, m, Y + (28 if ph else 31), 18.5 if ph else 19.5, 24 if ph else 25, fill=ink, w="600" if 0 else "400")
    bot = top + 4 * bh + 26
    for r in (60, 100): s += f'<ellipse class="ring" style="animation-delay:{(r-60)/300:.2f}s" cx="{px}" cy="{bot}" rx="{r}" ry="{r*.45:.0f}" fill="none" stroke="{YEL}" stroke-width="4"/>'
    s += f'<path fill="#fff" stroke="{NAVY}" stroke-width="3.5" d="M{px-pw/2} {top-52}h{pw}V{bot-18}l{-pw/2} 26l{-pw/2} -26z"/>' + "".join(f'<path stroke="{NAVY}" stroke-width="2.4" opacity=".35" d="M{px-pw/2} {y}h{pw}"/>' for y in range(int(top - 20), int(bot - 30), 34))
    s += f'<g stroke="{NAVY}" stroke-width="6" stroke-linecap="round"><path d="M{px-pw/2-16} {top+2}V22M{px+pw/2+16} {top+2}V22M{px-pw/2-16} 24H{px+pw/2+16}"/></g><g id="ham"><rect x="{px-pw/2-9}" y="{top-104}" width="{pw+18}" height="50" rx="6" fill="{COB}"/><path stroke="{NAVY}" stroke-width="3" d="M{px} 24V{top-104}"/></g>'
    save("ground", ph, W, H, "What it all stands on", "A pile being driven through five layers of ground. " + ". ".join(f"{n}: {' '.join(i)}" for n, i, _, _ in GROUND) + ".", s, css, "#F4F7FF")

# ---------- the last truck ----------
def close(ph):
    W, H = (480, 600) if ph else (840, 500); m = 30 if ph else 44; wl = H - 58; dk = wl - 52; css = WAVE + "@keyframes id{0%,100%{transform:none}50%{transform:translateY(-2.5px)}}#id{animation:id .5s ease-in-out infinite}@keyframes sm{0%{transform:scale(.3);opacity:.9}100%{transform:translate(-46px,-26px) scale(1.5);opacity:0}}.sm{transform-box:fill-box;transform-origin:center;animation:sm 1.8s ease-out infinite}@keyframes ge{0%,55%{transform:rotate(0)}70%,100%{transform:rotate(-62deg)}}#ge{animation:ge 5s ease-in-out infinite alternate}"
    k = 1.9 if ph else 2.1; tx = 222 if ph else 330; s = lines(["Got a heavy", "problem?"], m - 4, 98 if ph else 104, 76 if ph else 84, 74 if ph else 80, w="800") + text("Send it over. I’ll bring the bridge.", m, 214 if ph else 228, 25 if ph else 27, w="600")
    s += waves(W, wl, H, "#2C5BEA", "#0F2F9E"); e = 300 if ph else 470; px = tx + 24
    s += f'<path fill="#C9D8FF" d="M0 {dk}H{e}v16H0z"/><path fill="#C9D8FF" d="M{e-44} {dk+16}h28l8 {H-dk}h-44zM40 {dk+16}h28l8 {H-dk}h-44z"/><g stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-dasharray="3 11" opacity=".85"><path d="M{e+8} {dk+4}H{W}"/></g>'
    # the span that isn't built yet
    n = 4 if ph else 7; pan = (W - e + 30) / n; pt = lambda i, u: (e + (i + .5 * u) * pan, dk + 4 - u * pan * .95)
    s += '<g stroke="#fff" stroke-opacity=".5" stroke-width="2.4" stroke-dasharray="7 7" fill="none">' + "".join(f'<path d="M{pt(i,0)[0]:.0f} {pt(i,0)[1]:.0f}L{pt(i,1)[0]:.0f} {pt(i,1)[1]:.0f}L{pt(i+1,0)[0]:.0f} {pt(i+1,0)[1]:.0f}M{pt(i,1)[0]:.0f} {pt(i,1)[1]:.0f}L{pt(i+1,1)[0]:.0f} {pt(i+1,1)[1]:.0f}"/>' for i in range(n)) + "</g>"
    s += "".join(f'<circle class="sm" style="animation-delay:{i*.6}s" cx="{tx-78*k:.0f}" cy="{dk-14}" r="9" fill="#fff"/>' for i in range(3)) + f'<g transform="translate({tx} {dk})"><g id="id">{truck(k=k)}<rect x="{-73*k:.0f}" y="{-40*k:.0f}" width="{44*k:.0f}" height="{23*k:.0f}" rx="3" fill="#fff"/>{lines(["Your", "problem"], -51*k, -30.5*k, 9.4*k, 9.6*k, fill=NAVY, w="800", anchor="middle")}</g></g>'
    save("close", ph, W, H, "Got a heavy problem?", "Send it over. I'll bring the bridge. A truck with a crate marked Your problem waits at the end of the road, where the next span is still a dashed drawing.", s, css)

def button(n, label, main=False):
    w = width(label, 21, "600") + 48; p = os.path.join(OUT, "links", n + ".svg"); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(svg(round(w), 50, label, label, f'<rect x="1.5" y="1.5" width="{w-3:.0f}" height="47" rx="23.5" fill="{YEL if main else COB}"/>' + text(label, w / 2, 32.5, 21, fill=NAVY if main else WHITE, w="600", anchor="middle")))

if __name__ == "__main__":
    want = sys.argv[1:]; go = lambda n: not want or n in want
    for ph in (0, 1):
        if go("hero"): hero(ph); hero(ph, True)
        for f in (knot, mirro, clause, medrag, results, ground, close):
            if go(f.__name__): f(ph)
    if go("links"): button("portfolio", "Break my bridge", True); button("linkedin", "LinkedIn"); button("email", "Email me")
