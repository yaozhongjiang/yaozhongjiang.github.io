"""Figure 1: the trade. Two tests, four independences with what bought them and what
replaces them, where each ends up, and the price paid at every crossing.

Every text is registered with the box that contains it, and `Sheet.check` measures the
rendered bounding boxes at export resolution: text must sit inside its container with
PAD to spare, must not overlap other text, dots or arrows, and arrows must keep clear of
every box. The script fails rather than export a figure that breaks any of these.
"""
import math

from matplotlib.patches import FancyArrowPatch, Rectangle

from style import (ABSORBED_FILL, AXES, AXES_TEXT, AXIS_NAMES, COST, COST_FILL, DESKTOP_DPI, DESKTOP_W,
                   DURABLE, DURABLE_DARK, DURABLE_FILL, EVIDENCE, INK, MAS, MUTED, PHONE_DPI,
                   PHONE_W, SINGLE, box, canvas, save)

# 12 px at the 631 px desktop and 345 px phone display widths is 0.126 in and 0.129 in.
PAD = 0.13
M = 0.08          # outer margin
LH = 0.2          # line pitch inside cards, zones and tests
FS = 7.6          # body text
FS_NOTE = 7.2     # the "Instead" line
FS_HEAD = 9.0     # section headers
TAB = 0.92        # width of a card's coloured name tab
GAP_PAIR = 0.14   # between the two cards of a pair
GAP_GROUPS = 0.72  # between the absorbable and the durable pair, where the branches run
CLEAR = 0.1       # arrow ends stop this far from a box

# key, cases [(evidence, text)], instead
CARDS = [
    ("context", [("vendor", "Kimi swarm: “context sharding”"),
                 ("vendor", "Harvey: 80M tokens, 23.3 → 62.4%")],
     "Instead: a reset; gap falls 17.8 → 3.5"),
    ("errors", [("preprint", "2 diverse agents ≥ 16 copies"),
                ("preprint", "mixed-model teams break the ceiling")],
     "Instead: resample and re-check"),
    ("time", [("vendor", "Kimi swarm: 3–4.5× sooner"),
              ("vendor", "Cursor: ~1,000 commits an hour")],
     "Instead: parallel tool calls"),
    ("authority", [("foundation", "A2A: no access to each other’s state"),
                   ("vendor", "UCP: merchant is merchant of record")],
     "Instead: none; design the crossing"),
]
TESTS = [
    ("Sparse cut", [("text", "little has to cross the split"),
                    ("win", "wins: separable search"), ("lose", "loses: coupled code")]),
    ("Checked", [("text", "an independent check, an owner"),
                 ("text", "and a merge rule that rewards it"),
                 ("win", "e.g. tests and a judge")]),
]
NOTE = [("Context, errors and time must pass both tests. ", INK),
        ("Authority takes none: owners impose the split.", AXES["authority"])]
ABSORBED_WHAT = [("context within one window", "context"),
                 ("errors from copies of one model", "errors")]
DURABLE_WHAT = [("time under a deadline", "time"), ("authority between owners", "authority")]
ABSORBED = ("Absorbed by one controller",
            [("preprint", "gains shrank over one model generation"),
             ("vendor", "vendors advise folding subagents back")])
DURABLE_Z = ("Stays multi-agent",
             [("vendor", "Harvey’s 80M-token data rooms"),
              ("foundation", "A2A v1.0, UCP, agent identity")])
BRANCHES = ["context, beyond one window", "errors, if models or information differ"]
FIXES = "Fixes: structured protocols · typed interfaces · provenance"
ARROW_COLOR = {**AXES, "errors": "#e8963f"}


