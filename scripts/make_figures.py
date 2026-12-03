"""Draw the figures from the CSV tables in ../results.

Usage: python make_figures.py   (run from the scripts folder)
Style follows the think-cell charts of the e-SAF catalogue: stacked bars in a muted palette,
values on the bars, totals above, legend on top, no gridlines, no dual axes.
"""
import os

import matplotlib.pyplot as plt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(FIG, exist_ok=True)

NAVY, PERI, TERRA, SAGE, GOLD, GREY, LIGHT = "#2E3A67", "#A3B2D6", "#D18B67", "#84A98C", "#B8973B", "#8C8C8C", "#D9D9D9"
plt.rcParams.update({"font.family": "sans-serif", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "axes.grid": False,
                     "savefig.dpi": 200, "savefig.bbox": "tight"})


def finish(ax, title, subtitle, fname, legend_cols=4):
    ax.set_yticks([])
    ax.tick_params(axis="x", length=0)
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=NAVY, pad=38)
    ax.text(0, 1.105, subtitle, transform=ax.transAxes, fontsize=10, color="#555555")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=legend_cols, frameon=False, fontsize=9,
              handlelength=1, handleheight=1)
    plt.savefig(os.path.join(FIG, fname))
    plt.close()
    print("wrote", fname)


def bar_label(ax, x, y0, h, text, color="white"):
    if h > 0.45:
        ax.text(x, y0 + h / 2, text, ha="center", va="center", fontsize=9, color=color)


# Figure 1: heat supply in the large networks, with and without heat recovery
mix = pd.read_csv(os.path.join(RES, "heat_supply_2050.csv"))
group = {"CHP-BACK-PRESSURE": "CHP (waste, biomass)", "CHP-EXTRACTION": "CHP (waste, biomass)",
         "ELECT-TO-HEAT": "Heat pumps and electric boilers",
         "INTERSEASONAL-HEAT-STORAGE": "Heat storage discharge", "INTRASEASONAL-HEAT-STORAGE": "Heat storage discharge",
         "ELECTROLYSER-HEAT": "Electrolyser heat"}
mix["cat"] = mix.source.map(group).fillna("Other")
order = ["CHP (waste, biomass)", "Heat pumps and electric boilers", "Heat storage discharge", "Electrolyser heat"]
colors = dict(zip(order, [NAVY, PERI, SAGE, TERRA]))
bars = [(a, s) for a in ["DK1 large networks", "DK2 large networks (Copenhagen)"]
        for s in ["Without heat recovery", "With heat recovery"]]
xs = [0, 1, 2.6, 3.6]
fig, ax = plt.subplots(figsize=(8, 4.6))
for x, (a, s) in zip(xs, bars):
    sub = mix[(mix.area == a) & (mix.scenario == s)].groupby("cat")["TWh"].sum()
    y = 0
    for c in order:
        v = sub.get(c, 0)
        if v > 0:
            ax.bar(x, v, bottom=y, width=0.7, color=colors[c], label=c if x == 0 or c == "Electrolyser heat" and x == 1 else None)
            bar_label(ax, x, y, v, f"{v:.1f}", "white" if c in ("CHP (waste, biomass)", "Electrolyser heat") else "black")
            y += v
    ax.text(x, y + 0.2, f"{y:.1f}", ha="center", fontweight="bold", color=NAVY)
ax.set_xticks(xs, ["No recovery", "With recovery"] * 2)
for xm, a in [(0.5, "DK1 large networks"), (3.1, "DK2 large networks (Copenhagen)")]:
    ax.text(xm, -1.6, a, ha="center", fontweight="bold", color=NAVY)
h, l = ax.get_legend_handles_labels()
ax.legend(h, l)
finish(ax, "Electrolyser heat replaces heat pumps and half of CHP output",
       "District heat supply in the two large network groups, 2050 main case, TWh/year", "fig1_heat_supply_2050.png")

