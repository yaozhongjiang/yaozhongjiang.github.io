"""Figure 1: the trade. Two tests, four independences with what bought them and what
replaces them, where each ends up, and the price paid at every crossing."""
import math

from matplotlib.patches import FancyArrowPatch

from style import (ABSORBED_FILL, AXES, AXIS_NAMES, COST, COST_FILL, DESKTOP_DPI, DESKTOP_W,
                   DURABLE, DURABLE_DARK, DURABLE_FILL, EVIDENCE, INK, MAS, MUTED, PHONE_DPI,
                   PHONE_W, RULE, SINGLE, box, canvas, save, text_width)

# key, cases [(evidence, text)], instead
CARDS = [
    ("context", [("vendor", "Kimi swarm: “context sharding”"),
                 ("vendor", "Harvey: 80M tokens, 23.3 → 62.4%")],
     "Instead: a reset; the gap falls 17.8 → 3.5"),
    ("errors", [("preprint", "2 diverse agents ≥ 16 copies"),
                ("preprint", "mixed-model teams break the ceiling")],
     "Instead: resample; same-model debate ≤ placebo"),
    ("time", [("vendor", "Kimi swarm: 3–4.5× sooner"),
              ("vendor", "Cursor: about 1,000 commits an hour")],
     "Instead: parallel calls; fold-back ran 2× faster"),
    ("authority", [("foundation", "A2A: no access to each other’s state"),
                   ("vendor", "UCP: merchant stays merchant of record")],
     "Imposed: only the crossing is designed"),
]
FATE = {"context": "absorbed", "errors": "absorbed", "time": "durable", "authority": "durable"}


def arrow(ax, p0, p1, color="#9aa1a9", lw=1.1, ls="-", rad=0.0, z=2):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=9, color=color, lw=lw,
                                 ls=ls, shrinkA=0, shrinkB=0, zorder=z,
                                 connectionstyle=f"arc3,rad={rad}"))


def ev_dot(ax, x, y, ev, ms=4.8):
    ax.plot(x, y, "o", ms=ms, color=EVIDENCE[ev][0], zorder=6)


def axis_card(ax, x, y, w, h, key, cases, instead, tab_w, fs=8.0):
    col = AXES[key]
    box(ax, x, y, w, h, fc="white", ec=col, lw=1.4, r=0.05, z=3)
    box(ax, x, y, tab_w, h, fc=col, ec=col, lw=1.4, r=0.05, z=3)
    ax.text(x + tab_w / 2, y + h / 2, AXIS_NAMES[key], ha="center", va="center", fontsize=9.4,
            fontweight="bold", color="white" if key != "errors" else INK, zorder=5)
    tx = x + tab_w + 0.1
    lh = (h - 0.12) / 3
    yy = y + h - 0.06 - lh / 2
    for ev, t in cases:
        ev_dot(ax, tx + 0.03, yy, ev)
        ax.text(tx + 0.12, yy, t, va="center", fontsize=fs, zorder=5)
        yy -= lh
    ax.text(tx, yy, instead, va="center", fontsize=fs - 0.4, color=MUTED, zorder=5)


def gate(ax, x, y, w, h, num, title, lines, fs=7.9):
    box(ax, x, y, w, h, fc="#fafbfc", ec="#7d858e", lw=1.0, r=0.06, z=3)
    ax.plot(x + 0.17, y + h - 0.17, "o", ms=12, color=INK, zorder=5)
    ax.text(x + 0.17, y + h - 0.17, str(num), ha="center", va="center", fontsize=7.8,
            color="white", fontweight="bold", zorder=6)
    ax.text(x + 0.32, y + h - 0.17, title, va="center", fontsize=9.0, fontweight="semibold",
            zorder=5)
    yy = y + h - 0.42
    for kind, t in lines:
        color = {"text": INK, "win": DURABLE_DARK, "lose": COST}[kind]
        ax.text(x + 0.1, yy, t, va="center", fontsize=fs, color=color, zorder=5,
                fontweight="semibold" if kind != "text" else "normal")
        yy -= 0.17


