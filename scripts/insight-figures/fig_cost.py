"""Figure 3: what a team's extra spend buys. All five studies are preprints."""
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from style import (ABSORBED_FILL, COST, COST_FILL, DESKTOP_DPI, DESKTOP_W, DURABLE_DARK,
                   DURABLE_FILL, EVIDENCE, INK, MAS, MAS_LIGHT, MUTED, PHONE_DPI, PHONE_W,
                   SINGLE, evidence_pill, inch_axes, pill, save)

TITLE_H = 0.48


def header(fig, x, y, w, h, letter, title, sub):
    W, H = fig.get_size_inches()
    fig.text(x / W, (y + h - 0.02) / H, f"({letter}) {title}", ha="left", va="top",
             fontsize=9.6, fontweight="semibold")
    fig.text(x / W, (y + h - 0.21) / H, sub, ha="left", va="top", fontsize=8.3, color=MUTED)
    hdr = inch_axes(fig, x, y + h - TITLE_H, w, TITLE_H)
    hdr.axis("off")
    return hdr


def panel_bench(fig, x, y, w, h, label_w):
    hdr = header(fig, x, y, w, h, "a", "Six workflows against one agent",
                 "BenchAgent, GPT-4.1, 10 benchmarks")
    evidence_pill(hdr, 1.0, 0.86, "preprint", transform=hdr.transAxes)
    ax = inch_axes(fig, x + label_w, y + 0.42, w - label_w - 0.08, h - TITLE_H - 0.48)
    ax.axvspan(-10.5, 0, color=COST_FILL, lw=0, zorder=0)
    ax.axvspan(0, 5.5, color=DURABLE_FILL, lw=0, zorder=0)
    ax.axvline(0, color=INK, lw=1.0, ls=(0, (3, 2)), zorder=1)
    ax.hlines(0, -8.76, -1.71, color=MAS_LIGHT, lw=9, zorder=2)
    ax.plot([3.05], [1], "o", ms=9, color=MAS, zorder=3)
    ax.text(3.75, 1, "+3.05", ha="left", va="center", fontsize=8.8, fontweight="semibold")
    ax.text(3.05, 0.55, "1.27× tokens", ha="center", va="top", fontsize=7.9, color=MUTED)
    ax.text(-8.76, -0.42, "−8.76", ha="center", va="top", fontsize=8.6)
    ax.text(-1.71, -0.42, "−1.71", ha="center", va="top", fontsize=8.6)
    ax.text(-10.3, 1.68, "worse", ha="left", va="center", fontsize=8.2, color=COST,
            fontweight="semibold")
    ax.text(5.3, 1.68, "better", ha="right", va="center", fontsize=8.2, color=DURABLE_DARK,
            fontweight="semibold")
    ax.set_yticks([1, 0], ["EvoAgent", "five others"])
    ax.set_ylim(-0.95, 1.95)
    ax.set_xlim(-10.5, 5.5)
    ax.set_xticks([-10, -5, 0, 5], ["−10", "−5", "0", "+5"])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("points against one agent", fontsize=8.3, color=MUTED, labelpad=3)


# (name, outcome text, unit, lo, hi, kind) where kind is point, range or bound.
ROWS = {
    "better": [
        ("BenchAgent EvoAgent", "+3.05 points", "tokens", 1.27, 1.27, "point"),
        ("Parallel coding", "+1 to 5 pp", "cost", 1.0, 3.8, "bound"),
    ],
    "no clear difference": [
        ("MA-Evolve", "p = 0.80", "calls", 1.8, 1.8, "point"),
        ("Financial review", "Δ accuracy ≤ 0.02", "tokens", 2.2, 2.4, "range"),
    ],
    "worse": [
        ("Generated teams", "below CoT + SC", "cost", 1.0, 10.0, "bound"),
    ],
}
BAND_FILL = {"better": DURABLE_FILL, "no clear difference": ABSORBED_FILL, "worse": COST_FILL}
BAND_TEXT = {"better": DURABLE_DARK, "no clear difference": MUTED, "worse": COST}


