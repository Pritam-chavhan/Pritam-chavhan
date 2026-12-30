"""Two drawing sheets for the profile: the work I did alone, and the work I did with a team.
Every card has a small moving picture of what the project does. Run: python3 scripts/sheets.py"""
import math
from svgkit import text, width
from draw import pic, tilt, seal, ROUTE, CITY, mix
from compact import save, corners, PAPER, PANEL, INK, SOFT, DIM, HI, SKY, LINE

GREENOK, NAVYD = "#46E0A2", "#0A1A52"

def wrap(s, size, maxw, w="400"):
    out, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if width(t, size, w) > maxw and cur: out.append(cur); cur = word
        else: cur = t
    return out + [cur]

def box(x, y, w, h, uid, fill, inner):
    return f'<clipPath id="b{uid}"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="9"/></clipPath><g clip-path="url(#b{uid})"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>{inner}</g>'

# ---------------- the moving pictures ----------------
def v_knot(x, y, w, h, u):
    a = min(w / 3.3, (h - 26) / 2.16); ph = a * 2.16; cx = x + w / 2; ty = y + (h - ph) / 2 + 4
    css = f"@keyframes fl{u}{{50%{{transform:translateY(-6px)}}}}.fl{u}{{animation:fl{u} 6s ease-in-out infinite}}@keyframes lv{u}{{0%{{r:4;opacity:1}}100%{{r:13;opacity:0}}}}.lv{u}{{animation:lv{u} 1.8s ease-out infinite}}"
    s = ""
    for i, (k, dx, dy, sk, sx) in enumerate(((1, -1.55, 12, .13, .84), (4, .62, 18, -.13, .84), (2, -.5, 0, 0, 1))):
        s += f'<g class="fl{u}" style="animation-delay:-{i*2}s">{tilt(i, f"knot{k}.jpg", round(cx + dx * a), round(ty + dy), round(a), sk, sx, r_=round(a * .12))}</g>'
    s += f'<circle class="lv{u}" cx="{x+20}" cy="{y+20}" r="4" fill="none" stroke="{GREENOK}" stroke-width="2"/><circle cx="{x+20}" cy="{y+20}" r="4" fill="{GREENOK}"/>' + text("LIVE ON CAMPUS", x + 31, y + 24, 10.5, fill=GREENOK, w="600")
    return box(x, y, w, h, u, "#1B1250", f'<radialGradient id="kg{u}" cx="50%" cy="40%" r="60%"><stop stop-color="#5636E8" stop-opacity=".75"/><stop offset="1" stop-color="#1B1250" stop-opacity="0"/></radialGradient><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#kg{u})"/>' + s), css

def v_tensile(x, y, w, h, u):
    css = f"@keyframes vb{u}{{0%,100%{{d:path(var(--a))}}25%{{d:path(var(--b))}}75%{{d:path(var(--c))}}}}.vb{u}{{animation:vb{u} .18s linear infinite}}@keyframes gl{u}{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}.gl{u}{{animation:gl{u} 2.4s ease-in-out infinite}}"
    s = pic("tensile.jpg", x, y, w, h).replace("xMidYMin", "xMidYMid") + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#12051F" opacity=".35"/>'
    for i, (a, b, c, d) in enumerate(((.1, .28, .88, .2), (.16, .58, .82, .64), (.28, .84, .94, .72))):
        x0, y0, x1, y1 = x + a * w, y + b * h, x + c * w, y + d * h; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; amp = 4 + i * 1.5
        q = lambda k: f"'M{x0:.0f} {y0:.0f}Q{mx:.0f} {my + k:.0f} {x1:.0f} {y1:.0f}'"
        s += f'<path class="vb{u}" style="--a:{q(0)};--b:{q(amp)};--c:{q(-amp)};animation-delay:-{i*.05}s" d="M{x0:.0f} {y0:.0f}Q{mx:.0f} {my:.0f} {x1:.0f} {y1:.0f}" fill="none" stroke="#FFC38A" stroke-width="2.4" stroke-linecap="round"/>'
        s += "".join(f'<circle class="gl{u}" style="animation-delay:-{i*.7}s" cx="{px:.0f}" cy="{py:.0f}" r="5" fill="#FFE2B8"/>' for px, py in ((x0, y0), (x1, y1)))
    return box(x, y, w, h, u, "#12051F", s), css