GATES = [
    ("Sparse cut", [("text", "little has to cross"), ("text", "the split"),
                    ("win", "wins: separable search"), ("lose", "loses: coupled code")]),
    ("Checked", [("text", "an independent check,"), ("text", "an owner, and a merge"),
                 ("text", "rule that rewards it"), ("win", "e.g. tests and a judge")]),
]


def zone(ax, x, y, w, h, kind, title, lines, fs=7.8):
    if kind == "absorbed":
        box(ax, x, y, w, h, fc=ABSORBED_FILL, ec="#8f969e", lw=1.1, ls=(0, (4, 2.5)), r=0.07)
        tc = "#4d545c"
    else:
        box(ax, x, y, w, h, fc=DURABLE_FILL, ec=DURABLE, lw=1.4, r=0.07)
        tc = DURABLE_DARK
    nl = title.count("\n")
    ax.text(x + 0.1, y + h - 0.2 - nl * 0.08, title, va="center", fontsize=8.1,
            fontweight="bold", color=tc, zorder=5, linespacing=1.05)
    yy = y + h - 0.46 - nl * 0.17
    for ev, a, b in lines:
        ev_dot(ax, x + 0.13, yy, ev)
        ax.text(x + 0.23, yy, a, va="center", fontsize=fs, color=INK, zorder=5)
        ax.text(x + 0.23, yy - 0.18, b, va="center", fontsize=fs, color=INK, zorder=5)
        yy -= 0.44


ABSORBED_LINES = [("preprint", "gains shrank across", "one model generation"),
                  ("vendor", "vendors advise", "folding subagents back")]
DURABLE_LINES = [("vendor", "beyond one window:", "Harvey’s data rooms"),
                 ("foundation", "A2A v1.0, UCP,", "agent identity")]


def cost_cell(ax, x, y, w, h, kind):
    fig = ax.figure
    title = {"facts": "Facts lost", "checks": "Checks skipped", "spend": "Spend multiplied",
             "silence": "Failures unseen"}[kind]
    ev = {"facts": "peer", "checks": "preprint", "spend": "preprint", "silence": "preprint"}[kind]
    t = ax.text(x, y + h - 0.1, title, va="center", fontsize=8.6, fontweight="bold", color=COST,
                zorder=5)
    ev_dot(ax, x + text_width(fig, t) + 0.09, y + h - 0.1, ev)
    if kind == "facts":
        lab_w = 0.62
        bw = w - lab_w - 0.36
        for i, (lab, v, c) in enumerate([("one agent", 80.7, SINGLE), ("group", 30.1, MAS)]):
            yy = y + h - 0.36 - i * 0.22
            ax.text(x, yy, lab, va="center", fontsize=7.6, color=INK)
            ax.add_patch(_rect(x + lab_w, yy - 0.075, bw * v / 100, 0.15, c))
            ax.text(x + lab_w + bw * v / 100 + 0.04, yy, f"{v}", va="center", fontsize=7.8,
                    fontweight="semibold" if c == MAS else "normal")
        ax.text(x, y + 0.04, "% correct when facts are split", va="center", fontsize=7.0,
                color=MUTED)
    elif kind == "checks":
        ax.text(x, y + h - 0.44, "0", va="center", fontsize=21, fontweight="bold", color=COST)
        ax.text(x + 0.25, y + h - 0.36, "of 2,500+ runs had", va="center", fontsize=7.6)
        ax.text(x + 0.25, y + h - 0.52, "an agent check", va="center", fontsize=7.6)
        ax.text(x + 0.25, y + h - 0.68, "a peer’s facts unasked", va="center", fontsize=7.6)
    elif kind == "spend":
        ax0, ax1 = x + 0.08, x + w - 0.2
        L = lambda v: ax0 + (ax1 - ax0) * math.log10(v) / 1.0
        yy = y + h - 0.42
        ax.plot([ax0, ax1], [yy - 0.13, yy - 0.13], color="#3a3a3a", lw=0.7)
        for v, s in [(1, "1×"), (2, "2×"), (4, "4×"), (10, "10×")]:
            ax.plot([L(v)] * 2, [yy - 0.13, yy - 0.17], color="#3a3a3a", lw=0.7)
            ax.text(L(v), yy - 0.2, s, ha="center", va="top", fontsize=6.9, color=INK)
        ax.add_patch(_rect(L(1.27), yy - 0.07, L(10) - L(1.27), 0.14, "#e8a196"))
        ax.plot([L(1.27)], [yy], "o", ms=4.5, color=COST)
        ax.plot([L(10)], [yy], "|", ms=8, mew=2, color=COST)
        ax.text(L(1.27), yy + 0.17, "1.27×", ha="center", va="center", fontsize=7.4)
        ax.text(L(10), yy + 0.17, "up to 10×", ha="right", va="center", fontsize=7.4)
        ax.text(x, y + 0.04, "cost over one agent, five studies", va="center", fontsize=7.0,
                color=MUTED)
    elif kind == "silence":
        bw = w - 0.2
        yy = y + h - 0.4
        ax.add_patch(_rect(x, yy - 0.09, bw, 0.18, "white", ec=COST))
        ax.add_patch(_rect(x, yy - 0.09, bw * 0.51, 0.18, COST))
        ax.text(x + bw * 0.51 / 2, yy, "51%", ha="center", va="center", fontsize=7.8,
                color="white", fontweight="bold", zorder=6)
        ax.text(x, yy - 0.26, "of 150 compound-AI incidents", va="center", fontsize=7.6)
        ax.text(x, yy - 0.42, "degraded without an error", va="center", fontsize=7.6)


