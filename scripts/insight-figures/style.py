"""Shared style for the figures in the 'What one context cannot give' insight.

Colours follow the survey's charts: evidence level by colour, the four
independences by their own colours, one agent grey and multi-agent blue.
Desktop figures are 6.6 in wide and phone variants 3.7 in, so type renders
at about the same CSS size in the 631 px and 345 px prose columns.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "images" / "insights"

for f in Path("/usr/share/fonts/truetype/macos").glob("Inter-*.ttf"):
    font_manager.fontManager.addfont(str(f))

INK = "#1f1f1f"
MUTED = "#5b6470"
RULE = "#c9ced4"
PANE = "#f4f5f7"

EVIDENCE = {
    "peer": ("#1b7837", "peer-reviewed"),
    "preprint": ("#2166ac", "preprint"),
    "company": ("#762a83", "company research"),
    "vendor": ("#d6604d", "vendor-reported"),
    "customer": ("#f4a582", "customer or partner"),
    "foundation": ("#bf812d", "foundation or consortium"),
}

AXES = {
    "context": "#4393c3",
    "errors": "#fdae61",
    "time": "#1a9850",
    "authority": "#9e0142",
}
# The errors orange is too light for text on white; same hue, darker.
AXES_TEXT = {**AXES, "errors": "#d9771c"}
AXIS_NAMES = {
    "context": "Context",
    "errors": "Errors",
    "time": "Time",
    "authority": "Authority",
}

SINGLE = "#8c8c8c"
SINGLE_LIGHT = "#c7c7c7"
MAS = "#2166ac"
MAS_LIGHT = "#92b9dc"
DURABLE = "#1a9850"
DURABLE_DARK = "#17703a"
DURABLE_FILL = "#e8f4ec"
ABSORBED_FILL = "#f0f0f0"
COST = "#b2182b"
COST_FILL = "#fdecea"

RELATION = {"s": "o", "e": "^", "c": "s", "n": "D"}
RELATION_NAMES = {
    "s": "supports",
    "e": "extends",
    "c": "challenges",
    "n": "neutral",
}

DESKTOP_W = 6.6
PHONE_W = 3.7
DESKTOP_DPI = 330
PHONE_DPI = 560

plt.rcParams.update(
    {
        "font.family": "Inter",
        "font.size": 9,
        "text.color": INK,
        "axes.edgecolor": "#3a3a3a",
        "axes.labelcolor": INK,
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": "#3a3a3a",
        "ytick.color": "#3a3a3a",
        "xtick.labelcolor": INK,
        "ytick.labelcolor": INK,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 9,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "xtick.major.size": 3,
        "ytick.major.size": 0,
        "axes.unicode_minus": True,
        "hatch.linewidth": 1.1,
        "legend.frameon": False,
    }
)


def canvas(w, h):
    """A figure whose single axes uses inches as data units, origin bottom left."""
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def inch_axes(fig, x, y, w, h):
    """Add axes at a position given in inches from the bottom left."""
    W, H = fig.get_size_inches()
    return fig.add_axes([x / W, y / H, w / W, h / H])


def box(ax, x, y, w, h, fc="white", ec=RULE, lw=0.9, r=0.06, ls="-", z=1, **kw):
    p = FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
        fc=fc, ec=ec, lw=lw, ls=ls, zorder=z, **kw,
    )
    ax.add_patch(p)
    return p


def pill(ax, x, y, text, color, ha="right", va="center", size=7.6, transform=None, z=6):
    """An evidence tag: white text on the evidence colour."""
    return ax.text(
        x, y, text, ha=ha, va=va, fontsize=size, color="white", fontweight="semibold",
        transform=transform or ax.transData, zorder=z,
        bbox=dict(boxstyle="round,pad=0.28,rounding_size=0.55", fc=color, ec="none"),
    )


def evidence_pill(ax, x, y, key, **kw):
    color, name = EVIDENCE[key]
    return pill(ax, x, y, name, color, **kw)


def text_width(fig, t):
    r = fig.canvas.get_renderer()
    return t.get_window_extent(r).width / fig.dpi


def save(fig, name, dpi):
    path = OUT / name
    fig.savefig(path, dpi=dpi, facecolor="white")
    plt.close(fig)
    print(path)
    return path
