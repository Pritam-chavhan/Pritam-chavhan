"""The profile as one drawing set, sheets 00 to 05, in a single art direction.
Deep navy paper, amber for what matters, sky for structure. Run: python3 scripts/studio.py"""
import math, os
from svgkit import text, width, svg
from sheets import wrap, v_knot, v_tensile, v_mirro, v_clause, v_medrag, v_bank, v_hotel, v_kalpa, v_contract

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets", "v3")
BG, PANEL, PANEL2, INK, SOFT, DIM, HI, SKY, LINE = "#071530", "#0D2150", "#102860", "#F2F6FF", "#B3C3E8", "#7088BC", "#FFB627", "#7CC8FF", "#B4CDFF"

AMB = {  # ambient light behind the glass, per sheet: (x, y, radius, colour), in fractions of the sheet
    "hero": [(.82, .25, .55, "#FFB627"), (.15, .1, .6, "#6C4BFF"), (.55, .95, .5, "#1FA7FF")],
    "solo": [(.1, .2, .5, "#7B4DFF"), (.9, .15, .45, "#FF8A3D"), (.5, 1, .55, "#1FA7FF")],
    "team": [(.9, .2, .5, "#17C3B2"), (.1, .9, .5, "#3D6BFF"), (.5, .1, .4, "#FFB627")],
    "how": [(.15, .3, .5, "#FFB627"), (.85, .8, .5, "#7B4DFF")],
    "toolkit": [(.85, .2, .5, "#1FA7FF"), (.1, .85, .5, "#7B4DFF")],
    "experience": [(.2, .2, .5, "#17C3B2"), (.85, .9, .5, "#FFB627")],
    "signoff": [(.15, .5, .6, "#FFB627"), (.85, .3, .55, "#FF4D8D")],
}
def save(name, W, H, title, desc, body, css="", frame=True):
    os.makedirs(OUT, exist_ok=True); key = name.replace("-phone", "")
    g1 = "".join(f"M{x} 0V{H}" for x in range(0, W, 20)) + "".join(f"M0 {y}H{W}" for y in range(0, H, 20))
    g2 = "".join(f"M{x} 0V{H}" for x in range(0, W, 100)) + "".join(f"M0 {y}H{W}" for y in range(0, H, 100))
    amb = ""; R = max(W, H)
    for i, (fx, fy, fr, c) in enumerate(AMB.get(key, [])):
        amb += f'<radialGradient id="am{i}"><stop stop-color="{c}" stop-opacity=".55"/><stop offset=".45" stop-color="{c}" stop-opacity=".18"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
        css += f"@keyframes dr{i}{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate({(-1)**i*24}px,{(-1)**(i+1)*16}px)}}}}.dr{i}{{animation:dr{i} {16+i*5}s ease-in-out infinite}}"
    blobs = "".join(f'<circle class="dr{i}" cx="{fx*W:.0f}" cy="{fy*H:.0f}" r="{fr*R:.0f}" fill="url(#am{i})"/>' for i, (fx, fy, fr, c) in enumerate(AMB.get(key, [])))
    defs = (amb + f'<radialGradient id="vg" cx="50%" cy="40%" r="80%"><stop offset=".6" stop-color="#030A1C" stop-opacity="0"/><stop offset="1" stop-color="#030A1C" stop-opacity=".7"/></radialGradient>'
            f'<linearGradient id="pn" x1="0" y1="0" x2=".4" y2="1"><stop stop-color="#FFFFFF" stop-opacity=".13"/><stop offset=".5" stop-color="#FFFFFF" stop-opacity=".06"/><stop offset="1" stop-color="#FFFFFF" stop-opacity=".035"/></linearGradient>'
            f'<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#FFFFFF" stop-opacity=".55"/><stop offset=".35" stop-color="#FFFFFF" stop-opacity=".12"/><stop offset=".75" stop-color="#FFFFFF" stop-opacity=".05"/><stop offset="1" stop-color="{HI}" stop-opacity=".3"/></linearGradient>'
            f'<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#FFFFFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFFFFF" stop-opacity=".35"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>'
            f'<filter id="sh" x="-10%" y="-10%" width="120%" height="135%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#020814" flood-opacity=".55"/></filter>'
            f'<clipPath id="pg"><rect width="{W}" height="{H}" rx="22"/></clipPath>')
    bg = f'<rect width="{W}" height="{H}" fill="{BG}"/>{blobs}<path stroke="{LINE}" stroke-opacity=".05" d="{g1}"/><path stroke="{LINE}" stroke-opacity=".1" d="{g2}"/><rect width="{W}" height="{H}" fill="url(#vg)"/>'
    fr = f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="22" fill="none" stroke="url(#rim)" stroke-width="1.5"/>' + ticks(W, H) if frame else ""
    s = svg(W, H, title, desc, f'<defs>{defs}</defs><g clip-path="url(#pg)">{bg}{body}</g>{fr}', css)
    open(os.path.join(OUT, name + ".svg"), "w").write(s); print(name, len(s) // 1024, "KB")

def ticks(W, H):  # drawing-border ticks, like the edge of a real sheet
    t = "".join(f"M{x} 0v6M{x} {H}v-6" for x in range(100, W, 100)) + "".join(f"M0 {y}h6M{W} {y}h-6" for y in range(100, H, 100))
    return f'<path stroke="{LINE}" stroke-opacity=".35" d="{t}"/>'

def heading(x, y, num, title, sub, W_right=None, small=False):
    if not num: return text(title, x, y, 30 if not small else 26, fill=INK, w="800") + ((text(sub, W_right, y - 2, 12.5, fill=DIM, anchor="end") if W_right else text(sub, x, y + 22, 12.5, fill=DIM)) if sub else "")
    s = text(num, x, y, 30 if not small else 26, fill=HI, w="800") + text(title, x + width(num, 30 if not small else 26, "800") + 12, y, 30 if not small else 26, fill=INK, w="800")
    if sub:
        if W_right: s += text(sub, W_right, y - 2, 12.5, fill=DIM, anchor="end")
        else: s += text(sub, x, y + 22, 12.5, fill=DIM)
    return s

def panel(x, y, w, h, r=14):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="#0B1C46" fill-opacity=".55" filter="url(#sh)"/><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="url(#pn)"/>'
            f'<rect x="{x+.5:.1f}" y="{y+.5:.1f}" width="{w-1:.1f}" height="{h-1:.1f}" rx="{r}" fill="none" stroke="url(#rim)"/><path stroke="url(#sheen)" stroke-width="1.2" d="M{x+r:.1f} {y+.8:.1f}H{x+w-r:.1f}"/>')