def _rect(x, y, w, h, fc, ec="none"):
    from matplotlib.patches import Rectangle
    return Rectangle((x, y), w, h, fc=fc, ec=ec, lw=0.9, zorder=4)


def cost_band(ax, x, y, w, h, cols, reserve=0.0):
    box(ax, x, y, w, h, fc=COST_FILL, ec="#d6604d", lw=1.2, r=0.07)
    ax.text(x + 0.12, y + h - 0.19, "The price of every crossing", va="center", fontsize=9.4,
            fontweight="bold", color=COST)
    fx = ax.text(x + w - 0.12, y + h - 0.19,
                 "Fixes: structured protocols · typed interfaces · provenance", ha="right",
                 va="center", fontsize=7.8, color=DURABLE_DARK, fontweight="semibold")
    kinds = ["facts", "checks", "spend", "silence"]
    rows = math.ceil(4 / cols)
    cw = (w - 0.24 - (cols - 1) * 0.18) / cols
    ch = (h - 0.42 - reserve - (rows - 1) * 0.1) / rows
    for i, k in enumerate(kinds):
        r, c = divmod(i, cols)
        cx = x + 0.12 + c * (cw + 0.18)
        cy = y + h - 0.38 - (r + 1) * ch - r * 0.1
        cost_cell(ax, cx, cy, cw, ch, k)
        if c:
            ax.plot([cx - 0.09] * 2, [cy + 0.02, cy + ch - 0.02], color="#efc2bb", lw=0.8)
    return fx


def legend(ax, x, y, fs=7.6):
    fig = ax.figure
    t = ax.text(x, y, "Dot colour, evidence level:", va="center", fontsize=fs - 0.2, color=MUTED)
    xx = x + text_width(fig, t) + 0.12
    for k, n in [("peer", "peer-reviewed"), ("preprint", "preprint"), ("vendor", "vendor"),
                 ("foundation", "consortium")]:
        t = ax.text(xx + 0.12, y, n, va="center", fontsize=fs)
        w = text_width(fig, t)
        if xx + 0.12 + w > fig.get_figwidth() - 0.04:
            xx, y = x, y - 0.19
            t.set_position((xx + 0.12, y))
        ev_dot(ax, xx + 0.04, y, k)
        xx += 0.12 + w + 0.16


