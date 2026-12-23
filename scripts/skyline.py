"""Draws the commit city from live GitHub data. Standard library only.
Every building is a day and every lit window is one contribution."""
import datetime as dt, json, os, random, sys, urllib.request
from svgkit import text, lines, svg

def fetch(user, token):
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": user}}).encode(),
                               {"Authorization": f"bearer {token}", "User-Agent": user})
    d = json.load(urllib.request.urlopen(r, timeout=30))
    w = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {x["date"]: x["contributionCount"] for k in w for x in k["contributionDays"]}

def draw(days, today):
    active = sorted(d for d, c in days.items() if c); D = dt.date
    first = D.fromisoformat(active[0]) if active else today
    sunday = lambda d: d - dt.timedelta((d.weekday() + 1) % 7)
    start = max(sunday(first), sunday(today) - dt.timedelta(weeks=25))
    weeks = (sunday(today) - start).days // 7 + 1
    u = min(26, 590 / (weeks + 7)); v = u / 2; fl = u * .46; pad = .1
    ox, oy = 790 - weeks * u, 396 - (weeks + 7) * v
    P = lambda a, b, z=0: (ox + (a - b) * u, oy + (a + b) * v - z)
    poly = lambda ps, f, e="": f'<path fill="{f}" {e} d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in ps) + 'z"/>'
    random.seed(7); out = poly([P(-.4, -.4), P(weeks + .4, -.4), P(weeks + .4, 7.4), P(-.4, 7.4)], "#16308F"); css = ""; total = 0
    for w in range(weeks):
        css += f".w{w}{{animation:on .5s {w*.14:.2f}s both}}"
        for d in range(7):
            day = start + dt.timedelta(weeks=w, days=d)
            if day > today: continue
            n = days.get(day.isoformat(), 0); total += n
            a, b, A, B = w + pad, d + pad, w + 1 - pad, d + 1 - pad
            if not n:
                out += poly([P(a, b), P(A, b), P(A, B), P(a, B)], "#1E3DA8"); continue
            floors = -(-n // 4); h = floors * fl + fl * .4
            out += poly([P(a, B), P(A, B), P(A, B, h), P(a, B, h)], "#4D78F5") + poly([P(A, B), P(A, b), P(A, b, h), P(A, B, h)], "#2F57D9") + poly([P(a, b, h), P(A, b, h), P(A, B, h), P(a, B, h)], "#C9D8FF")
            slots = [(f, s) for f in range(floors) for s in range(4)]; lit = set(random.sample(slots, n)); win = {1: "", 0: ""}
            for f, s in slots:
                z0, z1 = f * fl + fl * .35, f * fl + fl * .95; q = .1 + .42 * (s % 2); span = .3; k = 1 - 2 * pad
                e = (lambda t, z: P(a + t * k, B, z)) if s < 2 else (lambda t, z: P(A, B - t * k, z))
                win[(f, s) in lit] += "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (e(q, z0), e(q + span, z0), e(q + span, z1), e(q, z1))) + "z"
            if win[0]: out += f'<path fill="#1B3BA6" d="{win[0]}"/>'
            out += f'<path fill="#1B3BA6" d="{win[1]}"/><g class="w{w}"><path class="t{(w*7+d)%5}" fill="#FFD02E" d="{win[1]}"/></g>'
    # stars, a shooting star, and cars on the ring road
    spots = [(random.randint(20, 820), random.randint(14, 210)) for _ in range(90)]
    spots = [(x, y) for x, y in spots if x > 470 or y > 190 or y < 26][:50]  # keep the words clear
    sky = "".join(f'<circle class="t{i%5}" cx="{x}" cy="{y}" r="{random.choice((1, 1.4, 2))}"/>' for i, (x, y) in enumerate(spots))
    css += "@keyframes tw{0%,100%{opacity:1}50%{opacity:.45}}" + "".join(f".t{i}{{animation:tw {3+i*.9:.1f}s ease-in-out {i*.7:.1f}s infinite}}" for i in range(5))
    css += "@keyframes sh{0%,82%{transform:translate(0,0);opacity:0}84%{opacity:1}92%,100%{transform:translate(-260px,120px);opacity:0}}#sh{animation:sh 9s linear infinite}"
    road = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (P(-.7, -.7), P(weeks + .7, -.7), P(weeks + .7, 7.7), P(-.7, 7.7))) + "z"
    front = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (P(-.7, 7.7), P(weeks + .7, 7.7), P(weeks + .7, -.7)))
    cars = "".join(f'<circle r="2.6" fill="{c}"><animateMotion dur="{t}s" begin="-{b}s" repeatCount="indefinite" path="{front}" keyPoints="{k}" keyTimes="0;1" calcMode="linear"/></circle>' for c, t, b, k in (("#FFF3C4", 14, 0, "0;1"), ("#FFF3C4", 14, 6, "0;1"), ("#FF6B6B", 17, 3, "1;0"), ("#FF6B6B", 17, 11, "1;0")))
    out = f'<g fill="#DCE6FF">{sky}</g><path id="sh" stroke="#fff" stroke-width="2" stroke-linecap="round" d="M700 30l34 -16"/><path fill="none" stroke="#0A1748" stroke-width="{u*.5:.1f}" stroke-linejoin="round" d="{road}"/>' + out + cars
    css += "@keyframes on{from{opacity:0}to{opacity:1}}"
    label = first.strftime("%B %Y") if start <= first else start.strftime("%B %Y")
    body = (f'<rect width="840" height="430" rx="14" fill="#0B1C5E"/>{out}' + text(f"{total:,} contributions", 38, 74, 44, w="800")
            + lines([f"since {label}. Each building", "is a day, and each lit window", "is one contribution."], 40, 110, 21, 29, fill="#B9CCFF"))
    return svg(840, 430, f"{total} contributions since {label}", "An isometric city. Each building is a day and each lit window is one contribution.", body, css)

if __name__ == "__main__":
    out = sys.argv[1]
    days = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else fetch(os.environ["GH_USER"], os.environ["GITHUB_TOKEN"])
    today = max(dt.date.fromisoformat(d) for d in days)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w").write(draw(days, today))
