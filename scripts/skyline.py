"""Draws the activity panel from live GitHub data, wide and for phones. Standard library only.
The graph opens as the usual grid of boxes, tilts back, and grows into a city:
every tower is a day and every lit window is one contribution."""
import datetime as dt, json, os, random, sys, urllib.request
from svgkit import text, lines, svg, width

T = 20  # seconds in one loop
TILT, RISE, HOLD, SINK, FLAT = 12, 22, 84, 91, 97  # when each act starts, in % of the loop
BG, LINE, SOFT, CYAN = "#081026", "#263A78", "#AEBFE6", "#62DFFF"
EMPTY = "#1B2A57"
LEVELS = [  # box and roof, left wall, right wall, unlit window
    ("#2347A8", "#1A3786", "#132963", "#0F214F"), ("#2E6BFF", "#2352CC", "#1A3D9C", "#14307A"),
    ("#46A6FF", "#317FD0", "#235FA3", "#1A4A80"), ("#62DFFF", "#3BA6D9", "#287EAD", "#1C5F85")]
SKIP = {"Jupyter Notebook", "HTML", "CSS", "Shell", "Dockerfile"}  # notebooks store their output, so their size says little

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))  # days start at midnight in India, as on my profile

def fetch(user, token):
    q = "query($u:String!,$a:DateTime!,$b:DateTime!){user(login:$u){contributionsCollection(from:$a,to:$b){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    today = dt.datetime.now(IST).date()
    span = {"a": f"{today - dt.timedelta(days=364)}T00:00:00Z", "b": f"{today}T23:59:59Z"}
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": user, **span}}).encode(),
                               {"Authorization": f"bearer {token}", "User-Agent": user})
    d = json.load(urllib.request.urlopen(r, timeout=30))
    if "errors" in d: raise SystemExit(d["errors"])
    w = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {x["date"]: x["contributionCount"] for k in w for x in k["contributionDays"]}

def languages(user, token):
    get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"Authorization": f"bearer {token}", "User-Agent": user}), timeout=30))
    size = {}
    for r in get(f"https://api.github.com/users/{user}/repos?per_page=100&type=owner"):
        if r["fork"] or r["private"]: continue
        for k, v in get(r["languages_url"]).items():
            if k not in SKIP: size[k] = size.get(k, 0) + v
    return size