class Sheet:
    """A canvas in inches that records what each text must fit inside."""

    def __init__(self, W, H):
        self.fig, self.ax = canvas(W, H)
        self.W = W
        self.texts = []   # (artist, container, pad, name, group)
        self.boxes = []   # (rect, parent rect or None, name)
        self.marks = []   # (rect, name): dots, rules and arrow bodies

    # drawing -----------------------------------------------------------------------
    def box(self, x, y, w, h, name, parent=None, **kw):
        box(self.ax, x, y, w, h, **kw)
        r = (x, y, x + w, y + h)
        self.boxes.append((r, parent, name))
        return r

    def text(self, x, y, s, container, pad=PAD, group=None, **kw):
        kw.setdefault("fontsize", FS)
        kw.setdefault("va", "center")
        kw.setdefault("zorder", 6)
        t = self.ax.text(x, y, s, **kw)
        self.texts.append((t, container, pad, s.replace("\n", " "), group))
        return t

    def dot(self, x, y, ev, ms=4.8):
        self.ax.plot(x, y, "o", ms=ms, color=EVIDENCE[ev][0], zorder=6)
        r = ms / 72 / 2
        self.marks.append(((x - r, y - r, x + r, y + r), f"dot {ev}"))

    def rule(self, x0, y0, x1, y1, **kw):
        self.ax.plot([x0, x1], [y0, y1], **kw)
        self.marks.append(((min(x0, x1) - 0.01, min(y0, y1) - 0.01,
                            max(x0, x1) + 0.01, max(y0, y1) + 0.01), "rule"))

    def arrow(self, p0, p1, color, lw=1.5, ls="-", name="arrow"):
        self.ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=11,
                                          color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0,
                                          zorder=5))
        w = 0.05
        r = (min(p0[0], p1[0]) - w, min(p0[1], p1[1]) - w, max(p0[0], p1[0]) + w,
             max(p0[1], p1[1]) + w)
        self.marks.append((r, name))

    # measuring ---------------------------------------------------------------------
    def width(self, s, fs=FS, weight="normal"):
        t = self.ax.text(0, 0, s, fontsize=fs, fontweight=weight)
        r = self.fig.canvas.get_renderer()
        e = t.get_window_extent(r)
        t.remove()
        return e.width / self.fig.dpi

    def wrap(self, s, width, fs=FS, weight="normal"):
        lines, cur = [], ""
        for word in s.split():
            trial = f"{cur} {word}".strip()
            if cur and self.width(trial, fs, weight) > width:
                lines.append(cur)
                cur = word
            else:
                cur = trial
        return lines + [cur]

    # cropping and checking ---------------------------------------------------------
    def crop(self, y_bottom):
        """Keep the canvas from y_bottom to the top; drawing was done top-down."""
        top = self.ax.get_ylim()[1]
        self.fig.set_size_inches(self.W, top - y_bottom)
        self.ax.set_ylim(y_bottom, top)

    def check(self, dpi, label):
        fig, ax = self.fig, self.ax
        fig.set_dpi(dpi)
        r = fig.canvas.get_renderer()
        inv = ax.transData.inverted()
        y0, y1 = ax.get_ylim()
        page = (0, y0, self.W, y1)
        problems = []

        def bbox(t):
            e = t.get_window_extent(r)
            (a, b), (c, d) = inv.transform([(e.x0, e.y0), (e.x1, e.y1)])
            return (a, b, c, d)

        def hit(p, q, gap=0.0):
            return not (p[2] + gap <= q[0] or q[2] + gap <= p[0] or
                        p[3] + gap <= q[1] or q[3] + gap <= p[1])

        tb = []
        for t, cont, pad, name, group in self.texts:
            b = bbox(t)
            c = cont or page
            p = pad if cont else M / 2
            over = [c[0] + p - b[0], b[2] - (c[2] - p), c[1] + p - b[1], b[3] - (c[3] - p)]
            worst = max(over)
            if worst > 1e-3:
                side = ["left", "right", "bottom", "top"][over.index(worst)]
                problems.append(f"overflow {worst * 96:.1f} px ({side}): {name!r}")
            tb.append((b, name, group))
        for i in range(len(tb)):
            for j in range(i + 1, len(tb)):
                if tb[i][2] is not None and tb[i][2] == tb[j][2]:
                    continue
                if hit(tb[i][0], tb[j][0], 0.015):
                    problems.append(f"text overlap: {tb[i][1]!r} / {tb[j][1]!r}")
        for b, name, _ in tb:
            for m, mname in self.marks:
                if hit(b, m, 0.03):
                    problems.append(f"text touches {mname}: {name!r}")
        for m, mname in self.marks:
            if not mname.startswith(("arrow", "branch")):
                continue
            for rect, _, bname in self.boxes:
                inside = rect[0] <= m[0] and m[2] <= rect[2] and rect[1] <= m[1] and m[3] <= rect[3]
                if not inside and hit(m, rect, 0.04):
                    problems.append(f"{mname} near-touches box {bname!r}")
        for i in range(len(self.boxes)):
            for j in range(i + 1, len(self.boxes)):
                a, pa, na = self.boxes[i]
                b, pb, nb = self.boxes[j]
                if pa == b or pb == a or pa == pb and pa is not None and na.endswith("tab"):
                    continue
                if pb == a or pa == b:
                    continue
                if hit(a, b, 0.06) and not (pb is a or pa is b):
                    problems.append(f"boxes too close: {na!r} / {nb!r}")
        if problems:
            raise SystemExit(f"{label}: {len(problems)} layout problems\n  " +
                             "\n  ".join(problems))
        print(f"{label}: {len(self.texts)} texts, {len(self.boxes)} boxes, "
              f"{len(self.marks)} marks; no overflow or overlap")


