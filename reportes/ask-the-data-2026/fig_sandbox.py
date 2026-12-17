"""Draw the life cycle of a sandbox in Ask the Data.

Usage: python3 fig_sandbox.py [output.png]   (default: img/sandbox.png)
Needs matplotlib.
"""
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

GREEN, TXT, MUTED = "#033529", "#1A1A1A", "#4D4D4D"
plt.rcParams["font.family"] = ["Liberation Sans", "DejaVu Sans"]
fig, ax = plt.subplots(figsize=(7.46, 1.25), dpi=300)
ax.set_xlim(0, 100); ax.set_ylim(0, 17); ax.axis("off")

steps = [
    ("Conversation starts", ["No sandbox yet"], False),
    ("First code request", ["Sandbox created from a", "prepared image in", "about 5 seconds"], False),
    ("Running", ["Python and shell,", "uploads up to 50 MB,", "5 minutes per command"], True),
    ("10 minutes idle", ["Sandbox stops"], False),
    ("14 days later", ["Sandbox deleted; files", "not downloaded are lost"], False),
]
GAP = 3.6
w = (100 - 1 - GAP * (len(steps) - 1)) / len(steps)
for k, (title, lines, dark) in enumerate(steps):
    x0 = 0.5 + k * (w + GAP)
    fc, tc = (GREEN, "white") if dark else ("white", TXT)
    ax.add_patch(FancyBboxPatch((x0, 1), w, 15, boxstyle="round,pad=0,rounding_size=0.8",
                                fc=fc, ec=GREEN, lw=0.9, zorder=2))
    ax.text(x0 + 1.1, 14.4, title, fontsize=7.2, fontweight="bold", color=tc, va="top", zorder=3)
    ax.text(x0 + 1.1, 10.9, "\n".join(lines), fontsize=6.4, color=tc, va="top", linespacing=1.45,
            zorder=3)
    if k:
        ax.add_patch(FancyArrowPatch((x0 - GAP + 0.3, 8.5), (x0 - 0.3, 8.5), arrowstyle="-|>",
                                     mutation_scale=7, lw=0.9, color=MUTED, zorder=4,
                                     shrinkA=0, shrinkB=0))

fig.subplots_adjust(0, 0, 1, 1)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "img", "sandbox.png")
fig.savefig(OUT, dpi=300)
