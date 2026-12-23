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
    ox, oy = 806 - weeks * u, 404 - (weeks + 7) * v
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
            out += f'<path fill="#1B3BA6" d="{win[1]}"/><path class="w{w}" fill="#FFD02E" d="{win[1]}"/>'
    css += "@keyframes on{from{opacity:0}to{opacity:1}}"
    label = first.strftime("%B %Y") if start <= first else start.strftime("%B %Y")
    body = (f'<rect width="840" height="430" rx="14" fill="#0B1C5E"/>{out}' + text(f"{total:,} contributions", 38, 74, 44, w="800")
            + lines([f"since {label}. Each building is a", "day, each lit window is one contribution."], 40, 112, 22, 31, fill="#B9CCFF"))
    return svg(840, 430, f"{total} contributions since {label}", "An isometric city. Each building is a day and each lit window is one contribution.", body, css)

if __name__ == "__main__":
    out = sys.argv[1]
    days = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else fetch(os.environ["GH_USER"], os.environ["GITHUB_TOKEN"])
    today = max(dt.date.fromisoformat(d) for d in days)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w").write(draw(days, today))