# components ------------------------------------------------------------------------
def card(s, x, top, w, key, cases, instead, parent=None):
    h = 2 * PAD + 3 * LH
    col = AXES[key]
    r = s.box(x, top - h, w, h, f"{key} card", parent, fc="white", ec=col, lw=1.4, r=0.05,
              z=3)
    box(s.ax, x, top - h, TAB, h, fc=col, ec=col, lw=1.4, r=0.05, z=3)
    tab = (x, top - h, x + TAB, top)
    s.text(x + TAB / 2, top - h / 2, AXIS_NAMES[key], tab, ha="center", fontsize=9.4,
           fontweight="bold", color="white" if key != "errors" else INK)
    body = (x + TAB, top - h, x + w, top)
    tx = x + TAB + PAD
    y = top - PAD - LH / 2
    for ev, t in cases:
        s.dot(tx + 0.035, y, ev)
        s.text(tx + 0.13, y, t, body)
        y -= LH
    s.text(tx, y, instead, body, fontsize=FS_NOTE, color=MUTED)
    return r


def card_height():
    return 2 * PAD + 3 * LH


def test_box(s, x, top, w, num, title, lines):
    h = test_height()
    r = s.box(x, top - h, w, h, f"test {num}", fc="#fafbfc", ec="#7d858e", lw=1.0, r=0.06,
              z=3)
    cy = top - PAD - 0.1
    s.ax.plot(x + PAD + 0.08, cy, "o", ms=12, color=INK, zorder=5)
    s.text(x + PAD + 0.08, cy, str(num), r, ha="center", fontsize=7.8, color="white",
           fontweight="bold", zorder=7)
    s.text(x + PAD + 0.24, cy, title, r, fontsize=9.0, fontweight="semibold")
    y = cy - 0.14 - LH / 2 - 0.02
    for kind, t in lines:
        color = {"text": INK, "win": DURABLE_DARK, "lose": COST}[kind]
        s.text(x + PAD, y, t, r, color=color,
               fontweight="semibold" if kind != "text" else "normal")
        y -= LH
    return r


def test_height():
    return 2 * PAD + 0.2 + 0.16 + 3 * LH


def zone(s, x, top, w, h, kind, title, name):
    if kind == "absorbed":
        r = s.box(x, top - h, w, h, name, fc=ABSORBED_FILL, ec="#8f969e", lw=1.1,
                  ls=(0, (4, 2.5)), r=0.07)
        tc = "#4d545c"
    else:
        r = s.box(x, top - h, w, h, name, fc=DURABLE_FILL, ec=DURABLE, lw=1.4, r=0.07)
        tc = DURABLE_DARK
    s.text(x + PAD, top - PAD - 0.08, title, r, fontsize=8.4, fontweight="bold", color=tc)
    return r


def zone_what(s, x, top, items, container):
    """What a zone holds, one axis-coloured line each; returns the y below them."""
    y = top - LH / 2
    for t, key in items:
        s.ax.plot([x, x + 0.08], [y, y], color=AXES[key], lw=3, solid_capstyle="butt",
                  zorder=5)
        s.marks.append(((x - 0.01, y - 0.03, x + 0.09, y + 0.03), "swatch"))
        s.text(x + 0.15, y, t, container, fontweight="semibold", color=AXES_TEXT[key])
        y -= LH
    return y + LH / 2


def zone_lines(s, x, top, w, lines, container):
    """Evidence-dotted entries with a hanging indent; returns the y below them."""
    y = top - LH / 2
    for ev, t in lines:
        s.dot(x + 0.035, y, ev)
        for k, line in enumerate(s.wrap(t, w - 0.13)):
            s.text(x + 0.13, y, line, container)
            y -= LH * 0.9
        y -= LH * 0.35
    return y + LH / 2


def zone_lines_height(s, w, lines):
    n = sum(len(s.wrap(t, w - 0.13)) for _, t in lines)
    return n * LH * 0.9 + (len(lines) - 1) * LH * 0.35 + 0.02