# Figure 2: electrolyser heat used and unused by quarter
q = pd.read_csv(os.path.join(RES, "electrolyser_heat_by_quarter_2050.csv"))
fig, ax = plt.subplots(figsize=(8, 4.6))
xs = [0, 1, 2, 3, 4.6, 5.6, 6.6, 7.6]
for i, (x, r) in enumerate(zip(xs, q.itertuples())):
    ax.bar(x, r.used_TWh, width=0.7, color=TERRA, label="Used in district heating" if i == 0 else None)
    ax.bar(x, r.available_TWh - r.used_TWh, bottom=r.used_TWh, width=0.7, color=LIGHT,
           label="Not used (cooled away)" if i == 0 else None)
    ax.text(x, r.available_TWh + 0.25, f"{r.used_share:.0%}", ha="center", fontweight="bold", color=NAVY)
ax.set_xticks(xs, list(q.quarter))
for xm, a in [(1.5, q.area.iloc[0]), (6.1, q.area.iloc[4])]:
    ax.text(xm, -2.0, a, ha="center", fontweight="bold", color=NAVY)
tot = q.used_TWh.sum() / q.available_TWh.sum()
finish(ax, "Almost all heat is used in January, almost none in July",
       f"Electrolyser heat available and used by quarter, 2050 main case, TWh. Share used over the year: {tot:.0%}",
       "fig2_heat_by_quarter_2050.png")

# Figure 3: share used by case, with the PhD reference
s = pd.read_csv(os.path.join(RES, "scenario_summary.csv"))
s = s[s.scenario == "With heat recovery"].sort_values("heat_available_TWh")
labels = {"2030 dataset default": "2030 reference", "2050 main (35 GW DK1, 4750 h cap)": "2050 main",
          "2050 national 35 GW, no hour cap": "2050 national 35 GW", "2050 no hour cap (35 GW DK1)": "2050 no hour cap"}
fig, ax = plt.subplots(figsize=(8, 4.6))
for i, r in enumerate(s.itertuples()):
    ax.bar(i, r.heat_used_share * 100, width=0.6, color=TERRA if r.case.startswith("2050 main") else PERI)
    ax.text(i, r.heat_used_share * 100 - 5, f"{r.heat_used_share:.0%}", ha="center", color="white" if r.case.startswith("2050 main") else NAVY, fontweight="bold")
    ax.text(i, -9, f"{r.heat_available_TWh:.1f} TWh available", ha="center", fontsize=9, color="#555555")
ax.axhline(30, color=GREY, linestyle="--", linewidth=1.2, label="PhD and Smart Energy paper (EnergyPLAN, 2045): about 30%")
ax.set_xticks(range(len(s)), [labels[c] for c in s.case])
finish(ax, "About a quarter of the heat is used once electrolysis is large",
       "Share of available electrolyser heat used in district heating, by Balmorel case", "fig3_share_used_by_case.png", 1)

# Figure 4: Danish hydrogen supply in 2030
h2 = pd.read_csv(os.path.join(RES, "hydrogen_supply_2030.csv"))
cols = {"Steam reforming with CCS": NAVY, "Steam reforming without CCS": PERI, "Electrolysis": TERRA}
fig, ax = plt.subplots(figsize=(8, 3.2))
for i, scen in enumerate(["Without heat recovery", "With heat recovery"]):
    sub = h2[h2.scenario == scen].set_index("source")["TWh"]
    x = 0
    for c in cols:
        v = sub.get(c, 0)
        if v > 0:
            ax.barh(i, v, left=x, height=0.55, color=cols[c], label=c if (i == 1) else None)
            if v > 1:
                ax.text(x + v / 2, i, f"{v:.1f}", ha="center", va="center", color="white", fontsize=9)
            x += v
    ax.text(x + 0.2, i, f"{x:.1f}", va="center", fontweight="bold", color=NAVY)
ax.set_yticks([0, 1], ["Without heat recovery", "With heat recovery"])
ax.invert_yaxis()
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
ax.spines["left"].set_visible(True)
ax.tick_params(axis="y", length=0)
ax.set_title("In 2030, heat recovery raises electrolytic hydrogen from 0.8 to 6.4 TWh", loc="left",
             fontsize=13, fontweight="bold", color=NAVY, pad=38)
ax.text(0, 1.16, "Hydrogen production in Denmark by source, 2030 dataset default (steam reforming allowed), TWh/year",
        transform=ax.transAxes, fontsize=10, color="#555555")
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9, handlelength=1, handleheight=1)
plt.savefig(os.path.join(FIG, "fig4_hydrogen_2030.png"))
plt.close()
print("wrote fig4_hydrogen_2030.png")
