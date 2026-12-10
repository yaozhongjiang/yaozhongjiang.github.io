"""Figure 4: research results and industry moves, December 2025 to November 2026.

Marker shape is the item's relation to the earlier compression thesis and marker
colour its evidence level, both as classified in the survey behind the note.
Items are placed by month. Cards are laid out greedily so that no card overlaps
another and no stem runs through a card; stems are vertical, so none cross.
"""
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from style import (DESKTOP_DPI, DESKTOP_W, EVIDENCE, INK, MUTED, PHONE_DPI, PHONE_W, RELATION,
                   RELATION_NAMES, RULE, box, canvas, save, text_width)

MONTHS = ["Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]

# month index from December 2025 = 0: [(name, detail, relation, evidence)]
RESEARCH = {
    2: [("Moltbook", "3.3% reciprocity", "e", "preprint"),
        ("Diversity", "2 kinds ≥ 16 copies", "c", "preprint")],
    4: [("Tran & Kiela", "one agent ≥ team", "s", "preprint")],
    6: [("Illusion", "CoT + SC ≥ teams", "s", "preprint"),
        ("Ringelmann", "30 debaters ≈ 1", "s", "preprint"),
        ("BenchAgent", "1 of 6 teams wins", "s", "preprint")],
    7: [("HiddenBench", "30.1 vs 80.7", "s", "peer"),
        ("LatentMAS", "≤ +14.6% vs one agent", "c", "peer")],
    9: [("MA-Evolve", "0.769 vs 0.754", "s", "preprint"),
        ("SAIGE", "coupled teams lose", "s", "preprint")],
    10: [("Eye-clinic RCT", "vs residents", "n", "peer"),
         ("A²-Failures", "no peer checks", "s", "preprint"),
         ("CaMeLs", "provenance, 0.0%", "c", "preprint"),
         ("Finance review", "Δ ≤ 0.02", "s", "preprint")],
    11: [("Parallel coding", "+1–5 pp", "s", "preprint"),
         ("PACE", "−0.042 matched", "s", "preprint"),
         ("SMARTriage", "one agent wins", "s", "peer")],
}
INDUSTRY = {
    0: [("AWS Kiro", "verifier subagent", "e", "vendor"),
        ("AAIF", "MCP, AGENTS.md", "e", "vendor")],
    1: [("UCP", "agent commerce", "c", "vendor"),
        ("Cursor", "20 agents ≈ 2–3", "c", "vendor"),
        ("Kimi K2.5", "3–4.5× sooner", "e", "vendor")],
    2: [("Codex app", "", "s", "vendor"),
        ("Claude Code", "agent teams", "s", "vendor"),
        ("Frontier", "OpenAI, agent IAM", "e", "vendor"),
        ("C compiler", "16 agents", "e", "vendor")],
    3: [("Grok 4.20", "multi-agent API", "s", "vendor"),
        ("A2A v1.0", "", "c", "foundation"),
        ("Codex", "subagents GA", "s", "vendor")],
    4: [("MS Agent", "Framework 1.0", "n", "vendor"),
        ("Kimi K2.6", "300 subagents", "e", "vendor"),
        ("Gemini", "Enterprise agents", "e", "vendor")],
    6: [("IOH, Huawei", "MTTR −15%", "e", "customer")],
    7: [("MCP", "stateless core", "n", "foundation")],
}

# Items that compare a team with one agent on the same model and task.
MATCHED = {"Tran & Kiela", "Illusion", "BenchAgent", "LatentMAS", "MA-Evolve", "SAIGE",
           "Finance review", "Parallel coding", "PACE", "SMARTriage", "Kimi K2.5"}
HIGHLIGHT = "#fde9a6"

FS = 7.7
LH = 0.162
PAD_X, PAD_Y = 0.07, 0.055
GLYPH_W = 0.15


def glyph(ax, x, y, rel, ev, ms=5.6):
    ax.plot(x, y, RELATION[rel], ms=ms * (0.92 if rel in "sD" else 1.0), color=EVIDENCE[ev][0],
            mec="white", mew=0.5, zorder=6)


def measure_item(fig, ax, name, detail):
    a = ax.text(0, 0, name, fontsize=FS, fontweight="semibold")
    b = ax.text(0, 0, detail, fontsize=FS)
    wa, wb = text_width(fig, a), text_width(fig, b) if detail else 0.0
    a.remove()
    b.remove()
    return wa, wb


def card_size(fig, ax, items, max_w=None):
    """Card width and per-item line counts; wraps the detail when the card would be too wide."""
    widths, lines = [], []
    for name, detail, _, _ in items:
        wa, wb = measure_item(fig, ax, name, detail)
        one = GLYPH_W + wa + (0.05 + wb if detail else 0)
        if max_w and one + 2 * PAD_X > max_w and detail:
            widths.append(GLYPH_W + max(wa, wb))
            lines.append(2)
        else:
            widths.append(one)
            lines.append(1)
    return max(widths) + 2 * PAD_X, sum(lines) * LH + 2 * PAD_Y - 0.02, lines


def draw_card(fig, ax, x, y, w, h, items, lines):
    """Card with bottom-left corner (x, y)."""
    box(ax, x, y, w, h, fc="white", ec=RULE, lw=0.8, r=0.04, z=4)
    yy = y + h - PAD_Y - LH / 2 + 0.01
    for (name, detail, rel, ev), n in zip(items, lines):
        if name in MATCHED:
            ax.add_patch(Rectangle((x + 0.03, yy - (n - 0.5) * LH + 0.012), w - 0.06,
                                   n * LH - 0.024, fc=HIGHLIGHT, ec="none", zorder=5))
        glyph(ax, x + PAD_X + 0.05, yy, rel, ev)
        t = ax.text(x + PAD_X + GLYPH_W, yy, name, fontsize=FS, fontweight="semibold",
                    va="center", zorder=6)
        if detail:
            if n == 1:
                ax.text(x + PAD_X + GLYPH_W + text_width(fig, t) + 0.05, yy, detail,
                        fontsize=FS, va="center", zorder=6)
            else:
                ax.text(x + PAD_X + GLYPH_W, yy - LH + 0.015, detail, fontsize=FS - 0.3,
                        va="center", color=MUTED, zorder=6)
        yy -= n * LH


def overlaps(a, b, pad=0.045):
    return not (a[1] + pad <= b[0] or b[1] + pad <= a[0] or a[3] + pad <= b[2] or
                b[3] + pad <= a[2])


def pack(cards, lefts, base, gap=0.07, pad=0.05):
    """Stack cards given their left edges; None if some card would cover another's stem
    in both directions. A stem under a card forces that stem's card nearer the ribbon."""
    n = len(cards)
    spans = [(l, l + c[1]) for c, l in zip(cards, lefts)]
    below = [{j for j in range(n) if j != i and spans[i][0] - pad <= cards[j][0] <= spans[i][1] + pad}
             for i in range(n)]
    order, done = [], set()
    while len(order) < n:
        ready = [i for i in range(n) if i not in done and below[i] <= done]
        if not ready:
            return None
        i = min(ready, key=lambda k: cards[k][0])
        order.append(i)
        done.add(i)
    placed = {}
    for i in order:
        l, r = spans[i]
        h = cards[i][2]
        d0 = max([base] + [placed[j][1] + gap for j in below[i]])
        while True:
            clash = [k for k, (a0, a1) in placed.items()
                     if not (r + pad <= spans[k][0] or spans[k][1] + pad <= l)
                     and not (d0 + h + gap <= a0 or a1 + gap <= d0)]
            if not clash:
                break
            d0 = max(placed[k][1] for k in clash) + gap
        placed[i] = (d0, d0 + h)
    return [placed[i][0] for i in range(n)], max(v[1] for v in placed.values())


def place(cards, xmin, xmax, base):
    """Try left, right and centred anchors for every card; keep the shortest stack."""
    from itertools import product
    opts = []
    for xs, w, h in cards:
        o = []
        for l in (xs - 0.07, xs - w + 0.07, xs - w / 2):
            l = min(max(l, xmin), xmax - w)
            if l + 0.04 <= xs <= l + w - 0.04 and all(abs(l - q) > 1e-6 for q in o):
                o.append(l)
        opts.append(o)
    best = None
    for combo in product(*[range(len(o)) for o in opts]):
        lefts = [opts[i][k] for i, k in enumerate(combo)]
        res = pack(cards, lefts, base)
        if res is None:
            continue
        key = (round(res[1], 3), sum(combo))
        if best is None or key < best[0]:
            best = (key, lefts, res[0])
    return list(zip(best[1], best[2]))


def bracket_h(ax, x0, x1, y, label, up, color=MUTED):
    s = 1 if up else -1
    ax.plot([x0, x0, x1, x1], [y - s * 0.05, y, y, y - s * 0.05], color=color, lw=0.9)
    ax.text((x0 + x1) / 2, y + s * 0.05, label, ha="center", va="bottom" if up else "top",
            fontsize=8.2, color=INK, fontweight="semibold")


def legend(ax, x, y, size, width, stack=False):
    """Two rows: relation shapes, then evidence colours. Wraps within width."""
    fig = ax.figure
    rows = [
        ("Shape, against the earlier thesis:",
         [(RELATION[k], "#555", RELATION_NAMES[k]) for k in "secn"]),
        ("Colour, evidence level:",
         [("o", EVIDENCE[k][0], n) for k, n in [("peer", "peer-reviewed"), ("preprint", "preprint"),
                                                 ("vendor", "vendor"), ("customer", "customer"),
                                                 ("foundation", "consortium")]]),
    ]
    for title, items in rows:
        t = ax.text(x, y, title, va="center", fontsize=size - 0.3, color=MUTED)
        xx = x + text_width(fig, t) + 0.12
        if stack:
            xx, y = x, y - 0.19
        for mk, col, name in items:
            t = ax.text(xx + 0.13, y, name, va="center", fontsize=size)
            w = text_width(fig, t)
            if xx + 0.13 + w > x + width:
                xx, y = x, y - 0.2
                t.set_position((xx + 0.13, y))
            ax.plot(xx + 0.05, y, mk, ms=6.2 * (0.92 if mk in "sD" else 1), color=col,
                    mec="white", mew=0.5)
            xx += 0.13 + w + 0.17
        y -= 0.22
    t = ax.text(x + 0.33, y, "compares a team with one agent on the same model and task",
                va="center", fontsize=size)
    ax.add_patch(Rectangle((x, y - 0.07), 0.26, 0.14, fc=HIGHLIGHT, ec="none"))
    if stack:
        t.set_text("compares a team with one agent\non the same model and task")
        t.set_linespacing(1.1)
        t.set_y(y - 0.09)
        y -= 0.18
    return y - 0.22


def count_chip(ax, x, y, n, label, va):
    t = ax.text(x, y, f"{n} of 17 {label}", ha="right", va=va, fontsize=8.0, color=INK,
                fontweight="semibold", zorder=7,
                bbox=dict(boxstyle="round,pad=0.25,rounding_size=0.5", fc="white", ec=RULE,
                          lw=0.8))
    return t


def desktop():
    W = DESKTOP_W
    x0, x1 = 0.42, W - 0.06
    mw = (x1 - x0) / 6
    RIB = 0.12
    probe, pax = canvas(W, 4)
    bands = []
    for months in (range(0, 6), range(6, 12)):
        xm = (lambda ms: (lambda m: x0 + (m - ms[0] + 0.5) * mw))(months)
        lanes = {}
        for lane, data in (("r", RESEARCH), ("i", INDUSTRY)):
            cards = []
            for m in months:
                if m in data:
                    w, h, lines = card_size(probe, pax, data[m], mw - 0.06)
                    cards.append((xm(m), w, h, m, lines))
            pos = place([(c[0], c[1], c[2]) for c in cards], 0.42, W - 0.05, 0.2) if cards else []
            top = max([d0 + c[2] for c, (l, d0) in zip(cards, pos)] + [0.36])
            lanes[lane] = (cards, pos, top)
        bands.append((months, xm, lanes))
    legend_h = 0.78
    band_h = [b[2]["r"][2] + b[2]["i"][2] + 2 * RIB for b in bands]
    sep = 0.3
    H = 0.08 + band_h[0] + sep + band_h[1] + 0.12 + legend_h
    fig, ax = canvas(W, H)
    ytop = H - 0.08
    for bi, (months, xm, lanes) in enumerate(bands):
        top_r, top_i = lanes["r"][2], lanes["i"][2]
        yc = ytop - top_r - RIB
        for k, m in enumerate(months):
            ax.add_patch(Rectangle((x0 + k * mw, yc - RIB), mw, 2 * RIB,
                                   fc="#e4e7eb" if m % 2 == 0 else "#eef0f3", ec="none",
                                   zorder=2))
            yr = {0: " 2025", 1: " 2026", 6: " 2026"}.get(m, "")
            ax.text(xm(m), yc, MONTHS[m] + yr, ha="center", va="center", fontsize=7.8,
                    color=INK, zorder=3)
        for lane, sign in (("r", 1), ("i", -1)):
            cards, pos, top = lanes[lane]
            data = RESEARCH if lane == "r" else INDUSTRY
            for (xs, w, h, m, lines), (l, d0) in zip(cards, pos):
                near = yc + sign * (RIB + d0 - 0.2 + 0.08)
                ax.plot([xs, xs], [yc + sign * RIB, near], color="#8a929b", lw=0.8, zorder=1)
                ax.plot(xs, yc + sign * RIB, "o", ms=2.6, color="#8a929b", zorder=3)
                yb = near if sign > 0 else near - h
                draw_card(fig, ax, l, yb, w, h, data[m], lines)
            n = sum(len(data[m]) for m in months if m in data)
            ym = yc + sign * (RIB + top / 2)
            strong = n > 3
            ax.text(0.13, ym, "Research" if lane == "r" else "Industry", rotation=90,
                    ha="center", va="center", fontsize=9.2, fontweight="semibold",
                    color=INK if strong else MUTED)
            ax.text(0.3, ym, f"{n} of 17", rotation=90, ha="center", va="center",
                    fontsize=8.2, color=INK if strong else MUTED,
                    fontweight="semibold" if strong else "normal")
        ytop = yc - RIB - top_i - sep
    ax.plot([0.08, W - 0.06], [legend_h + 0.04, legend_h + 0.04], color=RULE, lw=0.6)
    legend(ax, 0.1, legend_h - 0.17, 7.8, W - 0.2)
    save(fig, "independence-timeline.png", DESKTOP_DPI)


def phone():
    W = PHONE_W
    RIBW = 0.34
    xc = W / 2
    margin = 0.2
    lane_w = xc - RIBW / 2 - 0.07 - margin
    probe, pax = canvas(W, 4)
    rows = []
    for m in range(12):
        r = RESEARCH.get(m, [])
        i = INDUSTRY.get(m, [])
        rs = card_size(probe, pax, r, lane_w) if r else None
        is_ = card_size(probe, pax, i, lane_w) if i else None
        h = max([0.26] + [s[1] for s in (rs, is_) if s])
        rows.append((m, r, rs, i, is_, h))
    gap = 0.07
    head = 0.36
    legend_h = 1.55
    body = sum(r[5] for r in rows) + gap * 13
    H = head + body + legend_h
    fig, ax = canvas(W, H)
    ax.text(xc - RIBW / 2 - 0.07, H - 0.17, "Research", ha="right", va="center", fontsize=9.6,
            fontweight="semibold")
    ax.text(xc + RIBW / 2 + 0.07, H - 0.17, "Industry", ha="left", va="center", fontsize=9.6,
            fontweight="semibold")
    y = H - head - gap
    spans = {}
    for k, (m, r, rs, i, is_, h) in enumerate(rows):
        top, bot = y + gap / 2, y - h - gap / 2
        ax.add_patch(Rectangle((xc - RIBW / 2, bot), RIBW, top - bot,
                               fc="#e4e7eb" if m % 2 == 0 else "#eef0f3", ec="none", zorder=2))
        ax.text(xc, y - h / 2, MONTHS[m], ha="center", va="center", fontsize=7.8, zorder=3)
        if m == 0:
            ax.text(xc, top + 0.02, "2025", ha="center", va="bottom", fontsize=6.8, color=MUTED)
        if r:
            w, hh, lines = rs
            draw_card(fig, ax, xc - RIBW / 2 - 0.07 - w, y - hh, w, hh, r, lines)
        if i:
            w, hh, lines = is_
            draw_card(fig, ax, xc + RIBW / 2 + 0.07, y - hh, w, hh, i, lines)
        spans[m] = (top, bot)
        y -= h + gap
    ax.text(xc, spans[1][0] - 0.005, "2026", ha="center", va="top", fontsize=6.2,
            color=MUTED, zorder=3)

    def vbracket(x, m0, m1, label, left):
        ya, yb = spans[m0][0] - 0.03, spans[m1][1] + 0.03
        s = 1 if left else -1
        ax.plot([x + s * 0.05, x, x, x + s * 0.05], [ya, ya, yb, yb], color=MUTED, lw=0.9)
        ax.text(x - s * 0.05, (ya + yb) / 2, label, rotation=90, ha="center", va="center",
                fontsize=7.6, fontweight="semibold")

    vbracket(0.14, 6, 11, "14 of 17 from June on", True)
    vbracket(W - 0.14, 0, 4, "15 of 17 by end of April", False)
    ax.plot([0.06, W - 0.06], [legend_h - 0.06, legend_h - 0.06], color=RULE, lw=0.6)
    legend(ax, 0.08, legend_h - 0.17, 7.6, W - 0.14, stack=True)
    save(fig, "independence-timeline-phone.png", PHONE_DPI)


if __name__ == "__main__":
    desktop()
    phone()