def branches(s, x0, x1, top, bottom):
    """Dashed arrows from the absorbed zone down to the durable one, labelled on their
    right, in columns of equal width so neither a label nor a line crosses another."""
    gap = (x0, bottom, x1, top)
    col_w = (x1 - x0) / len(BRANCHES)
    for i, label in enumerate(BRANCHES):
        ax_x = x0 + i * col_w + 0.06
        s.arrow((ax_x, top - CLEAR), (ax_x, bottom + CLEAR), DURABLE, lw=1.2, ls=(0, (3, 2)),
                name=f"branch {i + 1}")
        lines = s.wrap(label, col_w - 0.24, fs=7.2, weight="semibold")
        s.text(ax_x + 0.12, (top + bottom) / 2, "\n".join(lines), gap, pad=0.06, fontsize=7.2,
               color=DURABLE_DARK, fontweight="semibold", linespacing=1.15)


def cost_band(s, x, top, w, cols):
    title_h = 0.3
    cell_h = 1.04
    rows = math.ceil(4 / cols)
    gap = 0.3
    cw = (w - 2 * PAD - (cols - 1) * gap) / cols
    fixes_lines = 1 if cols == 4 else 0
    foot = 0 if cols == 4 else 0.3
    h = 2 * PAD + title_h + rows * cell_h + (rows - 1) * 0.16 + foot
    band = s.box(x, top - h, w, h, "cost band", fc=COST_FILL, ec="#d6604d", lw=1.2, r=0.07)
    s.text(x + PAD, top - PAD - 0.08, "The price of every crossing", band, fontsize=9.4,
           fontweight="bold", color=COST)
    if fixes_lines:
        s.text(x + w - PAD, top - PAD - 0.08, FIXES, band, ha="right", fontsize=7.6,
               color=DURABLE_DARK, fontweight="semibold")
    else:
        s.text(x + PAD, top - h + PAD + 0.06, FIXES, band, fontsize=7.2, color=DURABLE_DARK,
               fontweight="semibold")
    for i, kind in enumerate(["facts", "checks", "spend", "silence"]):
        rr, cc = divmod(i, cols)
        cx = x + PAD + cc * (cw + gap)
        ctop = top - PAD - title_h - rr * (cell_h + 0.16)
        cell = (cx, ctop - cell_h, cx + cw, ctop)
        if cc:
            s.rule(cx - gap / 2, ctop - cell_h + 0.04, cx - gap / 2, ctop - 0.04,
                   color="#efc2bb", lw=0.8)
        cost_cell(s, cell, kind)
    return top - h


