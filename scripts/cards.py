"""Draws the static profile graphics. Run: python scripts/cards.py (needs numpy)."""
import math, os
import numpy as np
from svgkit import text, lines, width, svg
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
COBALT, DEEP, SKY, SUN, INK = "#1440C4", "#0C2A8A", "#B9CCFF", "#FFD02E", "#0A1B54"
def save(n, s): open(os.path.join(OUT, n), "w").write(s); print(n, len(s) // 1024, "KB")

# ---------- hero: a solved truss that becomes a network ----------
def hero():
    P, x0, deck, h, n = 66, 40, 322, 60, 6
    J = [(x0 + i * P, deck) for i in range(n + 1)] + [(x0 + P / 2 + i * P, deck - h) for i in range(n)]
    T = n + 1
    M = [(i, i + 1) for i in range(n)] + [(T + i, T + i + 1) for i in range(n - 1)]
    for i in range(n): M += [(i, T + i), (T + i, i + 1)]
    m = len(M); A = np.zeros((2 * len(J), m + 3))
    for k, (a, b) in enumerate(M):
        d = np.subtract(J[b], J[a]); u = d / np.hypot(*d)
        A[2*a:2*a+2, k] = u; A[2*b:2*b+2, k] = -u
    A[0, m] = A[1, m+1] = A[2*n+1, m+2] = 1
    steps, share, forces = 24, 50, []
    for s in range(steps + 1):
        pos = s / steps * n; i = min(int(pos), n - 1); f = pos - i
        b = np.zeros(2 * len(J)); b[2*i+1] -= 1 - f; b[2*(i+1)+1] -= f
        forces.append(np.linalg.solve(A, b)[:m])
    forces = np.array(forces); top = np.abs(forces).max(); css = ""; g = ""
    for k, (a, b) in enumerate(M):
        fr = ""
        for s in range(steps + 1):
            v = forces[s, k] / top; q = abs(v)
            c = SKY if q < .04 else (SUN if v > 0 else "#FFFFFF")
            fr += f"{s/steps*share:.1f}%{{stroke:{c};stroke-width:{2.5+5*q:.1f}}}"
        css += f"@keyframes m{k}{{{fr}{share+3}%,100%{{stroke:{SKY};stroke-width:2.5}}}}#m{k}{{animation:m{k} 8s linear infinite}}"
        g += f'<path id="m{k}" stroke="{SKY}" stroke-width="2.5" d="M{J[a][0]} {J[a][1]}L{J[b][0]} {J[b][1]}"/>'
    end = J[n]
    L = [[end], [(516, y) for y in (222, 290, 358)], [(592, y) for y in (150, 218, 286, 354)],
         [(668, y) for y in (74, 146, 218, 290, 362)], [(740, y) for y in (146, 218, 290)], [(800, 218)]]
    net = pul = ""; w = 7
    for q in range(5):
        s = share + q * w
        css += f"@keyframes p{q}{{0%,{s}%{{stroke-dashoffset:.36;opacity:1}}{s+w+1}%{{stroke-dashoffset:-1;opacity:1}}{s+w+1.1}%,100%{{stroke-dashoffset:-1;opacity:0}}}}.p{q}{{animation:p{q} 8s linear infinite}}"
        css += f"@keyframes n{q}{{0%,{s+w-1}%{{fill:{COBALT}}}{s+w+1}%{{fill:{SUN}}}{s+w+13 if q<4 else 97}%,100%{{fill:{COBALT}}}}}.n{q}{{animation:n{q} 8s linear infinite}}"
        for a in L[q]:
            for b in L[q+1]:
                d = f'd="M{a[0]} {a[1]}L{b[0]} {b[1]}"'
                net += f'<path {d}/>'
                pul += f'<path class="p{q}" pathLength="1" {d}/>'
    nodes = "".join(f'<circle class="n{q}" cx="{x}" cy="{y}" r="{13 if q==4 else 7}"/>' for q in range(5) for x, y in L[q+1])
    css += f"@keyframes load{{0%{{transform:translateX(0)}}{share}%{{transform:translateX({n*P}px);opacity:1}}{share+1}%,99%{{transform:translateX({n*P}px);opacity:0}}100%{{transform:translateX(0);opacity:0}}}}#load{{animation:load 8s linear infinite}}"
    css += ".pl{stroke-dasharray:.35 3;stroke-dashoffset:.36}"
    grid = "".join(f'<path d="M{x} 0V420"/>' for x in range(20, 840, 40)) + "".join(f'<path d="M0 {y}H840"/>' for y in range(20, 420, 40))
    piers = "".join(f'<path fill="{SKY}" d="M{x-6} {deck+8}h12l5 46h-22z"/>' for x in (x0, end[0]))
    body = f'''<defs><clipPath id="c"><rect width="840" height="420" rx="14"/></clipPath></defs><g clip-path="url(#c)">
<rect width="840" height="420" fill="{COBALT}"/><g stroke="#fff" stroke-opacity=".07">{grid}</g>
<path fill="{DEEP}" d="M0 376H840V420H0z"/>{piers}
<g stroke="{SKY}" stroke-opacity=".38" stroke-width="1.2">{net}</g>
<g class="pl" fill="none" stroke="{SUN}" stroke-width="2.6">{pul}</g>
<g stroke="{SKY}" stroke-width="2.5">{nodes}</g>
<g fill="none" stroke-linecap="round">{g}</g>
<g fill="{COBALT}" stroke="{SKY}" stroke-width="2.5">{"".join(f'<circle cx="{x}" cy="{y}" r="5"/>' for x, y in J)}</g>
<g id="load"><circle cx="{x0}" cy="{deck-14}" r="10" fill="{SUN}"/></g>
{text("Pritam Chavhan", 38, 98, 66, w="800")}
{lines(["Civil engineering graduate,", "now building AI products."], 40, 142, 27, 35, fill="#fff")}
{text("Forces in this truss are solved, not drawn: yellow is tension, white is compression.", 40, 404, 15.5, fill=SKY)}</g>'''
    save("hero.svg", svg(840, 420, "Pritam Chavhan", "Civil engineering graduate, now building AI products. A load crosses a truss bridge and turns into a signal running through a neural network.", body.replace('class="pl"', 'class="g"').replace('<path class="p', '<path class="pl p'), css))

def card(name, title, blurb, fact, bg, fg, sub, art, css="", desc=""):
    body = f'''<defs><clipPath id="c"><rect width="840" height="300" rx="14"/></clipPath></defs><g clip-path="url(#c)"><rect width="840" height="300" fill="{bg}"/>{art}
{text(title, 38, 84, 54, fill=fg, w="800")}{lines(blurb, 40, 130, 23, 32, fill=fg)}{lines(fact, 40, 236, 19, 27, fill=sub, w="600")}</g>'''
    save(name, svg(840, 300, title, desc or " ".join(blurb + fact), body, css))

# ---------- KNOT ----------
def knot():
    N, r, cx, cy = 240, 38, 650, 132; pts = []
    for i in range(N + 1):
        t = 2 * math.pi * i / N
        pts.append((cx + r * (math.sin(t) + 2 * math.sin(2*t)), cy - r * (math.cos(t) - 2 * math.cos(2*t))))
    path = lambda a, b: "M" + "L".join(f"{pts[k % N][0]:.1f} {pts[k % N][1]:.1f}" for k in range(a, b + 1))
    a = f'<path stroke="#8B7BFF" stroke-width="20" d="{path(0, N)}Z"/>'
    for c in (N//4, N//4 + N//3, N//4 + 2*N//3):  # where the strand passes over
        a += f'<path stroke="#171334" stroke-width="33" d="{path(c-17, c+17)}"/><path stroke="#8B7BFF" stroke-width="20" d="{path(c-20, c+20)}"/>'
    full = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    dots = "".join(f'<circle r="6.5" fill="{SUN}"><animateMotion dur="9s" begin="-{k*1.5}s" repeatCount="indefinite" path="{full}"/></circle>' for k in range(6))
    card("knot.svg", "KNOT", ["Campus email goes in, one live", "events feed comes out. See what\u2019s", "on, who\u2019s going, and join them."],
         ["Founder. Live at IIT Gandhinagar.", "Next.js, TypeScript, PostgreSQL"], "#171334", "#FFFFFF", "#B9AEFF", f'<g fill="none">{a}</g>{dots}')

# ---------- Mirro ----------
def mirro():
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="1.4"/>' for x in range(452, 840, 24) for y in range(18, 300, 24))
    notes = [("#FFD02E", 500, 62, -8, 508, 78), ("#FF9EC4", 590, 176, 7, 508, 156), ("#FFD02E", 712, 44, 6, 586, 78),
             ("#7FD6B4", 520, 196, -5, 688, 78), ("#7FD6B4", 640, 92, 9, 688, 156), ("#FF9EC4", 736, 190, -7, 586, 156)]
    css = ""; g = ""
    for i, (c, x, y, r, X, Y) in enumerate(notes):
        css += f"@keyframes s{i}{{0%,22%{{transform:translate({x}px,{y}px) rotate({r}deg)}}38%,84%{{transform:translate({X}px,{Y}px)}}100%{{transform:translate({x}px,{y}px) rotate({r}deg)}}}}#s{i}{{animation:s{i} 9s cubic-bezier(.6,0,.2,1) infinite}}"
        g += f'<g id="s{i}" transform="translate({X} {Y})"><rect width="66" height="66" rx="3" fill="{c}"/><path stroke="{INK}" stroke-opacity=".55" stroke-width="4" stroke-linecap="round" d="M11 20h{40-i*3}M11 33h{28+i*3}"/></g>'
    css += "@keyframes f{0%,34%{opacity:0}42%,82%{opacity:1}90%,100%{opacity:0}}.f{animation:f 9s linear infinite}"
    css += "@keyframes a{0%,100%{transform:translate(560px,250px)}30%{transform:translate(610px,130px)}60%{transform:translate(590px,238px)}}@keyframes b{0%,100%{transform:translate(770px,60px)}35%{transform:translate(720px,150px)}70%{transform:translate(786px,226px)}}#a{animation:a 9s ease-in-out infinite}#b{animation:b 9s ease-in-out infinite}"
    fr = f'<g class="f" fill="none" stroke="{COBALT}" stroke-width="2.5"><rect x="496" y="52" width="168" height="182" rx="6"/><rect x="676" y="52" width="90" height="182" rx="6"/></g>'
    def cur(i, c, n, x, y):
        wd = width(n, 15, "600") + 16
        return f'<g id="{i}" transform="translate({x} {y})"><path fill="{c}" stroke="#fff" stroke-width="1.5" d="M0 0l6 20 5-8 9-3z"/><rect x="13" y="16" width="{wd:.0f}" height="22" rx="4" fill="{c}"/>{text(n, 21, 32, 15, w="600")}</g>'
    card("mirro.svg", "Mirro", ["A realtime whiteboard where", "an AI facilitator sorts your", "sticky notes into themes."],
         ["A 2,000-object board opens in 0.6 s warm.", "React, Yjs, WebSockets, Redis, Gemini"], "#F1F5FF", INK, COBALT,
         f'<g fill="#9DB2EC">{dots}</g>{fr}{g}{cur("a", "#D6336C", "Asha", 590, 238)}{cur("b", "#0B7A55", "Ravi", 720, 150)}', css)

# ---------- Clause Finder ----------
def clause():
    rows = ""; import random; random.seed(4)
    for i in range(9):
        y = 62 + i * 25; x = 566
        while x < 748:
            wd = min(random.randint(18, 52), 756 - x)
            if wd > 8: rows += f'<rect x="{x}" y="{y}" width="{wd}" height="7" rx="2"/>'
            x += wd + 7
    css = "@keyframes h{0%,12%{transform:scaleX(0)}26%,92%{transform:scaleX(1)}100%{transform:scaleX(0)}}.h{animation:h 7s ease-in-out infinite;transform-origin:560px 0}.h2{animation-delay:.5s}" \
          "@keyframes k{0%,38%{transform:scale(0)}44%{transform:scale(1.15)}48%,92%{transform:scale(1)}100%{transform:scale(0)}}#k{animation:k 7s infinite;transform-origin:762px 226px}" \
          "@keyframes q{0%,28%{stroke-dashoffset:1}38%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:1}}#q{stroke-dasharray:1 2;animation:q 7s infinite}"
    art = f'''<g transform="rotate(3 650 160)"><rect x="548" y="30" width="226" height="300" fill="#0A3B33"/></g><rect x="540" y="24" width="230" height="300" fill="#fff"/>
<rect class="h" x="560" y="131" width="196" height="19" fill="{SUN}"/><rect class="h h2" x="560" y="156" width="120" height="19" fill="{SUN}"/><g fill="#5B7A74">{rows}</g>
<path id="q" pathLength="1" fill="none" stroke="#D93A2B" stroke-width="4" d="M552 126C545 126 545 126 545 134V170C545 180 545 180 552 180"/>
<g id="k"><circle cx="762" cy="226" r="28" fill="#0F6B5C" stroke="#fff" stroke-width="4"/><path fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" d="M750 227l9 9 16-19"/></g>'''
    card("clause-finder.svg", "Clause Finder", ["Ask about Gujarat\u2019s building rules in", "plain words. Code checks each quote", "against the regulation, word for word."],
         ["84% hit@5 on 19 held-out questions.", "Python, BM25, MiniLM, Gemini, Streamlit"], "#0F6B5C", "#FFFFFF", "#BFEBDD", art, css)

# ---------- MedRAG: one mark for each of the 616 guideline pages ----------
def medrag():
    X = lambda n: 504 + (n - 1) % 28 * 10.6; Y = lambda n: 20 + (n - 1) // 28 * 12
    pages = "".join(f"M{X(n):.1f} {Y(n)}h7v9h-7z" for n in range(1, 617))
    hits = (15, 154, 155, 156)  # expected pages for "What is the recommended malaria vaccine schedule?"
    css = "@keyframes sc{0%{transform:translateY(-14px);opacity:1}40%{transform:translateY(262px);opacity:1}42%,100%{transform:translateY(262px);opacity:0}}#sc{animation:sc 8s linear infinite}"
    css += "@keyframes dm{0%,40%{opacity:1}48%,92%{opacity:.4}100%{opacity:1}}#dm{animation:dm 8s infinite}@keyframes tg{0%,46%{opacity:0}52%,92%{opacity:1}98%,100%{opacity:0}}#tg{animation:tg 8s infinite}"
    g = ""
    for n in hits:
        at = 40 * (Y(n) + 14) / 276
        css += f"@keyframes h{n}{{0%,{at:.1f}%{{fill:#F2A3AE;transform:scale(1)}}{at+2:.1f}%{{fill:{SUN};transform:scale(1.5)}}{at+6:.1f}%,92%{{fill:{SUN};transform:scale(1.25)}}100%{{fill:#F2A3AE;transform:scale(1)}}}}#h{n}{{animation:h{n} 8s infinite;transform-origin:{X(n)+3.5:.1f}px {Y(n)+4.5}px}}"
        g += f'<path id="h{n}" fill="{SUN}" d="M{X(n):.1f} {Y(n)}h7v9h-7z"/>'
    lab = "WHO guideline, pages 154 to 156"; wd = width(lab, 16, "600") + 24; cx = X(155) + 3.5; ty = Y(155) + 26
    tag = f'<g id="tg"><path fill="{SUN}" d="M{cx-8:.1f} {ty+1}l8-10 8 10z"/><rect x="{cx-wd/2:.1f}" y="{ty}" width="{wd:.1f}" height="30" rx="5" fill="{SUN}"/>{text(lab, cx, ty+20.5, 16, fill="#5E0F1E", w="600", anchor="middle")}</g>'
    art = f'<path id="dm" fill="#F2A3AE" d="{pages}"/>{g}<rect id="sc" x="496" y="20" width="309" height="3" rx="1.5" fill="#fff"/>{tag}'
    card("medrag.svg", "MedRAG", ["Searches 616 pages of malaria and", "heart-failure guidelines, then cites", "the page or says it doesn\u2019t know."],
         ["Right page in the top 5 on all 13 test questions.", "Python, BM25, MiniLM, cross-encoder, Gemini"], "#A3203A", "#FFFFFF", "#FFD3DA", art, css)

# ---------- Intervue: bars drawn to scale ----------
def impact():
    a = css = ""
    for i, (lab, cut) in enumerate((("Team workload", 66), ("Interview drop-offs", 40))):
        y, w = 78 + i * 104, 340; k = 1 - cut / 100
        css += f"@keyframes b{i}{{0%,12%{{transform:scaleX(1)}}30%,94%{{transform:scaleX({k:.2f})}}100%{{transform:scaleX(1)}}}}#b{i}{{animation:b{i} 9s cubic-bezier(.6,0,.2,1) infinite;transform-origin:460px 0}}"
        a += text(lab, 460, y, 20, fill=INK, w="600") + text(f"{cut}% less", 460 + w, y, 26, fill=INK, w="800", anchor="end")
        a += f'<rect x="460" y="{y+14}" width="{w}" height="34" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="6 5"/><rect id="b{i}" x="460" y="{y+14}" width="{w}" height="34" fill="{COBALT}" transform="translate({460*(1-k):.1f} 0) scale({k:.2f} 1)"/>'
    card("intervue.svg", "Intervue", ["Product and operations. I cut", "the team\u2019s workload and the", "share of interviews that dropped."],
         ["Bars are drawn to scale:", "dashed is before, solid is after."], SUN, INK, INK, a, css, "Product and operations at Intervue: 66% less team workload and 40% fewer interview drop-offs.")

# ---------- stack as a borehole log ----------
def core():
    Ls = [("Product", "User research, PRDs, product analytics", SUN, "dots"), ("Interface", "React, Next.js, TypeScript, Streamlit", "#7FD6B4", "dash"),
          ("Intelligence", "RAG, hybrid search, evaluation, Gemini", "#8B7BFF", "wave"), ("Realtime and data", "PostgreSQL, Supabase, Redis, Yjs", "#5C86FF", "brick"),
          ("Bedrock", "Python, SQL, statistics", "#0A1B54", "cross")]
    pats = f'''<pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse"><g fill="{INK}"><circle cx="4" cy="4" r="1.8"/><circle cx="12" cy="12" r="1.8"/></g></pattern>
<pattern id="dash" width="24" height="14" patternUnits="userSpaceOnUse"><path stroke="{INK}" stroke-width="2" d="M2 4h11M14 11h9"/></pattern>
<pattern id="wave" width="24" height="12" patternUnits="userSpaceOnUse"><path fill="none" stroke="#fff" stroke-width="2" d="M0 6q6-7 12 0t12 0"/></pattern>
<pattern id="brick" width="28" height="20" patternUnits="userSpaceOnUse"><path fill="none" stroke="#fff" stroke-width="1.8" d="M0 1h28M0 11h28M7 1v10M21 11v10"/></pattern>
<pattern id="cross" width="16" height="16" patternUnits="userSpaceOnUse"><path stroke="#8FA8F5" stroke-width="1.8" d="M4 8h8M8 4v8"/></pattern>'''
    H = 66; y = 40; b = ""
    for i, (n, it, c, p) in enumerate(Ls):
        e = lambda yy, up: f"Q95 {yy+(8 if i%2 else -8)} 130 {yy}T220 {yy}"
        t_ = "M40 40" + "H220" if i == 0 else f"M40 {y}Q85 {y+(9 if i%2 else -9)} 130 {y}T220 {y}"
        yb = y + H; bot = f"V{yb}H40z" if i == 4 else f"V{yb}Q175 {yb+(9 if i%2 else -9)} 130 {yb}T40 {yb}z"
        b += f'<path fill="{c}" d="{t_}{bot}"/><path fill="url(#{p})" d="{t_}{bot}"/>'
        m = y + H / 2
        b += f'<path stroke="{COBALT}" stroke-width="2" d="M230 {m}h26"/>' + text(n, 270, m - 3, 25, fill=INK, w="800") + text(it, 270, m + 23, 20.5, fill="#33457F")
        y += H
    save("stack.svg", svg(840, 410, "What I build with", "; ".join(f"{a}: {c}" for a, c, *_ in Ls), f'<defs>{pats}</defs><rect width="840" height="410" rx="14" fill="#E4EBFF"/>{b}'))

def button(n, label):
    w = width(label, 21, "600") + 44
    save(n, svg(round(w), 46, label, label, f'<rect width="{w:.0f}" height="46" rx="8" fill="{SUN}"/>' + text(label, w/2, 30.5, 21, fill=INK, w="600", anchor="middle")))

hero(); knot(); mirro(); clause(); medrag(); impact(); core()
button("btn-knot.svg", "Try KNOT"); button("btn-linkedin.svg", "LinkedIn"); button("btn-email.svg", "Email me")
