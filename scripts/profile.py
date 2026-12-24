"""Draws every static graphic on the profile, in a wide and a phone version.
Run: python3 scripts/profile.py (standard library only)."""
import base64, os, re
from svgkit import text, lines, width, svg

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets")
BG, PANEL, LINE, CELL = "#081026", "#0E1A3A", "#263A78", "#1B2A57"
BLUE, CYAN, WHITE, SOFT = "#2E6BFF", "#62DFFF", "#F4F8FF", "#AEBFE6"

def save(name, phone, s):
    p = os.path.join(OUT, name + ("-phone" if phone else "") + ".svg"); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(s); print(os.path.relpath(p, OUT), len(s) // 1024, "KB")

def panel(w, h, inner):
    return (f'<defs><clipPath id="f"><rect width="{w}" height="{h}" rx="16"/></clipPath></defs><g clip-path="url(#f)"><rect width="{w}" height="{h}" fill="{BG}"/>{inner}</g>'
            f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="15.3" fill="none" stroke="{LINE}" stroke-width="1.5"/>')

def pic(name, x, y, w, h, extra=""):
    b = base64.b64encode(open(os.path.join(HERE, "shots", name), "rb").read()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMin slice" href="data:image/jpeg;base64,{b}" {extra}/>'

def tick(x, y, c=CYAN): return f'<circle cx="{x}" cy="{y}" r="12" fill="{c}"/><path fill="none" stroke="{BG}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" d="M{x-5.5} {y+.5}l4 4 7.5-8.5"/>'
def dash(x, y): return f'<circle cx="{x}" cy="{y}" r="11" fill="none" stroke="{SOFT}" stroke-width="2.4"/><path stroke="{SOFT}" stroke-width="2.6" stroke-linecap="round" d="M{x-4.5} {y}h9"/>'

# ---------- banner: two real questions put to Clause Finder ----------
def hero(ph):
    W, H = (480, 968) if ph else (840, 500); x = 34 if ph else 44; T = 9  # seconds per question
    css = f"""@keyframes a{{0%,49.9%{{opacity:1}}50%,100%{{opacity:0}}}}@keyframes b{{0%,49.9%{{opacity:0}}50%,100%{{opacity:1}}}}
.a{{animation:a {2*T}s step-end infinite}}.b{{opacity:0;animation:b {2*T}s step-end infinite}}
@keyframes ty{{0%{{transform:translateX(0)}}9%,100%{{transform:translateX(430px)}}}}@keyframes ty2{{0%,9%{{transform:translateX(0)}}18%,100%{{transform:translateX(430px)}}}}
.c1{{transform:translateX(430px);animation:ty {T}s steps(34) infinite}}.c2{{transform:translateX(430px);animation:ty2 {T}s steps(34) infinite}}
@keyframes re{{0%,52%{{opacity:0;transform:translateY(10px)}}57%,96%{{opacity:1;transform:none}}99%,100%{{opacity:0;transform:none}}}}.re{{animation:re {T}s ease-out infinite}}
@keyframes bob{{0%{{transform:none}}4%{{transform:translateY(-11px)}}10%,100%{{transform:none}}}}.w{{animation:bob {T}s ease-in-out infinite}}
@keyframes lit{{0%{{opacity:0}}4%{{opacity:1}}12%,100%{{opacity:0}}}}.w .g{{opacity:0;animation:lit {T}s ease-in-out infinite;animation-delay:inherit}}
@keyframes cand{{0%,36%{{transform:none}}41%,46%{{transform:translateY(-22px)}}51%,100%{{transform:none}}}}.cd{{animation:cand {T}s cubic-bezier(.3,1.4,.5,1) infinite}}
@keyframes cl{{0%,36%{{opacity:0}}41%,46%{{opacity:1}}51%,100%{{opacity:0}}}}.cd .g{{opacity:0;animation:cl {T}s infinite}}
@keyframes win{{0%,36%{{transform:none}}41%,46%{{transform:translateY(-22px)}}52%,94%{{transform:translateY(-58px)}}99%,100%{{transform:none}}}}.wn{{transform:translateY(-58px);animation:win {T}s cubic-bezier(.3,1.3,.5,1) infinite}}
@keyframes wl{{0%,36%{{opacity:0}}41%,95%{{opacity:1}}99%,100%{{opacity:0}}}}.wn .g{{animation:wl {T}s infinite}}
@keyframes beam{{0%,49%{{opacity:0;transform:scaleY(0)}}55%{{opacity:1;transform:none}}94%{{opacity:.85;transform:none}}98%,100%{{opacity:0;transform:none}}}}#beam{{transform-box:fill-box;transform-origin:50% 100%;animation:beam {T}s ease-out infinite}}
@keyframes glow{{50%{{opacity:.55}}}}#glow{{animation:glow 6s ease-in-out infinite}}"""
    if ph: px, py, pw, qs, bh, ql, u, top = 24, 322, 432, 20, 82, 29, 19.2, 508
    else: px, py, pw, qs, bh, ql, u, top = 440, 32, 366, 17, 72, 24, 16.2, 188
    v = u / 2; N = 16; ox = px + 6 * u + (pw - 22 * u) / 2; oy = top
    s = f'<defs><radialGradient id="gl"><stop stop-color="#1F4FD8" stop-opacity=".72"/><stop offset="1" stop-color="#1F4FD8" stop-opacity="0"/></radialGradient><linearGradient id="be" x2="0" y2="1"><stop stop-color="{CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".8"/></linearGradient></defs><ellipse id="glow" cx="{ox+5*u:.0f}" cy="{oy+11*v:.0f}" rx="{17*u:.0f}" ry="{12*u:.0f}" fill="url(#gl)"/>'
    if ph:
        s += lines(["Pritam", "Chavhan"], x - 3, 98, 84, 76, w="800")
        s += text("AI Engineer", x, 228, 34, w="600") + lines(["GenAI developer and", "technical product builder"], x, 262, 24, 31, fill=SOFT)
    else:
        s += lines(["Pritam", "Chavhan"], x - 3, 120, 80, 72, w="800")
        s += text("AI Engineer", x, 250, 32, w="600") + lines(["GenAI developer and", "technical product builder"], x, 284, 21, 28, fill=SOFT)
        s += lines(["I build AI that shows its evidence,", "and says when it doesn’t know."], x, 384, 20, 27, fill=CYAN, w="600") + text("Studying Agentic AI at IIT Gandhinagar", x, 452, 16, fill=SOFT)
    tx = px + 20
    q = lambda rows: "".join(text(r, tx, py + (35 if ph else 31) + i * ql, qs, fill=WHITE) + f'<rect class="c{i+1}" x="{px+8}" y="{py + 11 + i*ql}" width="{pw-16}" height="{ql+1}" fill="{PANEL}"/>' for i, r in enumerate(rows))
    s += f'<clipPath id="qb"><rect x="{px}" y="{py}" width="{pw}" height="{bh}" rx="12"/></clipPath><g clip-path="url(#qb)"><rect x="{px}" y="{py}" width="{pw}" height="{bh}" fill="{PANEL}"/>'
    s += f'<g class="a">{q(["Can the rainwater from my roof be", "drained onto my neighbour’s plot?"])}</g><g class="b">{q(["What if my house was built without", "following the approved plan?"])}</g></g>'
    s += f'<rect x="{px}" y="{py}" width="{pw}" height="{bh}" rx="12" fill="none" stroke="{BLUE}" stroke-width="2"/>'
    s += text("Searching 94 clauses of building rules", px, py + bh + (30 if ph else 24), 18 if ph else 14.5, fill=SOFT)
    # 94 blocks, one per clause, drawn back to front so a rising block hides behind the ones in front
    P = lambda a, b: (ox + (a - b) * u, oy + (a + b) * v)
    poly = lambda c, *ps: f'<path fill="{c}" d="M' + "L".join(f"{a:.1f} {b:.1f}" for a, b in ps) + 'z"/>'
    def block(c, r, deep, roof, left, right):
        a, b, A, B = c + .08, r + .08, c + .92, r + .92; dn = lambda p: (p[0], p[1] + deep)
        return poly(left, P(a, B), P(A, B), dn(P(A, B)), dn(P(a, B))) + poly(right, P(A, B), P(A, b), dn(P(A, b)), dn(P(A, B))) + poly(roof, P(a, b), P(A, b), P(A, B), P(a, B))
    e1, e2, e3 = P(0, 6), P(14, 6), P(16, 5.2); s += f'<clipPath id="pl"><path d="M0 0H{W}V{e3[1]-4:.0f}L{e3[0]:.0f} {e3[1]-4:.0f}L{e2[0]:.0f} {e2[1]-8:.0f}L{e1[0]:.0f} {e1[1]-4:.0f}L0 {e1[1]:.0f}z"/></clipPath>'
    win, cands = (12, 3), [(5, 1), (8, 4), (3, 3), (10, 0)]
    # which block is which clause: numbered so that clause 6.7.3 (the 15th) is the one that rises
    for c, r in sorted(((c, r) for r in range(6) for c in range(N) if r * N + c < 94), key=lambda t: (t[0] + t[1], t[0])):
        d = 1.55 + (c + r) * .075; norm = block(c, r, 15, "#2F4C9E", "#1D3069", "#152350"); hot = block(c, r, 15, BLUE, "#1D49BE", "#163A9A")
        if (c, r) == win:
            f = block(c, r, 72, "#2F4C9E", "#1D3069", "#152350"); g = block(c, r, 72, CYAN, "#2F9BD6", "#1E74B0"); bx, by = P(c + .5, r + .5)
            s += f'<g clip-path="url(#pl)"><g class="a"><path id="beam" fill="url(#be)" d="M{bx-u*.8:.1f} {by-58:.1f}V{by-58-(66 if ph else 58):.1f}H{bx+u*.8:.1f}V{by-58:.1f}L{bx:.1f} {by-58+v*.8:.1f}z"/><g class="wn">{f}<g class="g">{g}</g></g></g><g class="b"><g class="cd">{f}<g class="g">{block(c, r, 72, BLUE, "#1D49BE", "#163A9A")}</g></g></g></g>'
        elif (c, r) in cands: s += f'<g clip-path="url(#pl)"><g class="cd">{block(c, r, 38, "#2F4C9E", "#1D3069", "#152350")}<g class="g">{block(c, r, 38, BLUE, "#1D49BE", "#163A9A")}</g></g></g>'
        else: s += f'<g class="w" style="animation-delay:{d:.2f}s">{norm}<g class="g">{hot}</g></g>'
    ry = oy + 22 * v + (26 if ph else 18); rx = px + 34; hs, bs = (22, 19) if ph else (18.5, 15.5); ld = 26 if ph else 21
    s += f'<g class="a"><g class="re">{tick(px+12, ry+15)}{text("No. Clause 6.7.3 says so.", rx, ry+22, hs, w="600")}{lines(["“No rainwater from the roof shall be", "drained in the adjoining property.”"], rx, ry+22+ld+3, bs, ld, fill=SOFT)}{text("Quote checked word for word", rx, ry+25+3*ld+3, bs, fill=CYAN, w="600")}</g></g>'
    s += f'<g class="b"><g class="re">{dash(px+12, ry+15)}{text("Not enough verified information", rx, ry+22, hs, w="600")}{lines(["The rules it has loaded don’t cover", "this, so it doesn’t guess."], rx, ry+22+ld+3, bs, ld, fill=SOFT)}</g></g>'
    if ph: s += f'<path stroke="{LINE}" d="M34 {H-94}H446"/>' + lines(["I build AI that shows its evidence, and", "says when it doesn’t know."], x, H - 58, 21.5, 29, fill=CYAN, w="600")
    save("hero", ph, svg(W, H, "Pritam Chavhan, AI Engineer, GenAI developer and technical product builder",
        "I build AI that shows its evidence, and says when it doesn't know. Studying Agentic AI at IIT Gandhinagar. The animation shows two real questions put to Clause Finder, with one block for each of its 94 clauses: one question is answered with a checked quote from clause 6.7.3, the other is refused because the rules loaded don't cover it.", panel(W, H, s), css))

# ---------- project cards ----------
def card(name, title, state, rows, prows, visual, desc, ph, css=""):
    W, H = (480, 640) if ph else (840, 400); x = 34 if ph else 44
    y = 56 if ph else 118
    s = f'<circle cx="{x+6}" cy="{y-6}" r="6" fill="{CYAN}"/>' + text(state, x + 22, y, 20 if ph else 16, fill=CYAN, w="600")
    s += text(title, x - 2, y + (66 if ph else 66), 60 if ph else 54, w="800")
    s += lines(prows if ph else rows, x, y + (108 if ph else 108), 23 if ph else 20, 32 if ph else 28, fill=SOFT)
    vis, vcss = visual(ph)
    save("projects/" + name, ph, svg(W, H, title, desc, panel(W, H, vis + s), css + vcss))

CF = 'class="fa"'
FADE = "@keyframes fa{0%,40%{opacity:0}48%,92%{opacity:1}100%{opacity:0}}.fa{animation:fa 9s ease-in-out infinite}"

MCSS = "@keyframes ml{0%{opacity:0;transform:translate(0,0) rotate(-14deg)}14%{opacity:1}76%{opacity:1}100%{opacity:0;transform:translate(var(--x),var(--y)) rotate(8deg) scale(.5)}}.ml{opacity:0;animation:ml 5s cubic-bezier(.5,0,.6,1) infinite}@keyframes fl{50%{transform:translateY(-7px)}}.ph{animation:fl 6s ease-in-out infinite}"
def MAIL(ph):  # campus mail on its way into the feed
    s = ""; tx, ty = (240, 420) if ph else (606, 190)
    for i, (x, y) in enumerate([(60, 262), (420, 262), (130, 252), (350, 252)] if ph else [(380, 22), (800, 26), (360, 330), (470, 18), (735, 20)]):
        s += f'<g class="ml" style="--x:{tx-x}px;--y:{ty-y}px;animation-delay:{i*1.0-5:.1f}s"><rect x="{x-15}" y="{y-10}" width="30" height="21" rx="3" fill="{BLUE}"/><path fill="none" stroke="{WHITE}" stroke-width="2" d="M{x-13} {y-8}l13 10 13-10"/></g>'
    return s
def v_knot(ph):
    s = ""
    for i, (n, x, y) in enumerate([(1, 24, 296), (2, 170, 268), (4, 316, 296)] if ph else [(1, 392, 74), (2, 539, 40), (4, 686, 74)]):
        w, h = 140 if ph else 134, 303 if ph else 290
        if i == 1: s += MAIL(ph)
        s += f'<clipPath id="p{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18"/></clipPath><g class="ph" style="animation-delay:-{i*2}s"><rect x="{x-6}" y="{y-6}" width="{w+12}" height="{h+12}" rx="24" fill="#02060F" stroke="{LINE}" stroke-width="1.5"/><g clip-path="url(#p{i})">{pic(f"knot{n}.jpg", x, y, w, h)}{pic('knot3.jpg', x, y, w, h, CF) if i == 1 else ''}</g></g>'
    return s, FADE + MCSS

FROM = [(218, 134), (518, 146), (76, 166), (665, 168), (370, 172), (244, 260), (538, 270), (96, 290), (678, 294), (388, 296)]
TO = [(94, 276), (95, 384), (95, 170), (470, 168), (284, 169), (96, 492), (660, 276), (660, 169), (284, 278), (284, 384)]
THEMES = [(74, 135, 163, 470), (263, 135, 162, 362), (452, 135, 162, 149), (639, 135, 162, 256)]
def v_mirro(ph):  # the same ten notes, cut from one real board, travel to where the AI put them
    x, y, w = (24, 262, 432) if ph else (396, 40, 420); k = w / 852; h = 696 * k
    css = "@keyframes th{0%,24%{opacity:0;transform:translateY(12px)}32%,88%{opacity:1;transform:none}94%,100%{opacity:0;transform:none}}.th{animation:th 10s ease-out infinite}"
    s = f'<clipPath id="m"><rect width="852" height="696" rx="24"/></clipPath><g transform="translate({x} {y}) scale({k:.4f})"><g clip-path="url(#m)">{pic("board.jpg", 0, 0, 852, 696)}'
    for i, (a, b, c, d) in enumerate(THEMES): s += pic(f"theme{i}.jpg", a, b, c, d, f'class="th" style="animation-delay:{i*.12:.2f}s"')
    for i, ((a, b), (c, d)) in enumerate(zip(FROM, TO)):
        r = (-5, 4, -3, 6, 3, -6, 5, -4, 4, -5)[i]; t = 22 + i * 1.3
        css += f"@keyframes n{i}{{0%,{t:.1f}%{{transform:translate({a-c}px,{b-d}px);animation-timing-function:cubic-bezier(.6,0,.2,1)}}{t+4:.1f}%{{transform:translate({(a-c)/2:.0f}px,{(b-d)/2-26:.0f}px) scale(1.12);animation-timing-function:cubic-bezier(.3,0,.2,1.2)}}{t+9:.1f}%,88%{{transform:none;animation-timing-function:cubic-bezier(.6,0,.3,1)}}95%,100%{{transform:translate({a-c}px,{b-d}px)}}}}#n{i}{{transform-origin:{c+60}px {d+47}px;animation:n{i} 10s infinite}}"
        s += f'<g id="n{i}"><rect x="{c-1}" y="{d+3}" width="122" height="95" rx="4" fill="#1B2A57" opacity=".16"/>{pic(f"note{i}.jpg", c, d, 120, 94)}</g>'
    return s + "</g></g>", css

def v_clause(ph):
    x, y, k = (24, 268, .66) if ph else (428, 44, .62)
    w, h = 820 * k, 520 * k; W0 = x + (296 if ph else 262)
    css = "@keyframes hl{0%,20%{transform:scaleX(0)}45%,90%{transform:scaleX(1)}100%{transform:scaleX(1);opacity:0}}#hl{transform-box:fill-box;transform-origin:0 0;animation:hl 7s ease-in-out infinite;mix-blend-mode:multiply}"
    s = f'<clipPath id="c"><rect x="{x}" y="{y}" width="{w:.0f}" height="{h:.0f}" rx="12"/></clipPath><g clip-path="url(#c)">{pic("clause.jpg", x, y, round(w), round(h))}<rect id="hl" x="{x+46*k:.0f}" y="{y+308*k:.0f}" width="{568*k:.0f}" height="{32*k:.0f}" fill="#6FD9FF"/></g><g id="st"><rect x="{W0-22}" y="{y+h-54:.0f}" width="{170}" height="40" rx="20" fill="{BLUE}"/>{tick(W0, y + h - 34, WHITE)}{text("Quote matches", W0 + 20, y + h - 28, 17, w="600")}</g>'
    css += "@keyframes st{0%,44%{opacity:0;transform:scale(.4)}50%{opacity:1;transform:scale(1.12)}54%,92%{opacity:1;transform:none}98%,100%{opacity:0;transform:none}}#st{transform-box:fill-box;transform-origin:center;animation:st 7s infinite}"
    return s, css

ASKS = [("Malaria vaccine schedule", [15, 154, 155, 156], "WHO guideline, pages 15 and 154 to 156"), ("Diagnosing malaria", [164, 166], "WHO guideline, pages 164 and 166"), ("ARNI and ACE inhibitors in heart failure", [512], "2022 heart failure guideline, page 34")]
def v_medrag(ph):
    n = 28; pit = 15.4 if ph else 13.6; x, y = (24, 262) if ph else (424, 34); g = pit * .76
    s = f'<defs><pattern id="pg" x="{x}" y="{y}" width="{pit}" height="{pit}" patternUnits="userSpaceOnUse"><rect width="{g:.1f}" height="{g:.1f}" rx="2" fill="#24386F"/></pattern></defs><rect x="{x}" y="{y}" width="{n*pit:.1f}" height="{22*pit:.1f}" fill="url(#pg)"/>'
    css = "@keyframes q{0%{opacity:0}3%,31%{opacity:1}33.3%,100%{opacity:0}}.q{opacity:0;animation:q 15s infinite both}.q1{animation-delay:-15s;opacity:1}.q2{animation-delay:-10s}.q3{animation-delay:-5s}@media (prefers-reduced-motion:reduce){.q1{opacity:1}}"
    s += f'<defs><linearGradient id="sg" x2="1"><stop stop-color="{BLUE}" stop-opacity="0"/><stop offset=".85" stop-color="{BLUE}" stop-opacity=".75"/><stop offset="1" stop-color="{CYAN}"/></linearGradient><clipPath id="gr"><rect x="{x}" y="{y}" width="{n*pit:.0f}" height="{22*pit:.0f}"/></clipPath></defs><g clip-path="url(#gr)"><rect id="sb" x="{x-110}" y="{y}" width="110" height="{22*pit:.0f}" fill="url(#sg)" style="mix-blend-mode:screen"/></g>'
    css += f"@keyframes sb{{0%{{transform:none}}26%,100%{{transform:translateX({n*pit+112:.0f}px)}}}}rect#sb{{animation:sb 5s linear infinite}}@keyframes pop{{0%,18%{{transform:scale(0)}}26%{{transform:scale(1.5)}}32%,100%{{transform:none}}}}.pop{{transform-box:fill-box;transform-origin:center;animation:pop 5s infinite}}"
    for i, (a, ps, b) in enumerate(ASKS):
        cells = "".join(f'<rect class="pop" x="{x+((p-1)%n)*pit-3:.1f}" y="{y+((p-1)//n)*pit-3:.1f}" width="{g+6:.1f}" height="{g+6:.1f}" rx="4" fill="{CYAN}" stroke="{BG}" stroke-width="2"/>' for p in ps)
        ly = y + 22 * pit + (27 if ph else 25)
        s += f'<g class="q q{i+1}">{cells}{text(a, x, ly - 3, 18 if ph else 15.5, w="600")}{"" if ph else text(b, x, ly + 18, 14.5, fill=SOFT)}</g>'
    return s, css

# ---------- architecture diagrams ----------
class Diagram:
    def __init__(self, w, h, ph): self.w, self.h, self.ph, self.s, self.a = w, h, ph, "", ""; self.t, self.u = (20, 16.5) if ph else (16.5, 13.8)
    def box(self, x, y, w, h, title, sub=(), kind=""):
        fill, st = {"": (PANEL, LINE), "ai": (BLUE, BLUE), "end": (BG, CYAN), "io": (BG, SOFT)}[kind]
        self.s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{st}" stroke-width="1.6"/>'
        sub = [sub] if isinstance(sub, str) else list(sub); L = self.u * 1.32; tot = self.t * .74 + len(sub) * L + (3 if sub else 0); ty = y + h / 2 - tot / 2 + self.t * .74
        self.s += text(title, x + w / 2, ty, self.t, w="600", anchor="middle") + lines(sub, x + w / 2, ty + L + 3, self.u, L, fill=WHITE if kind == "ai" else SOFT, anchor="middle")
        for q in [title]: assert width(q, self.t, "600") < w - 10, (q, width(q, self.t, "600"), w)
        for q in sub: assert width(q, self.u) < w - 8, (q, width(q, self.u), w)
    def go(self, d, end, both=False):
        self.a += f'<path d="{d}" fill="none" stroke="#4A63AE" stroke-width="2"/><path class="fl" d="{d}" fill="none" stroke="{CYAN}" stroke-width="2.6" pathLength="100"/>' + self.tip(*end) + (self.tip(*both) if both else "")
    def tip(self, x, y, dr):
        p = {"r": f"M{x} {y}l-9-5.5v11z", "d": f"M{x} {y}l-5.5-9h11z", "l": f"M{x} {y}l9-5.5v11z", "u": f"M{x} {y}l-5.5 9h11z"}[dr]; return f'<path fill="#7F97DC" d="{p}"/>'
    def note(self, s, x, y, **k): self.s += text(s, x, y, self.u, **{"fill": SOFT, **k})
    def out(self, name, title, desc):
        css = "@keyframes fl{from{stroke-dashoffset:12}to{stroke-dashoffset:-100}}.fl{stroke-dasharray:12 200;stroke-dashoffset:12;stroke-linecap:round;animation:fl 2.8s linear infinite}@media (prefers-reduced-motion:reduce){.fl{opacity:0}}"
        save("architecture/" + name, self.ph, svg(self.w, self.h, title, desc, panel(self.w, self.h, self.a + self.s), css))

def arch_medrag(ph):
    desc = "Two guideline PDFs, 616 pages, become page text, then 700-token chunks, then a keyword index and an embedding index. A question first gets a domain check, then runs through both searches. Reciprocal Rank Fusion merges the lists, a cross-encoder keeps the best five passages, and Gemini answers only from those, with document and page. If the passages don't support an answer it says there is insufficient evidence."
    if ph:
        D = Diagram(480, 860, 1); m = 240
        D.box(40, 28, 400, 58, "Question", (), "io"); D.go("M240 86V112", (240, 116, "d"))
        D.box(40, 116, 400, 72, "Which guideline?", "malaria, heart failure, or unclear"); D.go("M140 188V222", (140, 226, "d")); D.go("M340 188V222", (340, 226, "d"))
        D.box(40, 226, 194, 74, "Meaning", "MiniLM"); D.box(246, 226, 194, 74, "Keywords", "BM25"); D.go("M140 300V334", (140, 338, "d")); D.go("M340 300V334", (340, 338, "d"))
        D.box(40, 338, 400, 72, "Merge the two lists", "Reciprocal Rank Fusion"); D.go("M240 410V436", (240, 440, "d"))
        D.box(40, 440, 400, 72, "Rerank, keep the best 5", "cross-encoder"); D.go("M240 512V538", (240, 542, "d"))
        D.box(40, 542, 400, 72, "Gemini", "may use only those passages", "ai"); D.go("M140 614V648", (140, 652, "d")); D.go("M340 614V648", (340, 652, "d"))
        D.box(40, 652, 194, 88, "Answer", ("with document", "and page"), "end"); D.box(246, 652, 194, 88, "No answer", ("insufficient", "evidence"), "end")
        D.note("Index: 2 PDFs, 616 pages, split into", 40, 782); D.note("700-token chunks, searched both ways", 40, 806)
    else:
        D = Diagram(840, 420, 0)
        D.box(30, 40, 130, 70, "2 PDFs", "616 pages", "io"); D.go("M160 75H186", (190, 75, "r")); D.box(190, 40, 130, 70, "Page text", "PyMuPDF"); D.go("M320 75H346", (350, 75, "r")); D.box(350, 40, 150, 70, "Chunks", "700 tokens"); D.go("M425 110V146", (425, 150, "d")); 
        D.box(30, 194, 130, 70, "Question", (), "io"); D.go("M160 229H186", (190, 229, "r")); D.box(190, 194, 130, 70, "Domain check", "or “unclear”")
        D.go("M320 229H334V185H346", (350, 185, "r")); D.go("M320 229H334V273H346", (350, 273, "r"))
        D.box(350, 150, 150, 70, "Meaning search", "MiniLM embeddings"); D.box(350, 238, 150, 70, "Keyword search", "BM25")
        D.go("M500 185H514V229H526", (530, 229, "r")); D.go("M500 273H514V229H526", (530, 229, "r")); D.box(530, 194, 120, 70, "Merge lists", "RRF, k = 60"); D.go("M650 229H676", (680, 229, "r")); D.box(680, 194, 130, 70, "Rerank to 5", "cross-encoder")
        D.go("M745 264V316", (745, 320, "d")); D.box(680, 320, 130, 70, "Gemini", "passages only", "ai"); D.go("M680 355H654", (650, 355, "l"))
        D.box(326, 330, 324, 50, "Cited answer, or “insufficient evidence”", (), "end")
    D.out("medrag", "How MedRAG answers a question", desc)

def arch_clause(ph):
    desc = "An everyday question is matched to regulatory terms, then searched by keyword and by meaning. The lists are merged with Reciprocal Rank Fusion. Gemini drafts an answer with word-for-word quotes. Code then checks that every quote, number and clause number is real, and a second model call checks that the clauses answer this question. If either check fails, the AI text is withheld and only the original clauses are shown."
    if ph:
        D = Diagram(480, 880, 1)
        D.box(40, 28, 400, 58, "Question in everyday words", (), "io"); D.go("M240 86V112", (240, 116, "d"))
        D.box(40, 116, 400, 72, "Translate the wording", "“edge of my land” to “margin”"); D.go("M140 188V222", (140, 226, "d")); D.go("M340 188V222", (340, 226, "d"))
        D.box(40, 226, 194, 74, "Keywords", "BM25"); D.box(246, 226, 194, 74, "Meaning", "MiniLM"); D.go("M140 300V334", (140, 338, "d")); D.go("M340 300V334", (340, 338, "d"))
        D.box(40, 338, 400, 72, "Merge the two lists", "Reciprocal Rank Fusion"); D.go("M240 410V436", (240, 440, "d"))
        D.box(40, 440, 400, 72, "Gemini drafts", "with word-for-word quotes", "ai"); D.go("M240 512V538", (240, 542, "d"))
        D.box(40, 542, 400, 72, "Code checks the draft", "every quote, number and clause"); D.go("M240 614V640", (240, 644, "d"))
        D.box(40, 644, 400, 72, "Second model call", "does this answer the question?", "ai"); D.go("M140 716V750", (140, 754, "d")); D.go("M340 716V750", (340, 754, "d"))
        D.box(40, 754, 194, 88, "Passed", ("answer beside", "original text"), "end"); D.box(246, 754, 194, 88, "Failed", ("AI text is", "withheld"), "end")
    else:
        D = Diagram(840, 390, 0)
        D.box(30, 74, 130, 70, "Question", "everyday words", "io"); D.go("M160 109H186", (190, 109, "r")); D.box(190, 74, 150, 70, "Term map", "land edge to margin")
        D.go("M340 109H354V71H366", (370, 71, "r")); D.go("M340 109H354V147H366", (370, 147, "r")); D.box(370, 36, 160, 70, "Keyword search", "BM25"); D.box(370, 112, 160, 70, "Meaning search", "MiniLM embeddings")
        D.go("M530 71H544V109H556", (560, 109, "r")); D.go("M530 147H544V109H556", (560, 109, "r")); D.box(560, 74, 110, 70, "Merge", "RRF"); D.go("M670 109H692", (696, 109, "r")); D.box(696, 74, 116, 70, "Gemini", "drafts, quotes", "ai")
        D.go("M754 144V218", (754, 222, "d")); D.box(612, 222, 200, 78, "Code checks", ("quotes, numbers, clauses",)); D.go("M612 261H576", (572, 261, "l")); D.box(382, 222, 190, 78, "Second model call", ("does it answer this?",), "ai")
        D.go("M382 261H360V239H334", (330, 239, "l")); D.go("M382 261H360V325H334", (330, 325, "l")) 
        D.box(30, 206, 300, 66, "Passed", "answer beside the original clause", "end"); D.box(30, 292, 300, 66, "Failed", "AI text withheld, clauses shown", "end")
    D.out("clause-finder", "How Clause Finder checks an answer", desc)

def arch_mirro(ph):
    desc = "Each browser holds a Yjs document and saves to IndexedDB. It syncs over a websocket to one of two Node server instances, which check roles and share updates through Redis pub/sub. Postgres stores snapshots, an update log and the AI job queue. A separate worker claims jobs, calls Gemini, checks the plan and sends it back as an edit people can undo."
    if ph:
        D = Diagram(480, 800, 1)
        D.box(40, 28, 400, 88, "Browsers", ("React, Yjs document,", "offline copy in IndexedDB"), "io"); D.go("M240 124V166", (240, 174, "d"), (240, 116, "u")); D.note("websocket", 254, 152)
        D.box(40, 174, 194, 88, "Server 1", ("sync, API,", "roles")); D.box(246, 174, 194, 88, "Server 2", ("sync, API,", "roles")); D.go("M140 270V300", (140, 308, "d"), (140, 262, "u")); D.go("M340 270V300", (340, 308, "d"), (340, 262, "u"))
        D.box(40, 308, 400, 66, "Redis", "keeps both servers in step")
        D.go("M40 218H22V462H34", (40, 462, "r")); D.go("M440 218H458V462H446", (440, 462, "l"))
        D.box(40, 418, 400, 88, "Postgres", ("snapshots, update log,", "AI job queue")); D.go("M240 506V546", (240, 550, "d"))
        D.box(40, 550, 400, 72, "AI worker", "a separate process"); D.go("M240 630V664", (240, 672, "d"), (240, 622, "u"))
        D.box(40, 672, 400, 72, "Gemini", "JSON checked and repaired", "ai"); D.note("Results land as an edit you can undo", 40, 778)
    else:
        D = Diagram(840, 380, 0)
        D.box(30, 40, 180, 92, "Browser A", ("React, Yjs document", "offline: IndexedDB"), "io"); D.box(30, 218, 180, 92, "Browser B", ("React, Yjs document", "offline: IndexedDB"), "io")
        D.go("M218 86H292", (300, 86, "r"), (210, 86, "l")); D.go("M218 264H292", (300, 264, "r"), (210, 264, "l")); D.note("websocket", 224, 76); D.note("websocket", 224, 254)
        D.box(300, 40, 170, 92, "Server 1", ("sync and API", "checks roles")); D.box(300, 218, 170, 92, "Server 2", ("sync and API", "checks roles")); D.go("M385 140V145", (385, 150, "d"), (385, 132, "u")); D.go("M385 200V210", (385, 218, "d"), (385, 200, "u"))
        D.box(300, 150, 170, 50, "Redis pub/sub", ())
        D.go("M470 86H500V130H522", (530, 130, "r")); D.go("M470 264H500V170H522", (530, 170, "r")); D.box(530, 96, 280, 106, "Postgres", ("snapshots and update log", "AI job queue"))
        D.go("M610 202V240", (610, 248, "d")); D.box(530, 248, 134, 62, "AI worker", "own process"); D.go("M672 279H684", (692, 279, "r"), (664, 279, "l")); D.box(692, 248, 118, 62, "Gemini", "strict JSON", "ai")
        D.note("AI results arrive as an ordinary edit on the shared board, so anyone can undo or revert them.", 30, 350)
    D.out("mirro", "How Mirro keeps everyone in sync", desc)

# ---------- skills ----------
SKILLS = [
    ("Languages", ["Python:python", "TypeScript:typescript", "JavaScript:javascript", "SQL"]),
    ("Machine learning", ["scikit-learn:scikitlearn", "Hugging Face models:huggingface", "ONNX:onnx", "NumPy:numpy"]),
    ("LLM engineering", ["Gemini API:googlegemini", "Structured output", "Grounding checks", "Evaluation sets"]),
    ("RAG and retrieval", ["Embeddings", "BM25", "Rank fusion", "Cross-encoder reranking"]),
    ("Agentic AI", ["Background AI workers", "Second-model review", "Undo and human review"]),
    ("Backend and web", ["Node.js:nodedotjs", "Next.js:nextdotjs", "React:react", "WebSockets", "Yjs CRDTs"]),
    ("Databases", ["PostgreSQL:postgresql", "Supabase:supabase", "Redis:redis", "MySQL:mysql"]),
    ("Analytics and tools", ["Pandas:pandas", "Power BI", "Streamlit:streamlit", "GitHub Actions:githubactions", "Vercel:vercel"])]
def icon(n, x, y, s): return f'<path fill="{CYAN}" transform="translate({x:.1f} {y:.1f}) scale({s/24:.4f})" d="{re.search(' d="([^"]+)"', open(os.path.join(HERE, "icons", n + ".svg")).read()).group(1)}"/>'
def skills(ph):
    W = 480 if ph else 840; x0 = 28 if ph else 216; fs = 19 if ph else 15.5; ch = 42 if ph else 36; y = 34 if ph else 30; s = ""
    for k, (cat, items) in enumerate(SKILLS):
        if k: s += f'<path stroke="{LINE}" stroke-width="1" d="M28 {y-12 if not ph else y-16}H{W-28}"/>'
        if ph: s += text(cat, 28, y + 20, 22, w="600"); y += 36
        else: s += text(cat, 32, y + 24, 18.5, w="600")
        x = x0
        for it in items:
            n, _, ic = it.partition(":"); w = width(n, fs, "400") + 26 + (26 if ic else 0)
            if x + w > W - 24: x = x0; y += ch + 8
            s += f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{ch}" rx="8" fill="{PANEL}" stroke="{LINE}"/>' + (icon(ic, x + 11, y + ch / 2 - 9, 18) if ic else "") + text(n, x + 13 + (24 if ic else 0), y + ch / 2 + fs * .32, fs)
            x += w + 8
        y += ch + (34 if ph else 24)
    H = y - (6 if ph else 0)
    save("skills", ph, svg(W, H, "Technical skills", ". ".join(f"{c}: {', '.join(i.split(':')[0] for i in it)}" for c, it in SKILLS), panel(W, H, s)))

def button(n, label, main=False):
    w = width(label, 20, "600") + 44
    save("buttons/" + n, 0, svg(round(w), 46, label, label, f'<rect x="1" y="1" width="{w-2:.0f}" height="44" rx="9" fill="{BLUE if main else BG}" stroke="{BLUE}" stroke-width="2"/>' + text(label, w / 2, 30, 20, w="600", anchor="middle")))

if __name__ == "__main__":
    for ph in (0, 1):
        hero(ph)
        card("knot", "KNOT", "Live at IIT Gandhinagar", ["AI reads the campus inbox,", "finds the events and shows", "students who’s going."], ["AI reads the campus inbox, finds the", "events and shows who’s going."], v_knot, "KNOT, live at IIT Gandhinagar. Screens show tonight's events, a plan with 14 people going, and a chat. The people and events are examples.", ph)
        card("mirro", "Mirro", "Live demo", ["A whiteboard for many people", "at once, with an AI facilitator", "that sorts the mess."], ["A whiteboard for many people at once,", "with an AI that sorts the mess."], v_mirro, "Mirro. A real board with ten scattered sticky notes, then the same board after the AI grouped them into four named themes.", ph)
        card("clause-finder", "Clause Finder", "Live prototype", ["Ask about building rules in", "plain words. Code checks", "every quote before you see it."], ["Ask about building rules in plain", "words. Code checks every quote."], v_clause, "Clause Finder. A real answer about roof rainwater, with the exact quote from clause 6.7.3 highlighted.", ph)
        card("medrag", "MedRAG", "Command-line tool", ["Searches 616 pages of", "clinical guidelines and", "cites the page it used."], ["Searches 616 pages of clinical", "guidelines and cites the page."], v_medrag, "MedRAG. A grid of 616 squares, one per guideline page. For each question the pages that hold the answer light up.", ph)
        arch_mirro(ph); arch_clause(ph); arch_medrag(ph); skills(ph)
    button("portfolio", "Portfolio", True); button("linkedin", "LinkedIn"); button("projects", "Projects"); button("email", "Email")
