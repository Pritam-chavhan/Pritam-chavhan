"""Draws the architecture diagrams, in a wide and a phone version.
Run: python3 scripts/architecture.py (standard library only)."""
import os
from svgkit import text, lines, width, svg

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets")
BG, PANEL, LINE, CELL = "#081026", "#0E1A3A", "#263A78", "#1B2A57"
BLUE, CYAN, WHITE, SOFT = "#2E6BFF", "#62DFFF", "#F4F8FF", "#AEBFE6"

def save(name, phone, s):
    p = os.path.join(OUT, name + ("-phone" if phone else "") + ".svg"); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(s); print(os.path.relpath(p, OUT), len(s) // 1024, "KB")

def panel(w, h, inner):
    return (f'<defs><clipPath id="f"><rect width="{w}" height="{h}" rx="16"/></clipPath></defs><g clip-path="url(#f)"><rect width="{w}" height="{h}" fill="{BG}"/>{inner}</g>'
            f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="15.3" fill="none" stroke="{LINE}" stroke-width="1.5"/>')

# ---------- architecture diagrams ----------
class Diagram:
    def __init__(self, w, h, ph): self.w, self.h, self.ph, self.s, self.a = w, h, ph, "", ""; self.t, self.u = (20, 16.5) if ph else (16.5, 13.8)
    def box(self, x, y, w, h, title, sub=(), kind=""):
        fill, st = {"": (PANEL, LINE), "ai": (BLUE, BLUE), "end": (BG, CYAN), "io": (BG, SOFT)}[kind]
        self.s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{st}" stroke-width="1.6"/>'
        sub = [sub] if isinstance(sub, str) else list(sub); L = self.u * 1.32; tot = self.t * .74 + len(sub) * L + (3 if sub else 0); ty = y + h / 2 - tot / 2 + self.t * .74
        self.s += text(title, x + w / 2, ty, self.t, w="600", anchor="middle") + lines(sub, x + w / 2, ty + L + 3, self.u, L, fill=WHITE if kind == "ai" else SOFT, anchor="middle")
        for q in [title]: assert width(q, self.t, "600") < w - 10, (q, width(q, self.t, "600"), w)
        for q in sub: assert width(q, self.u) < w - 8, (q, width(q, self.u), w)
    def go(self, d, end, both=False):
        self.a += f'<path d="{d}" fill="none" stroke="#4A63AE" stroke-width="2"/><path class="fl" d="{d}" fill="none" stroke="{CYAN}" stroke-width="2.6" pathLength="100"/>' + self.tip(*end) + (self.tip(*both) if both else "")
    def tip(self, x, y, dr):
        p = {"r": f"M{x} {y}l-9-5.5v11z", "d": f"M{x} {y}l-5.5-9h11z", "l": f"M{x} {y}l9-5.5v11z", "u": f"M{x} {y}l-5.5 9h11z"}[dr]; return f'<path fill="#7F97DC" d="{p}"/>'
    def note(self, s, x, y, **k): self.s += text(s, x, y, self.u, **{"fill": SOFT, **k})
    def out(self, name, title, desc):
        css = "@keyframes fl{from{stroke-dashoffset:12}to{stroke-dashoffset:-100}}.fl{stroke-dasharray:12 200;stroke-dashoffset:12;stroke-linecap:round;animation:fl 2.8s linear infinite}@media (prefers-reduced-motion:reduce){.fl{opacity:0}}"
        save("architecture/" + name, self.ph, svg(self.w, self.h, title, desc, panel(self.w, self.h, self.a + self.s), css))

def arch_medrag(ph):
    desc = "Two guideline PDFs, 616 pages, become page text, then 700-token chunks, then a keyword index and an embedding index. A question first gets a domain check, then runs through both searches. Reciprocal Rank Fusion merges the lists, a cross-encoder keeps the best five passages, and Gemini answers only from those, with document and page. If the passages don't support an answer it says there is insufficient evidence."
    if ph:
        D = Diagram(480, 860, 1); m = 240
        D.box(40, 28, 400, 58, "Question", (), "io"); D.go("M240 86V112", (240, 116, "d"))
        D.box(40, 116, 400, 72, "Which guideline?", "malaria, heart failure, or unclear"); D.go("M140 188V222", (140, 226, "d")); D.go("M340 188V222", (340, 226, "d"))
        D.box(40, 226, 194, 74, "Meaning", "MiniLM"); D.box(246, 226, 194, 74, "Keywords", "BM25"); D.go("M140 300V334", (140, 338, "d")); D.go("M340 300V334", (340, 338, "d"))
        D.box(40, 338, 400, 72, "Merge the two lists", "Reciprocal Rank Fusion"); D.go("M240 410V436", (240, 440, "d"))
        D.box(40, 440, 400, 72, "Rerank, keep the best 5", "cross-encoder"); D.go("M240 512V538", (240, 542, "d"))
        D.box(40, 542, 400, 72, "Gemini", "may use only those passages", "ai"); D.go("M140 614V648", (140, 652, "d")); D.go("M340 614V648", (340, 652, "d"))
        D.box(40, 652, 194, 88, "Answer", ("with document", "and page"), "end"); D.box(246, 652, 194, 88, "No answer", ("insufficient", "evidence"), "end")
        D.note("Index: 2 PDFs, 616 pages, split into", 40, 782); D.note("700-token chunks, searched both ways", 40, 806)
    else:
        D = Diagram(840, 420, 0)
        D.box(30, 40, 130, 70, "2 PDFs", "616 pages", "io"); D.go("M160 75H186", (190, 75, "r")); D.box(190, 40, 130, 70, "Page text", "PyMuPDF"); D.go("M320 75H346", (350, 75, "r")); D.box(350, 40, 150, 70, "Chunks", "700 tokens"); D.go("M425 110V146", (425, 150, "d")); 
        D.box(30, 194, 130, 70, "Question", (), "io"); D.go("M160 229H186", (190, 229, "r")); D.box(190, 194, 130, 70, "Domain check", "or “unclear”")
        D.go("M320 229H334V185H346", (350, 185, "r")); D.go("M320 229H334V273H346", (350, 273, "r"))
        D.box(350, 150, 150, 70, "Meaning search", "MiniLM embeddings"); D.box(350, 238, 150, 70, "Keyword search", "BM25")
        D.go("M500 185H514V229H526", (530, 229, "r")); D.go("M500 273H514V229H526", (530, 229, "r")); D.box(530, 194, 120, 70, "Merge lists", "RRF, k = 60"); D.go("M650 229H676", (680, 229, "r")); D.box(680, 194, 130, 70, "Rerank to 5", "cross-encoder")
        D.go("M745 264V316", (745, 320, "d")); D.box(680, 320, 130, 70, "Gemini", "passages only", "ai"); D.go("M680 355H654", (650, 355, "l"))
        D.box(326, 330, 324, 50, "Cited answer, or “insufficient evidence”", (), "end")
    D.out("medrag", "How MedRAG answers a question", desc)

def arch_clause(ph):
    desc = "An everyday question is matched to regulatory terms, then searched by keyword and by meaning. The lists are merged with Reciprocal Rank Fusion. Gemini drafts an answer with word-for-word quotes. Code then checks that every quote, number and clause number is real, and a second model call checks that the clauses answer this question. If either check fails, the AI text is withheld and only the original clauses are shown."
    if ph:
        D = Diagram(480, 880, 1)
        D.box(40, 28, 400, 58, "Question in everyday words", (), "io"); D.go("M240 86V112", (240, 116, "d"))
        D.box(40, 116, 400, 72, "Translate the wording", "“edge of my land” to “margin”"); D.go("M140 188V222", (140, 226, "d")); D.go("M340 188V222", (340, 226, "d"))
        D.box(40, 226, 194, 74, "Keywords", "BM25"); D.box(246, 226, 194, 74, "Meaning", "MiniLM"); D.go("M140 300V334", (140, 338, "d")); D.go("M340 300V334", (340, 338, "d"))
        D.box(40, 338, 400, 72, "Merge the two lists", "Reciprocal Rank Fusion"); D.go("M240 410V436", (240, 440, "d"))
        D.box(40, 440, 400, 72, "Gemini drafts", "with word-for-word quotes", "ai"); D.go("M240 512V538", (240, 542, "d"))
        D.box(40, 542, 400, 72, "Code checks the draft", "every quote, number and clause"); D.go("M240 614V640", (240, 644, "d"))
        D.box(40, 644, 400, 72, "Second model call", "does this answer the question?", "ai"); D.go("M140 716V750", (140, 754, "d")); D.go("M340 716V750", (340, 754, "d"))
        D.box(40, 754, 194, 88, "Passed", ("answer beside", "original text"), "end"); D.box(246, 754, 194, 88, "Failed", ("AI text is", "withheld"), "end")
    else:
        D = Diagram(840, 390, 0)
        D.box(30, 74, 130, 70, "Question", "everyday words", "io"); D.go("M160 109H186", (190, 109, "r")); D.box(190, 74, 150, 70, "Term map", "land edge to margin")
        D.go("M340 109H354V71H366", (370, 71, "r")); D.go("M340 109H354V147H366", (370, 147, "r")); D.box(370, 36, 160, 70, "Keyword search", "BM25"); D.box(370, 112, 160, 70, "Meaning search", "MiniLM embeddings")
        D.go("M530 71H544V109H556", (560, 109, "r")); D.go("M530 147H544V109H556", (560, 109, "r")); D.box(560, 74, 110, 70, "Merge", "RRF"); D.go("M670 109H692", (696, 109, "r")); D.box(696, 74, 116, 70, "Gemini", "drafts, quotes", "ai")
        D.go("M754 144V218", (754, 222, "d")); D.box(612, 222, 200, 78, "Code checks", ("quotes, numbers, clauses",)); D.go("M612 261H576", (572, 261, "l")); D.box(382, 222, 190, 78, "Second model call", ("does it answer this?",), "ai")
        D.go("M382 261H360V239H334", (330, 239, "l")); D.go("M382 261H360V325H334", (330, 325, "l")) 
        D.box(30, 206, 300, 66, "Passed", "answer beside the original clause", "end"); D.box(30, 292, 300, 66, "Failed", "AI text withheld, clauses shown", "end")
    D.out("clause-finder", "How Clause Finder checks an answer", desc)

def arch_mirro(ph):
    desc = "Each browser holds a Yjs document and saves to IndexedDB. It syncs over a websocket to one of two Node server instances, which check roles and share updates through Redis pub/sub. Postgres stores snapshots, an update log and the AI job queue. A separate worker claims jobs, calls Gemini, checks the plan and sends it back as an edit people can undo."
    if ph:
        D = Diagram(480, 800, 1)
        D.box(40, 28, 400, 88, "Browsers", ("React, Yjs document,", "offline copy in IndexedDB"), "io"); D.go("M240 124V166", (240, 174, "d"), (240, 116, "u")); D.note("websocket", 254, 152)
        D.box(40, 174, 194, 88, "Server 1", ("sync, API,", "roles")); D.box(246, 174, 194, 88, "Server 2", ("sync, API,", "roles")); D.go("M140 270V300", (140, 308, "d"), (140, 262, "u")); D.go("M340 270V300", (340, 308, "d"), (340, 262, "u"))
        D.box(40, 308, 400, 66, "Redis", "keeps both servers in step")
        D.go("M40 218H22V462H34", (40, 462, "r")); D.go("M440 218H458V462H446", (440, 462, "l"))
        D.box(40, 418, 400, 88, "Postgres", ("snapshots, update log,", "AI job queue")); D.go("M240 506V546", (240, 550, "d"))
        D.box(40, 550, 400, 72, "AI worker", "a separate process"); D.go("M240 630V664", (240, 672, "d"), (240, 622, "u"))
        D.box(40, 672, 400, 72, "Gemini", "JSON checked and repaired", "ai"); D.note("Results land as an edit you can undo", 40, 778)
    else:
        D = Diagram(840, 380, 0)
        D.box(30, 40, 180, 92, "Browser A", ("React, Yjs document", "offline: IndexedDB"), "io"); D.box(30, 218, 180, 92, "Browser B", ("React, Yjs document", "offline: IndexedDB"), "io")
        D.go("M218 86H292", (300, 86, "r"), (210, 86, "l")); D.go("M218 264H292", (300, 264, "r"), (210, 264, "l")); D.note("websocket", 224, 76); D.note("websocket", 224, 254)
        D.box(300, 40, 170, 92, "Server 1", ("sync and API", "checks roles")); D.box(300, 218, 170, 92, "Server 2", ("sync and API", "checks roles")); D.go("M385 140V145", (385, 150, "d"), (385, 132, "u")); D.go("M385 200V210", (385, 218, "d"), (385, 200, "u"))
        D.box(300, 150, 170, 50, "Redis pub/sub", ())
        D.go("M470 86H500V130H522", (530, 130, "r")); D.go("M470 264H500V170H522", (530, 170, "r")); D.box(530, 96, 280, 106, "Postgres", ("snapshots and update log", "AI job queue"))
        D.go("M610 202V240", (610, 248, "d")); D.box(530, 248, 134, 62, "AI worker", "own process"); D.go("M672 279H684", (692, 279, "r"), (664, 279, "l")); D.box(692, 248, 118, 62, "Gemini", "strict JSON", "ai")
        D.note("AI results arrive as an ordinary edit on the shared board, so anyone can undo or revert them.", 30, 350)
    D.out("mirro", "How Mirro keeps everyone in sync", desc)

if __name__ == "__main__":
    for ph in (0, 1): arch_mirro(ph); arch_clause(ph); arch_medrag(ph)