def v_mirro(x, y, w, h, u):
    cols = [("#FFD966", "#E0A100"), ("#9FD8FF", "#2F8FD8"), ("#B8F0C8", "#22A060")]; gw = (w - 32) / 3; nh = 15 if h < 170 else 17
    n = max(2, min(4, int((h - 44) // (nh + 7)))); css = f"@keyframes hd{u}{{0%,24%{{opacity:0}}32%,88%{{opacity:1}}96%,100%{{opacity:0}}}}.hd{u}{{animation:hd{u} 9s infinite}}@keyframes ai{u}{{0%,8%{{opacity:0}}12%,26%{{opacity:1}}32%,100%{{opacity:0}}}}.ai{u}{{animation:ai{u} 9s infinite}}"
    s = "".join(f'<circle cx="{x+gx}" cy="{y+gy}" r=".9" fill="#D9D4C8"/>' for gx in range(8, int(w), 13) for gy in range(8, int(h), 13)); k = 0
    for g, (c, edge) in enumerate(cols):
        gx = x + 10 + g * (gw + 6)
        s += f'<g class="hd{u}"><rect x="{gx:.1f}" y="{y+10}" width="{gw:.1f}" height="{h-20}" rx="7" fill="none" stroke="{edge}" stroke-width="1.3" stroke-dasharray="4 3"/><rect x="{gx+7:.1f}" y="{y+17}" width="{gw*.5:.1f}" height="6" rx="3" fill="{edge}"/></g>'
        for j in range(n):
            nx, ny = gx + 6, y + 30 + j * (nh + 7); sx = x + 12 + ((k * 53) % 100) / 100 * (w - gw - 10); sy = y + 14 + ((k * 37) % 100) / 100 * (h - 40); dx, dy = sx - nx, sy - ny; t = 14 + k * 1.1
            css += f"@keyframes n{u}{k}{{0%,{t:.1f}%{{transform:translate({dx:.0f}px,{dy:.0f}px) rotate({(k*17)%11-5}deg)}}{t+12:.1f}%,86%{{transform:none}}96%,100%{{transform:translate({dx:.0f}px,{dy:.0f}px) rotate({(k*17)%11-5}deg)}}}}#n{u}{k}{{transform-box:fill-box;transform-origin:center;animation:n{u}{k} 9s cubic-bezier(.5,0,.2,1) infinite}}"
            s += f'<g id="n{u}{k}"><rect x="{nx:.1f}" y="{ny:.1f}" width="{gw-12:.1f}" height="{nh}" rx="2" fill="{c}"/><path stroke="#0006" stroke-width="1.4" d="M{nx+5:.1f} {ny+nh*.42:.1f}h{(gw-12)*.62:.1f}M{nx+5:.1f} {ny+nh*.72:.1f}h{(gw-12)*.38:.1f}"/></g>'; k += 1
    s += f'<g class="ai{u}"><rect x="{x+w/2-48:.0f}" y="{y+h-30}" width="96" height="21" rx="10" fill="{NAVYD}"/>' + text("AI sorting...", x + w / 2, y + h - 15, 11, fill="#fff", w="600", anchor="middle") + "</g>"
    return box(x, y, w, h, u, "#F7F5F0", s), css

def v_clause(x, y, w, h, u):
    k = w / 820; css = f"@keyframes hl{u}{{0%,14%{{transform:scaleX(0)}}34%,94%{{transform:none;opacity:1}}100%{{transform:none;opacity:0}}}}#hl{u}{{transform-box:fill-box;transform-origin:0 0;animation:hl{u} 8s ease-in-out infinite}}@keyframes se{u}{{0%,36%{{transform:scale(0)}}42%{{transform:scale(1.2)}}46%,94%{{transform:none}}100%{{transform:scale(0)}}}}#se{u}{{transform-box:fill-box;transform-origin:center;animation:se{u} 8s infinite}}"
    top = 0 if h > 344 * k + 8 else 344 * k + 8 - h; Y = y - top
    s = f'<rect id="hl{u}" x="{x+44*k:.1f}" y="{Y+304*k:.1f}" width="{574*k:.1f}" height="{40*k:.1f}" fill="#FFCC2E"/>' + pic("clause.jpg", x, round(Y), round(w), round(520 * k), 'style="mix-blend-mode:multiply"').replace("xMidYMin", "xMinYMin")
    r = max(13, min(22, w * .06)); s += f'<g id="se{u}">{seal(x + w - r - 10, y + h - r - 10, r, "#1A4BD8", "#fff")}</g>'
    return box(x, y, w, h, u, "#FFFFFF", s), css

def v_medrag(x, y, w, h, u):
    cx, cy = x + w / 2, y + h / 2; k = (min(w, h) / 2 - 8) / math.sqrt(616); GA = math.pi * (3 - 5 ** .5); pt = lambda i: (cx + k * math.sqrt(i) * math.cos(i * GA), cy + k * math.sqrt(i) * math.sin(i * GA))
    css = f"@keyframes q{u}{{0%{{opacity:0}}4%,30%{{opacity:1}}33.3%,100%{{opacity:0}}}}.q{u}{{opacity:0;animation:q{u} 15s infinite both}}@keyframes dr{u}{{0%,10%{{stroke-dashoffset:1}}24%,100%{{stroke-dashoffset:0}}}}.dr{u}{{stroke-dasharray:1;animation:dr{u} 5s infinite}}@keyframes po{u}{{0%,22%{{transform:scale(0)}}28%{{transform:scale(1.4)}}32%,100%{{transform:none}}}}.po{u}{{transform-box:fill-box;transform-origin:center;animation:po{u} 5s infinite}}"
    s = "".join(f'<circle cx="{pt(i)[0]:.1f}" cy="{pt(i)[1]:.1f}" r="{k*.42:.2f}" fill="{"#FFC2CF" if i <= 478 else "#FF7294"}" fill-opacity=".6"/>' for i in range(1, 617))
    for j, ps in enumerate(([15, 154, 155, 156], [164, 166], [512])):
        s += f'<g class="q{u}" style="animation-delay:{-15+j*5}s">' + "".join(f'<path class="dr{u}" pathLength="1" fill="none" stroke="#FFCC2E" stroke-width="1.6" d="M{cx:.0f} {cy:.0f}L{pt(p)[0]:.0f} {pt(p)[1]:.0f}"/>' for p in ps) + "".join(f'<circle class="po{u}" cx="{pt(p)[0]:.1f}" cy="{pt(p)[1]:.1f}" r="{k*1.3:.1f}" fill="#FFCC2E"/>' for p in ps) + "</g>"
    s += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="4" fill="#fff"/>' + text("616 pages", x + 10, y + h - 10, 10.5, fill="#FFC2CF", w="600")
    return box(x, y, w, h, u, "#2A0A16", s), css

def v_bank(x, y, w, h, u):
    X0, X1 = x + 10, x + w - 74; top, tall = y + 10, h - 20; gap = 3; k = (tall - gap * 7) / 3380; ya = top + gap * 3.5; yb = top; mx = (X0 + X1) / 2; s = dots = ""
    for i, (n, c, col) in enumerate(ROUTE):
        t = c * k; s += f'<path fill="{col}" fill-opacity="{.85 if i in (0, 7) else .5}" d="M{X0+8} {ya:.1f}C{mx} {ya:.1f} {mx} {yb:.1f} {X1} {yb:.1f}V{yb+t:.1f}C{mx} {yb+t:.1f} {mx} {ya+t:.1f} {X0+8} {ya+t:.1f}z"/>' + text(n, X1 + 7, yb + t / 2 + 3.5, 10, fill="#FFCC2E" if i == 0 else INK, w="600")
        for q in range(max(1, round(c / 220))):
            f = (q + .5) / max(1, round(c / 220)); a, b = ya + t * f, yb + t * f; dots += f'<circle r="1.8" fill="{NAVYD if i in (0, 7) else "#fff"}"><animateMotion dur="{3.4 + (q * 7 + i * 3) % 5 * .3:.2f}s" begin="-{(q * 1.37 + i * .61) % 4:.2f}s" repeatCount="indefinite" path="M{X0+4} {a:.1f}C{mx} {a:.1f} {mx} {b:.1f} {X1} {b:.1f}"/></circle>'
        ya += t; yb += t + gap
    return box(x, y, w, h, u, "#08163F", s + f'<rect x="{X0}" y="{top+gap*3.5:.1f}" width="8" height="{3380*k:.1f}" rx="2" fill="#fff"/>' + dots), ""

def v_hotel(x, y, w, h, u):
    tw = (w - 40) / 3; base = y + h - 24; css = f"@keyframes wi{u}{{0%{{opacity:0}}3%,100%{{opacity:1}}}}.wi{u}{{animation:wi{u} 10s both infinite}}"; s = f'<path stroke="#fff" stroke-opacity=".45" d="M{x+8} {base}H{x+w-8}"/>'
    st = min((h - 58) / 17, tw / 6.4); ws = st * .74
    for t, (lab, v, eur, col) in enumerate((("No extras", 97, "4.83M", "#FF9A62"), ("Flat rule", 40, "2.02M", "#FFC98F"), ("Ours", 26, "1.32M", "#FFCC2E"))):
        X = x + 14 + t * (tw + 6); rows = math.ceil(v / 6); Ht = rows * st + 6; ox = X + (tw - 6 * st) / 2
        s += f'<rect x="{X:.1f}" y="{base-Ht:.1f}" width="{tw:.1f}" height="{Ht:.1f}" fill="#160D3A"/>'
        for q in range(v): r_, c_ = divmod(q, 6); s += f'<rect class="wi{u}" style="animation-delay:{r_*.1 + t*.6:.2f}s" x="{ox+c_*st+(st-ws)/2:.1f}" y="{base-4-(r_+1)*st+(st-ws)/2:.1f}" width="{ws:.1f}" height="{ws:.1f}" rx="1" fill="{col}"/>'
        s += text("EUR " + eur, X + tw / 2, base - Ht - 6, 10.5, fill="#FFCC2E" if t == 2 else INK, w="800", anchor="middle") + text(lab, X + tw / 2, base + 15, 9.5, fill="#FFCC2E" if t == 2 else SOFT, w="600", anchor="middle")
    return box(x, y, w, h, u, "#1A0F45", s), css

def v_kalpa(x, y, w, h, u):
    uu = min(w / 13, h / 11.2); hf = uu * .155; ox, oy = x + w / 2, y + h - 6 * uu - 10; P = lambda a, b: (ox + (a - b) * uu, oy + (a + b) * uu * .5)
    poly = lambda c, *p: f'<path fill="{c}" d="M' + "L".join(f"{a:.1f} {b:.1f}" for a, b in p) + 'z"/>'
    css = f"@keyframes up{u}{{0%{{transform:scaleY(.04)}}12%,100%{{transform:none}}}}.up{u}{{transform-box:fill-box;transform-origin:50% 100%;animation:up{u} 10s cubic-bezier(.2,.8,.3,1) infinite both}}"; s = poly("#04202F", P(-.15, -.15), P(6.15, -.15), P(6.15, 6.15), P(-.15, 6.15))
    for r_ in range(6):
        for c in range(6):
            short = 100 - CITY[c][1][r_]; hh = short * hf * 1.0; bad = c < 2; q = short / 28; top = mix("#FFE08A", "#FFB400", q) if bad else mix("#46BFE3", "#BFF1FF", 1 - q * 1.6 if q < .6 else 0); dk = "#5A3200" if bad else "#064C68"; L, R_ = mix(top, dk, .38), mix(top, dk, .62); a, b, A, B = c + .1, r_ + .1, c + .9, r_ + .9; e = lambda p: (p[0], p[1] - hh)
            s += f'<g class="up{u}" style="animation-delay:{(r_+c)*.06:.2f}s">' + poly(L, P(a, B), P(A, B), e(P(A, B)), e(P(a, B))) + poly(R_, P(A, B), P(A, b), e(P(A, b)), e(P(A, B))) + poly(top, e(P(a, b)), e(P(A, b)), e(P(A, B)), e(P(a, B))) + "</g>"
    return box(x, y, w, h, u, "#0B2F45", s + text("Taller: further below plan", x + 10, y + 18, 10, fill="#BFE9F7", w="600")), css

def v_contract(x, y, w, h, u):
    narrow = w < 260; dw = w - 24 if narrow else min(w * .42, 150); dx, dy = x + 12, y + 12; dh = h * .5 if narrow else h - 24; css = f"@keyframes sw{u}{{0%,10%{{transform:scaleX(0)}}25%,90%{{transform:none}}100%{{transform:none;opacity:0}}}}#sw{u}{{transform-box:fill-box;transform-origin:0 0;animation:sw{u} 10s ease-in-out infinite}}"
    css += f"@keyframes a1{u}{{0%,18%{{opacity:0;transform:translateY(6px)}}24%,48%{{opacity:1;transform:none}}52%,100%{{opacity:0}}}}.a1{u}{{animation:a1{u} 10s infinite}}@keyframes a2{u}{{0%,58%{{opacity:0;transform:translateY(6px)}}64%,90%{{opacity:1;transform:none}}94%,100%{{opacity:0}}}}.a2{u}{{animation:a2{u} 10s infinite}}@media (prefers-reduced-motion:reduce){{.a2{u}{{opacity:0}}}}"
    s = f'<rect x="{dx}" y="{dy}" width="{dw:.0f}" height="{dh}" rx="5" fill="#fff"/>' + text("PARTNER AGREEMENT", dx + 8, dy + 15, 7.5, fill="#7A86A8", w="600"); ln = int((dh - 28) // 9)
    for i in range(ln):
        yy = dy + 24 + i * 9
        if i == ln // 2: s += f'<rect id="sw{u}" x="{dx+6}" y="{yy-2}" width="{dw-12:.0f}" height="8" fill="#FFCC2E"/>'
        s += f'<rect x="{dx+8}" y="{yy}" width="{(dw-16)*(.55 + ((i*29)%40)/100):.0f}" height="3.2" rx="1.5" fill="#C9D1E6"/>'
    bx, bw = (x + 10, w - 20) if narrow else (dx + dw + 12, x + w - (dx + dw + 12) - 10); fs = 10 if bw > 150 else 9.5
    def bubble(t, yy, fill, ink, right=False):
        tw = min(bw, width(t, fs, "600") + 18); X = bx + (bw - tw if right else 0); return f'<rect x="{X:.0f}" y="{yy:.0f}" width="{tw:.0f}" height="{fs*2.1:.0f}" rx="{fs:.0f}" fill="{fill}"/>' + text(t, X + 9, yy + fs * 1.42, fs, fill=ink, w="600")
    my = dy + dh + 10 if narrow else y + h / 2 - fs * 2.6
    s += f'<g class="a1{u}">' + bubble("Can we end it early?", my, "#24407A", INK) + bubble("Clause quoted, checked", my + fs * 2.6, GREENOK, NAVYD, True) + "</g>"
    s += f'<g class="a2{u}">' + bubble("Is there a late fee?", my, "#24407A", INK) + bubble("Not in it: a plain no", my + fs * 2.6, "#FFCC2E", NAVYD, True) + "</g>"
    return box(x, y, w, h, u, "#0C2350", s), css

# ---------------- the cards ----------------
SOLO = [
    dict(v=v_knot, tag="FOUNDER  /  LIVE", name="KNOT", about="Every event at IIT Gandhinagar, who's going, and an easy way to go together. AI reads the campus inbox; when it isn't sure, a person checks.", stat=("Live", "used on campus"), stack="Next.js  TypeScript  Supabase  LLM pipeline"),
    dict(v=v_tensile, tag="SOLO  /  LIVE", name="Tensile", about="Pull strings out of thin air and play them. Sound made live from physics.", stat=("0", "audio samples"), stack="MediaPipe  Web Audio  Canvas"),
    dict(v=v_mirro, tag="SOLO  /  LIVE", name="Mirro", about="Realtime whiteboard. An AI facilitator sorts the notes into themes.", stat=("0.6 s", "to open 2,000 objects"), stack="React  Yjs  WebSockets  Redis"),
    dict(v=v_clause, tag="CIVIL x AI  /  LIVE", name="Clause Finder", about="Building rules in plain words. No exact quote from the law, no answer.", stat=("63 to 84%", "right clause, top five"), stack="BM25  Embeddings  Gemini"),
    dict(v=v_medrag, tag="RETRIEVAL + EVALS", name="MedRAG", about="616 guideline pages. Cites the page, or says the evidence isn't there.", stat=("13/13", "test questions found"), stack="Hybrid search  Reranking"),
]
TEAM = [
    dict(v=v_bank, role="PRODUCT OWNER", tag="BUILD 3  /  BANK SUPPORT", name="Bank triage", about="Routes bank support messages to the right desk, or to a person. I wrote the PRD and the safety tests, and made the ship call.", stat=("0/240", "fraud messages missed"), stack="scikit-learn  PyTorch  Calibration"),
    dict(v=v_contract, role="TEAM LEAD", tag="BUILD 4  /  IN PROGRESS", name="Contract assistant", about="Ask about a partner agreement, get the clause word for word or a plain no. Every quote is checked in code.", stat=("Lead", "of a team of 4"), stack="RAG  Quote checks  Evals"),
    dict(v=v_hotel, role="COST MODEL + FORECASTS", tag="HOTEL OVERSELLING", name="Hotel overselling", about="How many extra rooms to sell. I wrote the cost rule and compared four forecasting methods.", stat=("73%", "lower cost, 486 nights"), stack="scikit-learn  DVC  MLflow"),
    dict(v=v_kalpa, role="BUSINESS ANALYSIS LEAD", tag="KALPA HEALTH", name="Kalpa Health", about="Why bookings grew 5% against an 18% plan. I led the analysis and the board deck.", stat=("74%", "of the gap was the plan"), stack="pandas  Root-cause analysis"),
]

def card(x, y, w, h, p, n, team, lay, vsz):
    s = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-opacity=".3"/>' + corners(x, y, w, h, HI, 10)
    if lay == "top": vx, vy, vw, vh = x + 10, y + 10, w - 20, vsz; X, Y, Wt = x + 16, y + vsz + 14, w - 32
    elif lay == "left": vx, vy, vw, vh = x + 10, y + 10, vsz, h - 20; X, Y, Wt = x + vsz + 24, y + 6, w - vsz - 38
    else: vx, vy, vw, vh = x + w - vsz - 10, y + 10, vsz, h - 20; X, Y, Wt = x + 18, y + 10, w - vsz - 44
    v, css = p["v"](vx, vy, vw, vh, n); s += v
    code = ("T-0" if team else "S-0") + str(n % 10)
    s += text(f'{code}  {p["tag"]}', X, Y + 20, 10, fill=HI if not team else SKY, w="600"); yy = Y + 20
    if team:
        rw = width("MY ROLE: " + p["role"], 10, "600") + 16; s += f'<rect x="{X}" y="{yy+8}" width="{rw:.0f}" height="20" rx="10" fill="{HI}"/>' + text("MY ROLE: " + p["role"], X + 8, yy + 22, 10, fill=PAPER, w="600"); yy += 26
    nsz = 24 if width(p["name"], 24, "800") < Wt else 20; s += text(p["name"], X - 1, yy + 32, nsz, fill=INK, w="800"); yy += 32
    ab = wrap(p["about"], 12, Wt)
    bottom = y + h - 12 if lay != "top" else y + h - 12
    room = int((bottom - 44 - (yy + 4)) // 16.5); ab = ab[:max(1, room)]
    s += "".join(text(l, X, yy + 20 + i * 16.5, 12, fill=SOFT) for i, l in enumerate(ab))
    s += f'<path stroke="{LINE}" stroke-opacity=".2" d="M{X} {bottom-36:.0f}H{X+Wt:.0f}"/>'
    sn, sl = p["stat"]; s += text(sn, X, bottom - 12, 19, fill=HI, w="800") + text(sl, X + width(sn, 19, "800") + 7, bottom - 13, 10.5, fill=SOFT)
    cy = bottom - 36 - 30; end = yy + 20 + (len(ab) - 1) * 16.5 + 8
    if cy > end:
        cx = X
        for it in p["stack"].split("  "):
            cw_ = width(it, 9.5, "600") + 12
            if cx + cw_ > X + Wt: break
            s += f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cw_:.1f}" height="19" rx="5" fill="none" stroke="{LINE}" stroke-opacity=".4"/>' + text(it, cx + 6, cy + 13, 9.5, fill=SOFT, w="600"); cx += cw_ + 5
    return s, css

def sheet(team, ph):
    items = TEAM if team else SOLO; css = ""; body = ""
    title = ("SHEET 02  /  TEAM WORK", "Built with classmates at IIT Gandhinagar. My part is named on each.") if team else ("SHEET 01  /  SOLO WORK", "I found the problem, designed it, built it and shipped it.")
    if ph:
        W = 480; m = 18; ch = 236 if team else 214; y = 76
        body += text(title[0], m + 4, 40, 12, fill=HI, w="600") + text(title[1], m + 4, 60, 11.5, fill=DIM) if len(title[1]) < 70 else ""
        body = text(title[0], m + 4, 38, 12, fill=HI, w="600") + "".join(text(l, m + 4, 58 + i * 15, 11.5, fill=DIM) for i, l in enumerate(wrap(title[1], 11.5, W - 2 * m)))
        y = 58 + 15 * len(wrap(title[1], 11.5, W - 2 * m)) + 6
        for i, p in enumerate(items):
            c, cs = card(m, y, W - 2 * m, ch, p, i + 1, team, "left", 168); body += c; css += cs; y += ch + 12
        H = y + 8
    else:
        W = 840; m = 22; g = 14
        body = text(title[0], m + 4, 40, 12, fill=HI, w="600") + text(title[1], W - m - 4, 40, 12, fill=DIM, anchor="end")
        if team:
            cw = (W - 2 * m - g) / 2; ch = 228
            for i, p in enumerate(items):
                c, cs = card(m + (i % 2) * (cw + g), 58 + (i // 2) * (ch + g), cw, ch, p, i + 1, True, "left", 176); body += c; css += cs
            H = 58 + 2 * ch + g + 22
        else:
            cw = (W - 2 * m - 2 * g) / 3; ch = 312
            c, cs = card(m, 58, 2 * cw + g, ch, items[0], 1, False, "right", 300); body += c; css += cs
            c, cs = card(m + 2 * (cw + g), 58, cw, ch, items[1], 2, False, "top", 150); body += c; css += cs
            for i, p in enumerate(items[2:]):
                c, cs = card(m + i * (cw + g), 58 + ch + g, cw, ch, p, i + 3, False, "top", 150); body += c; css += cs
            H = 58 + 2 * ch + g + 22
    desc = ("Team projects, each with my role. " if team else "Solo projects. ") + " ".join(f'{p["name"]}' + (f' (my role: {p["role"].lower()})' if team else "") + f': {p["about"]} {p["stat"][0]} {p["stat"][1]}.' for p in items)
    save(("team" if team else "solo") + ("-phone" if ph else ""), W, H, "Team work" if team else "Solo work", desc, body, css)

if __name__ == "__main__":
    for t in (0, 1):
        for ph in (0, 1): sheet(t, ph)
