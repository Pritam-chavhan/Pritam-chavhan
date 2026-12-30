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

STORY = [("Unread campus email", "KNOT", NAVY), ("A wall of sticky notes", "Mirro", NAVY), ("A dense building rulebook", "Clause Finder", NAVY), ("616 pages of guidelines", "MedRAG", NAVY), ("A webcam and thin air", "Tensile", NAVY)]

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
    W, H = (480, 1172) if ph else (840, 660); C = 6.4; T = C * len(STORY); m = 30 if ph else 44; css = WAVE
    s = f'<defs><radialGradient id="sun" cx="{.5 if ph else .82}" cy="{.52 if ph else .5}" r=".75"><stop stop-color="#3B73FF"/><stop offset="1" stop-color="{COB}" stop-opacity="0"/></radialGradient></defs><rect width="{W}" height="{H}" fill="url(#sun)"/>'
    s += f'<path stroke="#fff" stroke-opacity=".07" d="' + "".join(f"M{x} 0V{H}" for x in range(20, W, 40)) + "".join(f"M0 {y}H{W}" for y in range(20, H, 40)) + '"/>'
    if ph:
        s += lines(["Pritam", "Chavhan"], m - 4, 108, 104, 94, w="800") + lines(["Heavy problems go in.", "Working AI products come out."], m, 254, 28, 36, w="600") + lines(["AI engineer and product builder. Civil", "engineer. Studying at IIT Gandhinagar."], m, 328, 21, 27, fill=SOFT)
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
    s += f'<use href="#br" transform="translate({16 if ph else 20} {-12 if ph else -15})" opacity=".22"/>'
    wt = wl; s += f'<rect y="{wl+8}" width="{W}" height="{H}" fill="#0F2F9E"/>' + waves(W, wl,  wl + 60, "#2C5BEA", "#0F2F9E")
    pier = lambda x: f'<path fill="#C9D8FF" d="M{x-10} {deck+8}h20l7 {wl-deck+14}h-34z"/>'
    s += pier(x0) + pier(x1)
    s += f'<path stroke="#C9D8FF" stroke-width="9" d="M-4 {deck+3}H{x0}"/>'
    # the truck, cut off where it enters the gate
    sag = bridge(x0, deck, pan, C, still, want_sag=True); n = len(sag); lead = 34 * truckk
    ride = f'<animateTransform attributeName="transform" type="translate" dur="{C}s" repeatCount="indefinite" keyTimes="0;{";".join(f"{.10+.40*i/(n-1):.3f}" for i in range(n))};.501;1" values="-20 0;{";".join(f"{x0+6*pan*i/(n-1)+lead:.1f} {-v:.1f}" for i, v in enumerate(sag))};-60 0;-60 0"/>' if not still else ""
    css += f"@keyframes tg{{0%{{transform:translateX(-160px)}}10%{{transform:translateX({x0-40}px)}}46%{{transform:translateX({x1-(150 if ph else 44)}px);opacity:1}}51%,100%{{transform:translateX({x1-(140 if ph else 34)}px);opacity:0}}}}#tg{{animation:tg {C}s linear infinite}}"
    br = bridge(x0, deck, pan, C, still); s += f'<g id="br">{br}</g>'
    tx = f'transform="translate({x0+3.6*pan:.0f} 12)"' if still else 'transform="translate(-200 0)"' if False else ""
    s += f'<radialGradient id="halo"><stop stop-color="{YEL}" stop-opacity=".7"/><stop offset="1" stop-color="{YEL}" stop-opacity="0"/></radialGradient><g transform="translate(0 {deck})"><g {tx}>{ride}{load(13 if ph else 14)}</g></g>'
    # problems over the truck, products over the last node
    ox, oy = L[4][0]; fs, ps = (21, 30) if ph else (18.5, 29); ty = deck - pan * 1.15 - (62 if ph else 58)
    tags = outs = ""
    for i, (a, b, c) in enumerate(STORY):
        on = "" if i or not still else 'style="opacity:1"'
        sl = 100 / len(STORY); last = i == len(STORY) - 1
        css += f"@keyframes t{i}{{0%,{i*sl:.2f}%{{opacity:0}}{i*sl+.01:.2f}%,{i*sl+sl-.1:.2f}%{{opacity:1}}{100 if last else i*sl+sl:.2f}%,100%{{opacity:{1 if last else 0}}}}}.t{i}{{opacity:{0 if i else 1};animation:t{i} {T}s linear infinite}}"
        w = width(a, fs, "600") + fs * 1.5; tags += f'<g class="t{i}">{pill(a, 0, ty, fs, WHITE, NAVY)}<path fill="#fff" d="M30 {ty+fs*1.9-2:.0f}h18l-9 12z"/></g>'
        o = pill(b, ox if ph else W - 30, oy - (92 if ph else 142), ps, c, WHITE, "middle" if ph else "end"); w = width(b, ps, "600") + ps * 1.5; X = ox - w / 2 if ph else W - 30 - w; h = ps * 1.9
        outs += f'<g class="t{i}"><rect x="{X-4:.1f}" y="{oy-(96 if ph else 146)}" width="{w+8:.1f}" height="{h+8:.1f}" rx="{h/2+4:.1f}" fill="#fff"/>{o}<path fill="#fff" d="M{ox-10:.0f} {oy-(96 if ph else 146)+h+7:.0f}h20l-10 {13 if ph else 48}z"/></g>'
    css += f"@keyframes po{{0%,{go+20}%{{transform:scale(0)}}{go+25}%{{transform:scale(1.12)}}{go+28}%,97%{{transform:scale(1)}}100%{{transform:scale(0)}}}}#po{{transform-origin:{ox:.0f}px {oy-16:.0f}px;animation:po {C}s ease-out infinite}}"
    s += f'<g id="tg" {f"transform=\"translate({x0+1.6*pan:.0f} 0)\"" if still else ""}>{tags}</g><g id="po">{outs}</g>'
    if still: css = ""; css = WAVE + "".join(f".t{i}{{opacity:{0 if i else 1}}}" for i in range(len(STORY)))
    s += text("The forces are solved, not drawn: yellow is pulled, white is pushed.", m, wl + (44 if ph else 42), 13.6 if ph else 15, fill="#B9CBFF")
    by = wl + (62 if ph else 60); s += f'<rect y="{by}" width="{W}" height="{H-by}" fill="{NAVY}"/>'
    for i, (a, b) in enumerate([("Live", ["KNOT, used by students", "at IIT Gandhinagar"]), ("0 of 240", ["fraud messages missed", "by our bank triage AI"]), ("63 to 84%", ["better legal search", "in Clause Finder"]), ("7th", ["in India, MeitY", "product hackathon"])]):
        X, Y = (m + (i % 2) * 218, by + 50 + (i // 2) * 88) if ph else (m + (0, 196, 392, 606)[i], by + 48); s += text(a, X, Y, 30 if ph else 32, fill=YEL, w="800") + lines(b, X, Y + 22, 14.6 if ph else 14.5, 18, fill=SOFT)
    save("hero", ph, W, H, "Pritam Chavhan", "Heavy problems go in, working AI products come out. A load, labelled with a problem, travels across a truss bridge whose members change colour with the real forces in them. It reaches the far side, a signal runs through a neural network, and a product pops out: unread campus email becomes KNOT, a wall of sticky notes becomes Mirro, a dense building rulebook becomes Clause Finder, 616 pages of guidelines become MedRAG, and a webcam and thin air become Tensile.", s, css, still=still)




# ---------- project cards ----------
WALL = "#AFC3FF"
def glow(i, W, H, cx, cy, r_, a, b): return f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r_}"><stop stop-color="{b}"/><stop offset="1" stop-color="{a}"/></radialGradient><rect width="{W}" height="{H}" fill="url(#{i})"/>'
def card(name, kind, title, claim, pclaim, stats, visual, desc, ph, vh, cols, ink=WHITE, soft="#D5DEFF", hot=YEL, H=500):
    W = 480 if ph else 840; m = 30 if ph else 44; y = 60; zt = min(64 if ph else 66, 60 * (420 if ph else 346) / width(title, 60, "800")); rows = pclaim if ph else claim; zc, lc = (24, 32) if ph else (22, 30)
    t = text(kind, m, y, 18.5 if ph else 16.5, fill=hot, w="600") + text(title, m - 3, y + 66, zt, fill=ink, w="800") + lines(rows, m, y + 112, zc, lc, fill=ink); yb = y + 112 + (len(rows) - 1) * lc
    if ph: v, css = visual(30, yb + 30, 420, vh, ph); sy = yb + 30 + vh + 62; H = sy + 74
    else: v, css = visual(420, 0, 420, H, ph); sy = H - 72
    x = m; b = ""
    for n, lab in stats:
        b += text(n, x - 1, sy, 40, fill=hot, w="800") + lines(lab, x, sy + 27, 16.5 if ph else 15, 20 if ph else 19, fill=soft); x += (W - 2 * m) / len(stats) if ph else max([width(n, 40, "800")] + [width(l, 15) for l in lab]) + 30
    g = glow("bg", W, H, W * (.5 if ph else .74), H * (.55 if ph else .5), W * (.95 if ph else .62), cols[0], cols[1]); save(name, ph, W, H, title, desc, g + v + t + b, css, cols[0])

def tilt(i, name, x, y, w, sky, sx=1.0, r_=18):  # a phone screen turned in space
    h = w * 2.16; return f'<g transform="translate({x} {y}) matrix({sx} {sky} 0 1 0 0)"><rect x="-5" y="-5" width="{w+10}" height="{h+10:.0f}" rx="{r_+5}" fill="#0A0626"/><rect x="-5" y="-5" width="{w+10}" height="{h+10:.0f}" rx="{r_+5}" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1.5"/><clipPath id="ti{i}"><rect width="{w}" height="{h:.0f}" rx="{r_}"/></clipPath><g clip-path="url(#ti{i})">{pic(name, 0, 0, w, round(h))}</g></g>'
def v_knot(x, y, w, h, ph):
    css = "@keyframes ri{50%{transform:translateY(-8px)}}.ri{animation:ri 7s ease-in-out infinite}"; X, Y, a = (x, y, 150) if ph else (406, 0, 152); s = ""
    for i, (k, dx, dy, sk, sx) in enumerate(((1, 2, 52, .13, .84), (4, 288, 72, -.13, .84), (2, 134, 22, 0, 1))): s += f'<g class="ri" style="animation-delay:-{i*2.3}s">{tilt(i, f"knot{k}.jpg", X + dx, Y + dy + (0 if ph else 8), a, sk, sx)}</g>'
    # what happens to one email
    Yp = y + h - 74 if ph else 424; X0 = x if ph else 420; W_ = w if ph else 396; s += f'<rect x="{X0-12}" y="{Yp-6}" width="{W_+24}" height="{74}" rx="14" fill="#140A45"/>'
    st = [("Campus email", 0), ("AI reads it", .36), ("Published if sure", .68)]; ln = f"M{X0+8} {Yp+18}H{X0+W_-8}"
    s += f'<path stroke="{WALL}" stroke-opacity=".5" stroke-width="3" d="{ln}"/>' + "".join(f'<circle r="6" fill="{YEL}"><animateMotion dur="4.5s" begin="-{i*1.5}s" repeatCount="indefinite" path="{ln}"/></circle>' for i in range(3))
    for t_, f in st: s += f'<circle cx="{X0+8+f*(W_-16):.0f}" cy="{Yp+18}" r="8" fill="#140A45" stroke="#fff" stroke-width="3"/>' + text(t_, X0 + f * (W_ - 16), Yp + 42, 14.5 if ph else 13.8, w="600")
    s += text("If unsure, a person checks", X0 + .36 * (W_ - 16), Yp + 60, 14 if ph else 13.4, fill=WALL)
    return s, css

FROM = [(218, 134), (518, 146), (76, 166), (665, 168), (370, 172), (244, 260), (538, 270), (96, 290), (678, 294), (388, 296)]
TO = [(94, 276), (95, 384), (95, 170), (470, 168), (284, 169), (96, 492), (660, 276), (660, 169), (284, 278), (284, 384)]
THEMES = [(74, 135, 163, 470), (263, 135, 162, 362), (452, 135, 162, 149), (639, 135, 162, 256)]
def v_mirro(x, y, w, h, ph):
    k = .47 if ph else .66; a, b, c, d = .82 * k, .25 * k, -.48 * k, .56 * k; ox, oy = (186, y + 14) if ph else (512, 74); det = a * d - b * c; lx, ly = (lambda dy: (-c * dy / det, a * dy / det))(-52 if ph else -74)
    css = "@keyframes th{0%,22%{opacity:0}30%,88%{opacity:1}94%,100%{opacity:0}}.th{animation:th 11s infinite}@keyframes cu{0%,100%{transform:none}25%{transform:translate(60px,30px)}55%{transform:translate(-36px,54px)}80%{transform:translate(-50px,-10px)}}.cu{animation:cu 11s ease-in-out infinite}"
    mat = f"matrix({a:.4f} {b:.4f} {c:.4f} {d:.4f} {ox} {oy})"; s = f'<g transform="translate(0 {30 if ph else 44})"><g transform="{mat}"><rect width="852" height="696" rx="24" fill="#A86F00" opacity=".45"/></g></g><g transform="translate(0 {9 if ph else 13})"><g transform="{mat}"><rect width="852" height="696" rx="24" fill="#C7D3F3"/></g></g><g transform="{mat}"><clipPath id="m"><rect width="852" height="696" rx="24"/></clipPath><g clip-path="url(#m)">{pic("board.jpg", 0, 0, 852, 696)}'
    s += "".join(pic(f"theme{i}.jpg", *q, 'class="th"') for i, q in enumerate(THEMES)); sh = nt = ""
    for i, ((x_, y_), (X, Y)) in enumerate(zip(FROM, TO)):
        t = 20 + i * 1.4; e1, e2 = "animation-timing-function:cubic-bezier(.4,0,.2,1)", "animation-timing-function:cubic-bezier(.5,0,.3,1)"; A = (x_ - X, y_ - Y)
        css += (f"@keyframes n{i}{{0%,{t:.1f}%{{transform:translate({A[0]}px,{A[1]}px);{e1}}}{t+4:.1f}%{{transform:translate({A[0]+lx:.0f}px,{A[1]+ly:.0f}px);{e2}}}{t+10:.1f}%{{transform:translate({lx:.0f}px,{ly:.0f}px);{e1}}}{t+14:.1f}%,88%{{transform:none;{e2}}}95%,100%{{transform:translate({A[0]}px,{A[1]}px)}}}}#n{i}{{animation:n{i} 11s infinite}}"
                f"@keyframes h{i}{{0%,{t+4:.1f}%{{transform:translate({A[0]}px,{A[1]}px);{e2}}}{t+10:.1f}%,88%{{transform:none;{e2}}}95%,100%{{transform:translate({A[0]}px,{A[1]}px)}}}}#h{i}{{animation:h{i} 11s infinite}}")
        sh += f'<rect id="h{i}" x="{X+3}" y="{Y+5}" width="120" height="94" fill="{NAVY}" opacity=".13"/>'; nt += f'<g id="n{i}">{pic(f"note{i}.jpg", X, Y, 120, 94)}</g>'
    s += f"{sh}</g>{nt}</g>"; cur = lambda x, y, c_, n, dl: f'<g class="cu" style="animation-delay:-{dl}s"><g transform="translate({x} {y})"><path fill="{c_}" stroke="#fff" stroke-width="2" d="M0 0l7 24 6-10 11-3z"/><rect x="16" y="18" width="{width(n, 16, "600")+18:.0f}" height="27" rx="6" fill="{c_}"/>{text(n, 25, 37, 16, w="600")}</g></g>'
    return s + cur(*((130, y + 140) if ph else (500, 210)), "#D42A62", "Asha", 0) + cur(*((330, y + 210) if ph else (690, 300)), COB, "Ravi", 5), css

def v_clause(x, y, w, h, ph):
    k = .5 if ph else .6; X, Y = (x + 4, y + 26) if ph else (436, 66); css = "@keyframes hl{0%,14%{transform:scaleX(0)}34%,94%{transform:none;opacity:1}100%{transform:none;opacity:0}}#hl{transform-box:fill-box;transform-origin:0 0;animation:hl 8s ease-in-out infinite}@keyframes se{0%,36%{transform:scale(0)}42%{transform:scale(1.18)}46%,94%{transform:none}100%{transform:scale(0)}}#se{transform-box:fill-box;transform-origin:center;animation:se 8s infinite}"
    m = "matrix(.985 -.06 .05 .99 0 0)"; body = f'<g transform="translate({X+14} {Y+22}) {m} scale({k})"><rect width="820" height="520" rx="20" fill="#021D18" opacity=".55"/></g><g transform="translate({X} {Y}) {m} scale({k})"><clipPath id="cl"><rect width="820" height="520" rx="20"/></clipPath><g clip-path="url(#cl)"><rect width="820" height="520" fill="#fff"/><rect id="hl" x="44" y="304" width="574" height="40" fill="{YEL}"/>{pic("clause.jpg", 0, 0, 820, 520, "style=" + chr(34) + "mix-blend-mode:multiply" + chr(34))}</g></g>'
    s = body + f'<g id="se">{seal(X + (574*k + 40 if ph else 306), Y + (304*k - 14 if ph else 218), 24 if ph else 27, COB, WHITE)}</g>'; bx, by, bw = (x, y + h - 92, 420) if ph else (440, 408, 340)
    for i, (l, v, c, ink) in enumerate((("Clause Finder", 84, YEL, NAVY), ("Keyword search", 63, "#2B8C76", WHITE))): yy = by + i * 38; s += f'<rect x="{bx}" y="{yy}" width="{bw*v/100:.0f}" height="32" rx="6" fill="{c}"/>' + text(l, bx + 12, yy + 22, 15.5, fill=ink, w="600") + text(f"{v}%", bx + bw * v / 100 - 10, yy + 22.5, 18, fill=ink, w="800", anchor="end")
    return s, css

def v_medrag(x, y, w, h, ph):
    cx, cy, k = (240, y + 208, 8.2) if ph else (622, 250, 9.3); GA = math.pi * (3 - 5 ** .5); pt = lambda i: (cx + k * math.sqrt(i) * math.cos(i * GA), cy + k * math.sqrt(i) * math.sin(i * GA)); g = [""] * 14
    for i in range(1, 617): a, b = pt(i); g[min(13, int(math.sqrt(i / 616) * 14))] += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{2.5 + i/616*1.2:.1f}" fill="{"#FFC2CF" if i <= 478 else "#FF7294"}"/>'
    css = "@keyframes wv{0%{opacity:.45}7%{opacity:1}18%,100%{opacity:.45}}.r{opacity:.45;animation:wv 6s linear infinite}@keyframes q{0%{opacity:0}4%,30%{opacity:1}33.3%,100%{opacity:0}}.q{opacity:0;animation:q 18s infinite both}@keyframes dr{0%,18%{stroke-dashoffset:1}32%,100%{stroke-dashoffset:0}}.dr{stroke-dasharray:1;animation:dr 6s infinite}@keyframes po{0%,28%{transform:scale(0)}35%{transform:scale(1.35)}40%,100%{transform:none}}.po{transform-box:fill-box;transform-origin:center;animation:po 6s infinite}@media (prefers-reduced-motion:reduce){.q1{opacity:1}}"
    s = "".join(f'<g class="r" style="animation-delay:{i*.1:.1f}s">{c}</g>' for i, c in enumerate(g))
    for j, (qn, ps, a) in enumerate([("What is the malaria vaccine schedule?", [15, 154, 155, 156], "Pages 15 and 154 to 156"), ("How is malaria diagnosed?", [164, 166], "Pages 164 and 166"), ("When should ARNI be used?", [512], "Heart failure guideline, page 34")]):
        s += f'<g class="q q{j+1}" style="animation-delay:{-18+j*6}s">' + "".join(f'<path class="dr" pathLength="1" fill="none" stroke="{YEL}" stroke-width="3" d="M{cx} {cy}L{pt(p)[0]:.0f} {pt(p)[1]:.0f}"/>' for p in ps) + "".join(f'<g class="po"><circle cx="{pt(p)[0]:.1f}" cy="{pt(p)[1]:.1f}" r="16" fill="{YEL}"/>{text(str(p if p < 479 else p - 478), pt(p)[0], pt(p)[1] + 5, 14.5, fill=NAVY, w="800", anchor="middle")}</g>' for p in ps)
        X, Y, bw = (30, y + h - 66, 420) if ph else (444, 412, 356); s += f'<rect x="{X}" y="{Y}" width="{bw}" height="66" rx="12" fill="#fff"/>{text(qn, X + 16, Y + 28, 18.5 if ph else 17, fill=NAVY, w="600")}{text(a, X + 16, Y + 51, 17.5 if ph else 16, fill="#A81C3A", w="600")}</g>'
    return s + f'<circle cx="{cx}" cy="{cy}" r="7" fill="#fff"/>', css

ROUTE = [("Fraud", 218, YEL), ("Cards", 704, "#6E9BFF"), ("Charges", 565, "#5C8BFA"), ("Transfers", 335, "#7FA8FF"), ("Account", 319, "#5C8BFA"), ("Top-ups", 312, "#6E9BFF"), ("Cash", 152, "#7FA8FF"), ("A person", 775, "#FFFFFF")]
def v_tensile(x, y, w, h, ph):  # a real frame from Tensile, with strings that ring
    X, Y, iw = (x, y + 4, 420) if ph else (424, 64, 384); ih = iw * 9 / 16
    css = "@keyframes vb{0%,100%{d:path(var(--a))}25%{d:path(var(--b))}75%{d:path(var(--c))}}.vb{animation:vb .18s linear infinite}@keyframes pl{0%,62%{opacity:0}66%,92%{opacity:1}100%{opacity:0}}.pl{opacity:0;animation:pl 5s infinite}"
    s = f'<g transform="translate({X+12} {Y+16})"><rect width="{iw}" height="{ih:.0f}" rx="16" fill="#0A0418" opacity=".5"/></g><clipPath id="tn"><rect x="{X}" y="{Y}" width="{iw}" height="{ih:.0f}" rx="16"/></clipPath><g clip-path="url(#tn)">{pic("tensile.jpg", X, Y, iw, round(ih))}<rect x="{X}" y="{Y}" width="{iw}" height="{ih:.0f}" fill="#12051F" opacity=".35"/></g>'
    for i, (a, b, c, d) in enumerate(((.12, .30, .86, .22), (.18, .55, .80, .62), (.30, .80, .92, .70))):
        x0, y0, x1, y1 = X + a * iw, Y + b * ih, X + c * iw, Y + d * ih; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; amp = 7 + i * 2
        q = lambda k: f"'M{x0:.0f} {y0:.0f}Q{mx:.0f} {my + k:.0f} {x1:.0f} {y1:.0f}'"
        s += f'<path class="vb" style="--a:{q(0)};--b:{q(amp)};--c:{q(-amp)};animation-delay:-{i*.05}s" d="M{x0:.0f} {y0:.0f}Q{mx:.0f} {my:.0f} {x1:.0f} {y1:.0f}" fill="none" stroke="#FFC38A" stroke-width="3" stroke-linecap="round"/>'
        s += "".join(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="6" fill="#FFE2B8"/>' for px, py in ((x0, y0), (x1, y1)))
    s += f'<g class="pl">{pill("Synthesized live", X + iw - 190, Y + ih - 52, 16, "#FFC38A", "#2A0E3A")}</g>'
    tw = (iw - 16) / 3; ty = Y + ih + 14  # three more of the five stages
    for i, n in enumerate(("paan", "dhaba", "diwali")):
        tx = X + i * (tw + 8); s += f'<clipPath id="tt{i}"><rect x="{tx:.1f}" y="{ty:.0f}" width="{tw:.1f}" height="{tw*9/16:.0f}" rx="8"/></clipPath><g clip-path="url(#tt{i})">{pic(f"tensile-{n}.jpg", round(tx), round(ty), round(tw), round(tw*9/16))}</g>'
    return s, css

def v_bank(x, y, w, h, ph):  # where all 3,380 test messages went, widths to scale
    X0, X1 = (x, x + 314) if ph else (448, 706); top, tall = (y + 26, 350) if ph else (56, 380); gap = 9; k = (tall - gap * 7) / 3380; ya = top + gap * 3.5; yb = top; s = text("3,380 messages", X0, top + gap * 3.5 - 10, 15.5 if ph else 14.5, w="600"); dots = ""
    for i, (n, c, col) in enumerate(ROUTE):
        t = c * k; mx = (X0 + X1) / 2; s += f'<path fill="{col}" fill-opacity="{.85 if i in (0, 7) else .55}" d="M{X0+14} {ya:.1f}C{mx} {ya:.1f} {mx} {yb:.1f} {X1} {yb:.1f}V{yb+t:.1f}C{mx} {yb+t:.1f} {mx} {ya+t:.1f} {X0+14} {ya+t:.1f}z"/><rect x="{X1}" y="{yb:.1f}" width="10" height="{t:.1f}" rx="2" fill="{col}"/>' + text(n, X1 + 20, yb + t / 2 + 5, 15.5 if ph else 15, w="600")
        for q in range(max(1, round(c / 160))):
            f = (q + .5) / max(1, round(c / 160)); a, b = ya + t * f, yb + t * f; dots += f'<circle r="{3 if ph else 3.2}" fill="{NAVY if i in (0, 7) else WHITE}"><animateMotion dur="{3.6 + (q * 7 + i * 3) % 5 * .35:.2f}s" begin="-{(q * 1.37 + i * .61) % 4:.2f}s" repeatCount="indefinite" path="M{X0+6} {a:.1f}C{mx} {a:.1f} {mx} {b:.1f} {X1+4} {b:.1f}"/></circle>'
        ya += t; yb += t + gap
    return s + f'<rect x="{X0}" y="{top+gap*3.5:.1f}" width="14" height="{3380*k:.1f}" rx="3" fill="#fff"/>' + dots, ""

def v_hotel(x, y, w, h, ph):  # one lit window for every EUR 50,000 of cost
    X0, base = (x, y + h - 40) if ph else (440, 430); tw = 118; gp = (w - 3 * tw) / 2 if ph else 12; css = "@keyframes wi{0%{opacity:0}2.5%,100%{opacity:1}}.wi{animation:wi 11s both infinite}@keyframes tw{0%,92%{opacity:1}96%{opacity:.35}}.tw{animation:tw 5s infinite}"; s = f'<path stroke="#fff" stroke-opacity=".5" stroke-width="2" d="M{X0-20} {base}H{X0+3*tw+2*gp+20:.0f}"/>'
    for t, (lab, v, eur, col) in enumerate((("No extra rooms", 97, "4.83 million", "#FF9A62"), ("Flat rule", 40, "2.02 million", "#FFC98F"), ("Our model", 26, "1.32 million", YEL))):
        X = X0 + t * (tw + gp); rows = math.ceil(v / 6); st = 19.6; Ht = rows * st + 14; s += f'<path fill="#2B1C5E" d="M{X+tw:.0f} {base-Ht:.0f}l10 -8V{base}h-10zM{X:.0f} {base-Ht:.0f}l10 -8h{tw}l-10 8z"/><rect x="{X:.0f}" y="{base-Ht:.0f}" width="{tw}" height="{Ht:.0f}" fill="#160D3A"/>'
        for q in range(v): r_, c_ = divmod(q, 6); s += f'<g class="wi" style="animation-delay:{r_*.09 + t*.5:.2f}s"><rect class="tw" style="animation-delay:-{(q*37)%50/10:.1f}s" x="{X+7+c_*17.8:.1f}" y="{base-12-(r_+1)*st+6:.1f}" width="13" height="13" rx="2" fill="{col}"/></g>'
        s += text("EUR " + eur, X + tw / 2, base - Ht - 16, 15.5, w="800", anchor="middle", fill=YEL if t == 2 else WHITE) + text(lab, X + tw / 2, base + 24, 16, w="600", anchor="middle", fill=YEL if t == 2 else WHITE)
    return s + text("One window is EUR 50,000 of cost, over 486 hotel nights", X0 if ph else X0 + 3 * tw / 2 + gp, base + (0 if ph else 48), 14, fill="#CFC4FF", anchor="start" if ph else "middle") if not ph else s, css

CITY = [("Jaipur", [76.4, 72.6, 72, 80.3, 76.8, 84.6]), ("Chennai", [88.5, 97.7, 80.7, 82.8, 84.8, 82.3]), ("Bengaluru", [89.1, 98.6, 83, 92, 89.5, 86.1]), ("Pune", [93.2, 87.8, 97.8, 90.7, 84.1, 91.6]), ("Hyderabad", [88.9, 91.9, 93.3, 88.5, 88.4, 95.5]), ("Ahmedabad", [92.6, 98.2, 97, 89.3, 93, 92.6])]
def v_kalpa(x, y, w, h, ph):  # how far each city fell short of plan, month by month
    u = 27 if ph else 28.5; ox, oy = (262, y + 128) if ph else (628, 172); P = lambda a, b: (ox + (a - b) * u, oy + (a + b) * u * .5); poly = lambda c, *p: f'<path fill="{c}" d="M' + "L".join(f"{a:.1f} {b:.1f}" for a, b in p) + 'z"/>'
    css = "@keyframes up{0%{transform:scaleY(.04)}12%,100%{transform:none}}.up{transform-box:fill-box;transform-origin:50% 100%;animation:up 10s cubic-bezier(.2,.8,.3,1) infinite both}"; s = poly("#04202F", P(-.15, -.15), P(6.15, -.15), P(6.15, 6.15), P(-.15, 6.15))
    for r_ in range(6):
        for c in range(6):
            short = 100 - CITY[c][1][r_]; hh = short * (4.1 if ph else 4.4); bad = c < 2; q = short / 28; top = mix("#FFE08A", "#FFB400", q) if bad else mix("#46BFE3", "#BFF1FF", 1 - q * 1.6 if q < .6 else 0); L, R_ = (mix(top, "#5A3200" if bad else "#064C68", .38), mix(top, "#5A3200" if bad else "#064C68", .62)); a, b, A, B = c + .1, r_ + .1, c + .9, r_ + .9; e = lambda p: (p[0], p[1] - hh)
            s += f'<g class="up" style="animation-delay:{(r_+c)*.06:.2f}s">' + poly(L, P(a, B), P(A, B), e(P(A, B)), e(P(a, B))) + poly(R_, P(A, B), P(A, b), e(P(A, b)), e(P(A, B))) + poly(top, e(P(a, b)), e(P(A, b)), e(P(A, B)), e(P(a, B))) + "</g>"
    for c, (n, _) in enumerate(CITY): a, b = P(c + .5, 6.25); s += text(n, a - 4, b + 11, 14.5, fill=YEL if c < 2 else WHITE, w="600", anchor="end")
    for r_, n in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun"]): a, b = P(6.25, r_ + .5); s += text(n, a + 4, b + 11, 13.5, fill="#BFE9F7")
    return s + text("Taller means further below plan", (240 if ph else 628), (y + h + 2 if ph else 420), 15.5 if ph else 15, fill="#BFE9F7", anchor="middle"), css

def cards(ph):
    card("knot", "Founder. Live at IIT Gandhinagar", "KNOT", ["Good campus events were", "buried in email. AI now", "reads the inbox and shows", "students who’s going."], ["Good campus events were buried in", "email. AI now reads the inbox and", "shows students who’s going."], [("Live", ["used by students", "on campus"]), ("Solo", ["problem, PRD,", "design and build"])], v_knot, "KNOT, live at IIT Gandhinagar. Three real screens with example people and events. Below, an email's path: AI reads it, publishes it if sure, and asks a person if not.", ph, 478, ("#1E0F5C", "#5636E8"))
    card("mirro", "Full-stack build. Live demo", "Mirro", ["A whiteboard for many", "people at once, even", "offline. AI sorts the mess", "into themes."], ["A whiteboard for many people at once,", "even offline. AI sorts the mess into", "themes."], [("0.6 s", ["to open 2,000", "objects, once warm"]), ("2", ["servers live,", "kept in sync"])], v_mirro, "Mirro. A real board tilted in space while ten sticky notes lift off and land in the four themes the AI chose. Cursor names are examples.", ph, 340, ("#FFB81F", "#FFD45C"), NAVY, "#4A3A00", NAVY)
    card("clause-finder", "AI search. Live prototype", "Clause Finder", ["An AI that isn’t allowed to", "make up a rule. No exact", "quote from the law, no", "answer."], ["An AI that isn’t allowed to make up", "a rule. No exact quote from the law,", "no answer."], [("63 to 84%", ["right clause in the top five,", "19 held-out questions"])], v_clause, "Clause Finder. A real answer from the live app: the quote from clause 6.7.3 is highlighted, then stamped as checked. The right clause is in the top five for 84% of test questions, against 63% for keyword search.", ph, 390, ("#04332B", "#0F8069"), WHITE, "#CDEFE5")
    card("medrag", "Retrieval pipeline. Command line", "MedRAG", ["616 pages of clinical", "guidelines. It finds the", "page that answers you, or", "says it can’t."], ["616 pages of clinical guidelines. It", "finds the page that answers you, or", "says it can’t."], [("13 of 13", ["test questions had a right", "page in the top five"])], v_medrag, "MedRAG. 616 points of light, one per guideline page. For each question, lines reach out to the pages that answer it.", ph, 500, ("#3D0716", "#A31A38"), WHITE, "#FFD6DF")
    card("tensile", "Solo build. Live in the browser", "Tensile", ["Pull strings out of thin", "air and play them with", "your fingers. Every sound", "is synthesized live."], ["Pull strings out of thin air and play", "them with your fingers. Every sound", "is synthesized live."], [("0", ["audio samples:", "string physics only"]), ("5", ["stages, every one", "drawn in code"])], v_tensile, "Tensile. A real frame from the app, a village chaupal at dusk, with glowing strings that vibrate, and three more of its stages: a paan shop, a highway dhaba and a Diwali rooftop.", ph, 330, ("#1A0830", "#6A2C8E"), WHITE, "#F0D9FF", "#FFC38A")
    card("bank-triage", "Team project. I owned product and field tests", "Bank support triage", ["Every message goes to the", "right desk, or to a person", "when the AI isn’t sure."], ["Every message goes to the right desk,", "or to a person when the AI isn’t sure."], [("0", ["of 240 fraud", "messages missed"]), ("Rs 3,201", ["per 1,000 messages,", "down from Rs 12,000"])], v_bank, "Bank support triage. All 3,380 test messages flow to eight places, drawn to scale: cards 704, charges 565, transfers 335, account 319, top-ups 312, fraud 218, cash 152, and 775 to a person. No fraud message went to a wrong desk.", ph, 400, ("#050F33", "#1D49CF"))
    card("hotel-oversell", "Team project. I built the cost rule and models", "Hotel overselling", ["How many extra rooms can", "a hotel sell without turning", "a guest away?"], ["How many extra rooms can a hotel sell", "without turning a guest away?"], [("35%", ["cheaper than", "a flat rule"]), ("6.8", ["guests moved per", "1,000. Limit is 10"])], v_hotel, "Hotel overselling. Three towers with one lit window for every EUR 50,000 of cost over 486 hotel nights: no extra rooms 4.83 million, a flat rule 2.02 million, our model 1.32 million.", ph, 440, ("#0E0829", "#4A2F9E"), WHITE, "#D6CCFF")
    card("kalpa-health", "Team project. I led the business analysis", "Kalpa Health", ["Bookings grew 5% against", "an 18% plan. Every city", "missed, but two had a", "different problem."], ["Bookings grew 5% against an 18% plan.", "Every city missed, but two had a", "different problem."], [("74%", ["of the gap was", "the plan itself"]), ("568,007", ["bookings", "analysed"])], v_kalpa, "Kalpa Health. A 3D grid of six cities by six months, where taller bars are further below plan. Jaipur and Chennai stand out in yellow.", ph, 370, ("#03202F", "#0B6F92"), WHITE, "#CBEFFA")

# ---------- experience, in numbers ----------
def impact(ph):
    W, H = (480, 900) if ph else (840, 420); m = 30 if ph else 44; css = "@keyframes rg{0%{stroke-dashoffset:100}18%,100%{stroke-dashoffset:var(--e)}}.rg{animation:rg 10s cubic-bezier(.2,.7,.2,1) infinite}@keyframes dt{0%{opacity:.15}3%,100%{opacity:1}}.dt{animation:dt 10s both infinite}"
    s = glow("bg", W, H, W * .5, H * .55, W * .75, "#071340", "#1A4BD8") + text("What I moved before this", m - 2, 72 if ph else 78, 34 if ph else 46, w="800")
    def ring(cx, cy, r_, pct, col): return f'<g transform="rotate(-90 {cx} {cy})" fill="none" stroke-width="15"><circle cx="{cx}" cy="{cy}" r="{r_}" stroke="#fff" stroke-opacity=".16"/><circle class="rg" style="--e:{100-pct}" pathLength="100" stroke-dasharray="100" stroke-dashoffset="{100-pct}" stroke-linecap="round" cx="{cx}" cy="{cy}" r="{r_}" stroke="{col}"/></g>' + text(f"{pct}%", cx, cy + 13, 36, w="800", anchor="middle")
    dots = lambda x, y, p: "".join(f'<circle class="dt" style="animation-delay:{(q%25)*.05+(q//25)*.04:.2f}s" cx="{x+(q%25)*p:.1f}" cy="{y+(q//25)*p:.1f}" r="{p*.33:.1f}" fill="{YEL}"/>' for q in range(250))
    lab = lambda x, y, a, b: lines(a, x, y, 17.5, 23, w="600") + lines(b, x, y + 23 * len(a) + 3, 14.6, 19, fill=SOFT)
    if ph:
        s += ring(98, 180, 58, 66, YEL) + lab(180, 158, ["less operational", "workload"], ["Intervue, by automating", "onboarding, 2024 to 2025"]) + ring(98, 344, 58, 40, "#8FB0FF") + lab(180, 322, ["fewer interview", "drop-offs"], ["Intervue, product", "operations intern"])
        s += text("25,000+", m, 480, 46, fill=YEL, w="800") + dots(m + 4, 504, 16.6) + lab(m, 700, ["customers reached"], ["Team Innovation, growth and product", "operations, 2023 to 2024. One dot is 100."]) + text("7th", m, 830, 58, fill=YEL, w="800") + lab(150, 800, ["in India"], ["MeitY product hackathon,", "Government of India, 2025"])
    else:
        s += ring(114, 192, 60, 66, YEL) + lab(m, 300, ["less operational", "workload"], ["Intervue, by automating", "onboarding"]) + ring(294, 192, 60, 40, "#8FB0FF") + lab(226, 300, ["fewer interview", "drop-offs"], ["Intervue, product", "operations intern"])
        s += text("25,000+", 408, 160, 44, fill=YEL, w="800") + dots(412, 182, 8.2) + lab(408, 300, ["customers reached"], ["Team Innovation, growth", "and product operations.", "One dot is 100 people"]) + text("7th", 660, 226, 84, fill=YEL, w="800") + lab(662, 300, ["in India"], ["MeitY product", "hackathon, 2025"])
    save("impact", ph, W, H, "What I moved before this", "66% less operational workload and 40% fewer interview drop-offs at Intervue. 25,000+ customers reached at Team Innovation. 7th in India at the MeitY product hackathon.", s, css, "#071340")

# ---------- skills against projects ----------
PJ = [["KNOT"], ["Mirro"], ["Clause", "Finder"], ["MedRAG"], ["Tensile"], ["Bank", "triage"], ["Hotel"], ["Kalpa"]]
SK = [("LLM features", "Gemini, structured output", "11110000"), ("Search and RAG", "Embeddings, BM25, reranking", "00110000"), ("Safety checks", "Guardrails, human review", "11110100"), ("Testing AI", "Held-out sets, error checks", "00110110"), ("Machine learning", "scikit-learn, calibration", "00000110"), ("Vision and audio", "MediaPipe, Web Audio, DSP", "00001000"), ("Full stack", "React, Next.js, Node.js", "11000000"), ("Data", "SQL, pandas, PostgreSQL, Redis", "11000111"), ("Product", "User research, PRDs, analysis", "10000101")]
def skills(ph):
    W, H = (480, 860) if ph else (840, 700); m = 30 if ph else 44; x0, st = (222, 30) if ph else (322, 64); y0, rw = (242, 64) if ph else (186, 53); css = "@keyframes pp{0%{transform:scale(0)}4%{transform:scale(1.25)}7%,100%{transform:none}}.pp{transform-box:fill-box;transform-origin:center;animation:pp 12s both infinite}"
    s = text("Skills, with proof", m - 2, 76 if ph else 82, 40 if ph else 46, fill=NAVY, w="800")
    for c, n in enumerate(PJ):
        X = x0 + c * st
        s += f'<g transform="rotate(-62 {X+4} {y0-34})">{text(" ".join(n), X + 4, y0 - 34, 14.5, fill=COB, w="600")}</g>' if ph else lines(n, X, y0 - 32 - (len(n) - 1) * 17, 14.8, 17, fill=COB, w="600", anchor="middle")
    for r_, (n, t, on) in enumerate(SK):
        Y = y0 + r_ * rw; s += f'<rect x="{m-14}" y="{Y-rw/2+2:.0f}" width="{W-2*m+28}" height="{rw-4}" rx="10" fill="{"#EDF2FF" if r_ % 2 == 0 else "#F8FAFF"}"/>' + text(n, m, Y - 2, 18 if ph else 18.5, fill=NAVY, w="800") + (text(t, m, Y + 18, 14.4, fill="#4B5B8C") if not ph else text(t.split(", ")[0] + ("" if len(t.split(", ")[0]) > 11 else ", " + t.split(", ")[1]), m, Y + 18, 14, fill="#4B5B8C"))
        idx = [c for c in range(len(PJ)) if on[c] == "1"]; X = lambda c: x0 + c * st
        s += f'<path stroke="#B9CBFF" stroke-width="{4 if ph else 6}" stroke-linecap="round" d="M{X(idx[0])} {Y}H{X(idx[-1])}"/>'
        for c in range(len(PJ)): s += f'<circle class="pp" style="animation-delay:{r_*.09+c*.06:.2f}s" cx="{X(c)}" cy="{Y}" r="{10 if ph else 13}" fill="{COB if c < 5 else YEL}" stroke="#fff" stroke-width="3"/>' if on[c] == "1" else f'<circle cx="{X(c)}" cy="{Y}" r="{3 if ph else 4}" fill="#C6D2F2"/>'
    yk = H - 26; s += f'<circle cx="{m+7}" cy="{yk-5}" r="7" fill="{COB}"/>' + text("My own projects", m + 22, yk, 15, fill=NAVY) + f'<circle cx="{m+167}" cy="{yk-5}" r="7" fill="{YEL}"/>' + text("Team projects", m + 182, yk, 15, fill=NAVY)
    save("skills", ph, W, H, "Skills, with proof", "A grid of skills against projects. " + ". ".join(f"{n} ({t}): " + ", ".join(" ".join(PJ[c]) for c in range(len(PJ)) if on[c] == "1") for n, t, on in SK) + ".", s, css, "#F8FAFF")

def button(n, label, main=False):
    w = width(label, 21, "600") + 48; p = os.path.join(OUT, "links", n + ".svg"); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(svg(round(w), 50, label, label, f'<rect x="1.5" y="1.5" width="{w-3:.0f}" height="47" rx="10" fill="{YEL if main else COB}"/>' + text(label, w / 2, 32.5, 21, fill=NAVY if main else WHITE, w="600", anchor="middle")))

if __name__ == "__main__":
    want = sys.argv[1:]; go = lambda n: not want or n in want
    for ph in (0, 1):
        if go("hero"): hero(ph); hero(ph, True)
        if go("cards"): cards(ph)
        if go("impact"): impact(ph)
        if go("skills"): skills(ph)
    if go("links"): button("portfolio", "Portfolio", True); button("linkedin", "LinkedIn"); button("email", "Email")