def panel_spend(fig, x, y, w, h, label_w, band_names):
    hdr = header(fig, x, y, w, h, "b", "What the extra spend bought",
                 "cost multiple in each study's own unit, against its reported gain")
    pill(hdr, 1.0, 0.86, "preprints", EVIDENCE["preprint"][0], transform=hdr.transAxes)
    ax = inch_axes(fig, x + label_w, y + 0.42, w - label_w - 0.08, h - TITLE_H - 0.5)
    ax.set_xscale("log")
    ax.set_xlim(0.9, 24)
    ax.spines["bottom"].set_bounds(1, 10)
    ax.minorticks_off()
    ax.set_xticks([1, 2, 4, 10], ["1×", "2×", "4×", "10×"])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("cost multiple over one agent (log scale)", fontsize=8.3, color=MUTED,
                  labelpad=3)
    ax.tick_params(axis="y", length=0)

    sub = 0.95
    y0 = 0.0
    ticks, ticklabels = [], []
    for band in ["worse", "no clear difference", "better"]:
        rows = ROWS[band]
        top = y0 + len(rows) * sub + 0.2
        ax.axhspan(y0, top, color=BAND_FILL[band], lw=0, zorder=0)
        ticks.append((y0 + top) / 2)
        ticklabels.append(band_names[band])
        for i, (name, out, unit, lo, hi, kind) in enumerate(reversed(rows)):
            yy = y0 + 0.2 + i * sub + 0.2
            if kind == "point":
                ax.plot([lo], [yy], "o", ms=7.5, color=MAS, zorder=3)
            elif kind == "range":
                ax.hlines(yy, lo, hi, color=MAS, lw=7, zorder=3)
            else:
                ax.hlines(yy, lo, hi, color=SINGLE, lw=1.6, zorder=2)
                ax.plot([hi], [yy], "|", ms=11, mew=2.6, color=MAS, zorder=3)
            t = ax.text(1.0, yy + 0.3, name, ha="left", va="bottom", fontsize=8.5,
                        fontweight="semibold")
            r = fig.canvas.get_renderer()
            bb = t.get_window_extent(r)
            xr = ax.transData.inverted().transform((bb.x1, bb.y0))[0]
            ax.text(xr * 1.04, yy + 0.3, out, ha="left", va="bottom", fontsize=8.5)
            ax.text(hi * (1.09 if kind != "point" else 1.13), yy, f"≤ {hi:g}× {unit}" if kind == "bound" else
                    (f"{lo:g}–{hi:g}× {unit}" if kind == "range" else f"{lo:g}× {unit}"),
                    ha="left", va="center", fontsize=7.9, color=MUTED)
        y0 = top
    ax.set_ylim(0, y0)
    ax.set_yticks(ticks, ticklabels)
    for lab, band in zip(ax.get_yticklabels(), ["worse", "no clear difference", "better"]):
        lab.set_color(BAND_TEXT[band])
        lab.set_fontweight("semibold")
    return ax


def legend(fig, y, labels=("reported multiple", "reported range", "upper bound only")):
    handles = [
        Line2D([], [], marker="o", ls="", ms=7, color=MAS),
        Line2D([], [], color=MAS, lw=6),
        Line2D([0, 1], [0, 0], color=SINGLE, lw=1.6, marker="|", ms=10, mew=2.4, mec=MAS,
               markevery=[1]),
    ]
    fig.legend(handles, list(labels),
               loc="center", bbox_to_anchor=(0.5, y / fig.get_figheight()), ncol=3,
               fontsize=8.3, handlelength=1.8, columnspacing=1.3)


def desktop():
    W, H = DESKTOP_W, 5.05
    fig = plt.figure(figsize=(W, H))
    bands = {"better": "better than\none agent", "no clear difference": "no clear\ndifference",
             "worse": "worse than\none agent"}
    panel_bench(fig, 0.06, 3.28, W - 0.1, 1.72, 1.05)
    panel_spend(fig, 0.06, 0.34, W - 0.1, 2.86, 1.05, bands)
    legend(fig, 0.13)
    save(fig, "independence-cost.png", DESKTOP_DPI)


def phone():
    W, H = PHONE_W, 5.5
    fig = plt.figure(figsize=(W, H))
    bands = {"better": "better", "no clear difference": "no clear\ndifference",
             "worse": "worse"}
    panel_bench(fig, 0.04, 3.68, W - 0.08, 1.78, 0.86)
    panel_spend(fig, 0.04, 0.42, W - 0.08, 3.18, 0.74, bands)
    legend(fig, 0.13, ("multiple", "range", "upper bound"))
    save(fig, "independence-cost-phone.png", PHONE_DPI)


if __name__ == "__main__":
    desktop()
    phone()
