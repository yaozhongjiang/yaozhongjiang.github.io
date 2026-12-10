"""Figure 2: matched comparisons. Every number is the source's own; ranges stay ranges."""
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

from style import (DESKTOP_DPI, DESKTOP_W, INK, MAS, MUTED, PHONE_DPI, PHONE_W, SINGLE,
                   SINGLE_LIGHT, evidence_pill, inch_axes, save)

TITLE_H = 0.46
LABEL_W = 1.16


def frame(fig, x, y, w, h, letter, title, sub, evidence, xlabel_h=0.42):
    fig.text(x / fig.get_figwidth(), (y + h - 0.02) / fig.get_figheight(), f"({letter}) {title}",
             ha="left", va="top", fontsize=9.6, fontweight="semibold")
    fig.text(x / fig.get_figwidth(), (y + h - 0.21) / fig.get_figheight(), sub,
             ha="left", va="top", fontsize=8.3, color=MUTED)
    hdr = inch_axes(fig, x, y + h - TITLE_H, w, TITLE_H)
    hdr.axis("off")
    evidence_pill(hdr, 1.0, 0.86, evidence, transform=hdr.transAxes)
    ax = inch_axes(fig, x + LABEL_W, y + xlabel_h, w - LABEL_W - 0.05, h - TITLE_H - xlabel_h - 0.06)
    ax.spines["left"].set_visible(False)
    return ax


def bars(ax, labels, values, colors, xmax, hatch=None, fmt="{:.1f}"):
    n = len(values)
    ys = list(range(n))[::-1]
    texts = []
    for i, (yv, v, c) in enumerate(zip(ys, values, colors)):
        h = hatch[i] if hatch else None
        ax.barh(yv, v, height=0.62, color=c if not h else "white", edgecolor=c,
                hatch=h, lw=1.2 if h else 0)
        texts.append(ax.text(v + xmax * 0.018, yv, fmt.format(v), va="center", ha="left",
                             fontsize=8.8, fontweight="semibold" if c == MAS else "normal"))
    ax.set_yticks(ys, labels)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlim(0, xmax)
    ax.tick_params(axis="y", pad=4)
    return ys, texts


def right_edge(ax, texts):
    """Rightmost data x of the given text artists."""
    r = ax.figure.canvas.get_renderer()
    inv = ax.transData.inverted()
    return max(inv.transform((t.get_window_extent(r).x1, 0))[0] for t in texts)


def bracket(ax, ya, yb, clear, label, gap=0.07, tick=0.05):
    """A bracket between rows ya and yb, placed right of every artist in `clear`."""
    r = ax.figure.canvas.get_renderer()
    inv = ax.transData.inverted()
    px = ax.figure.dpi
    x0 = right_edge(ax, clear)
    to_data = lambda inches: inv.transform((inches * px, 0))[0] - inv.transform((0, 0))[0]
    xb = x0 + to_data(gap + tick)
    t = to_data(tick)
    ax.plot([xb - t, xb, xb, xb - t], [ya, ya, yb, yb], color=INK, lw=0.8,
            solid_capstyle="butt", clip_on=False)
    return ax.text(xb + to_data(0.05), (ya + yb) / 2, label, va="center", fontsize=8.4)


def panel_triage(fig, x, y, w, h):
    ax = frame(fig, x, y, w, h, "a", "Emergency triage", "SMARTriage, pre-locked protocol", "peer")
    ax.hlines([1, 0], 0.75, [0.822, 0.794], color=["#d9d9d9", "#c5d8ea"], lw=1.4, zorder=1)
    ax.hlines(1, 0.821, 0.823, color=SINGLE, lw=9, zorder=2)
    ax.plot([0.794], [0], "o", ms=9, color=MAS, zorder=3)
    ax.text(0.8268, 1, "0.821–0.823", va="center", fontsize=8.8)
    ax.text(0.8005, 0, "0.794", va="center", fontsize=8.8, fontweight="semibold")
    ax.set_yticks([1, 0], ["one agent", "multi-agent"])
    ax.set_ylim(-0.6, 1.6)
    ax.set_xlim(0.75, 0.872)
    ax.spines["bottom"].set_bounds(0.75, 0.85)
    ax.set_xticks([0.75, 0.80, 0.85], ["0.75", "0.80", "0.85"])
    ax.set_xlabel("AUC; the axis starts at 0.75", fontsize=8.3, color=MUTED, labelpad=3)