def cost_cell(s, cell, kind):
    x, y0, x1, top = cell
    w = x1 - x
    title = {"facts": "Facts lost", "checks": "Checks skipped", "spend": "Spend multiplied",
             "silence": "Failures unseen"}[kind]
    ev = {"facts": "peer", "checks": "preprint", "spend": "preprint", "silence": "preprint"}[kind]
    ty = top - 0.09
    s.text(x, ty, title, cell, pad=0, fontsize=8.6, fontweight="bold", color=COST)
    s.dot(x + s.width(title, 8.6, "bold") + 0.1, ty, ev)
    body_top = top - 0.26
    if kind == "facts":
        lab_w = 0.62
        val_w = s.width("80.7", 7.8, "semibold") + 0.06
        bw = w - lab_w - val_w
        for i, (lab, v, c) in enumerate([("one agent", 80.7, SINGLE), ("group", 30.1, MAS)]):
            yy = body_top - 0.12 - i * 0.24
            s.text(x, yy, lab, cell, pad=0, fontsize=7.6)
            s.ax.add_patch(Rectangle((x + lab_w, yy - 0.075), bw * v / 100, 0.15, fc=c,
                                     ec="none", zorder=4))
            s.text(x + lab_w + bw * v / 100 + 0.05, yy, f"{v}", cell, pad=0, fontsize=7.8,
                   fontweight="semibold" if c == MAS else "normal")
        s.text(x, y0 + 0.09, "% correct, facts split", cell, pad=0, fontsize=7.0,
               color=MUTED)
    elif kind == "checks":
        cy = body_top - 0.3
        zero = s.text(x, cy, "0", cell, pad=0, fontsize=22, fontweight="bold", color=COST)
        zw = s.width("0", 22, "bold") + 0.08
        lines = s.wrap("peer checks made unasked in 2,500+ runs", w - zw, 7.6)
        s.text(x + zw, cy, "\n".join(lines), cell, pad=0, fontsize=7.6, linespacing=1.25)
    elif kind == "spend":
        a0, a1 = x + 0.06, x1 - 0.12
        L = lambda v: a0 + (a1 - a0) * math.log10(v)
        yy = body_top - 0.2
        s.text(L(1.27), yy + 0.16, "1.27×", cell, pad=0, ha="left", fontsize=7.4)
        s.text(L(10) + 0.06, yy + 0.16, "up to 10×", cell, pad=0, ha="right", fontsize=7.4)
        s.ax.add_patch(Rectangle((L(1.27), yy - 0.07), L(10) - L(1.27), 0.14, fc="#e8a196",
                                 ec="none", zorder=4))
        s.ax.plot([L(1.27)], [yy], "o", ms=4.5, color=COST, zorder=5)
        s.ax.plot([L(10)], [yy], "|", ms=8, mew=2, color=COST, zorder=5)
        base = yy - 0.17
        s.ax.plot([a0, a1], [base, base], color="#3a3a3a", lw=0.7)
        for v, lab in [(1, "1×"), (2, "2×"), (4, "4×"), (10, "10×")]:
            s.ax.plot([L(v)] * 2, [base, base - 0.04], color="#3a3a3a", lw=0.7)
            s.text(L(v), base - 0.12, lab, cell, pad=0, ha="center", fontsize=6.9)
        s.text(x, y0 + 0.09, "over one agent, five studies", cell, pad=0, fontsize=7.0,
               color=MUTED)
    elif kind == "silence":
        bw = w - 0.04
        yy = body_top - 0.12
        s.ax.add_patch(Rectangle((x, yy - 0.09), bw, 0.18, fc="white", ec=COST, lw=0.9,
                                 zorder=4))
        s.ax.add_patch(Rectangle((x, yy - 0.09), bw * 0.51, 0.18, fc=COST, ec="none",
                                 zorder=4))
        bar = (x, yy - 0.09, x + bw * 0.51, yy + 0.09)
        s.text(x + bw * 0.51 / 2, yy, "51%", bar, pad=0.02, ha="center", fontsize=7.8,
               color="white", fontweight="bold", zorder=7)
        lines = s.wrap("of 150 compound-AI incidents degraded with no error", w - 0.04, 7.6)
        s.text(x, yy - 0.16, "\n".join(lines), cell, pad=0, va="top", fontsize=7.6,
               linespacing=1.25)


def legend(s, x, y, width):
    t = s.text(x, y, "Dot colour, evidence level:", None, fontsize=7.4, color=MUTED)
    xx = x + s.width("Dot colour, evidence level:", 7.4) + 0.14
    for k, n in [("peer", "peer-reviewed"), ("preprint", "preprint"), ("vendor", "vendor"),
                 ("foundation", "consortium")]:
        w = s.width(n, 7.6)
        if xx + 0.13 + w > x + width:
            xx, y = x, y - 0.2
        s.dot(xx + 0.04, y, k)
        s.text(xx + 0.13, y, n, None, fontsize=7.6)
        xx += 0.13 + w + 0.2
    return y


def note(s, x, y, width):
    """The two-colour note under the tests; wraps to a second line if it must."""
    first, second = NOTE
    w1 = s.width(first[0].strip())
    if w1 + s.width(second[0]) <= width:
        w1 += 0.07
        s.text(x, y, first[0], None, color=first[1], group="note")
        s.text(x + w1, y, second[0], None, color=second[1], fontweight="semibold",
               group="note")
        return y
    s.text(x, y, first[0].strip(), None, color=first[1])
    s.text(x, y - LH, second[0], None, color=second[1], fontweight="semibold")
    return y - LH


