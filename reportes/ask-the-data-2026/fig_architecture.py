"""Draw the cloud architecture diagram of Ask the Data (web version).

Usage: python3 fig_architecture.py [output.png]   (default: img/architecture.png)
Needs matplotlib.
"""
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

GREEN, GREY, TXT = "#033529", "#E2E0DF", "#1A1A1A"
plt.rcParams["font.family"] = ["Liberation Sans", "DejaVu Sans"]
fig, ax = plt.subplots(figsize=(7.46, 2.98), dpi=300)
ax.set_xlim(0, 100); ax.set_ylim(0, 40); ax.axis("off")


def box(x0, y0, x1, y1, title, lines, dark=False, cols=None):
    fc, ec, tc = (GREEN, GREEN, "white") if dark else ("white", GREEN, TXT)
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.8",
                                fc=fc, ec=ec, lw=0.9, zorder=2))
    ax.text(x0 + 1.4, y1 - 1.6, title, fontsize=7.6, fontweight="bold", color=tc, va="top", zorder=3)
    if cols:
        for k, col in enumerate(cols):
            ax.text(x0 + 1.4 + k * (x1 - x0) / len(cols), y1 - 5.0, "\n".join(col), fontsize=6.6,
                    color=tc, va="top", linespacing=1.45, zorder=3)
    else:
        ax.text(x0 + 1.4, y1 - 5.0, "\n".join(lines), fontsize=6.6, color=tc, va="top",
                linespacing=1.45, zorder=3)


def arrow(p, q, label=None, lp=None, both=False):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="<|-|>" if both else "-|>", mutation_scale=7,
                                 lw=0.9, color="#4D4D4D", zorder=4, shrinkA=0, shrinkB=0))
    if label:
        x, y = lp or ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 1.2)
        ax.text(x, y, label, fontsize=5.9, color="#4D4D4D", ha="center", va="bottom", zorder=5,
                bbox=dict(fc="white", ec="none", pad=0.6))


# LangSmith group
ax.add_patch(FancyBboxPatch((23, 1), 48.5, 38, boxstyle="round,pad=0,rounding_size=1",
                            fc="#F4F4F3", ec="#8C8C8C", lw=0.8, ls=(0, (4, 3)), zorder=1))
ax.text(24.5, 37.9, "LangSmith (managed service)", fontsize=7.2, fontweight="bold",
        color="#4D4D4D", va="top")

box(1, 21, 19, 34, "Web client", ["React app, static files", "on Amazon S3 and", "CloudFront"])
box(1, 3.5, 19, 16.5, "WorkOS", ["Sign-in for cgiar.org", "accounts (AuthKit),", "vault for model keys"])
box(25, 20, 69.5, 34.5, "Agent server (LangSmith Deployment)", None, dark=True,
    cols=[["Coordinator agent", "11 specialist subagents", "Approval before key steps"],
          ["12 skills, memory, projects", "Conversation state", "File, upload and report routes"]])
box(25, 3.5, 46, 14.5, "Tracing and Studio", ["Every run recorded,", "tagged by researcher"], dark=True)
box(48.5, 3.5, 69.5, 14.5, "Sandbox", ["One per conversation", "Python, shell, Asta CLI"], dark=True)
box(76, 25.5, 99, 36, "MCP servers", ["Asta, AGROVOC,", "Crop Ontology, CIP Dataverse"])
box(76, 14.2, 99, 24.2, "Model providers", ["OpenAI, Anthropic, Google,", "Mistral (researcher's own key)"])
box(76, 3, 99, 13, "Ai2 Asta services", ["Paper Finder, Theorizer,", "DataVoyager (hosted jobs)"])

arrow((19, 28), (25, 28), both=True)
arrow((10, 21), (10, 16.5), "sign-in", lp=(13.6, 18.1))
arrow((25, 20.6), (19, 15.2))
arrow((35.5, 20), (35.5, 14.5), "traces", lp=(39.3, 16.6))
arrow((59, 20), (59, 14.5), "code, files", lp=(64, 16.6), both=True)
arrow((69.5, 31), (76, 31), both=True)
arrow((69.5, 22.5), (76, 20.5), both=True)
arrow((69.5, 8), (76, 8), both=True)
fig.subplots_adjust(0, 0, 1, 1)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "img", "architecture.png")
fig.savefig(OUT, dpi=300)
