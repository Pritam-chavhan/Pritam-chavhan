"""PRITAM as a steel truss. Every letter is triangulated, and the forces are solved with the
direct stiffness method for each position of a load rolling over the top. Needs numpy."""
import numpy as np

CHORD = set()  # the outline of each letter, drawn heavier than the lacing
def strip(pairs):  # two chords, rungs between them, one diagonal per panel
    m = []
    for i, (a, b) in enumerate(pairs):
        m.append((a, b))
        if i in (0, len(pairs) - 1): CHORD.add((a, b))
        if i: c, d = pairs[i - 1]; m += [(c, a), (d, b), (c, b) if i % 2 else (d, a)]; CHORD.update([(c, a), (d, b)])
    return m
S = 1.15
stem = lambda x, ys: [((x, y), (x + S, y)) for y in ys]
BOWL = [((S, 6), (S, 4.85)), ((2.7, 6), (2.3, 4.85)), ((3.7, 5.3), (2.65, 4.65)), ((3.7, 3.5), (2.65, 4.15)), ((2.8, 2.8), (2.3, 3.95)), ((1.75, 2.8), (1.75, 3.95)), ((S, 2.8), (S, 3.95))]
YS = [0, 1.4, 2.8, 3.95, 4.85, 6]
mir = lambda ps, w: [tuple((w - x, y) for x, y in p) for p in ps]
AL = [((0, 0), (1.2, 0)), ((.41, 1.5), (1.54, 1.5)), ((.69, 2.5), (1.77, 2.5)), ((1.21, 4.4), (2.2, 4.4)), ((1.65, 6), (2.2, 4.4))]
MY = [0, 1.4, 2.8, 4.3, 6]; MV = [((S, 6), (S, 4.3)), ((1.78, 5.05), (1.78, 3.35)), ((2.4, 4.1), (2.4, 2.4))]
LETTERS = [
    (3.7, strip(stem(0, YS)) + strip(BOWL)),
    (3.85, strip(stem(0, YS)) + strip(BOWL) + strip([((1.75, 2.8), (2.8, 2.8)), ((2.15, 1.4), (3.25, 1.4)), ((2.6, 0), (3.85, 0))])),
    (S, strip(stem(0, YS))),
    (4, strip([((0, 6), (0, 4.85)), ((1.425, 6), (1.425, 4.85)), ((2.575, 6), (2.575, 4.85)), ((4, 6), (4, 4.85))]) + strip([((1.425, y), (2.575, y)) for y in (4.85, 3.65, 2.45, 1.2, 0)])),
    (4.4, strip(AL) + strip(mir(AL, 4.4)) + [((1.65, 6), (2.75, 6)), ((1.54, 1.5), (2.86, 1.5)), ((1.77, 2.5), (2.63, 2.5)), ((1.54, 1.5), (2.63, 2.5))]),
    (4.8, strip(stem(0, MY)) + strip(stem(4.8 - S, MY)) + strip(MV) + strip(mir(MV, 4.8)))]

def build(gap=.62):
    nodes, idx, mem, x = [], {}, {}, 0; inner = {((S, y1), (S, y2)) for y1 in (2.8, 3.95, 4.85) for y2 in (3.95, 4.85, 6)}
    def n(p):
        k = (round(p[0], 2), round(p[1], 2))
        if k not in idx: idx[k] = len(nodes); nodes.append(k)
        return idx[k]
    tops = []
    for w, ms in LETTERS:
        for a, b in ms:
            i, j = n((a[0] + x, a[1])), n((b[0] + x, b[1]))
            if i != j: q = (min(i, j), max(i, j)); mem[q] = max(mem.get(q, 0), int((a, b) in CHORD))
        t = sorted({k for k in idx if k[1] == 6 and x - .01 <= k[0] <= x + w + .01})
        if tops: mem[tuple(sorted((idx[tops[-1]], idx[t[0]])))] = 1  # the deck carries the load across the gap
        tops += t; x += w + gap
    return np.array(nodes), list(mem), [mem[k] for k in mem], [idx[t] for t in tops], x - gap

def solve(nodes, mem, tops, xs):
    N = len(nodes); K = np.zeros((2 * N, 2 * N)); dirs = []
    for i, j in mem:
        d = nodes[j] - nodes[i]; L = np.hypot(*d); c = d / L; dirs.append((c, L)); k = np.outer(np.r_[-c, c], np.r_[-c, c]) / L
        q = [2*i, 2*i+1, 2*j, 2*j+1]; K[np.ix_(q, q)] += k
    fixed = [2*i + a for i in range(N) if nodes[i][1] == 0 for a in (0, 1)]; free = [i for i in range(2 * N) if i not in fixed]
    assert np.linalg.cond(K[np.ix_(free, free)]) < 1e7, "a letter is loose"
    Ki = np.linalg.inv(K[np.ix_(free, free)]); U, Q = [], []; tx = nodes[tops][:, 0]
    for x in xs:
        f = np.zeros(2 * N)
        if x is not None:
            b = int(np.clip(np.searchsorted(tx, x), 1, len(tx) - 1)); t = (x - tx[b-1]) / (tx[b] - tx[b-1]); f[2*tops[b-1]+1] -= 1 - t; f[2*tops[b]+1] -= t
        u = np.zeros(2 * N); u[free] = Ki @ f[free]; u = u.reshape(-1, 2)
        U.append(u); Q.append([float(c @ (u[j] - u[i]) / L) for (i, j), (c, L) in zip(mem, dirs)])
    return np.array(U), np.array(Q)
