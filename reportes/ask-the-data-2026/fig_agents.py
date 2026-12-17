"""Draw the agent team of Ask the Data: coordinator, specialists and what they use.

Usage: python3 fig_agents.py [output.png]   (default: img/agents.png)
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
fig, ax = plt.subplots(figsize=(7.46, 2.8), dpi=300)
ax.set_xlim(0, 100); ax.set_ylim(0, 38); ax.axis("off")


def box(x0, y0, x1, y1, title, lines, dark=False):
    fc, tc = (GREEN, "white") if dark else ("white", TXT)
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.8",
                                fc=fc, ec=GREEN, lw=0.9, zorder=2))
    ax.text(x0 + 1.3, y1 - 1.5, title, fontsize=7.4, fontweight="bold", color=tc, va="top", zorder=3)
    ax.text(x0 + 1.3, y1 - 4.9, "\n".join(lines), fontsize=6.6, color=tc, va="top",
            linespacing=1.45, zorder=3)


def arrow(p, q):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="<|-|>", mutation_scale=7, lw=0.9, color=MUTED,
                                 zorder=4, shrinkA=0, shrinkB=0))


def group(x0, y0, x1, y1, title):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=1",
                                fc="#F4F4F3", ec="#8C8C8C", lw=0.8, ls=(0, (4, 3)), zorder=1))
    ax.text(x0 + 1.4, y1 - 1.2, title, fontsize=7.2, fontweight="bold", color=MUTED, va="top")


box(1, 23.5, 17, 34.5, "Researcher", ["Asks in plain language,", "confirms each step"])
box(1, 6.5, 17, 17.5, "Coordinator agent", ["Plans the work and", "delegates each part"], dark=True)
arrow((9, 23.5), (9, 17.5))

group(21, 1, 69.5, 37, "11 specialist subagents")
box(22.5, 18.5, 44.5, 32.5, "Plan and literature",
    ["Research planner", "Academic researcher", "PDF librarian"])
box(46, 18.5, 68, 32.5, "Analysis",
    ["Exploratory data analysis", "Diagnostic analytics", "Predictive analytics", "Data Voyager"])
box(22.5, 3, 44.5, 17, "Data", ["Dataverse explorer", "Data cleaning"])
box(46, 3, 68, 17, "Theories and report", ["Hypothesis generator", "Report writer"])
arrow((17, 12), (21, 12))

ax.text(74, 35.8, "What the specialists use", fontsize=7.2, fontweight="bold", color=MUTED, va="top")
box(74, 23, 99, 32.5, "12 skills", ["Written procedures with", "scripts and templates"])
box(74, 12, 99, 21.5, "4 MCP servers", ["Asta, AGROVOC,", "Crop Ontology, CIP Dataverse"])
box(74, 1, 99, 10.5, "Sandbox", ["Python, shell and Asta's", "command-line tool"])
for y in (27.7, 16.7, 5.7):
    arrow((69.5, y), (74, y))

fig.subplots_adjust(0, 0, 1, 1)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "img", "agents.png")
fig.savefig(OUT, dpi=300)