def chip(s, x, y, size=10, ink=SOFT, stroke=LINE, so=".35", fill="none"):
    w = width(s, size, "600") + size * 1.3; h = size * 1.95
    return w, f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" fill="{fill}" stroke="{stroke}" stroke-opacity="{so}"/>' + text(s, x + size * .65, y + h * .68, size, fill=ink, w="600")

# ===================== 00 hero: a bridge under a load test =====================
CABLES = ["RAG", "LLM evals", "Agents", "Guardrails", "Reranking", "Python", "SQL", "TypeScript", "Next.js", "PyTorch", "Product", "MediaPipe"]
STATS = [("Live", "KNOT, used by students", "at IIT Gandhinagar"), ("63 to 84%", "right clause in top five", "Clause Finder"), ("13/13", "test questions found", "MedRAG"), ("0/240", "fraud messages missed", "bank triage, team"), ("7th", "in India, MeitY", "product hackathon")]

def bridge(tx, top, deck, x0, x1, nl, nr, T=6.0, k=1.0):
    """A cable-stayed bridge drawn like a lit model: light runs down each cable in turn, and the water holds a faint reflection."""
    css = ("@keyframes fl{0%{stroke-dashoffset:1}100%{stroke-dashoffset:-1}}.fl{stroke-dasharray:.12 1.88;animation:fl 3.2s linear infinite}"
           "@keyframes gw{0%,100%{opacity:.55}50%{opacity:1}}.gw{animation:gw 3.2s ease-in-out infinite}")
    s = f'<defs><linearGradient id="py" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#FFFFFF" stop-opacity=".95"/><stop offset="1" stop-color="{SKY}" stop-opacity=".5"/></linearGradient>'
    s += f'<radialGradient id="glw"><stop stop-color="{HI}" stop-opacity=".55"/><stop offset="1" stop-color="{HI}" stop-opacity="0"/></radialGradient></defs>'
    s += f'<circle class="gw" cx="{tx}" cy="{top-6}" r="{46*k:.0f}" fill="url(#glw)"/>'
    i = 0; cab = ""; glow = ""; lab = ""; refl = ""
    for side, n, end in ((-1, nl, x0), (1, nr, x1)):
        for j in range(n):
            q = j / (n - 1); ay = top + 14 + q * (deck - top) * .36; bx = end + (tx + side * 26 * k - end) * q
            cab += f'<path stroke="{LINE}" stroke-opacity=".5" stroke-width="1.1" d="M{tx} {ay:.1f}L{bx:.1f} {deck}"/>'
            glow += f'<path class="fl" pathLength="2" style="animation-delay:-{(i*0.27)%3.2:.2f}s" stroke="{HI}" stroke-width="2.4" stroke-linecap="round" d="M{tx} {ay:.1f}L{bx:.1f} {deck}"/>'
            refl += f'<path stroke="{SKY}" stroke-opacity=".08" d="M{tx} {2*deck+16-ay:.1f}L{bx:.1f} {deck+16}"/>'
            cab += f'<circle cx="{bx:.1f}" cy="{deck}" r="1.8" fill="{INK}"/>'
            if False:
                ang = math.degrees(math.atan2(ay - deck, tx - bx)); lx, ly = bx + (tx - bx) * .2, deck + (ay - deck) * .2
                if side > 0: ang += 180
                nm = CABLES[i]; lab += f'<g transform="translate({lx:.1f} {ly:.1f}) rotate({ang:.1f})">' + text(nm, 0 if side < 0 else -width(nm, 10 * k, "600"), -5, 10 * k, fill=SKY, w="600") + "</g>"
            i += 1
    s += refl + cab + glow + lab
    s += f'<path fill="url(#py)" d="M{tx-6*k:.1f} {deck+56}L{tx-4*k:.1f} {top}H{tx+4*k:.1f}L{tx+6*k:.1f} {deck+56}Z"/><path fill="none" stroke="#fff" stroke-width="1.6" d="M{tx-10*k:.1f} {top}L{tx} {top-14*k:.1f}L{tx+10*k:.1f} {top}"/>'
    s += f'<rect x="{x0-60}" y="{deck}" width="{x1-x0+120}" height="{6*k:.0f}" rx="1" fill="#E8F0FF"/>'
    s += "".join(f'<circle class="gw" style="animation-delay:-{(n_*.4)%3:.1f}s" cx="{x}" cy="{deck+3*k:.0f}" r="1.3" fill="{HI}"/>' for n_, x in enumerate(range(x0 - 50, x1 + 60, 22)))
    for px in (x0 - 20, x1 + 20): s += f'<rect x="{px-4}" y="{deck+6*k:.0f}" width="8" height="{50-6*k:.0f}" fill="#C9D8F5" fill-opacity=".85"/>'
    s += f'<path stroke="{SKY}" stroke-opacity=".25" d="M{x0-120} {deck+50}H{x1+120}"/><rect x="{x0-120}" y="{deck+50}" width="{x1-x0+240}" height="60" fill="{SKY}" fill-opacity=".04"/>'
    return s, css

