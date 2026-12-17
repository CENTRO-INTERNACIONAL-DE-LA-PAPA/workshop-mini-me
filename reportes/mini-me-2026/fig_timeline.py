"""Draw the timeline of the three generations of Mini-Me in 2026.

Usage: python3 fig_timeline.py [output.png]   (default: img/timeline.png)
Needs matplotlib.
"""
import os
import sys
from datetime import date
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

GREEN, GREY, TXT = "#033529", "#8C8C8C", "#1A1A1A"
plt.rcParams["font.family"] = ["Liberation Sans", "DejaVu Sans"]
fig, ax = plt.subplots(figsize=(7.46, 1.7), dpi=300)

rows = [
    ("Ask the Data (web)", "Managed cloud services", date(2026, 5, 8), date(2026, 11, 25),
     [(date(2026, 5, 15), "Cloud sandboxes"), (date(2026, 7, 30), "Decision to go local")]),
    ("Mini-Me Desktop v1", "Rust and GPUI", date(2026, 7, 29), date(2026, 11, 24),
     [(date(2026, 8, 21), "First public release"), (date(2026, 11, 24), "Workshop, 33 CIP staff")]),
    ("Mini-Me v2", "Rust, Tauri and React", date(2026, 10, 13), date(2026, 12, 17),
     [(date(2026, 12, 15), "Workshop materials move to v2")]),
]
for k, (name, sub, d0, d1, marks) in enumerate(rows):
    y = 2 - k
    ax.barh(y, (d1 - d0).days, left=mdates.date2num(d0), height=0.3, color=GREEN, zorder=2)
    t = ax.text(mdates.date2num(d0), y + 0.2, name, fontsize=8, fontweight="bold", color=TXT, va="bottom")
    ax.annotate(sub, xy=(1, 0), xycoords=t, xytext=(7, 1.2), textcoords="offset points",
                fontsize=6.6, color="#4D4D4D", va="bottom")
    for j, (d, lab) in enumerate(marks):
        ax.plot(mdates.date2num(d), y, "o", ms=5.2, mfc="white", mec=GREEN, mew=1.1, zorder=3)
        ha = "left" if (d - d0).days < 20 else ("right" if (d1 - d).days < 20 else "center")
        ax.text(mdates.date2num(d) + {"left": -2, "right": 2, "center": 0}[ha], y - 0.2,
                "%s (%d %s)" % (lab, d.day, d.strftime("%b")), fontsize=6.2, color="#4D4D4D",
                va="top", ha=ha)
# v2 is still in development
ax.annotate("", xy=(mdates.date2num(date(2026, 12, 28)), 0), xytext=(mdates.date2num(date(2026, 12, 17)), 0),
            arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.2), zorder=2)
ax.set_xlim(mdates.date2num(date(2026, 4, 28)), mdates.date2num(date(2026, 12, 31)))
ax.set_ylim(-0.62, 2.62)
ax.xaxis.set_major_locator(mdates.MonthLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
ax.tick_params(axis="x", labelsize=6.8, colors="#4D4D4D", length=0, pad=3)
ax.set_yticks([])
for s in ("left", "right", "top"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#BFBFBF")
ax.grid(axis="x", color="#E2E0DF", lw=0.6, zorder=0)
ax.set_axisbelow(True)
ax.set_xlabel("2026", fontsize=6.8, color="#4D4D4D", labelpad=1)
fig.subplots_adjust(0.015, 0.16, 0.99, 0.99)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "img", "timeline.png")
fig.savefig(OUT, dpi=300)
