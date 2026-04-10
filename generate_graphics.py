"""Generate data visualizations for the ceasefire prediction report."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
from pathlib import Path

OUT = Path(__file__).parent / "graphics"
OUT.mkdir(exist_ok=True)

# -- Colour palette --
BG = "#0d1117"
FG = "#c9d1d9"
GRID = "#21262d"
ACCENT = "#58a6ff"
WARN = "#f85149"
OK = "#3fb950"
ORANGE = "#d29922"
PURPLE = "#bc8cff"

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "axes.edgecolor": GRID,
    "axes.labelcolor": FG,
    "text.color": FG,
    "xtick.color": FG,
    "ytick.color": FG,
    "grid.color": GRID,
    "font.family": "sans-serif",
    "font.size": 11,
})

# ── Data ──
windows = ["+24h", "+72h", "+1 week", "+1 month"]
x = np.arange(len(windows))

# Per-lens probabilities (ceasefire holds)
lenses = {
    "Neutral":       [62, 28, 15,  8],
    "Pessimistic":   [18, 12,  8,  3],
    "Optimistic":    [72, 58, 45, 32],
    "Blindsides":    [12,  3,  0.5, 0],
    "Probabilistic": [72, 38, 18,  8],
    "Historical":    [45, 18,  8,  3],
}
chairman = [55, 22, 10, 4]
simulation = [55, 28, None, None]  # sim only gave 72h explicitly; 24h inferred

# ── Figure 1: Convergence chart — all lenses + chairman + simulation ──
fig, ax = plt.subplots(figsize=(12, 7))

colours = ["#8b949e", "#f85149", "#3fb950", "#d29922", "#58a6ff", "#bc8cff"]
for (name, vals), col in zip(lenses.items(), colours):
    ax.plot(x, vals, "o--", color=col, alpha=0.5, linewidth=1.2, markersize=5, label=name)

ax.plot(x, chairman, "s-", color="#fff", linewidth=2.5, markersize=9, label="Chairman (final)", zorder=10)

sim_x = [0, 1]
sim_y = [55, 28]
ax.plot(sim_x, sim_y, "D-", color=ORANGE, linewidth=2.5, markersize=9, label="Stage A simulation", zorder=10)

# Annotate convergence at 72h
ax.annotate(
    "6-point\nconvergence",
    xy=(1, 25), xytext=(1.6, 40),
    arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.5),
    fontsize=10, color=ORANGE, fontweight="bold",
    ha="center",
)

ax.set_xticks(x)
ax.set_xticklabels(windows, fontsize=13)
ax.set_ylabel("Probability ceasefire holds (%)", fontsize=13)
ax.set_title("Ceasefire Survival Probability: All Lenses vs Simulation", fontsize=15, fontweight="bold", pad=15)
ax.yaxis.set_major_formatter(mtick.PercentFormatter())
ax.set_ylim(-2, 82)
ax.legend(loc="upper right", fontsize=9, framealpha=0.3, edgecolor=GRID)
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(OUT / "convergence_all_lenses.png", dpi=180)
plt.close(fig)
print("  convergence_all_lenses.png")

# ── Figure 2: Chairman forecast with credible intervals ──
fig, ax = plt.subplots(figsize=(10, 6))

ci_low  = [42, 15, 6,  2]
ci_high = [68, 32, 16, 8]
ci_err = [[c - l for c, l in zip(chairman, ci_low)],
          [h - c for c, h in zip(chairman, ci_high)]]

ax.bar(x, chairman, color=ACCENT, alpha=0.8, width=0.5, zorder=5)
ax.errorbar(x, chairman, yerr=ci_err, fmt="none", ecolor=FG, capsize=6, capthick=1.5, zorder=6)

for i, v in enumerate(chairman):
    ax.text(i, v + 4, f"{v}%", ha="center", fontsize=14, fontweight="bold", color="#fff")

ax.set_xticks(x)
ax.set_xticklabels(windows, fontsize=13)
ax.set_ylabel("Probability ceasefire holds (%)", fontsize=13)
ax.set_title("Chairman Forecast: Ceasefire Survival with 90% Credible Intervals", fontsize=14, fontweight="bold", pad=15)
ax.yaxis.set_major_formatter(mtick.PercentFormatter())
ax.set_ylim(0, 85)
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(OUT / "chairman_forecast.png", dpi=180)
plt.close(fig)
print("  chairman_forecast.png")

# ── Figure 3: Key predictions heatmap ──
predictions = [
    ("Hezbollah 100+ rocket barrage", "72h", 45),
    ("Mossad Natanz sabotage", "72h", 65),
    ("IDF kills senior Hezbollah leader", "72h", 38),
    ("Iran ballistic missile strike on Israel", "1wk", 52),
    ("Israel strikes nuclear facilities", "1mo", 48),
    ("Netanyahu orders Lebanon ground invasion", "1mo", 35),
    ("Iran announces 90% enrichment", "1mo", 42),
    ("Strait of Hormuz fully closed", "1mo", 28),
    ("US strikes Iranian territory", "1mo", 55),
    ("Iranian regime collapse / IRGC coup", "1mo", 8),
]

fig, ax = plt.subplots(figsize=(10, 7))

labels = [p[0] for p in predictions]
probs = [p[2] for p in predictions]
horizons = [p[1] for p in predictions]
horizon_colors = {"72h": WARN, "1wk": ORANGE, "1mo": PURPLE}
bar_colors = [horizon_colors[h] for h in horizons]

y_pos = np.arange(len(predictions))
bars = ax.barh(y_pos, probs, color=bar_colors, alpha=0.85, height=0.6)

for i, (bar, prob) in enumerate(zip(bars, probs)):
    ax.text(prob + 1.5, i, f"{prob}%", va="center", fontsize=11, fontweight="bold", color=FG)

ax.set_yticks(y_pos)
ax.set_yticklabels(labels, fontsize=10)
ax.set_xlabel("Probability (%)", fontsize=12)
ax.set_title("Key Predictions by Horizon", fontsize=14, fontweight="bold", pad=15)
ax.set_xlim(0, 75)
ax.invert_yaxis()
ax.grid(axis="x", alpha=0.3)

# Legend
from matplotlib.patches import Patch
legend_elements = [
    Patch(facecolor=WARN, alpha=0.85, label="72-hour"),
    Patch(facecolor=ORANGE, alpha=0.85, label="1 week"),
    Patch(facecolor=PURPLE, alpha=0.85, label="1 month"),
]
ax.legend(handles=legend_elements, loc="lower right", fontsize=10, framealpha=0.3, edgecolor=GRID)

fig.tight_layout()
fig.savefig(OUT / "key_predictions.png", dpi=180)
plt.close(fig)
print("  key_predictions.png")

# ── Figure 4: Lens spread at 72h (the convergence story) ──
fig, ax = plt.subplots(figsize=(10, 5))

lens_names = list(lenses.keys()) + ["Chairman", "Simulation"]
lens_72h = [v[1] for v in lenses.values()] + [22, 28]
lens_cols = colours + ["#ffffff", ORANGE]

sorted_pairs = sorted(zip(lens_72h, lens_names, lens_cols), reverse=True)
lens_72h_s, lens_names_s, lens_cols_s = zip(*sorted_pairs)

y_pos = np.arange(len(lens_names_s))
bars = ax.barh(y_pos, lens_72h_s, color=lens_cols_s, alpha=0.85, height=0.55)

for i, (bar, prob) in enumerate(zip(bars, lens_72h_s)):
    ax.text(prob + 1, i, f"{prob}%", va="center", fontsize=12, fontweight="bold", color=FG)

# Highlight the chairman-simulation convergence zone
ax.axvspan(22, 28, alpha=0.12, color=OK, zorder=0)
ax.text(25, len(lens_names_s) - 0.3, "convergence\nzone", ha="center", fontsize=9,
        color=OK, fontweight="bold", fontstyle="italic")

ax.set_yticks(y_pos)
ax.set_yticklabels(lens_names_s, fontsize=11)
ax.set_xlabel("Probability ceasefire holds at +72h (%)", fontsize=12)
ax.set_title("72-Hour Survival: Lens Spread and Simulation-Council Convergence", fontsize=13, fontweight="bold", pad=15)
ax.set_xlim(0, 68)
ax.invert_yaxis()
ax.grid(axis="x", alpha=0.3)

fig.tight_layout()
fig.savefig(OUT / "72h_convergence.png", dpi=180)
plt.close(fig)
print("  72h_convergence.png")

print("\nAll graphics generated.")