def gates_with_bus(ax, gx, gw, g_top, gh, gap, bus_x, card_x, card_ys, ch, fs=7.9):
    gate(ax, gx, g_top - gh, gw, gh, 1, *GATES[0], fs=fs)
    gate(ax, gx, g_top - 2 * gh - gap, gw, gh, 2, *GATES[1], fs=fs)
    ax.text(gx + gw / 2, g_top - gh - gap / 2, "and", ha="center", va="center", fontsize=7.8,
            color=MUTED, fontweight="semibold")
    ys = [y + ch / 2 for y in card_ys]
    for gy in (g_top - gh / 2, g_top - 1.5 * gh - gap):
        ax.plot([gx + gw, bus_x], [gy, gy], color="#9aa1a9", lw=1.1, zorder=2)
    ax.plot([bus_x, bus_x], [min(ys + [g_top - 1.5 * gh - gap]), max(ys + [g_top - gh / 2])],
            color="#9aa1a9", lw=1.1, zorder=2)
    for y in ys:
        arrow(ax, (bus_x, y), (card_x - 0.03, y))


def imposed_note(ax, x, y, w, h, fs=7.4):
    col = AXES["authority"]
    box(ax, x, y, w, h, fc="#fbeef2", ec=col, lw=1.0, ls=(0, (3, 2)), r=0.06, z=3)
    ax.text(x + 0.1, y + h - 0.17, "No test applies", va="center", fontsize=fs + 0.6,
            fontweight="semibold", color=col, zorder=5)
    ax.text(x + 0.1, y + h - 0.36, "where owners differ:", va="center", fontsize=fs, zorder=5)
    ax.text(x + 0.1, y + h - 0.52, "the split is imposed", va="center", fontsize=fs, zorder=5)


def branches(ax, x, y_top, y_bot, x_max, items, fs=6.7):
    """Vertical dashed arrows from the absorbed zone down to the durable zone, each
    labelled on its right, laid out left to right so neither label nor line crosses."""
    fig = ax.figure
    ym = (y_top + y_bot) / 2
    for label in items:
        arrow(ax, (x, y_top), (x, y_bot), color=DURABLE, lw=1.1, ls=(0, (3, 2)))
        t = ax.text(x + 0.07, ym, label, fontsize=fs, color=DURABLE_DARK, va="center",
                    ha="left", linespacing=1.05, fontweight="semibold", zorder=4)
        x += 0.07 + text_width(fig, t) + 0.13
    assert x - 0.13 <= x_max + 1e-6, f"branch labels overflow by {x - 0.13 - x_max:.2f} in"


def desktop():
    W, H = DESKTOP_W, 5.42
    fig, ax = canvas(W, H)
    top = H - 0.06
    gx, gw = 0.06, 1.3
    cx, cw, ch, gap, tab = 1.56, 3.0, 0.74, 0.1, 0.68
    zx = cx + cw + 0.42
    zw = W - zx - 0.06
    for x, t in [(gx, "When a split pays"), (cx, "Four independences a split can give"),
                 (zx, "Where each ends up")]:
        ax.text(x, top - 0.12, t, fontsize=9.0, fontweight="bold", va="center")
    y_cards = [top - 0.3 - (i + 1) * ch - i * gap for i in range(4)]
    for (key, cases, inst), yc in zip(CARDS, y_cards):
        axis_card(ax, cx, yc, cw, ch, key, cases, inst, tab, fs=7.6)
    g_top = top - 0.3
    gh = (y_cards[0] + ch - y_cards[2] - 0.16) / 2
    gates_with_bus(ax, gx, gw, g_top, gh, 0.16, gx + gw + 0.13, cx, y_cards[:3], ch, fs=7.6)
    imposed_note(ax, gx, y_cards[3] + 0.04, gw, ch - 0.08)
    arrow(ax, (gx + gw + 0.02, y_cards[3] + ch / 2), (cx - 0.03, y_cards[3] + ch / 2),
          color=AXES["authority"], lw=1.1, ls=(0, (3, 2)))
    za_top, za_bot = y_cards[0] + ch, y_cards[1] + 0.22
    zone(ax, zx, za_bot, zw, za_top - za_bot, "absorbed", "Absorbed by\none controller",
         ABSORBED_LINES, fs=7.4)
    zd_top, zd_bot = y_cards[2] + 0.5, y_cards[3]
    zone(ax, zx, zd_bot, zw, zd_top - zd_bot, "durable", "Stays multi-agent", DURABLE_LINES,
         fs=7.4)
    for (key, _, _), yc in zip(CARDS, y_cards):
        yy = yc + ch / 2
        arrow(ax, (cx + cw + 0.03, yy), (zx - 0.03, yy),
              color=AXES[key] if key != "errors" else "#e8963f", lw=1.5)
    branches(ax, zx + 0.14, za_bot - 0.02, zd_top + 0.03, zx + zw - 0.06,
             ["context,\nbeyond one\nwindow", "errors, if\nmodels or\ninformation\ndiffer"])
    band_top = y_cards[3] - 0.16
    cost_band(ax, 0.06, 0.32, W - 0.12, band_top - 0.32, cols=4)
    legend(ax, 0.08, 0.14)
    save(fig, "independence-overview.png", DESKTOP_DPI)


