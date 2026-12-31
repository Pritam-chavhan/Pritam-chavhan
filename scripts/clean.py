"""The profile, restrained: one dark base, one amber accent, real screenshots, one card per project.
Run: python3 scripts/clean.py  (writes assets/v4)"""
import math, os
from svgkit import text, width, svg
from draw import pic

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets", "v4")
BG, CARD, MEDIA, INK, MUTED, DIM, ACC = "#0A0C10", "#10131A", "#0C0F14", "#EDEFF3", "#A3ABB8", "#6B7484", "#F5B544"

def wrap(s, size, maxw, w="400"):
    out, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if width(t, size, w) > maxw and cur: out.append(cur); cur = word
        else: cur = t
    return out + [cur]

def save(name, W, H, title, desc, body, css=""):
    os.makedirs(OUT, exist_ok=True)
    defs = (f'<clipPath id="pg"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
            f'<radialGradient id="hl" cx="30%" cy="0%" r="90%"><stop stop-color="#FFFFFF" stop-opacity=".055"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="edge" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#FFFFFF" stop-opacity=".16"/><stop offset="1" stop-color="#FFFFFF" stop-opacity=".05"/></linearGradient>')
    s = svg(W, H, title, desc, f'<defs>{defs}</defs><g clip-path="url(#pg)"><rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#hl)"/>{body}</g>'
            f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="url(#edge)"/>', css)
    open(os.path.join(OUT, name + ".svg"), "w").write(s); print(name, len(s) // 1024, "KB")

def arrow(x, y, c, k=1.0):
    return f'<path fill="none" stroke="{c}" stroke-width="{1.7*k:.1f}" stroke-linecap="round" stroke-linejoin="round" d="M{x} {y+8*k:.1f}l{8*k:.1f} {-8*k:.1f}M{x+2.5*k:.1f} {y}h{5.5*k:.1f}v{5.5*k:.1f}"/>'

# ---------------- hero ----------------
STATS = [("Live", "KNOT, used by students", "at IIT Gandhinagar"), ("63 to 84%", "right clause in top five", "Clause Finder"), ("13/13", "test questions found", "MedRAG"), ("0/240", "fraud messages missed", "Bank triage, team")]
def bridge(tx, top, deck, x0, x1, nl, nr):
    css = "@keyframes fl{0%{stroke-dashoffset:1}100%{stroke-dashoffset:-1}}.fl{stroke-dasharray:.1 1.9;animation:fl 4s linear infinite}"
    s = ""; i = 0
    for side, n, end in ((-1, nl, x0), (1, nr, x1)):
        for j in range(n):
            q = j / (n - 1); ay = top + 12 + q * (deck - top) * .34; bx = end + (tx + side * 22 - end) * q
            s += f'<path stroke="#FFFFFF" stroke-opacity=".22" d="M{tx} {ay:.1f}L{bx:.1f} {deck}"/>'
            s += f'<path class="fl" pathLength="2" style="animation-delay:-{(i*.37)%4:.2f}s" stroke="{ACC}" stroke-opacity=".9" stroke-width="1.6" stroke-linecap="round" d="M{tx} {ay:.1f}L{bx:.1f} {deck}"/>'; i += 1
    s += f'<path fill="#FFFFFF" fill-opacity=".85" d="M{tx-4} {deck+44}L{tx-2.5} {top}H{tx+2.5}L{tx+4} {deck+44}Z"/><rect x="{x0-40}" y="{deck}" width="{x1-x0+80}" height="4" fill="#FFFFFF" fill-opacity=".75"/>'
    s += "".join(f'<rect x="{px-2.5}" y="{deck+4}" width="5" height="40" fill="#FFFFFF" fill-opacity=".35"/>' for px in (x0 - 14, x1 + 14))
    s += f'<path stroke="#FFFFFF" stroke-opacity=".12" d="M{x0-60} {deck+44}H{x1+60}"/>'
    return s, css

def hero(ph):
    if ph:
        W, H, m = 480, 600, 28
        b, css = bridge(352, 300, 410, 200, 470, 6, 4)
        s = text("AI ENGINEER  /  PRODUCT BUILDER", m, 52, 11, fill=ACC, w="600") + text("Pritam", m - 2, 118, 58, fill=INK, w="800") + text("Chavhan", m - 2, 176, 58, fill=INK, w="800")
        s += text("I build AI products that", m, 222, 18, fill=MUTED) + text("show their evidence.", m, 246, 18, fill=MUTED) + text("Founder of KNOT  /  IIT Gandhinagar", m, 278, 12, fill=DIM, w="600") + b
        s += f'<path stroke="#FFFFFF" stroke-opacity=".08" d="M0 470H{W}"/>'
        for i, (a, l1, l2) in enumerate(STATS):
            x = m + (i % 2) * 220; y = 504 + (i // 2) * 56; s += text(a, x, y, 22, fill=INK, w="800") + text(l1, x, y + 18, 11, fill=DIM)
    else:
        W, H, m = 840, 360, 44
        b, css = bridge(700, 64, 232, 540, 816, 7, 5)
        s = text("AI ENGINEER  /  GENAI DEVELOPER  /  TECHNICAL PRODUCT BUILDER", m, 62, 11, fill=ACC, w="600")
        s += text("Pritam Chavhan", m - 3, 132, 62, fill=INK, w="800") + text("I build AI products that show their evidence.", m, 172, 19, fill=MUTED)
        s += text("Founder of KNOT  /  PG Diploma in AI-ML and Agentic AI, IIT Gandhinagar  /  Civil engineer", m, 202, 12, fill=DIM, w="600") + b
        s += f'<path stroke="#FFFFFF" stroke-opacity=".08" d="M0 268H{W}"/>'; cw = (W - 2 * m) / 4
        for i, (a, l1, l2) in enumerate(STATS):
            x = m + i * cw
            if i: s += f'<path stroke="#FFFFFF" stroke-opacity=".08" d="M{x-18:.0f} 286V{H-20}"/>'
            s += text(a, x, 314, 26, fill=INK, w="800") + text(l1, x, 334, 11.5, fill=MUTED) + text(l2, x, 349, 11.5, fill=DIM)
    save("hero" + ("-phone" if ph else ""), W, H, "Pritam Chavhan", "Pritam Chavhan. AI engineer, GenAI developer and technical product builder. I build AI products that show their evidence. Founder of KNOT, PG Diploma in AI-ML and Agentic AI at IIT Gandhinagar, civil engineer. KNOT is live at IIT Gandhinagar. Clause Finder: right clause in the top five rose from 63% to 84%. MedRAG: 13 of 13 test questions found. Bank triage, team project: 0 of 240 fraud messages missed.", s, css)

# ---------------- skills ----------------
SKILLS = [("AI and LLMs", ["RAG", "Hybrid search", "Reranking", "LLM evaluation", "Guardrails", "Agentic AI", "Prompt design", "Gemini and Claude APIs"]),
          ("ML and data", ["Python", "SQL", "pandas", "scikit-learn", "PyTorch", "Calibration", "Forecasting", "Power BI"]),
          ("Full-stack", ["TypeScript", "Next.js", "React", "Node.js", "PostgreSQL", "Supabase", "Redis", "WebSockets"]),
          ("Product", ["User research", "PRDs", "Product analytics", "Root-cause analysis", "Roadmaps", "Ship decisions"])]
def skills(ph):
    W = 480 if ph else 840; m = 14; cols = 2 if ph else 4; g = 10; cw = (W - 2 * m - (cols - 1) * g) / cols; blocks = []
    for name, items in SKILLS:
        b = f'<rect x="16" y="22" width="7" height="7" rx="1.5" fill="{ACC}"/>' + text(name, 31, 30, 14.5, fill=INK, w="800"); x, y = 16, 46
        for it in items:
            w_ = width(it, 11, "600") + 20
            if x + w_ > cw - 12: x = 16; y += 30
            b += f'<rect x="{x:.1f}" y="{y}" width="{w_:.1f}" height="23" rx="6" fill="#FFFFFF" fill-opacity=".03" stroke="#FFFFFF" stroke-opacity=".12"/>' + text(it, x + 10, y + 15.5, 11, fill=INK, w="600"); x += w_ + 6
        blocks.append((b, y + 39))
    s = ""; y = m
    for r in [blocks[i:i + cols] for i in range(0, 4, cols)]:
        rh = max(h for _, h in r)
        for k, (b, _) in enumerate(r): s += f'<g transform="translate({m + k * (cw + g):.0f} {y})"><rect width="{cw:.0f}" height="{rh}" rx="10" fill="{CARD}" stroke="#FFFFFF" stroke-opacity=".07"/>{b}</g>'
        y += rh + g
    save("skills" + ("-phone" if ph else ""), W, y + m - g, "Skills", "Skills in four areas. " + " ".join(f"{n}: " + ", ".join(i) + "." for n, i in SKILLS), s)

# ---------------- one card per project ----------------
def shot(name, x, y, w, h, uid, fit="xMidYMin"):
    return f'<clipPath id="m{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/></clipPath><g clip-path="url(#m{uid})">{pic(name, x, y, w, h).replace("xMidYMin", fit)}</g><rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="10" fill="none" stroke="#FFFFFF" stroke-opacity=".1"/>'
def figure(big, lab, x, y, w, h, uid):  # no screenshot: the number is the picture
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{MEDIA}" stroke="#FFFFFF" stroke-opacity=".08"/>'
    s += "".join(f'<path stroke="#FFFFFF" stroke-opacity=".035" d="M{x+gx} {y}V{y+h}"/>' for gx in range(24, int(w), 24)) + "".join(f'<path stroke="#FFFFFF" stroke-opacity=".035" d="M{x} {y+gy}H{x+w}"/>' for gy in range(24, int(h), 24))
    sz = min(64, w / max(3.2, len(big) * .62)); s += text(big, x + w / 2, y + h / 2 + sz * .28, sz, fill=ACC, w="800", anchor="middle")
    return s + text(lab, x + w / 2, y + h / 2 + sz * .28 + 26, 12, fill=MUTED, w="600", anchor="middle")


def panel(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{MEDIA}" stroke="#FFFFFF" stroke-opacity=".08"/>'

def hbars(title, src, rows, x, y, w, h, ref=None, vmax=None, uid=""):
    """A real result from the project, drawn as a quiet bar chart. rows: (label, value, shown, hi, note)."""
    s = panel(x, y, w, h); p = 16
    s += text(title, x + p, y + p + 10, 11, fill=INK, w="600")
    lw = max(width(r[0], 10.5, "600") for r in rows) + 10; vw = max(width(r[2], 11, "800") for r in rows) + 8
    bx = x + p + lw; bw = w - 2 * p - lw - vw; top = y + p + 26; bot = y + h - p - 14
    rh = (bot - top) / len(rows); vmax = vmax or max(r[1] for r in rows); bh = min(12, rh * .5)
    for i, (lab, v, shown, hi, note) in enumerate(rows):
        cy = top + rh * i + rh / 2
        s += text(lab, bx - 10, cy + 3.6, 10.5, fill=INK if hi else MUTED, w="600", anchor="end")
        s += f'<rect x="{bx}" y="{cy-bh/2:.1f}" width="{bw}" height="{bh:.1f}" rx="{bh/2:.1f}" fill="#FFFFFF" fill-opacity=".04"/>'
        L = max(bh, bw * min(v, vmax) / vmax)
        s += f'<rect x="{bx}" y="{cy-bh/2:.1f}" width="{L:.1f}" height="{bh:.1f}" rx="{bh/2:.1f}" fill="{ACC if hi else "#FFFFFF"}" fill-opacity="{1 if hi else .28}"/>'
        s += text(shown, x + w - p, cy + 4, 11, fill=ACC if hi else INK, w="800", anchor="end")
        if note: s += text(note, bx + L + 6, cy + 3.4, 9, fill=ACC if hi else DIM, w="600") if L + width(note, 9, "600") + 10 < bw else ""
    if ref:
        rv, rl = ref; rx = bx + bw * rv / vmax
        s += f'<path stroke="{INK}" stroke-opacity=".55" stroke-dasharray="3 3" d="M{rx:.1f} {top-4}V{bot+2}"/>' + text(rl, rx + 4, top - 7, 9, fill=MUTED, w="600")
    return s + text(src, x + p, y + h - p + 2, 9, fill=DIM, w="600")

def pipeline(x, y, w, h, uid=""):
    """MedRAG's retrieval path, from its own architecture diagram."""
    s = panel(x, y, w, h); p = 16; g = 26
    s += text("How a question is answered", x + p, y + p + 10, 11, fill=INK, w="600")
    bw = (w - 2 * p - g) / 2; bh = (h - 2 * p - 26 - 20 - 18) / 2; y1 = y + p + 24; y2 = y1 + bh + 20
    boxes = [(x + p, y1, "616 guideline pages", "2 PDFs, 1,382 chunks", 0), (x + p + bw + g, y1, "Hybrid search", "meaning + keyword", 0),
             (x + p + bw + g, y2, "Rerank to 5", "cross-encoder", 0), (x + p, y2, "Cited answer", "or 'not enough evidence'", 1)]
    for bx, by, t1, t2, hi in boxes:
        s += f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="8" fill="{"#1A1608" if hi else "#151922"}" stroke="{ACC if hi else "#FFFFFF"}" stroke-opacity="{.9 if hi else .14}"/>'
        s += text(t1, bx + bw / 2, by + bh / 2 - 1, 12, fill=ACC if hi else INK, w="800", anchor="middle") + text(t2, bx + bw / 2, by + bh / 2 + 15, 9.5, fill=MUTED, w="600", anchor="middle")
    a = f'stroke="{ACC}" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    mx1 = x + p + bw; ym1 = y1 + bh / 2; s += f'<path {a} d="M{mx1+5:.1f} {ym1:.1f}H{mx1+g-6:.1f}M{mx1+g-11:.1f} {ym1-4:.1f}l5 4l-5 4"/>'
    cx = x + p + bw + g + bw / 2; s += f'<path {a} d="M{cx:.1f} {y1+bh+4:.1f}V{y2-5:.1f}M{cx-4:.1f} {y2-10:.1f}l4 5l4 -5"/>'
    ym2 = y2 + bh / 2; s += f'<path {a} d="M{mx1+g-5:.1f} {ym2:.1f}H{mx1+6:.1f}M{mx1+11:.1f} {ym2-4:.1f}l-5 4l5 4"/>'
    return s + text("Answers only from the five passages it found", x + p, y + h - p + 2, 9, fill=DIM, w="600")

CHART_DESC = {
    "bank": "Chart: cost per 1,000 messages on the frozen test set. All-human baseline Rs 12,000, keyword rules Rs 59,593, PyTorch model Rs 3,523, shipped model (my ship call) Rs 3,201, against the bank's limit of Rs 12,000.",
    "hotel": "Chart: cost over 486 hotel nights. Selling no extra rooms EUR 4.83M, flat rule 2.02M, segment table 1.78M, random forest 1.37M but breaks the walk limit, logistic 1.32M, chosen.",
    "kalpa": "Chart: bookings as a share of plan, January to June 2026. Ahmedabad 93.7%, Hyderabad 91.0%, Pune 90.9%, Bengaluru 89.7%, Chennai 86.0%, Jaipur 76.8%, network 88.8%.",
    "medrag": "Diagram: 616 guideline pages, then hybrid meaning and keyword search, then rerank to five passages, then a cited answer or 'not enough evidence'.",
}
CHARTS = {
    "bank": lambda x, y, w, h: hbars("Cost per 1,000 messages, frozen test set", "From the team repo: results/final, 3,380 messages",
        [("All-human baseline", 12000, "Rs 12,000", 0, ""), ("Keyword rules", 59593, "Rs 59,593", 0, ""),
         ("PyTorch model", 3523, "Rs 3,523", 0, ""), ("Shipped, my call", 3201, "Rs 3,201", 1, "")], x, y, w, h, ref=(12000, "bank's limit")),
    "hotel": lambda x, y, w, h: hbars("Cost over 486 hotel nights, EUR", "From the team repo: proof period, deduplicated",
        [("Sell no extra rooms", 4.83, "4.83M", 0, ""), ("Flat rule", 2.02, "2.02M", 0, ""), ("Segment table", 1.78, "1.78M", 0, ""),
         ("Random forest", 1.37, "1.37M", 0, "breaks walk limit"), ("Logistic", 1.32, "1.32M", 1, "chosen")], x, y, w, h),
    "kalpa": lambda x, y, w, h: hbars("Bookings as a share of plan, Jan to Jun 2026", "From the team repo: 458,002 booked vs 515,740 planned",
        [("Ahmedabad", 93.7, "93.7%", 0, ""), ("Hyderabad", 91.0, "91.0%", 0, ""), ("Pune", 90.9, "90.9%", 0, ""), ("Bengaluru", 89.7, "89.7%", 0, ""),
         ("Chennai", 86.0, "86.0%", 0, ""), ("Jaipur", 76.8, "76.8%", 0, ""), ("Network", 88.8, "88.8%", 1, "")], x, y, w, h, ref=(100, "plan"), vmax=100),
    "medrag": pipeline,
}

CARDS = {
    "knot": dict(kind="FOUNDER  /  LIVE APP", name="KNOT", desc="Every campus event, who's going, and an easy way to go together. AI reads the campus inbox and asks a person when unsure.", stack="Next.js  /  TypeScript  /  Supabase  /  LLM pipeline", stat=("Live", "used by students at IIT Gandhinagar"), cta="Open the app", media=("shot", "knot-live.jpg", "xMinYMin")),
    "tensile": dict(kind="SOLO  /  LIVE APP", name="Tensile", desc="Pull strings out of thin air and play them. Hand tracking, with sound synthesized from string physics.", stack="MediaPipe  /  Web Audio  /  Canvas", stat=("0", "audio samples, all synthesized"), cta="Play it", media=("shot", "tensile-live.jpg", "xMidYMid")),
    "truss": dict(kind="SOLO  /  LIVE APP", name="Truss Lab", desc="Build a bridge, then race a genetic algorithm to the cheapest design that still carries a truck. Real physics, all in the browser.", stack="Genetic algorithm  /  Stiffness solver  /  Canvas", stat=("3 of 5", "levels where the AI beats the textbook"), cta="Play it", media=("shot", "truss-live.jpg", "xMidYMid")),
    "mirro": dict(kind="SOLO  /  LIVE APP", name="Mirro", desc="A realtime whiteboard for teams, with an AI facilitator that sorts the notes into themes.", stack="React  /  Yjs  /  WebSockets  /  Redis", stat=("0.6 s", "to open 2,000 objects"), cta="Open the app", media=("shot", "mirro-live.jpg", "xMinYMin")),
    "clause": dict(kind="CIVIL x AI  /  LIVE APP", name="Clause Finder", desc="Gujarat building rules in plain words. If the quote isn't in the law word for word, there's no answer.", stack="BM25  /  Embeddings  /  Gemini", stat=("63 to 84%", "right clause in the top five"), cta="Ask a question", media=("shot", "clause.jpg", "xMinYMin")),
    "medrag": dict(kind="SOLO  /  CODE", name="MedRAG", desc="Searches 616 guideline pages and cites the page, or says the evidence isn't there.", stack="Hybrid search  /  Cross-encoder reranking", stat=("13/13", "test questions found"), cta="Read the code", media=("fig", "616", "guideline pages, page-cited")),
    "bank": dict(kind="TEAM  /  MY ROLE: PRODUCT OWNER", name="Bank support triage", desc="Routes bank support messages to the right desk, or to a person. I wrote the PRD and safety tests and made the ship call.", stack="scikit-learn  /  PyTorch  /  Calibration", stat=("0/240", "fraud messages missed"), cta="See the project", media=("fig", "3,380", "test messages routed")),
    "hotel": dict(kind="TEAM  /  MY ROLE: COST RULE AND MODELS", name="Hotel overselling", desc="How many extra rooms to sell. I wrote the cost rule and compared four forecasting methods.", stack="scikit-learn  /  DVC  /  MLflow", stat=("73%", "lower cost over 486 nights"), cta="See the project", media=("fig", "486", "hotel nights modelled")),
    "kalpa": dict(kind="TEAM  /  MY ROLE: ANALYSIS LEAD", name="Kalpa Health", desc="Why bookings grew 5% against an 18% plan. I led the analysis and the board presentation.", stack="Python  /  pandas  /  Root-cause analysis", stat=("74%", "of the gap was the plan itself"), cta="See the project", media=("fig", "568,007", "bookings analysed")),
}
def card(key, ph):
    c = CARDS[key]; kind, nm, desc, stack, (sn, sl), cta, media = c["kind"], c["name"], c["desc"], c["stack"], c["stat"], c["cta"], c["media"]
    if ph:
        W = 480; mx, my, mw, mh = 12, 12, 456, 214; X, Wt = 24, 432; Y = mh + 40
    else:
        W = 840; mx, my, mw, mh = 12, 12, 336, 196; X, Wt = 376, 432; Y = 42
    if key in CHARTS: s = CHARTS[key](mx, my, mw, mh)
    else: s = shot(media[1], mx, my, mw, mh, key, media[2]) if media[0] == "shot" else figure(media[1], media[2], mx, my, mw, mh, key)
    s += text(kind, X, Y, 10.5, fill=ACC, w="600") + text(nm, X - 1, Y + 32, 24, fill=INK, w="800")
    dl = wrap(desc, 13, Wt)[:3]; s += "".join(text(l, X, Y + 58 + i * 19, 13, fill=MUTED) for i, l in enumerate(dl)); yy = Y + 58 + len(dl) * 19 + 4
    s += text(stack, X, yy + 4, 11, fill=DIM, w="600")
    base = yy + 46 if ph else 196
    s += f'<path stroke="#FFFFFF" stroke-opacity=".08" d="M{X} {base-30}H{X+Wt}"/>' + text(sn, X, base, 20, fill=INK, w="800") + text(sl, X + width(sn, 20, "800") + 8, base - 1, 11, fill=DIM)
    cw_ = width(cta, 12, "800"); s += text(cta, X + Wt - 18, base - 1, 12, fill=ACC, w="800", anchor="end") + arrow(X + Wt - 11, base - 10, ACC, .9)
    if ph and width(sn, 20, "800") + width(sl, 11) + cw_ + 40 > Wt:  # move the call to action under the number on narrow cards
        pass
    H = base + 22 if ph else 220
    k = kind.lower().replace("  /  ", ", ").replace(" ai", " AI").replace("knot", "KNOT"); k = k[0].upper() + k[1:]
    save(f"card-{key}" + ("-phone" if ph else ""), W, H, nm, f"{nm}. {k}. {desc} {CHART_DESC.get(key, '')} {sn} {sl}. {cta}.".replace("  ", " "), s)

def button(n, label, main=False):
    w = width(label, 15, "800") + 66; fg = BG if main else INK
    body = f'<rect x="1" y="1" width="{w-2:.0f}" height="40" rx="10" fill="{ACC if main else "#10131A"}" stroke="{ACC if main else "#FFFFFF"}" stroke-opacity="{1 if main else .16}"/>' + text(label, 20, 26.5, 15, fill=fg, w="800") + arrow(w - 31, 17, fg, .85)
    open(os.path.join(OUT, f"btn-{n}.svg"), "w").write(svg(round(w), 42, label, label, body))

if __name__ == "__main__":
    for ph in (0, 1):
        hero(ph); skills(ph)
        for k in CARDS: card(k, ph)
    button("portfolio", "Portfolio", True); button("linkedin", "LinkedIn"); button("email", "Email")