# layouts ---------------------------------------------------------------------------
def desktop():
    W = DESKTOP_W
    s = Sheet(W, 12)
    top = 12 - M
    s.text(M, top - 0.1, "When a split pays", None, fontsize=FS_HEAD, fontweight="bold")
    y = top - 0.3
    cw, ag = 3.34, 0.7
    zx = M + cw + ag
    zw = W - M - zx
    th = test_height()
    test_box(s, M, y, cw, 1, *TESTS[0])
    test_box(s, zx, y, zw, 2, *TESTS[1])
    s.text(M + cw + ag / 2, y - th / 2, "and", None, ha="center", fontsize=8.0, color=MUTED,
           fontweight="semibold")
    y -= th + 0.22
    y = note(s, M, y, W - 2 * M) - 0.34

    s.text(M, y, "Four independences a split can give", None, fontsize=FS_HEAD,
           fontweight="bold")
    s.text(zx, y, "Where each ends up", None, fontsize=FS_HEAD, fontweight="bold")
    y -= 0.2
    ch = card_height()
    tops = [y, y - ch - GAP_PAIR]
    tops += [tops[1] - ch - GAP_GROUPS, tops[1] - 2 * ch - GAP_GROUPS - GAP_PAIR]
    for (key, cases, inst), t in zip(CARDS, tops):
        card(s, M, t, cw, key, cases, inst)
        s.arrow((M + cw + CLEAR, t - ch / 2), (zx - CLEAR, t - ch / 2), ARROW_COLOR[key],
                name=f"arrow {key}")
    pair_h = 2 * ch + GAP_PAIR
    za = zone(s, zx, tops[0], zw, pair_h, "absorbed", ABSORBED[0], "absorbed zone")
    yy = zone_what(s, zx + PAD, tops[0] - PAD - 0.3, ABSORBED_WHAT, za)
    zone_lines(s, zx + PAD, yy - 0.16, zw - 2 * PAD, ABSORBED[1], za)
    zd = zone(s, zx, tops[2], zw, pair_h, "durable", DURABLE_Z[0], "durable zone")
    yy = zone_what(s, zx + PAD, tops[2] - PAD - 0.3, DURABLE_WHAT, zd)
    zone_lines(s, zx + PAD, yy - 0.16, zw - 2 * PAD, DURABLE_Z[1], zd)
    branches(s, zx + PAD, zx + zw - PAD, tops[1] - ch, tops[2])
    y = tops[3] - ch - 0.3
    y = cost_band(s, M, y, W - 2 * M, cols=4) - 0.22
    y = legend(s, M + 0.02, y, W - 2 * M)
    s.crop(y - 0.16)
    s.check(DESKTOP_DPI, "desktop")
    save(s.fig, "independence-overview.png", DESKTOP_DPI)


def phone():
    W = PHONE_W
    s = Sheet(W, 20)
    top = 20 - M
    s.text(M, top - 0.1, "When a split pays: both tests", None, fontsize=FS_HEAD,
           fontweight="bold")
    y = top - 0.3
    th = test_height()
    for i, (title, lines) in enumerate(TESTS):
        test_box(s, M, y, W - 2 * M, i + 1, title, lines)
        y -= th
        if i == 0:
            s.text(W / 2, y - 0.14, "and", None, ha="center", fontsize=8.0, color=MUTED,
                   fontweight="semibold")
            y -= 0.28
    y -= 0.22
    for part, color in NOTE:
        for line in s.wrap(part.strip(), W - 2 * M):
            s.text(M, y, line, None, color=color,
                   fontweight="semibold" if color != INK else "normal")
            y -= LH
    y -= 0.2

    zw = W - 2 * M
    inner = zw - 2 * PAD
    ch = card_height()

    def group(y, kind, title, keys, lines, name):
        h = PAD + 0.3 + len(keys) * ch + (len(keys) - 1) * GAP_PAIR + 0.18 \
            + zone_lines_height(s, inner, lines) + PAD
        z = zone(s, M, y, zw, h, kind, title, name)
        yy = y - PAD - 0.3
        for key in keys:
            k, cases, inst = next(c for c in CARDS if c[0] == key)
            card(s, M + PAD, yy, inner, k, cases, inst, parent=z)
            yy -= ch + GAP_PAIR
        zone_lines(s, M + PAD, yy + GAP_PAIR - 0.18, inner, lines, z)
        return y - h

    y = group(y, "absorbed", ABSORBED[0], ["context", "errors"], ABSORBED[1], "absorbed zone")
    gap_top = y
    y -= GAP_GROUPS
    branches(s, M + PAD, W - M - PAD, gap_top, y)
    y = group(y, "durable", DURABLE_Z[0], ["time", "authority"], DURABLE_Z[1], "durable zone")
    y = cost_band(s, M, y - 0.24, W - 2 * M, cols=2) - 0.22
    y = legend(s, M + 0.02, y, W - 2 * M)
    s.crop(y - 0.16)
    s.check(PHONE_DPI, "phone")
    save(s.fig, "independence-overview-phone.png", PHONE_DPI)


if __name__ == "__main__":
    desktop()
    phone()