def hero(ph):
    if ph:
        W, H = 480, 760; m = 26
        b, css = bridge(338, 352, 488, 140, 460, 7, 5, k=.8)
        s = ""
        s += text("Pritam", m - 3, 112, 64, w="800") + text("Chavhan", m - 3, 172, 64, w="800")
        s += text("AI ENGINEER  /  GENAI DEVELOPER", m, 208, 12.5, fill=SKY, w="600") + text("TECHNICAL PRODUCT BUILDER", m, 228, 12.5, fill=SKY, w="600")
        s += text("I build AI products,", m, 270, 22, fill=INK, w="600") + text("then load-test them.", m, 298, 22, fill=HI, w="600")
        s += text("Founder of KNOT  /  IIT Gandhinagar", m, 324, 11.5, fill=SOFT, w="600")
        s += b
        s += f'<rect y="566" width="{W}" height="{H-566}" fill="url(#pn)"/><rect y="566" width="{W}" height="{H-566}" fill="#0B1C46" fill-opacity=".35"/><path stroke="url(#sheen)" stroke-width="1.5" d="M0 566H{W}"/>'
        for i, (a, l1, l2) in enumerate(STATS[:4]):
            x = m + (i % 2) * 220; y = 606 + (i // 2) * 76; s += text(a, x, y, 28, fill=HI, w="800") + text(l1, x, y + 20, 11.5, fill=SOFT) + text(l2, x, y + 35, 11.5, fill=DIM)
    else:
        W, H = 840, 470; m = 44
        b, css = bridge(688, 92, 300, 490, 812, 7, 5)
        s = ""
        s += text("Pritam", m - 4, 132, 76, w="800") + text("Chavhan", m - 4, 204, 76, w="800")
        s += text("AI ENGINEER  /  GENAI DEVELOPER  /  TECHNICAL PRODUCT BUILDER", m, 240, 12, fill=SKY, w="600")
        s += text("I build AI products,", m, 282, 26, fill=INK, w="600") + text("then load-test them.", m, 314, 26, fill=HI, w="600")
        s += text("Founder of KNOT  /  IIT Gandhinagar  /  Civil engineer", m, 344, 11.5, fill=SOFT, w="600")
        s += b
        s += f'<rect y="364" width="{W}" height="{H-364}" fill="url(#pn)"/><rect y="364" width="{W}" height="{H-364}" fill="#0B1C46" fill-opacity=".35"/><path stroke="url(#sheen)" stroke-width="1.5" d="M0 364H{W}"/>'
        cw = (W - 2 * m) / 4
        for i, (a, l1, l2) in enumerate(STATS[:4]):
            x = m + i * cw
            if i: s += f'<path stroke="{LINE}" stroke-opacity=".18" d="M{x-16:.0f} 384V{H-20}"/>'
            s += text(a, x, 414, 28, fill=HI, w="800") + text(l1, x, 436, 11.5, fill=SOFT) + text(l2, x, 452, 11.5, fill=DIM)
    save("hero" + ("-phone" if ph else ""), W, H, "Pritam Chavhan", "Pritam Chavhan. AI engineer, GenAI developer and technical product builder. I build AI products, then load-test them. A cable-stayed bridge with light running down its cables, each cable naming a skill: " + ", ".join(CABLES) + ". KNOT is live at IIT Gandhinagar. Clause Finder: right clause in the top five rose from 63% to 84%. MedRAG: 13 of 13 test questions found. Bank triage, team project: 0 of 240 fraud messages missed. 7th in India at the MeitY product hackathon.", s, css)

# ===================== 01 solo and 02 team =====================
SOLO = [
    dict(v=v_knot, tag="FOUNDER  /  LIVE", name="KNOT", about="Every event at IIT Gandhinagar, who's going, and an easy way to go together. AI reads the campus inbox. When it isn't sure, a person checks.", stat=("Live", "used on campus"), stack="Next.js  TypeScript  Supabase  LLM pipeline"),
    dict(v=v_tensile, tag="SOLO  /  LIVE", name="Tensile", about="Pull strings out of thin air and play them.", stat=("0", "audio samples"), stack="MediaPipe  Web Audio"),
    dict(v=v_mirro, tag="SOLO  /  LIVE", name="Mirro", about="A live whiteboard. AI sorts notes into themes.", stat=("0.6 s", "opens 2,000 objects"), stack="React  Yjs  Redis"),
    dict(v=v_clause, tag="CIVIL x AI  /  LIVE", name="Clause Finder", about="Building law in plain words. No exact quote, no answer.", stat=("84%", "right clause, up from 63%"), stack="BM25  Embeddings"),
    dict(v=v_medrag, tag="RETRIEVAL + EVALS", name="MedRAG", about="616 guideline pages. Cites the page, or says it can't.", stat=("13/13", "questions found"), stack="Hybrid search  Reranking"),
]
TEAM = [
    dict(v=v_bank, role="PRODUCT OWNER", tag="BUILD 3  /  BANK SUPPORT", name="Bank triage", about="Sends each bank message to the right desk, or to a person. I wrote the PRD and safety tests and made the ship call.", stat=("0/240", "fraud cases missed")),
    dict(v=v_contract, role="TEAM LEAD", tag="BUILD 4  /  IN PROGRESS", name="Contract assistant", about="Ask about a partner agreement. Get the clause word for word, or a plain no.", stat=("Lead", "of a team of 4")),
    dict(v=v_hotel, role="COST RULE + MODELS", tag="HOTEL OVERSELLING", name="Hotel overselling", about="How many extra rooms to sell. I wrote the cost rule and compared four forecasting methods.", stat=("73%", "lower cost, 486 nights")),
    dict(v=v_kalpa, role="ANALYSIS LEAD", tag="KALPA HEALTH", name="Kalpa Health", about="Why bookings grew 5% against an 18% plan. I led the analysis and the board deck.", stat=("74%", "of the gap was the plan")),
]

def card(x, y, w, h, p, n, team, lay, vsz):
    s = panel(x, y, w, h)
    if lay == "top": vx, vy, vw, vh = x + 10, y + 10, w - 20, vsz; X, Y, Wt = x + 18, y + vsz + 16, w - 36
    elif lay == "left": vx, vy, vw, vh = x + 10, y + 10, vsz, h - 20; X, Y, Wt = x + vsz + 26, y + 8, w - vsz - 42
    else: vx, vy, vw, vh = x + w - vsz - 10, y + 10, vsz, h - 20; X, Y, Wt = x + 22, y + 14, w - vsz - 48
    v, css = p["v"](vx, vy, vw, vh, n); s += v + f'<rect x="{vx:.1f}" y="{vy:.1f}" width="{vw:.1f}" height="{vh:.1f}" rx="9" fill="none" stroke="#fff" stroke-opacity=".08"/>'
    code = ("T-0" if team else "S-0") + str(n); yy = Y + 20
    s += text(p["tag"], X, yy, 10, fill=HI, w="600")
    if team:
        rw = width("MY ROLE  " + p["role"], 10, "600") + 18
        s += f'<rect x="{X}" y="{yy+9}" width="{rw:.0f}" height="21" rx="10.5" fill="{HI}"/>' + text("MY ROLE", X + 9, yy + 23.5, 10, fill=BG, w="800") + text(p["role"], X + 9 + width("MY ROLE  ", 10, "800"), yy + 23.5, 10, fill=BG, w="600"); yy += 28
    big = lay == "right"; nsz = 34 if big else (26 if width(p["name"], 26, "800") < Wt - 22 else 21)
    s += text(p["name"], X - 1, yy + (44 if big else 34), nsz, w="800"); yy += 44 if big else 34
    asz = 14 if big else 12.5; lead = asz * 1.42; ab = wrap(p["about"], asz, Wt)
    bottom = y + h - 14; room = int((bottom - 46 - yy - 6) // lead); ab = ab[:max(1, room)]
    s += "".join(text(l, X, yy + 22 + i * lead, asz, fill=SOFT) for i, l in enumerate(ab))
    end = yy + 22 + (len(ab) - 1) * lead + 10
    if "stack" in p and bottom - 46 - 30 > end:
        cx = X
        for it in p["stack"].split("  "):
            cw_, c = chip(it, cx, bottom - 46 - 28, 9.5)
            if cx + cw_ > X + Wt: break
            s += c; cx += cw_ + 6
    sn, sl = p["stat"]; ssz = 30 if big else 24
    s += f'<path stroke="{LINE}" stroke-opacity=".16" d="M{X} {bottom-40:.0f}H{X+Wt:.0f}"/>' + text(sn, X, bottom - 8, ssz, fill=HI, w="800") + text(sl, X + width(sn, ssz, "800") + 8, bottom - 10, 11, fill=SOFT)
    return s, css

def sheet(team, ph):
    items = TEAM if team else SOLO; css = ""; body = ""
    num, title, sub = ("", "Team projects", "Built with classmates at IIT Gandhinagar. My role is on each card.") if team else ("", "Solo projects", "I found the problem, designed it, built it and shipped it.")
    if ph:
        W = 480; m = 16; body = heading(m + 6, 52, num, title, None, small=True) + "".join(text(l, m + 6, 76 + i * 16, 12.5, fill=DIM) for i, l in enumerate(wrap(sub, 12.5, W - 2 * m - 12)))
        y = 76 + 16 * len(wrap(sub, 12.5, W - 2 * m - 12)) + 10; ch = 246 if team else 222
        for i, p in enumerate(items):
            c, cs = card(m, y, W - 2 * m, ch, p, i + 1, team, "left", 170); body += c; css += cs; y += ch + 14
        H = y + 10
    else:
        W = 840; m = 24; g = 16; body = heading(m + 4, 58, num, title, sub, W - m - 4)
        if team:
            cw = (W - 2 * m - g) / 2; ch = 246
            for i, p in enumerate(items):
                c, cs = card(m + (i % 2) * (cw + g), 84 + (i // 2) * (ch + g), cw, ch, p, i + 1, True, "left", 180); body += c; css += cs
            H = 84 + 2 * ch + g + 26
        else:
            cw = (W - 2 * m - 2 * g) / 3; ch1, ch2 = 340, 340
            c, cs = card(m, 84, 2 * cw + g, ch1, items[0], 1, False, "right", 318); body += c; css += cs
            c, cs = card(m + 2 * (cw + g), 84, cw, ch1, items[1], 2, False, "top", 160); body += c; css += cs
            for i, p in enumerate(items[2:]):
                c, cs = card(m + i * (cw + g), 84 + ch1 + g, cw, ch2, p, i + 3, False, "top", 160); body += c; css += cs
            H = 84 + ch1 + g + ch2 + 26
    desc = ("Team projects, with my role on each. " if team else "Solo projects. ") + " ".join(f'{p["name"]}' + (f' (my role: {p["role"].lower()})' if team else "") + f': {p["about"]} {p["stat"][0]} {p["stat"][1]}.' for p in items)
    save(("team" if team else "solo") + ("-phone" if ph else ""), W, H, title, desc, body, css)

# ===================== 03 toolkit =====================
GROUPS = [
    ("AI and LLMs", "Clause Finder, MedRAG, KNOT, Mirro", ["RAG", "Hybrid search", "Reranking", "LLM evaluation", "Guardrails", "Agentic AI", "Prompting", "Gemini and Claude APIs"]),
    ("ML and data", "Bank triage, hotel, Kalpa, Retail SQL", ["Python", "SQL", "pandas", "scikit-learn", "PyTorch", "Calibration", "Power BI", "Excel"]),
    ("Building", "KNOT, Mirro, Tensile", ["TypeScript", "Next.js", "React", "Node.js", "PostgreSQL", "Supabase", "Redis", "WebSockets", "MediaPipe", "Web Audio"]),
    ("Product", "KNOT, bank triage, Meesho, Intervue", ["User research", "PRDs", "Product analytics", "Root-cause analysis", "Ship decisions", "Stakeholder interviews"]),
]
ICONS = {  # small line drawings for each group
    0: lambda x, y: f'<g fill="none" stroke="{HI}" stroke-width="1.8"><circle cx="{x+11}" cy="{y+11}" r="4"/><circle cx="{x+2}" cy="{y+3}" r="2"/><circle cx="{x+20}" cy="{y+3}" r="2"/><circle cx="{x+2}" cy="{y+19}" r="2"/><circle cx="{x+20}" cy="{y+19}" r="2"/><path d="M{x+4} {y+5}l4 3M{x+18} {y+5}l-4 3M{x+4} {y+17}l4 -3M{x+18} {y+17}l-4 -3"/></g>',
    1: lambda x, y: f'<g fill="{HI}"><rect x="{x+1}" y="{y+12}" width="4" height="9" rx="1"/><rect x="{x+8}" y="{y+6}" width="4" height="15" rx="1"/><rect x="{x+15}" y="{y+1}" width="4" height="20" rx="1"/></g>',
    2: lambda x, y: f'<g fill="none" stroke="{HI}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M{x+7} {y+5}l-6 6 6 6M{x+15} {y+5}l6 6-6 6M{x+13} {y+2}l-4 18"/></g>',
    3: lambda x, y: f'<g fill="none" stroke="{HI}" stroke-width="1.8"><circle cx="{x+11}" cy="{y+11}" r="9"/><circle cx="{x+11}" cy="{y+11}" r="4.5"/><circle cx="{x+11}" cy="{y+11}" r="1" fill="{HI}"/></g>',
}
def toolkit(ph):
    W = 480 if ph else 840; m = 16 if ph else 24; cols = 1 if ph else 2; g = 14; gw = (W - 2 * m - (cols - 1) * g) / cols; blocks, hs = [], []
    for k, (name, proof, items) in enumerate(GROUPS):
        b = ICONS[k](18, 18) + text(name, 50, 36, 20, w="800") + text("Used in " + proof, 18, 62, 11.5, fill=DIM); x, y = 18, 76
        for it in items:
            w_ = width(it, 12, "600") + 22
            if x + w_ > gw - 16: x = 18; y += 34
            b += f'<rect x="{x}" y="{y}" width="{w_:.1f}" height="26" rx="13" fill="#FFFFFF" fill-opacity=".07" stroke="#FFFFFF" stroke-opacity=".22"/>' + text(it, x + 11, y + 17.5, 12, fill=INK, w="600"); x += w_ + 7
        hs.append(y + 44); blocks.append(b)
    s = heading(m + 4, 58, "04", "Toolkit", None if ph else "Every skill here is used in a project above.", None if ph else W - m - 4, small=ph); y0 = 84
    if ph: s += text("Every skill is used in a project above.", m + 6, 80, 12.5, fill=DIM); y0 = 98
    rows = [hs[i:i + cols] for i in range(0, 4, cols)]; y = y0; k = 0
    for r in rows:
        rh = max(r)
        for c in range(len(r)):
            s += f'<g transform="translate({m + c * (gw + g):.0f} {y})">{panel(0, 0, gw, rh)}{blocks[k]}</g>'; k += 1
        y += rh + g
    save("toolkit" + ("-phone" if ph else ""), W, y + 12, "Toolkit", "Skills in four groups, each used in a project. " + " ".join(f"{n} (used in {p}): " + ", ".join(i) + "." for n, p, i in GROUPS), s)

# ===================== 03 how I work =====================
STEPS = [("Find the real problem", "Talk to people before writing code.", [("KNOT", "began with campus events lost in email"), ("Meesho", "15+ stakeholder interviews traced a 20% sales leak")]),
         ("Ship the smallest thing that works", "Put it in front of real users early.", [("KNOT", "live on campus, shaped by student feedback"), ("Bank triage", "shipped the simpler model: it met all 5 client terms")]),
         ("Measure where it fails", "Write the test set first, publish the misses.", [("Clause Finder", "19 held-out questions, 63% to 84%"), ("MedRAG", "13/13 found, and it says when evidence is missing")])]
def icon(k, x, y):
    if k == 0: return f'<g fill="none" stroke="{HI}" stroke-width="2"><circle cx="{x+10}" cy="{y+10}" r="8"/><path stroke-linecap="round" d="M{x+16} {y+16}l7 7"/></g>'
    if k == 1: return f'<g fill="none" stroke="{HI}" stroke-width="2" stroke-linejoin="round"><path d="M{x+2} {y+20}l8-18 8 18M{x+5} {y+14}h10M{x+20} {y+2}v6M{x+17} {y+5}h6"/></g>'
    return f'<g fill="none" stroke="{HI}" stroke-width="2" stroke-linecap="round"><path d="M{x+1} {y+22}h22M{x+4} {y+18}v-6M{x+10} {y+18}v-12M{x+16} {y+18}v-9M{x+22} {y+18}v-15"/></g>'
def how(ph):
    css = "@keyframes ar{0%,100%{transform:translateX(0)}50%{transform:translateX(5px)}}.ar{animation:ar 2.4s ease-in-out infinite}"
    if ph:
        W = 480; m = 16; s = heading(m + 6, 52, "03", "How I work", None, small=True) + text("The same loop on every project, solo or team.", m + 6, 76, 12.5, fill=DIM); y = 96; ch = 182
        for k, (t, sub, pr) in enumerate(STEPS):
            s += panel(m, y, W - 2 * m, ch) + icon(k, m + 18, y + 18) + text(f"0{k+1}", W - m - 18, y + 36, 22, fill=DIM, w="800", anchor="end") + text(t, m + 52, y + 36, 18, w="800") + text(sub, m + 18, y + 64, 12.5, fill=SOFT)
            for j, (p, line) in enumerate(pr):
                yy = y + 92 + j * 40; s += f'<path stroke="{LINE}" stroke-opacity=".15" d="M{m+18} {yy-12}H{W-m-18}"/>' + text(p, m + 18, yy + 6, 11.5, fill=HI, w="800") + text(line, m + 18, yy + 22, 11.5, fill=SOFT)
            y += ch + 12
        H = y + 8
    else:
        W = 840; m = 24; g = 16; s = heading(m + 4, 58, "03", "How I work", "The same loop on every project, solo or team.", W - m - 4); cw = (W - 2 * m - 2 * g) / 3; ch = 282; y = 84
        for k, (t, sub, pr) in enumerate(STEPS):
            x = m + k * (cw + g); s += panel(x, y, cw, ch) + icon(k, x + 18, y + 20) + text(f"0{k+1}", x + cw - 18, y + 40, 26, fill=DIM, w="800", anchor="end")
            tl = wrap(t, 19, cw - 36); s += "".join(text(l, x + 18, y + 72 + i * 23, 19, w="800") for i, l in enumerate(tl)); yy = y + 72 + len(tl) * 23
            s += text(sub, x + 18, yy + 4, 12, fill=SOFT); yy += 26
            for j, (p, line) in enumerate(pr):
                s += f'<path stroke="{LINE}" stroke-opacity=".15" d="M{x+18} {yy:.0f}H{x+cw-18:.0f}"/>' + text(p, x + 18, yy + 20, 11.5, fill=HI, w="800")
                for i, l in enumerate(wrap(line, 11.5, cw - 36)[:2]): s += text(l, x + 18, yy + 37 + i * 15, 11.5, fill=SOFT)
                yy += 64
            if k < 2: s += f'<g class="ar"><path fill="none" stroke="{HI}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M{x+cw+3:.0f} {y+ch/2:.0f}h8M{x+cw+8:.0f} {y+ch/2-4:.0f}l4 4-4 4"/></g>'
        H = y + ch + 26
    save("how" + ("-phone" if ph else ""), W, H, "How I work", "How I work, the same loop on every project. " + " ".join(f"{k+1}. {t}: {sub} " + " ".join(f"{p}: {l}." for p, l in pr) for k, (t, sub, pr) in enumerate(STEPS)), s, css)

# ===================== 04 skills: one panel per discipline, every skill with its proof =====================
SKILLS = [
    ("ai", "A", "AI and LLM engineering", "Retrieval and LLM systems that show their evidence, and say no when they should.", "#FFB627",
     [("Py", "Python"), ("Ge", "Gemini API"), ("Cl", "Claude API"), ("BM", "BM25"), ("Em", "Embeddings"), ("CE", "Cross-encoders"), ("St", "Streamlit")],
     [("RAG and hybrid search", "Keyword and meaning search merged by rank fusion", "Clause Finder, MedRAG"),
      ("Reranking", "Cross-encoder cuts candidates to the five best passages", "MedRAG"),
      ("LLM evaluation", "Held-out test sets: 63% to 84%, and 13 of 13", "Clause Finder, MedRAG"),
      ("Guardrails", "Every quote checked in code before an answer shows", "Clause Finder, Build 4"),
      ("Agentic pipelines", "Reads campus mail, publishes sure events, asks a person", "KNOT"),
      ("AI inside products", "AI facilitator sorts notes; output validated, undoable", "Mirro")]),
    ("ml", "B", "Machine learning and data", "Models chosen by what they cost when wrong, not by accuracy alone.", "#7CC8FF",
     [("Pd", "pandas"), ("SK", "scikit-learn"), ("PT", "PyTorch"), ("SQ", "SQL"), ("DV", "DVC"), ("MF", "MLflow"), ("BI", "Power BI")],
     [("Classification and calibration", "Bank messages routed to 7 desks; 0 of 240 fraud missed", "Bank triage"),
      ("Forecasting and cost models", "Compared 4 methods; 73% lower cost over 486 nights", "Hotel overselling"),
      ("Root-cause analysis", "568,007 bookings; 74% of the gap was the plan itself", "Kalpa Health"),
      ("SQL analysis", "20 queries on 1,500 promotion events, findings written up", "Retail SQL"),
      ("ML pipelines", "Versioned data and tracked runs with DVC, MLflow, CI", "Hotel overselling")]),
    ("build", "C", "Full-stack product engineering", "Shipped, live software that real people use, built end to end.", "#46E0A2",
     [("TS", "TypeScript"), ("Nx", "Next.js"), ("Re", "React"), ("No", "Node.js"), ("Pg", "PostgreSQL"), ("Sb", "Supabase"), ("Rd", "Redis")],
     [("Web apps end to end", "Next.js, TypeScript and Supabase, live on campus", "KNOT"),
      ("Privacy in the database", "Row-level access rules on every table", "KNOT"),
      ("Realtime collaboration", "WebSockets, Yjs and Redis across two synced servers", "Mirro"),
      ("Vision and audio in the browser", "Hand tracking plus strings synthesized from physics", "Tensile"),
      ("Performance", "Opens a 2,000-object board in 0.6 seconds", "Mirro")]),
    ("product", "D", "Product management", "Find the real problem, decide with data, and ship.", "#B39BFF",
     [("Re", "User research"), ("PR", "PRDs"), ("An", "Analytics"), ("Ex", "Excel"), ("Ro", "Roadmaps")],
     [("Problem discovery", "15+ stakeholder interviews traced a 20% sales leak", "Meesho DICE"),
      ("PRDs and specs", "Wrote the PRDs before building", "KNOT, Bank triage"),
      ("Ship decisions", "Picked the model that met all 5 client terms", "Bank triage"),
      ("Ops automation", "Automated onboarding: 66% less team workload", "Intervue"),
      ("Metrics and growth", "Tracked the metrics behind Rs 20 lakh+ daily business", "Team Innovation"),
      ("Roadmaps", "7th in India with a medical tourism roadmap", "MeitY hackathon")]),
]
def tool(mono, name, x, y, c):
    w = width(name, 11.5, "600") + 44
    return w, (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="32" rx="9" fill="#FFFFFF" fill-opacity=".06" stroke="#FFFFFF" stroke-opacity=".18"/>'
               f'<rect x="{x+5:.1f}" y="{y+5:.1f}" width="22" height="22" rx="6" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-opacity=".6"/>' + text(mono, x + 16, y + 20.5, 9.5, fill=c, w="800", anchor="middle") + text(name, x + 34, y + 20.5, 11.5, fill=INK, w="600"))
def skill_panel(idx, ph):
    key, letter, title, line, c, tools, rows = SKILLS[idx]; W = 480 if ph else 840; m = 16 if ph else 24
    css = f"@keyframes sc{{0%{{transform:scaleX(0)}}30%,100%{{transform:none}}}}.sc{{transform-box:fill-box;transform-origin:0 0;animation:sc 5s cubic-bezier(.2,.8,.2,1) infinite}}"
    s = ""; y = 26
    if idx == 0:
        s += heading(m + 4, 58, "04", "Skills", None if ph else "Four disciplines. Every skill shown where I used it.", None if ph else W - m - 4, small=ph); y = 84
        if ph: s += text("Every skill shown where I used it.", m + 6, 80, 12.5, fill=DIM); y = 98
    top = y; body = ""; X = m + 22; IW = W - 2 * m - 44
    body += f'<rect x="{X}" y="{y+18}" width="4" height="40" rx="2" fill="{c}"/>' + text(f"04.{letter}", X + 16, y + 32, 10.5, fill=c, w="800")
    body += text(title, X + 16, y + 56, 22 if ph else 26, w="800")
    ll = wrap(line, 12.5, IW - 16); body += "".join(text(l, X + 16, y + 78 + i * 17, 12.5, fill=SOFT) for i, l in enumerate(ll)); y += 78 + 17 * len(ll) + 8
    tx = X
    for mono, nm in tools:
        tw, t = tool(mono, nm, 0, 0, c)
        if tx + tw > X + IW: tx = X; y += 40
        body += tool(mono, nm, tx, y, c)[1]; tx += tw + 8
    y += 50
    if not ph: body += text("SKILL", X, y, 9.5, fill=DIM, w="800") + text("WHAT I DID", X + 230, y, 9.5, fill=DIM, w="800") + text("WHERE", X + IW, y, 9.5, fill=DIM, w="800", anchor="end"); y += 12
    for r, (sk, did, where) in enumerate(rows):
        body += f'<path stroke="#FFFFFF" stroke-opacity=".1" d="M{X} {y}H{X+IW}"/>'
        if ph:
            body += text(sk, X, y + 24, 14, w="800") + "".join(text(l, X, y + 43 + i * 16, 12, fill=SOFT) for i, l in enumerate(wrap(did, 12, IW)))
            nl = len(wrap(did, 12, IW)); body += text(where, X, y + 47 + nl * 16, 10.5, fill=c, w="800"); y += 58 + nl * 16
        else:
            body += f'<rect class="sc" style="animation-delay:{r*.12:.2f}s" x="{X}" y="{y+14}" width="3" height="16" rx="1.5" fill="{c}"/>' + text(sk, X + 12, y + 27, 14, w="800")
            body += text(did, X + 230, y + 27, 12.5, fill=SOFT)
            ww = width(where, 10.5, "800") + 16; body += f'<rect x="{X+IW-ww:.1f}" y="{y+12}" width="{ww:.1f}" height="21" rx="10.5" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-opacity=".5"/>' + text(where, X + IW - ww / 2, y + 26.5, 10.5, fill=c, w="800", anchor="middle")
            y += 44
    y += 14; s += panel(m, top, W - 2 * m, y - top) + body; H = y + 22
    global AMB
    AMB["skills-" + key] = [(.9, .1, .5, c), (.05, .95, .45, "#3D6BFF")]
    save(f"skills-{key}" + ("-phone" if ph else ""), W, H, title, f"{title}. {line} Tools: " + ", ".join(n for _, n in tools) + ". " + " ".join(f"{a}: {b} ({w_})." for a, b, w_ in rows), s, css)

# ===================== skills, simple =====================
SIMPLE = [("AI and LLMs", "#FFB627", ["RAG", "Hybrid search", "Reranking", "LLM evaluation", "Guardrails", "Agentic AI", "Prompt design", "Gemini and Claude APIs"]),
          ("ML and data", "#7CC8FF", ["Python", "SQL", "pandas", "scikit-learn", "PyTorch", "Calibration", "Forecasting", "Power BI"]),
          ("Full-stack", "#46E0A2", ["TypeScript", "Next.js", "React", "Node.js", "PostgreSQL", "Supabase", "Redis", "WebSockets"]),
          ("Product", "#B39BFF", ["User research", "PRDs", "Product analytics", "Root-cause analysis", "Roadmaps", "Ship decisions"])]
def skills_simple(ph):
    W = 480 if ph else 840; m = 16 if ph else 24; cols = 2 if ph else 4; g = 12; cw = (W - 2 * m - (cols - 1) * g) / cols
    s = heading(m + 4, 56, "", "Skills", None if ph else "Four areas, each used in the projects below.", None if ph else W - m - 4, small=ph); y0 = 80
    blocks = []
    for name, c, items in SIMPLE:
        b = f'<rect x="18" y="20" width="4" height="22" rx="2" fill="{c}"/>' + "".join(text(l, 30, 37 + i * 20, 16, w="800") for i, l in enumerate(wrap(name, 16, cw - 44)))
        y = 37 + 20 * len(wrap(name, 16, cw - 44)) + 6; x = 18
        for it in items:
            w_ = width(it, 11.5, "600") + 22
            if x + w_ > cw - 14: x = 18; y += 33
            b += f'<rect x="{x:.1f}" y="{y}" width="{w_:.1f}" height="26" rx="13" fill="{c}" fill-opacity=".1" stroke="{c}" stroke-opacity=".45"/>' + text(it, x + 11, y + 17.5, 11.5, fill=INK, w="600"); x += w_ + 6
        blocks.append((b, y + 44))
    rows = [blocks[i:i + cols] for i in range(0, 4, cols)]; y = y0
    for r in rows:
        rh = max(h for _, h in r)
        for k, (b, _) in enumerate(r): s += f'<g transform="translate({m + k * (cw + g):.0f} {y})">{panel(0, 0, cw, rh)}{b}</g>'
        y += rh + g
    AMB["skills"] = [(.85, .1, .5, "#1FA7FF"), (.1, .9, .5, "#7B4DFF")]
    save("skills" + ("-phone" if ph else ""), W, y + 10, "Skills", "Skills in four areas. " + " ".join(f"{n}: " + ", ".join(i) + "." for n, _, i in SIMPLE), s)

def contact(ph):
    W, H = (480, 150) if ph else (840, 120); m = 26 if ph else 40
    s = text("Have a heavy problem? Let's build it.", m, 58 if ph else 66, 21 if ph else 26, w="800") + text("pritam14chavhan@gmail.com", m, 92 if ph else 94, 14, fill=HI, w="600")
    AMB["contact"] = [(.1, .5, .6, "#FFB627"), (.9, .5, .5, "#7B4DFF")]
    save("contact" + ("-phone" if ph else ""), W, H, "Contact", "Have a heavy problem? Let's build it. Email pritam14chavhan@gmail.com.", s)

# ===================== 05 experience =====================
JOBS = [("NOV 2023 TO SEP 2024", "Team Innovation", "Growth and product ops", "25,000+", "customers reached"),
        ("NOV 2024 TO JAN 2025", "Intervue", "Product operations intern", "66%", "less ops workload"),
        ("JUL 2025", "MeitY hackathon", "Product hackathon, Government of India", "7th", "in India"),
        ("SEP 2025", "Meesho DICE", "Business track", "15+", "stakeholders interviewed"),
        ("2025 TO MAR 2027", "IIT Gandhinagar", "PG Diploma, AI-ML and Agentic AI", "Now", "full-time, founder of KNOT")]
def record(ph):
    css = "@keyframes rn{0%{stroke-dashoffset:1}40%,100%{stroke-dashoffset:0}}.rn{stroke-dasharray:1;animation:rn 6s ease-out infinite}@keyframes nd{0%,100%{r:5}50%{r:7}}"
    if ph:
        W = 480; m = 16; s = heading(m + 6, 52, "05", "Experience", None, small=True) + text("B.Tech Civil Engineering, TCET Mumbai, 2025.", m + 6, 76, 12.5, fill=DIM); y0 = 104; rh = 92
        lx = m + 22; s += f'<path class="rn" pathLength="1" stroke="{HI}" stroke-width="2" d="M{lx} {y0}V{y0+rh*len(JOBS)-40}"/>'
        for i, (d, org, role, n, lab) in enumerate(JOBS):
            y = y0 + i * rh; s += f'<circle cx="{lx}" cy="{y+6}" r="6" fill="{BG}" stroke="{HI}" stroke-width="2"/>'
            s += text(d, lx + 22, y + 10, 10, fill=HI, w="600") + text(org, lx + 22, y + 34, 18, w="800") + text(role, lx + 22, y + 53, 11.5, fill=SOFT)
            s += text(n, W - m - 10, y + 36, 24, fill=HI, w="800", anchor="end") + text(lab, W - m - 10, y + 53, 10.5, fill=DIM, anchor="end")
        H = y0 + rh * len(JOBS) - 20
    else:
        W = 840; m = 24; s = heading(m + 4, 58, "05", "Experience", "B.Tech Civil Engineering, TCET Mumbai, 2025.", W - m - 4); H = 300
        ly = 120; cw = (W - 2 * m) / 5; s += f'<path class="rn" pathLength="1" stroke="{HI}" stroke-width="2" d="M{m+10} {ly}H{W-m-10}"/>'
        for i, (d, org, role, n, lab) in enumerate(JOBS):
            x = m + i * cw + 10; s += f'<circle cx="{x+6}" cy="{ly}" r="6" fill="{BG}" stroke="{HI}" stroke-width="2"/>'
            s += text(d, x, ly - 18, 9.5, fill=HI, w="600") + panel(x - 4, ly + 22, cw - 14, 148, 12)
            s += text(org, x + 10, ly + 52, 16 if width(org, 16, "800") < cw - 36 else 14, w="800") + "".join(text(l, x + 10, ly + 72 + j * 15, 11, fill=SOFT) for j, l in enumerate(wrap(role, 11, cw - 38)))
            s += text(n, x + 10, ly + 140, 26, fill=HI, w="800") + text(lab, x + 10, ly + 158, 10, fill=DIM) if width(lab, 10) < cw - 36 else text(n, x + 10, ly + 140, 26, fill=HI, w="800") + "".join(text(l, x + 10, ly + 156 + j * 12, 10, fill=DIM) for j, l in enumerate(wrap(lab, 10, cw - 38)[:1]))
    save("experience" + ("-phone" if ph else ""), W, H, "Experience", "Experience. " + " ".join(f"{d}: {org}, {role}. {n} {lab}." for d, org, role, n, lab in JOBS) + " B.Tech Civil Engineering, TCET Mumbai, 2025.", s, css)

# ===================== 05 title block: the sign-off =====================
def titleblock(ph):
    if ph:
        W, H = 480, 330; m = 26
        s = text("Have a heavy problem?", m, 62, 28, w="800") + text("Let's build it.", m, 98, 28, fill=HI, w="800") + text("pritam14chavhan@gmail.com", m, 130, 15, fill=INK, w="600")
        y0 = 160; rows = [("DRAWN BY", "Pritam Chavhan"), ("CHECKED", "Load-tested"), ("SCALE", "1 : 1"), ("SHEET", "06 of 06")]
        for i, (a, b) in enumerate(rows):
            x = m + (i % 2) * 214; y = y0 + (i // 2) * 66; s += f'<rect x="{x}" y="{y}" width="208" height="60" fill="#FFFFFF" fill-opacity=".05" stroke="#FFFFFF" stroke-opacity=".25"/>' + text(a, x + 12, y + 20, 9.5, fill=DIM, w="600") + text(b, x + 12, y + 44, 15, fill=INK, w="800")
    else:
        W, H = 840, 210; m = 44
        s = text("Have a heavy problem?", m, 82, 36, w="800") + text("Let's build it.", m, 126, 36, fill=HI, w="800") + text("pritam14chavhan@gmail.com", m, 164, 16, fill=INK, w="600")
        x0 = 470; rows = [("DRAWN BY", "Pritam Chavhan"), ("CHECKED", "Load-tested"), ("SCALE", "1 : 1"), ("SHEET", "06 of 06"), ("DATE", "2026"), ("SET", "Profile")]
        for i, (a, b) in enumerate(rows):
            x = x0 + (i % 3) * 112; y = 40 + (i // 3) * 66; s += f'<rect x="{x}" y="{y}" width="112" height="66" fill="#FFFFFF" fill-opacity=".05" stroke="#FFFFFF" stroke-opacity=".25"/>' + text(a, x + 12, y + 22, 9.5, fill=DIM, w="600") + text(b, x + 12, y + 46, 14 if width(b, 14, "800") < 92 else 12, fill=INK, w="800")
    save("signoff" + ("-phone" if ph else ""), W, H, "Have a heavy problem? Let's build it.", "Have a heavy problem? Let's build it. Email pritam14chavhan@gmail.com. Drawing title block: drawn by Pritam Chavhan, checked: load-tested, scale 1 to 1, sheet 06 of 06.", s)

# ===================== links and buttons =====================
ARROW = f'<path fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M0 8L8 0M2 0h6v6"/>'
def linkchip(n, label, kind):
    kc = {"LIVE": HI, "CODE": SKY, "CASE": SKY, "TEAM": SKY}[kind]; kw = width(kind, 10, "800") + 14; lw = width(label, 14, "600"); w = kw + lw + 46
    body = (f'<rect x="1" y="1" width="{w-2:.0f}" height="34" rx="17" fill="#0D2150" stroke="{LINE}" stroke-opacity=".35"/><rect x="6" y="6" width="{kw:.0f}" height="24" rx="12" fill="{kc}"/>' + text(kind, 13, 22, 10, fill=BG, w="800")
            + text(label, kw + 14, 23.5, 14, fill=INK, w="600") + f'<g transform="translate({w-22:.0f} 14)" stroke="{kc}">{ARROW}</g>')
    os.makedirs(OUT, exist_ok=True); open(os.path.join(OUT, f"link-{n}.svg"), "w").write(svg(round(w), 36, f"{label}, {kind.lower()}", f"{label}, {kind.lower()}", body))
def button(n, label, main=False):
    w = width(label, 17, "800") + 66
    body = f'<rect x="1" y="1" width="{w-2:.0f}" height="44" rx="22" fill="{HI if main else "#0D2150"}" stroke="{HI if main else LINE}" stroke-opacity="{1 if main else .45}"/>' + text(label, 24, 29, 17, fill=BG if main else INK, w="800") + f'<g transform="translate({w-30:.0f} 19)" stroke="{BG if main else HI}">{ARROW}</g>'
    open(os.path.join(OUT, f"btn-{n}.svg"), "w").write(svg(round(w), 46, label, label, body))

if __name__ == "__main__":
    for ph in (0, 1): hero(ph); sheet(0, ph); sheet(1, ph); skills_simple(ph); contact(ph); how(ph); record(ph)
    button("portfolio", "Portfolio", True); button("linkedin", "LinkedIn"); button("email", "Email me")
    for n, l, k in [("knot", "KNOT", "LIVE"), ("tensile", "Tensile", "LIVE"), ("mirro", "Mirro", "LIVE"), ("clause", "Clause Finder", "LIVE"),
                    ("knot-case", "KNOT", "CASE"), ("tensile-code", "Tensile", "CODE"), ("mirro-code", "Mirro", "CODE"), ("clause-code", "Clause Finder", "CODE"), ("medrag-code", "MedRAG", "CODE"),
                    ("bank", "Bank triage", "TEAM"), ("hotel", "Hotel overselling", "TEAM"), ("kalpa", "Kalpa Health", "TEAM")]: linkchip(n, l, k)
