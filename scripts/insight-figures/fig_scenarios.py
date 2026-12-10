"""Figure 5: nine scenarios placed on the four independences.

Marks are a qualitative reading of the survey's scenario table, not measurements.
"""
from matplotlib.patches import Rectangle

from style import (ABSORBED_FILL, AXES, AXES_TEXT, AXIS_NAMES, DESKTOP_DPI, DESKTOP_W,
                   DURABLE_DARK, DURABLE_FILL, EVIDENCE, INK, MUTED, PHONE_DPI, PHONE_W, RULE,
                   canvas, save, text_width)

ORDER = ["context", "errors", "time", "authority"]
# name, marks (2 main, 1 partial), evidence text, evidence level, verdict, verdict kind
ROWS = [
    ("A. Wide search and research", [2, 0, 2, 0], "resetting agent within 3.5 points",
     "vendor", "partly: time lasts", "partly"),
    ("B. Long-horizon software", [0, 0, 2, 0], "strong tests; no matched baseline",
     "vendor", "durable for time;\nneeds an owner", "durable"),
    ("C. Generate, then verify", [0, 2, 0, 0], "same-model debate ≤ placebo", "preprint",
     "if models or\ninformation differ", "cond"),
    ("D. Enterprise front door", [0, 0, 0, 1], "one loop often better and faster", "vendor",
     "mostly absorbed", "absorbed"),
    ("E. Cross-owner transactions", [0, 0, 0, 2], "no substitute: owners impose it",
     "foundation", "durable", "durable"),
    ("F. High-stakes operations", [0, 2, 0, 2], "compared only with the old process",
     "customer", "durable (authority);\nerrors untested", "durable"),
    ("G. Clinical decision support", [1, 1, 0, 0], "one agent scores higher AUC", "peer",
     "batches only", "absorbed"),
    ("H. Scientific discovery", [1, 0, 2, 0], "no one-agent control; synthesis 57.9%",
     "vendor", "partly: time lasts", "partly"),
    ("I. Agent societies, markets", [0, 0, 0, 0], "no emergent collaboration", "preprint",
     "no shared goal", "none"),
]
VERDICT_STYLE = {
    "durable": (DURABLE_DARK, "semibold"),
    "partly": (DURABLE_DARK, "normal"),
    "cond": (INK, "normal"),
    "absorbed": (MUTED, "normal"),
    "none": (MUTED, "normal"),
}


def mark(ax, x, y, level, color, ms):
    if level == 2:
        ax.plot(x, y, "o", ms=ms, color=color, mec=color, zorder=4)
    elif level == 1:
        ax.plot(x, y, "o", ms=ms, color=color, fillstyle="left", markerfacecoloralt="white",
                mec=color, mew=1.4, zorder=4)


def ev_line(ax, x, y, text, level, size):
    ax.plot(x + 0.045, y, "o", ms=4.6, color=EVIDENCE[level][0], zorder=4)
    ax.text(x + 0.12, y, text, ha="left", va="center", fontsize=size, color=MUTED)


def bands(ax, x0, dx, top, bottom):
    ax.add_patch(Rectangle((x0 - dx / 2, bottom), 2 * dx, top - bottom, fc=ABSORBED_FILL,
                           ec="none", zorder=0))
    ax.add_patch(Rectangle((x0 + 1.5 * dx, bottom), 2 * dx, top - bottom, fc=DURABLE_FILL,
                           ec="none", zorder=0))


def legend(ax, x, y, size, two_rows):
    fig = ax.figure
    mark(ax, x + 0.07, y, 2, "#555", 9)
    t = ax.text(x + 0.2, y, "main need", va="center", fontsize=size)
    x2 = x + 0.2 + text_width(fig, t) + 0.22
    mark(ax, x2 + 0.07, y, 1, "#555", 9)
    t = ax.text(x2 + 0.2, y, "partial need", va="center", fontsize=size)
    if two_rows:
        xx, y = x, y - 0.25
    else:
        xx = x2 + 0.2 + text_width(fig, t) + 0.4
    for key in ["peer", "preprint", "vendor", "customer", "foundation"]:
        color, name = EVIDENCE[key]
        name = {"foundation": "consortium", "customer": "customer"}.get(key, name)
        t = ax.text(xx + 0.11, y, name, va="center", fontsize=size - 0.3, color=MUTED)
        w = text_width(fig, t)
        if xx + 0.11 + w > fig.get_figwidth() - 0.04:
            xx, y = x, y - 0.22
            t.set_position((xx + 0.11, y))
        ax.plot(xx + 0.04, y, "o", ms=5, color=color)
        xx += 0.11 + w + 0.15