def phone():
    W = PHONE_W
    gh, ch, gap, tab = 1.12, 0.8, 0.08, 0.72
    group_h = lambda n, lines: 0.36 + n * ch + (n - 1) * gap + 0.1 + len(lines) * 0.2 + 0.08
    band_h = 2.5
    H = 0.3 + gh + 0.34 + group_h(2, ABSORBED_LINES) + 0.44 + 0.1 + group_h(2, DURABLE_LINES) \
        + 0.24 + band_h + 0.5
    fig, ax = canvas(W, H)
    top = H - 0.04
    ax.text(0.04, top - 0.12, "When an optional split pays: both tests", fontsize=9.0,
            fontweight="bold", va="center")
    gw = (W - 0.08 - 0.12) / 2
    gate(ax, 0.04, top - 0.28 - gh, gw, gh, 1, *GATES[0], fs=7.6)
    gate(ax, 0.04 + gw + 0.12, top - 0.28 - gh, gw, gh, 2, *GATES[1], fs=7.6)
    y = top - 0.28 - gh - 0.06
    arrow(ax, (W / 2, y), (W / 2, y - 0.24))
    y -= 0.3

    def group(y, kind, title, keys, lines):
        h = group_h(len(keys), lines)
        zone(ax, 0.04, y - h, W - 0.08, h, kind, title, [])
        yy = y - 0.36
        for key in keys:
            k, cases, inst = next(c for c in CARDS if c[0] == key)
            axis_card(ax, 0.12, yy - ch, W - 0.24, ch, k, cases, inst, tab, fs=7.3)
            yy -= ch + gap
        yy -= 0.02
        for ev, a, b in lines:
            ev_dot(ax, 0.2, yy - 0.06, ev)
            ax.text(0.3, yy - 0.06, f"{a} {b}", va="center", fontsize=7.4)
            yy -= 0.2
        return y - h

    y = group(y, "absorbed", "Absorbed by one controller", ["context", "errors"],
              ABSORBED_LINES)
    for t in ("context stays multi-agent beyond one window",
              "errors do if models or information differ"):
        ax.plot([0.16, 0.36], [y - 0.13, y - 0.13], color=DURABLE, lw=1.1, ls=(0, (3, 2)))
        ax.text(0.42, y - 0.13, t, va="center", fontsize=7.1, color=DURABLE_DARK,
                fontweight="semibold")
        y -= 0.22
    y -= 0.1
    y = group(y, "durable", "Stays multi-agent", ["time", "authority"], DURABLE_LINES)
    ax.text(0.06, y - 0.13, "Authority takes no test: where owners differ, the split is imposed.",
            va="center", fontsize=7.0, color=AXES["authority"], fontweight="semibold")
    y -= 0.26
    fx = cost_band(ax, 0.04, y - band_h, W - 0.08, band_h, cols=2, reserve=0.24)
    fx.set_visible(False)
    ax.text(0.16, y - band_h + 0.13, "Fixes: structured protocols · typed interfaces · provenance",
            va="center", fontsize=7.1, color=DURABLE_DARK, fontweight="semibold")
    legend(ax, 0.06, y - band_h - 0.16, fs=7.1)
    save(fig, "independence-overview-phone.png", PHONE_DPI)


if __name__ == "__main__":
    desktop()
    phone()
