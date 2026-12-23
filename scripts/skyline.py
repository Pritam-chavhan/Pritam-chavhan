"""Draws the commit graph from live GitHub data. Standard library only.
It opens as the usual grid of green boxes, tilts back, and grows into a city:
every tower is a day and every lit window is one contribution."""
import datetime as dt, json, os, random, sys, urllib.request
from svgkit import text, lines, svg, width

T = 20  # seconds in one loop
TILT, RISE, HOLD, SINK, FLAT = 12, 22, 84, 91, 97  # when each act starts, in % of the loop
EMPTY = "#16245C"
LEVELS = [  # box and roof, left wall, right wall, unlit window
    ("#1F7A43", "#17633A", "#0F4A2B", "#0C3D24"), ("#2C9C50", "#1F7A43", "#17633A", "#11492B"),
    ("#39C463", "#2A9A4E", "#1E7A3E", "#155C2F"), ("#6BF08F", "#39C463", "#279148", "#1A6B37")]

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

def draw(days, today):
    D = dt.date; active = sorted(d for d, c in days.items() if c)
    first = D.fromisoformat(active[0]) if active else today
    sunday = lambda d: d - dt.timedelta((d.weekday() + 1) % 7)
    start = max(sunday(first), sunday(today) - dt.timedelta(weeks=25))
    weeks = (sunday(today) - start).days // 7 + 1
    shown = {start + dt.timedelta(i): days.get((start + dt.timedelta(i)).isoformat(), 0) for i in range((today - start).days + 1)}
    total, most = sum(shown.values()), max(max(shown.values()), 1)
    peak = max(shown, key=lambda d: (shown[d], d))

    u = min(25, 560 / (weeks + 7)); v = u / 2; floor = u * .46; pad = .09
    ox, oy = 792 - weeks * u, 424 - (weeks + 7) * v
    P = lambda a, b, z=0: (ox + (a - b) * u, oy + (a + b) * v - z)
    s = min(33, 470 / weeks); fx, fy = 806 - weeks * s, 176
    iso, flat = f"matrix({u:.3f},{v:.3f},{-u:.3f},{v:.3f},{ox:.2f},{oy:.2f})", f"matrix({s:.3f},0,0,{s:.3f},{fx:.2f},{fy})"
    pts = lambda ps: "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in ps) + "z"
    random.seed(7)

    ease = "animation-timing-function:cubic-bezier(.65,0,.2,1)"
    css = (f"@keyframes tilt{{0%,{TILT}%{{transform:{flat};{ease}}}{RISE-1}%,{SINK}%{{transform:{iso};{ease}}}{FLAT}%,100%{{transform:{flat}}}}}#board{{transform:{iso};animation:tilt {T}s infinite}}"
           f"@keyframes lab{{0%,{TILT-1}%{{opacity:1}}{TILT+2}%,{FLAT}%{{opacity:0}}100%{{opacity:1}}}}.lab{{opacity:0;animation:lab {T}s infinite}}"
           f"@keyframes wave{{0%,100%{{opacity:1}}50%{{opacity:.45}}}}@keyframes tw{{50%{{opacity:.5}}}}"
           + "".join(f".t{i}{{animation:tw {3+i*.8:.1f}s ease-in-out {i*.6:.1f}s infinite}}" for i in range(5)))

    # the board: one box per day, drawn once and moved as a whole
    board, towers, clips = f'<rect x="-.35" y="-.35" width="{weeks+.7}" height="7.7" rx=".4" fill="#101C4C"/>', "", ""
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
        body += f'<path fill="{dark}" d="{win[0]}{win[1]}"/><g class="l{i}"><path class="t{i%5}" fill="#FFE27A" d="{win[1]}"/></g>'
        # the tower slides up out of its own box: everything below the box's front edges is hidden
        l, m, r = P(a, B), P(A, B), P(A, b)
        clips += f'<clipPath id="c{i}"><path d="M{l[0]-1:.1f} -60V{l[1]:.1f}L{m[0]:.1f} {m[1]:.1f}L{r[0]+1:.1f} {r[1]:.1f}V-60z"/></clipPath>'
        drop = h + 1; cv = "animation-timing-function:cubic-bezier(.2,1.3,.4,1)"
        css += (f"@keyframes u{i}{{0%,{at:.1f}%{{transform:translateY({drop:.0f}px);opacity:0;{cv}}}{at+.05:.2f}%{{transform:translateY({drop:.0f}px);opacity:1;{cv}}}{at+4:.1f}%,{HOLD}%{{transform:none;opacity:1}}{SINK-1}%{{transform:translateY({drop:.0f}px);opacity:1}}{SINK}%,100%{{transform:translateY({drop:.0f}px);opacity:0}}}}#u{i}{{animation:u{i} {T}s infinite}}"
                f"@keyframes l{i}{{0%,{at+3:.1f}%{{opacity:0}}{at+5:.1f}%,{HOLD-1}%{{opacity:1}}{HOLD}%,100%{{opacity:0}}}}.l{i}{{animation:l{i} {T}s infinite}}")
        towers += f'<g clip-path="url(#c{i})"><g id="u{i}">{body}</g></g>'

    # month and weekday names belong to the flat view
    names, seen = "", None
    for w in range(weeks):
        m = (start + dt.timedelta(weeks=w, days=6)).strftime("%b")
        if m != seen: names += text(m, fx + w * s + 2, fy - 12, 16, fill="#B9CCFF", w="600"); seen = m
    for d, nm in ((1, "Mon"), (3, "Wed"), (5, "Fri")): names += text(nm, fx - 20, fy + d * s + s * .66, 15, fill="#B9CCFF", anchor="end")

    # a flag on the busiest day
    pi = (peak - start).days; pw, pd = divmod(pi, 7); top = -(-shown[peak] // 4) * floor + floor * .4
    x, y = P(pw + .5, pd + .5, top); lab = f"Busiest day: {shown[peak]} on {peak.day} {peak.strftime('%b')}"; lw = width(lab, 16, "600") + 22
    lx = min(max(x - lw / 2, 20), 826 - lw)
    css += f"@keyframes flag{{0%,62%{{transform:scale(0)}}64.5%{{transform:scale(1.08)}}66%,{HOLD-2}%{{transform:scale(1)}}{HOLD}%,100%{{transform:scale(0)}}}}#flag{{animation:flag {T}s infinite;transform-origin:{x:.0f}px {y:.0f}px}}"
    flag = f'<g id="flag"><path stroke="#fff" stroke-width="2.5" d="M{x:.1f} {y:.1f}V{y-26:.1f}"/><rect x="{lx:.1f}" y="{y-55:.1f}" width="{lw:.1f}" height="30" rx="6" fill="#fff"/>{text(lab, lx + 11, y - 34.5, 16, fill="#0B1C5E", w="600")}</g>'

    # night sky, and cars on the road in front once the city stands
    spots = [(random.randint(14, 826), random.randint(12, 250)) for _ in range(120)]
    spots = [(a, b) for a, b in spots if a > 480 or b > 214 or b < 24][:60]
    sky = "".join(f'<circle class="t{i%5}" cx="{a}" cy="{b}" r="{random.choice((.9, 1.3, 1.8))}"/>' for i, (a, b) in enumerate(spots))
    css += f"@keyframes sky{{0%,{TILT}%{{opacity:0}}{RISE+4}%,{HOLD}%{{opacity:1}}{SINK+2}%,100%{{opacity:0}}}}.sky{{animation:sky {T}s infinite}}"
    front = "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in (P(-.75, 7.75), P(weeks + .75, 7.75), P(weeks + .75, -.75)))
    cars = "".join(f'<circle r="2.8" fill="{c}"><animateMotion dur="{t}s" begin="-{b}s" repeatCount="indefinite" path="{front}" keyPoints="{k}" keyTimes="0;1" calcMode="linear"/></circle>'
                   for c, t, b, k in (("#FFF3C4", 12, 0, "0;1"), ("#FFF3C4", 12, 5, "0;1"), ("#FF6B6B", 15, 3, "1;0"), ("#FF6B6B", 15, 10, "1;0")))
    label = (first if start <= first else start).strftime("%B %Y")
    body = (f'<defs>{clips}<clipPath id="frame"><rect width="840" height="460" rx="14"/></clipPath><linearGradient id="n" x2="0" y2="1"><stop stop-color="#070F33"/><stop offset="1" stop-color="#0F2470"/></linearGradient></defs>'
            f'<g clip-path="url(#frame)"><rect width="840" height="460" fill="url(#n)"/><g class="sky" fill="#DCE6FF">{sky}</g><g id="board">{board}</g><g class="lab">{names}</g><g class="sky">{cars}</g>{towers}{flag}'
            + text(f"{total:,} contributions", 38, 72, 44, w="800") + lines([f"since {label}. Every box is a day.", "Watch them grow: one window per contribution."], 40, 106, 20, 27, fill="#B9CCFF") + "</g>")
    return svg(840, 460, f"{total} contributions since {label}", f"A grid of green boxes, one per day, tilts back and grows into a city. Each lit window is one contribution. {lab}.", body, css)

if __name__ == "__main__":
    out = sys.argv[1]
    days = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else fetch(os.environ["GH_USER"], os.environ["GITHUB_TOKEN"])
    today = min(max(dt.date.fromisoformat(d) for d in days), dt.datetime.now(IST).date())
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w").write(draw(days, today))
