"""The compact profile: one header, one board of projects, one block of skills.
Same blueprint look as the portfolio site. Run: python3 scripts/compact.py"""
import math, os
from svgkit import text, lines, width, svg
from draw import pic

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets", "v2")
PAPER, PANEL, INK, SOFT, DIM, HI, SKY = "#0A1C45", "#10295E", "#EAF1FF", "#B4C6EC", "#7F97C9", "#FFB627", "#6FC3FF"
LINE = "#B4CDFF"

def save(name, W, H, title, desc, body, css=""):
    os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, name + ".svg")
    grid = "".join(f"M{x} 0V{H}" for x in range(0, W, 24)) ; major = "".join(f"M{x} 0V{H}" for x in range(0, W, 120))
    grid += "".join(f"M0 {y}H{W}" for y in range(0, H, 24)); major += "".join(f"M0 {y}H{W}" for y in range(0, H, 120))
    bg = f'<rect width="{W}" height="{H}" fill="{PAPER}"/><path stroke="{LINE}" stroke-opacity=".06" d="{grid}"/><path stroke="{LINE}" stroke-opacity=".13" d="{major}"/>'
    s = svg(W, H, title, desc, f'<defs><clipPath id="pg"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs><g clip-path="url(#pg)">{bg}{body}</g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{LINE}" stroke-opacity=".35"/>', css)
    open(p, "w").write(s); print(name, len(s) // 1024, "KB")

def chip(s, x, y, size=13, fill="none", ink=SOFT, stroke=LINE, so=".45"):
    w = width(s, size, "600") + size * 1.3; h = size * 2
    return w, f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6" fill="{fill}" stroke="{stroke}" stroke-opacity="{so}"/>' + text(s, x + size * .65, y + h * .68, size, fill=ink, w="600")

def corners(x, y, w, h, c=HI, k=12):
    return f'<path fill="none" stroke="{c}" stroke-width="1.5" d="M{x} {y+k}V{y}H{x+k}M{x+w-k} {y+h}H{x+w}V{y+h-k}"/>'

# ---------- header: name, what I do, a bridge whose cables light up one by one ----------
SKILLS = ["RAG", "LLM evals", "Agents", "Python", "TypeScript", "SQL", "Product"]
CABLES = ["RAG", "LLM evals", "Agents", "Guardrails", "Reranking", "Python", "SQL", "TypeScript", "Next.js", "PyTorch", "MediaPipe", "Product"]
def bridge(tx, top, deck, x0, x1, n_l, n_r, k=1.0, labels=True):
    s = f'<path stroke="#E8C266" stroke-opacity=".45" stroke-dasharray="10 4 2 4" d="M{tx} {top-18}V{deck+46}"/>'
    s += f'<rect x="{tx-5*k:.1f}" y="{top}" width="{10*k:.1f}" height="{deck+40-top}" fill="{PAPER}" stroke="{INK}" stroke-width="1.6"/>'
    s += f'<path fill="none" stroke="{INK}" stroke-width="1.6" d="M{tx-10*k:.1f} {top}L{tx} {top-12*k:.1f}L{tx+10*k:.1f} {top}Z"/>'
    s += f'<path stroke="{INK}" stroke-width="1.6" d="M{x0-30} {deck}H{x1+30}M{x0-30} {deck+7}H{x1+30}"/>'
    css = ""; i = 0
    for side, n, end in ((-1, n_l, x0), (1, n_r, x1)):
        for j in range(n):
            q = j / (n - 1); ay = top + 10 + q * (deck - top) * .38; bx = end + (tx + side * 28 * k - end) * q
            css += f"#c{i}{{animation:pl 7s {i*.22:.2f}s infinite}}"
            s += f'<path id="c{i}" stroke="{LINE}" stroke-opacity=".7" stroke-width="1.4" d="M{tx} {ay:.1f}L{bx:.1f} {deck}"/><circle cx="{bx:.1f}" cy="{deck}" r="2" fill="{LINE}"/>'
            if labels and j < n - 2:  # each long cable carries a skill, written along it
                ang = math.degrees(math.atan2(ay - deck, tx - bx)); f = .2; lx, ly = bx + (tx - bx) * f, deck + (ay - deck) * f
                if side > 0: ang += 180
                css += f"#l{i}{{animation:lb 7s {i*.22:.2f}s infinite}}"
                s += f'<g id="l{i}" transform="translate({lx:.1f} {ly:.1f}) rotate({ang:.1f})">' + text(CABLES[i % len(CABLES)], 0 if side < 0 else -width(CABLES[i % len(CABLES)], 9.5 * k, "600"), -4, 9.5 * k, fill=SKY, w="600") + "</g>"
            i += 1
    css = "@keyframes pl{0%,6%{stroke:#B4CDFF;stroke-opacity:.7;stroke-width:1.4}2%{stroke:#FFB627;stroke-opacity:1;stroke-width:3}}@keyframes lb{0%,6%{fill:#6FC3FF}2%{fill:#FFB627}}" + css
    s += "".join(f'<path stroke="{LINE}" stroke-opacity=".35" d="M{x} {deck+44}q8 -4 16 0t16 0"/>' for x in range(x0 - 30, x1 + 30, 34))
    return s, css

STATS = [("Live", "KNOT, my campus app,", "at IIT Gandhinagar"), ("63 to 84%", "right clause in top five,", "Clause Finder"), ("13/13", "test questions found,", "MedRAG"), ("0/240", "fraud messages missed,", "bank triage (team)"), ("7th", "in India, MeitY", "product hackathon")]
def header(ph):
    if ph:
        W, H = 480, 640; m = 28
        b, css = bridge(330, 300, 430, 170, 450, 7, 5, .8)
        s = b + text("SHEET 00  /  GENERAL ARRANGEMENT", m, 52, 12, fill=HI, w="600")
        s += lines(["Pritam", "Chavhan"], m - 3, 116, 62, 58, w="800") + lines(["AI ENGINEER  /  GENAI DEVELOPER", "TECHNICAL PRODUCT BUILDER"], m, 214, 13, 20, fill=SKY, w="600")
        s += lines(["Civil engineer turned AI", "product builder. Founder of", "KNOT. AI-ML and Agentic AI", "at IIT Gandhinagar."], m, 290, 16.5, 23, fill=SOFT)
        s += f'<rect y="500" width="{W}" height="{H-500}" fill="#0D2458"/><path stroke="{LINE}" stroke-opacity=".3" d="M0 500H{W}"/>'
        for i, (a, b1, b2) in enumerate(STATS[:4]):
            x = m + (i % 2) * 220; y = 530 + (i // 2) * 60; s += text(a, x, y, 23, fill=HI, w="800") + text(b1, x, y + 18, 11.5, fill=SOFT) + text(b2, x, y + 32, 11.5, fill=SOFT)
    else:
        W, H = 840, 360; m = 40
        b, css = bridge(690, 70, 236, 470, 812, 7, 5)
        s = b + text("SHEET 00  /  GENERAL ARRANGEMENT", m, 54, 12, fill=HI, w="600")
        s += text("Pritam Chavhan", m - 3, 116, 60, w="800") + text("AI ENGINEER  /  GENAI DEVELOPER  /  TECHNICAL PRODUCT BUILDER", m, 146, 12.5, fill=SKY, w="600")
        s += lines(["Civil engineer turned AI product builder.", "Founder of KNOT. PG Diploma in AI-ML and", "Agentic AI at IIT Gandhinagar, until 2027."], m, 184, 16.5, 23, fill=SOFT)
        s += text("A1", 444, 228, 10, fill=DIM) + text("P1", 702, 66, 10, fill=HI)
        s += f'<rect y="276" width="{W}" height="{H-276}" fill="#0D2458"/><path stroke="{LINE}" stroke-opacity=".3" d="M0 276H{W}"/>'
        cw = (W - 2 * m) / 5
        for i, (a, b1, b2) in enumerate(STATS):
            x = m + i * cw
            if i: s += f'<path stroke="{LINE}" stroke-opacity=".2" d="M{x-14:.0f} 290V{H-14}"/>'
            s += text(a, x, 314, 25, fill=HI, w="800") + text(b1, x, 334, 11.5, fill=SOFT) + text(b2, x, 349, 11.5, fill=SOFT)
    s += corners(10, 10, W - 20, H - 20)
    save("header" + ("-phone" if ph else ""), W, H, "Pritam Chavhan", "Pritam Chavhan. AI engineer, GenAI developer and technical product builder. Civil engineer turned AI product builder, founder of KNOT, studying AI-ML and Agentic AI at IIT Gandhinagar. A cable-stayed bridge whose cables light up one after another. KNOT is live at IIT Gandhinagar. Clause Finder: 63 to 84% right clause in the top five. MedRAG: 13 of 13 test questions. Bank triage: 0 of 240 fraud messages missed. 7th in India at the MeitY product hackathon.", s, css)

# ---------- the projects, on one board ----------
def thumb_img(name, x, y, w, h, i, top=0.0):
    return f'<clipPath id="t{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/></clipPath><g clip-path="url(#t{i})">{pic(name, x, y - top * h, w, round(h * (1 + top))).replace("xMidYMin", "xMinYMin")}</g>'
def thumb_medrag(x, y, w, h, i):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#2A0A16"/>'; c = ((w - 16) * (h - 16) / 616) ** .5 * .97; cols = int((w - 16) // c); c = (w - 16) / cols; hit = {14, 153, 154, 155, 511}
    for k in range(616):
        cx, cy = x + 8 + (k % cols) * c, y + 8 + (k // cols) * c
        if cy + c > y + h - 4: break
        s += f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{c*.78:.1f}" height="{c*.78:.1f}" rx="1" fill="{HI if k in hit else ("#FF8FA8" if k >= 478 else "#FFD0DA")}" fill-opacity="{1 if k in hit else .35}"/>'
    return s
def thumb_mirro(x, y, w, h, i):  # notes, already sorted into three themes
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#F7F5F0"/>'
    s += "".join(f'<circle cx="{x+gx}" cy="{y+gy}" r=".9" fill="#D9D4C8"/>' for gx in range(10, int(w), 14) for gy in range(10, int(h), 14))
    cols = [("#FFD966", "#F4B400"), ("#9FD8FF", "#3B9BE0"), ("#B8F0C8", "#2FB36B")]; gw = (w - 40) / 3
    for g, (c, edge) in enumerate(cols):
        gx = x + 12 + g * (gw + 8); n = min((5, 4, 3)[g], int((h - 50) // 26))
        s += f'<rect x="{gx:.1f}" y="{y+12}" width="{gw:.1f}" height="{h-24}" rx="8" fill="none" stroke="{edge}" stroke-width="1.4" stroke-dasharray="5 3"/>'
        s += f'<rect x="{gx+8:.1f}" y="{y+20}" width="{gw*.55:.1f}" height="7" rx="3" fill="{edge}"/>'
        one = gw < 70; nw = gw - 16 if one else gw / 2 - 10
        for k in range(n):
            nx = gx + 8 + (0 if one else (k % 2) * (gw / 2 - 4)); ny = y + 36 + (k if one else k // 2) * 26
            s += f'<g transform="rotate({(-3, 2, -1, 3, -2)[k]} {nx+15:.1f} {ny+10:.1f})"><rect x="{nx:.1f}" y="{ny:.1f}" width="{nw:.1f}" height="21" rx="2" fill="{c}"/><path stroke="#0005" stroke-width="1.5" d="M{nx+5:.1f} {ny+8:.1f}h{nw*.7:.1f}M{nx+5:.1f} {ny+14:.1f}h{nw*.45:.1f}"/></g>'
    return s
def thumb_bank(x, y, w, h, i):
    rows = [("Cards", 704), ("Charges", 565), ("Transfers", 335), ("Account", 319), ("Top-ups", 312), ("Fraud", 218), ("To a person", 775)]
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#08163F"/>'; rh = (h - 14) / len(rows)
    for k, (n, v) in enumerate(rows):
        yy = y + 7 + k * rh; bw = (w - 96) * v / 775; c = HI if n == "Fraud" else ("#8FB0FF" if n != "To a person" else "#46E0A2")
        s += text(n, x + 10, yy + rh * .72, 10.5, fill=SOFT) + f'<rect x="{x+86}" y="{yy+2:.1f}" width="{bw:.1f}" height="{rh-5:.1f}" rx="2" fill="{c}"/>'
    return s

PROJECTS = [
    ("KNOT", "FOUNDER  /  LIVE", ["Campus events and people in", "one app. When the AI isn't", "sure, it asks a person."], ("Live", "at IIT Gandhinagar"), lambda x, y, w, h, i: thumb_img("knot1.jpg", x, y, w, h, i)),
    ("Tensile", "SOLO  /  LIVE", ["Play strings in mid-air.", "Hand tracking, and sound", "synthesized from physics."], ("0", "audio samples used"), lambda x, y, w, h, i: thumb_img("tensile.jpg", x, y, w, h, i)),
    ("Mirro", "SOLO  /  LIVE", ["Realtime whiteboard with", "an AI facilitator that sorts", "notes into themes."], ("0.6 s", "to open 2,000 objects"), thumb_mirro),
    ("Clause Finder", "CIVIL x AI  /  LIVE", ["Building rules in plain", "words. No exact quote from", "the law, no answer."], ("63 to 84%", "right clause in top five"), lambda x, y, w, h, i: thumb_img("clause.jpg", x, y, w, h, i)),
    ("MedRAG", "RETRIEVAL + EVALS", ["616 guideline pages. Cites", "the page, or says the", "evidence isn't there."], ("13/13", "test questions found"), thumb_medrag),
    ("Bank triage", "TEAM  /  PRODUCT OWNER", ["Routes bank support", "messages to the right desk,", "or to a person."], ("0/240", "fraud messages missed"), thumb_bank),
]
def card(x, y, w, h, p, i, ph):
    name, tag, about, (n, lab), th = p
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-opacity=".3"/>' + corners(x, y, w, h, HI, 10)
    if ph:
        tw = 150; s += th(x + 12, y + 12, tw, h - 24, i); X = x + tw + 26
        s += text(f"S-0{i+1}  {tag}", X, y + 30, 10.5, fill=HI, w="600") + text(name, X - 1, y + 60, 25, w="800") + lines(about, X, y + 84, 12.5, 17, fill=SOFT)
        s += text(n, X, y + h - 18, 21, fill=HI, w="800") + text(lab, X + width(n, 21, "800") + 8, y + h - 19, 11, fill=SOFT)
    else:
        ih = 112; s += th(x + 12, y + 12, w - 24, ih, i); Y = y + ih + 12
        s += text(f"S-0{i+1}  {tag}", x + 16, Y + 26, 10.5, fill=HI, w="600") + text(name, x + 15, Y + 56, 26, w="800") + lines(about, x + 16, Y + 80, 13, 18, fill=SOFT)
        s += f'<path stroke="{LINE}" stroke-opacity=".2" d="M{x+16} {y+h-46}H{x+w-16}"/>' + text(n, x + 16, y + h - 18, 22, fill=HI, w="800") + text(lab, x + 22 + width(n, 22, "800"), y + h - 19, 11.5, fill=SOFT)
    return s
def board(ph):
    if ph:
        W = 480; m = 20; ch = 178; H = 64 + 6 * (ch + 12) + 8
        s = text("SHEET 01  /  WHAT I BUILT", m + 4, 42, 12, fill=HI, w="600")
        for i, p in enumerate(PROJECTS): s += card(m, 60 + i * (ch + 12), W - 2 * m, ch, p, i, True)
    else:
        W = 840; m = 22; g = 14; cw = (W - 2 * m - 2 * g) / 3; ch = 302; H = 58 + 2 * ch + g + 22
        s = text("SHEET 01  /  WHAT I BUILT", m + 4, 40, 12, fill=HI, w="600") + text("Links to each one are right under this board.", W - m - 4, 40, 12, fill=DIM, anchor="end")
        for i, p in enumerate(PROJECTS): s += card(m + (i % 3) * (cw + g), 58 + (i // 3) * (ch + g), cw, ch, p, i, False)
    save("projects" + ("-phone" if ph else ""), W, H, "What I built", "Six projects. KNOT: founder, live at IIT Gandhinagar, campus events and people in one app; when the AI isn't sure, it asks a person. Tensile: play strings in mid-air with hand tracking and synthesized sound, no audio samples. Mirro: realtime whiteboard with an AI facilitator, opens 2,000 objects in 0.6 seconds. Clause Finder: building rules in plain words, right clause in the top five rose from 63% to 84%. MedRAG: 616 guideline pages with page citations, 13 of 13 test questions found. Bank triage, a team project where I was product owner: 0 of 240 fraud messages missed.", s)

# ---------- skills: four groups, each with the work that proves it ----------
GROUPS = [
    ("AI and LLMs", "Clause Finder, MedRAG, KNOT, Mirro", ["RAG", "Hybrid search", "Reranking", "LLM evaluation", "Guardrails", "Agentic AI", "Prompting", "Gemini and Claude APIs"]),
    ("ML and data", "Bank triage, hotel, Kalpa, Retail SQL", ["Python", "SQL", "pandas", "scikit-learn", "PyTorch", "Calibration", "Power BI", "Excel"]),
    ("Building", "KNOT, Mirro, Tensile", ["TypeScript", "Next.js", "React", "Node.js", "PostgreSQL", "Supabase", "Redis", "WebSockets", "MediaPipe", "Web Audio"]),
    ("Product", "KNOT, bank triage, Meesho, Intervue", ["User research", "PRDs", "Product analytics", "Root-cause analysis", "Ship decisions", "Stakeholder interviews"]),
]
def skills(ph):
    W = 480 if ph else 840; m = 22; cols = 1 if ph else 2; gw = (W - 2 * m - (cols - 1) * 14) / cols
    blocks, heights = [], []
    for name, proof, items in GROUPS:  # lay out each group's chips to find its height
        b = text(name, 16, 34, 19, w="800") + text("Proof: " + proof, 16, 54, 11.5, fill=DIM); x, y = 16, 70
        for it in items:
            w_, _ = chip(it, 0, 0)
            if x + w_ > gw - 14: x = 16; y += 34
            _, c = chip(it, x, y); b += c; x += w_ + 8
        heights.append(y + 46); blocks.append(b)
    s = text("SHEET 04  /  BILL OF MATERIALS", m + 4, 40, 12, fill=HI, w="600"); y0 = 58
    if ph:
        y = y0
        for b, h in zip(blocks, heights): s += f'<g transform="translate({m} {y})"><rect width="{gw}" height="{h}" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-opacity=".3"/>{b}</g>'; y += h + 12
        H = y + 10
    else:
        rows = [max(heights[0], heights[1]), max(heights[2], heights[3])]; y = y0
        for r in range(2):
            for c in range(2):
                k = r * 2 + c; s += f'<g transform="translate({m + c * (gw + 14):.0f} {y})"><rect width="{gw:.0f}" height="{rows[r]}" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-opacity=".3"/>{blocks[k]}</g>'
            y += rows[r] + 14
        H = y + 8
    save("skills" + ("-phone" if ph else ""), W, H, "Skills", "Skills in four groups, each with the projects that prove it. " + " ".join(f"{n} (proof: {p}): " + ", ".join(i) + "." for n, p, i in GROUPS), s)

# ---------- buttons in the same look ----------
def button(n, label, main=False):
    w = width(label, 19, "600") + 44; p = os.path.join(OUT, f"btn-{n}.svg")
    open(p, "w").write(svg(round(w), 46, label, label, f'<rect x="1" y="1" width="{w-2:.0f}" height="44" rx="10" fill="{HI if main else PAPER}" stroke="{HI if main else LINE}" stroke-opacity="{1 if main else .5}"/>' + text(label, w / 2, 29.5, 19, fill=PAPER if main else INK, w="600", anchor="middle")))

if __name__ == "__main__":
    for ph in (0, 1): header(ph); skills(ph)