def draw(days, today, langs, ph):
    W, GH = (480, 560) if ph else (840, 460); H = GH + (196 if ph else 118)
    D = dt.date; active = sorted(d for d, c in days.items() if c)
    first = D.fromisoformat(active[0]) if active else today
    sunday = lambda d: d - dt.timedelta((d.weekday() + 1) % 7)
    start = max(sunday(first), sunday(today) - dt.timedelta(weeks=25))
    weeks = (sunday(today) - start).days // 7 + 1
    shown = {start + dt.timedelta(i): days.get((start + dt.timedelta(i)).isoformat(), 0) for i in range((today - start).days + 1)}
    total, most = sum(shown.values()), max(max(shown.values()), 1)
    peak = max(shown, key=lambda d: (shown[d], d))

    u = min(25, (420 if ph else 560) / (weeks + 7)); v = u / 2; floor = u * .46; pad = .09
    ox, oy = W - (30 if ph else 48) - weeks * u, GH - 36 - (weeks + 7) * v
    P = lambda a, b, z=0: (ox + (a - b) * u, oy + (a + b) * v - z)
    s = min(33, (390 if ph else 470) / weeks); fx, fy = W - (28 if ph else 34) - weeks * s, (230 if ph else 176)
    iso, flat = f"matrix({u:.3f},{v:.3f},{-u:.3f},{v:.3f},{ox:.2f},{oy:.2f})", f"matrix({s:.3f},0,0,{s:.3f},{fx:.2f},{fy})"
    pts = lambda ps: "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in ps) + "z"
    random.seed(7)

    ease = "animation-timing-function:cubic-bezier(.65,0,.2,1)"
    css = (f"@keyframes tilt{{0%,{TILT}%{{transform:{flat};{ease}}}{RISE-1}%,{SINK}%{{transform:{iso};{ease}}}{FLAT}%,100%{{transform:{flat}}}}}#board{{transform:{iso};animation:tilt {T}s infinite}}"
           f"@keyframes lab{{0%,{TILT-1}%{{opacity:1}}{TILT+2}%,{FLAT}%{{opacity:0}}100%{{opacity:1}}}}.lab{{opacity:0;animation:lab {T}s infinite}}"
           f"@keyframes wave{{0%,100%{{opacity:1}}50%{{opacity:.45}}}}@keyframes tw{{50%{{opacity:.5}}}}"
           + "".join(f".t{i}{{animation:tw {3+i*.8:.1f}s ease-in-out {i*.6:.1f}s infinite}}" for i in range(5)))

    # the board: one box per day, drawn once and moved as a whole
    board, towers, clips = f'<rect x="-.35" y="-.35" width="{weeks+.7}" height="7.7" rx=".4" fill="#0E1A3A"/>', "", ""
    for i, (day, n) in enumerate(shown.items()):
        w, d = divmod(i, 7); lv = min(3, int(4 * (n - 1) / most)) if n else None
        fill = LEVELS[lv][0] if n else EMPTY
        board += f'<rect x="{w+pad}" y="{d+pad}" width="{1-2*pad:.2f}" height="{1-2*pad:.2f}" rx=".17" fill="{fill}"/>'

    order = sorted((d for d in shown if shown[d]), key=lambda d: d)
    up = {d: RISE + 34 * k / max(len(order), 1) for k, d in enumerate(order)}  # towers rise in date order
    for i, (day, n) in sorted(enumerate(shown.items()), key=lambda t: (sum(divmod(t[0], 7)), t[0])):
        if not n: continue
        w, d = divmod(i, 7); roof, left, right, dark = LEVELS[min(3, int(4 * (n - 1) / most))]
        a, b, A, B = w + pad, d + pad, w + 1 - pad, d + 1 - pad
        floors = -(-n // 4); h = floors * floor + floor * .4; k = 1 - 2 * pad; at = up[day]
        body = f'<path fill="{left}" d="{pts([P(a, B), P(A, B), P(A, B, h), P(a, B, h)])}"/><path fill="{right}" d="{pts([P(A, B), P(A, b), P(A, b, h), P(A, B, h)])}"/><path fill="{roof}" d="{pts([P(a, b, h), P(A, b, h), P(A, B, h), P(a, B, h)])}"/>'
        slots = [(f, q) for f in range(floors) for q in range(4)]; lit = set(random.sample(slots, n)); win = {1: "", 0: ""}
        for f, q in slots:
            z0, z1, t = f * floor + floor * .35, f * floor + floor * .95, .1 + .42 * (q % 2)
            e = (lambda t, z: P(a + t * k, B, z)) if q < 2 else (lambda t, z: P(A, B - t * k, z))
            win[(f, q) in lit] += pts([e(t, z0), e(t + .3, z0), e(t + .3, z1), e(t, z1)])
        body += f'<path fill="{dark}" d="{win[0]}{win[1]}"/><g class="l{i}"><path class="t{i%5}" fill="#EAFBFF" d="{win[1]}"/></g>'
        # the tower slides up out of its own box: everything below the box's front edges is hidden
        l, m, r = P(a, B), P(A, B), P(A, b)
        clips += f'<clipPath id="c{i}"><path d="M{l[0]-1:.1f} -60V{l[1]:.1f}L{m[0]:.1f} {m[1]:.1f}L{r[0]+1:.1f} {r[1]:.1f}V-60z"/></clipPath>'
        drop = h + 1; cv = "animation-timing-function:cubic-bezier(.2,1.3,.4,1)"
        css += (f"@keyframes u{i}{{0%,{at:.2f}%{{transform:translateY({drop:.0f}px);opacity:0;{cv}}}{at+.1:.2f}%{{transform:translateY({drop:.0f}px);opacity:1;{cv}}}{at+4:.1f}%,{HOLD}%{{transform:none;opacity:1}}{SINK-1}%{{transform:translateY({drop:.0f}px);opacity:1}}{SINK}%,100%{{transform:translateY({drop:.0f}px);opacity:0}}}}#u{i}{{animation:u{i} {T}s infinite}}"
                f"@keyframes l{i}{{0%,{at+3:.1f}%{{opacity:0}}{at+5:.1f}%,{HOLD-1}%{{opacity:1}}{HOLD}%,100%{{opacity:0}}}}.l{i}{{animation:l{i} {T}s infinite}}")
        towers += f'<g clip-path="url(#c{i})"><g id="u{i}">{body}</g></g>'

    # month and weekday names belong to the flat view
    names, seen = "", None
    for w in range(weeks):
        m = (start + dt.timedelta(weeks=w, days=6)).strftime("%b")
        if m != seen: names += text(m, fx + w * s + 2, fy - 12, 16, fill="#AEBFE6", w="600"); seen = m
    for d, nm in ((1, "Mon"), (3, "Wed"), (5, "Fri")): names += text(nm, fx - 20, fy + d * s + s * .66, 15, fill="#AEBFE6", anchor="end")

    # a flag on the busiest day
    pi = (peak - start).days; pw, pd = divmod(pi, 7); top = -(-shown[peak] // 4) * floor + floor * .4
    x, y = P(pw + .5, pd + .5, top); lab = f"Busiest day: {shown[peak]} on {peak.day} {peak.strftime('%b')}"; lw = width(lab, 16, "600") + 22
    lx = min(max(x - lw / 2, 14), W - 14 - lw)
    css += f"@keyframes flag{{0%,62%{{transform:scale(0)}}64.5%{{transform:scale(1.08)}}66%,{HOLD-2}%{{transform:scale(1)}}{HOLD}%,100%{{transform:scale(0)}}}}#flag{{animation:flag {T}s infinite;transform-origin:{x:.0f}px {y:.0f}px}}"
    flag = f'<g id="flag"><path stroke="#fff" stroke-width="2.5" d="M{x:.1f} {y:.1f}V{y-26:.1f}"/><rect x="{lx:.1f}" y="{y-55:.1f}" width="{lw:.1f}" height="30" rx="6" fill="#fff"/>{text(lab, lx + 11, y - 34.5, 16, fill="#0B1C5E", w="600")}</g>'

    # night sky, and cars on the road in front once the city stands
    spots = [(random.randint(14, W - 14), random.randint(12, 250)) for _ in range(120)]
    spots = [(a, b) for a, b in spots if (a > 480 and not ph) or b > 214 or b < 24][:60]
    sky = "".join(f'<circle class="t{i%5}" cx="{a}" cy="{b}" r="{random.choice((.9, 1.3, 1.8))}"/>' for i, (a, b) in enumerate(spots))
    css += f"@keyframes sky{{0%,{TILT}%{{opacity:0}}{RISE+4}%,{HOLD}%{{opacity:1}}{SINK+2}%,100%{{opacity:0}}}}.sky{{animation:sky {T}s infinite}}"
    front = "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in (P(-.75, 7.75), P(weeks + .75, 7.75), P(weeks + .75, -.75)))
    cars = "".join(f'<circle r="2.8" fill="{c}"><animateMotion dur="{t}s" begin="-{b}s" repeatCount="indefinite" path="{front}" keyPoints="{k}" keyTimes="0;1" calcMode="linear"/></circle>'
                   for c, t, b, k in (("#FFFFFF", 12, 0, "0;1"), ("#FFFFFF", 12, 5, "0;1"), ("#62DFFF", 15, 3, "1;0"), ("#62DFFF", 15, 10, "1;0")))
    label = (first if start <= first else start).strftime("%B %Y")
    # under the city: three totals and the languages, by size of code
    n_days = sum(1 for c in shown.values() if c); top = sorted(langs.items(), key=lambda t: -t[1]); size = sum(langs.values()) or 1
    top = [(k, v / size) for k, v in top if v / size >= .01][:4]; tones = ["#2E6BFF", "#62DFFF", "#8FA6E8", "#F4F8FF"]
    foot = f'<path stroke="{LINE}" stroke-width="1.5" d="M0 {GH}H{W}"/>'
    x0, y0, bw = (28, GH + 98, 424) if ph else (410, GH + 36, 392)
    if ph: foot += text(f"{n_days} active days", 28, GH + 42, 25, w="600") + text("Languages in my public code", 28, GH + 80, 18, fill=SOFT)
    else: foot += text(str(n_days), 40, GH + 56, 40, w="800") + text("active days", 40, GH + 86, 16, fill=SOFT) + text(str(most), 200, GH + 56, 40, w="800") + text("on the busiest day", 200, GH + 86, 16, fill=SOFT) + text("Languages in my public code", 410, GH + 28, 16, fill=SOFT)
    foot += f'<clipPath id="bar"><rect x="{x0}" y="{y0 + 4}" width="{bw}" height="14" rx="7"/></clipPath><g clip-path="url(#bar)"><rect x="{x0}" y="{y0}" width="{bw}" height="20" fill="{EMPTY}"/>'
    at = x0
    for (k, v), c in zip(top, tones): foot += f'<rect x="{at:.1f}" y="{y0}" width="{v * bw - 2:.1f}" height="20" fill="{c}"/>'; at += v * bw
    foot += "</g>"; at = x0; ly = y0 + (52 if ph else 46)
    for i, ((k, v), c) in enumerate(zip(top, tones)):
        lab_ = f"{k} {v * 100:.0f}%"; fs = 18.5 if ph else 15.5; need = width(lab_, fs) + 38
        if at + need > x0 + bw + 24: at = x0; ly += 28
        foot += f'<circle cx="{at + 6:.1f}" cy="{ly - 5.5}" r="6" fill="{c}"/>' + text(lab_, at + 18, ly, fs); at += need
    head = (text(f"{total:,}", 28, 74, 60, w="800") + lines([f"contributions since {label}.", "Every box is a day. Watch them grow."], 28, 112, 21, 29, fill=SOFT)) if ph else \
        (text(f"{total:,} contributions", 38, 72, 44, w="800") + lines([f"since {label}. Every box is a day.", "Watch them grow: one window per contribution."], 40, 106, 20, 27, fill=SOFT))
    body = (f'<defs>{clips}<clipPath id="frame"><rect width="{W}" height="{H}" rx="16"/></clipPath><linearGradient id="n" x2="0" y2="1"><stop stop-color="{BG}"/><stop offset="1" stop-color="#10265F"/></linearGradient></defs>'
            f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{GH}" fill="url(#n)"/><g class="sky" fill="#DCE6FF">{sky}</g><g id="board">{board}</g><g class="lab">{names}</g><g class="sky">{cars}</g>{towers}{flag}{head}{foot}</g>'
            f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="15.3" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
    return svg(W, H, f"{total} contributions since {label}", f"A grid of boxes, one per day, tilts back and grows into a city. Each lit window is one contribution. {n_days} active days. {lab}. Languages in my public code: {', '.join(f'{k} {v*100:.0f}%' for k, v in top)}.", body, css)

if __name__ == "__main__":
    out = sys.argv[1]; user, token = os.environ.get("GH_USER"), os.environ.get("GITHUB_TOKEN")
    days, langs = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else (fetch(user, token), languages(user, token))
    today = min(max(dt.date.fromisoformat(d) for d in days), dt.datetime.now(IST).date())
    os.makedirs(out, exist_ok=True)
    for ph, name in ((0, "activity.svg"), (1, "activity-phone.svg")): open(os.path.join(out, name), "w").write(draw(days, today, langs, ph))