def desktop():
    W, H = DESKTOP_W, 5.55
    fig, ax = canvas(W, H)
    x_name, x_ax0, dx, x_ver = 0.06, 3.0, 0.5, 4.95
    head_y, rule_y = H - 0.5, H - 0.68
    row_h = 0.49
    bottom = rule_y - len(ROWS) * row_h
    bands(ax, x_ax0, dx, H - 0.06, bottom)
    ax.text(x_ax0 + dx / 2, H - 0.2, "one controller\ncan make it", ha="center", va="center",
            fontsize=7.8, color=MUTED, linespacing=1.1)
    ax.text(x_ax0 + 2.5 * dx, H - 0.2, "needs a\nsplit", ha="center", va="center",
            fontsize=7.8, color=DURABLE_DARK, linespacing=1.1)
    for j, k in enumerate(ORDER):
        ax.text(x_ax0 + j * dx, head_y, AXIS_NAMES[k], ha="center", va="center", fontsize=8.2,
                color=AXES_TEXT[k], fontweight="semibold")
    ax.text(x_name, head_y, "Scenario, and its key evidence", ha="left",
            va="center", fontsize=8.6, fontweight="semibold")
    ax.text(x_ver, head_y, "Verdict", ha="left", va="center", fontsize=8.6,
            fontweight="semibold")
    ax.plot([x_name, W - 0.06], [rule_y, rule_y], color=INK, lw=1.0)
    for i, (name, marks, ev, lvl, verdict, kind) in enumerate(ROWS):
        yc = rule_y - (i + 0.5) * row_h
        if i:
            ax.plot([x_name, W - 0.06], [yc + row_h / 2] * 2, color=RULE, lw=0.5, zorder=1)
        ax.text(x_name, yc + 0.09, name, ha="left", va="center", fontsize=8.9,
                fontweight="semibold")
        ev_line(ax, x_name + 0.12, yc - 0.11, ev, lvl, 8.0)
        for j, k in enumerate(ORDER):
            mark(ax, x_ax0 + j * dx, yc, marks[j], AXES[k], 13)
        color, weight = VERDICT_STYLE[kind]
        ax.text(x_ver, yc, verdict, ha="left", va="center", fontsize=8.8 if "\n" not in verdict
                else 8.2, color=color, fontweight=weight, linespacing=1.1)
    ax.plot([x_name, W - 0.06], [bottom, bottom], color=INK, lw=1.0)
    legend(ax, x_name, bottom - 0.25, 8.0, two_rows=False)
    save(fig, "independence-scenarios.png", DESKTOP_DPI)


def phone():
    W, H = PHONE_W, 7.3
    fig, ax = canvas(W, H)
    x_name, x_ax0, dx = 0.04, 2.66, 0.3
    head_y, rule_y = H - 0.75, H - 0.98
    row_h = 0.62
    bottom = rule_y - len(ROWS) * row_h
    bands(ax, x_ax0, dx, H - 0.04, bottom)
    ax.text(x_ax0 + dx / 2, H - 0.14, "absorbable", ha="center", va="center",
            fontsize=7.2, color=MUTED)
    ax.text(x_ax0 + 2.5 * dx, H - 0.14, "durable", ha="center", va="center",
            fontsize=7.2, color=DURABLE_DARK, fontweight="semibold")
    for j, k in enumerate(ORDER):
        ax.text(x_ax0 + j * dx, rule_y + 0.06, AXIS_NAMES[k], ha="center", va="bottom",
                rotation=90, fontsize=8.0, color=AXES_TEXT[k], fontweight="semibold")
    ax.text(x_name, rule_y + 0.1, "Scenario, key evidence,\nverdict", ha="left", va="bottom",
            fontsize=8.4, fontweight="semibold", linespacing=1.15)
    ax.plot([x_name, W - 0.04], [rule_y, rule_y], color=INK, lw=1.0)
    for i, (name, marks, ev, lvl, verdict, kind) in enumerate(ROWS):
        yc = rule_y - (i + 0.5) * row_h
        if i:
            ax.plot([x_name, W - 0.04], [yc + row_h / 2] * 2, color=RULE, lw=0.5, zorder=1)
        ax.text(x_name, yc + 0.17, name, ha="left", va="center", fontsize=8.4,
                fontweight="semibold")
        ev_line(ax, x_name + 0.04, yc, ev, lvl, 7.4)
        color, weight = VERDICT_STYLE[kind]
        ax.text(x_name + 0.16, yc - 0.17, verdict.replace("\n", " "), ha="left", va="center", fontsize=8.0,
                color=color, fontweight=weight)
        for j, k in enumerate(ORDER):
            mark(ax, x_ax0 + j * dx, yc, marks[j], AXES[k], 11)
    ax.plot([x_name, W - 0.04], [bottom, bottom], color=INK, lw=1.0)
    legend(ax, x_name, bottom - 0.22, 7.6, two_rows=True)
    save(fig, "independence-scenarios-phone.png", PHONE_DPI)


if __name__ == "__main__":
    desktop()
    phone()