def panel_evolve(fig, x, y, w, h):
    ax = frame(fig, x, y, w, h, "b", "Equal inference cost",
               "MA-Evolve, ALFWorld; the team makes 1.8× the calls", "preprint")
    ys, lab = bars(ax, ["before evolution", "one agent, evolved", "team, evolved"],
                   [0.657, 0.754, 0.769], [SINGLE_LIGHT, SINGLE, MAS], 1.62, fmt="{:.3f}")
    bracket(ax, ys[1], ys[2], lab[1:], "p = 0.80")
    ax.set_xticks([0, 0.5, 1.0], ["0", "0.5", "1"])
    ax.spines["bottom"].set_bounds(0, 1)
    ax.set_xlabel("success rate", fontsize=8.3, color=MUTED, labelpad=3)


def panel_browse(fig, x, y, w, h):
    ax = frame(fig, x, y, w, h, "c", "Wide search, same model",
               "Kimi K2.5, BrowseComp; the swarm is 3–4.5× sooner", "vendor")
    ys, lab = bars(ax, ["one agent", "one agent,\ndiscard-all", "agent swarm"],
                   [60.6, 74.9, 78.4], [SINGLE, SINGLE, MAS], 152, hatch=[None, "////", None])
    inner = bracket(ax, ys[1], ys[2], lab[1:], "+3.5")
    bracket(ax, ys[0], ys[2], lab + [inner], "+17.8", gap=0.05)
    ax.set_xticks([0, 50, 100])
    ax.spines["bottom"].set_bounds(0, 100)
    ax.set_xlabel("percent correct", fontsize=8.3, color=MUTED, labelpad=3)


def panel_hidden(fig, x, y, w, h):
    ax = frame(fig, x, y, w, h, "d", "Facts split across a group",
               "HiddenBench, 15 models; larger groups do worse", "peer")
    ys, lab = bars(ax, ["one agent,\nall facts", "group,\nfacts split"], [80.7, 30.1],
                   [SINGLE, MAS], 152)
    bracket(ax, ys[0], ys[1], lab, "−50.6")
    ax.set_xticks([0, 50, 100])
    ax.spines["bottom"].set_bounds(0, 100)
    ax.set_xlabel("percent correct", fontsize=8.3, color=MUTED, labelpad=3)


def legend(fig, y, ncol, short=False):
    handles = [Patch(fc=SINGLE, ec=SINGLE), Patch(fc="white", ec=SINGLE, hatch="////"),
               Patch(fc=MAS, ec=MAS)]
    labels = ["one agent", "discard-all" if short else "one agent, discard-all context",
              "multi-agent"]
    fig.legend(handles, labels, loc="center", bbox_to_anchor=(0.5, y / fig.get_figheight()),
               ncol=ncol, fontsize=8.5, handlelength=1.4, handleheight=1.0, columnspacing=1.4)


PANELS = [panel_triage, panel_evolve, panel_browse, panel_hidden]


def desktop():
    W, H = DESKTOP_W, 4.85
    fig = plt.figure(figsize=(W, H))
    pw, ph, gx = 3.08, 2.05, 0.34
    pos = [(0.06, 2.45), (0.06 + pw + gx, 2.45), (0.06, 0.12), (0.06 + pw + gx, 0.12)]
    for f, (px, py) in zip(PANELS, pos):
        f(fig, px, py, pw, ph)
    legend(fig, H - 0.17, 3)
    save(fig, "independence-matched.png", DESKTOP_DPI)


def phone():
    W, H = PHONE_W, 9.2
    fig = plt.figure(figsize=(W, H))
    ph = 2.0
    for i, f in enumerate(PANELS):
        f(fig, 0.04, H - 0.48 - (i + 1) * ph - i * 0.18, W - 0.1, ph)
    legend(fig, H - 0.2, 3, short=True)
    save(fig, "independence-matched-phone.png", PHONE_DPI)


if __name__ == "__main__":
    desktop()
    phone()
