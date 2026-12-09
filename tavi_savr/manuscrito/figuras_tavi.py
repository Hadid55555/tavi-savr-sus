#!/usr/bin/env python3
"""Figuras do manuscrito TAVI (inglês), a partir dos resultados já auditados. Saída: tavi_savr/manuscrito/figuras/."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
O = os.path.join(R, "manuscrito", "figuras")
os.makedirs(O, exist_ok=True)
# Paleta Lancet (ggsci "lancet"): SUS navy, planos vermelho, neutros cinza-azulado; Liberation Sans (métrica Arial)
SUS, PL, GR, INK, INK2 = "#00468B", "#ED0000", "#ADB6B6", "#1B1B1B", "#5B6770"
NAVY_D = "#002B55"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 11, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#E5E8EA", "grid.linewidth": 0.6, "axes.axisbelow": True,
                     "legend.frameon": False})
nac = pd.read_csv(f"{R}/resultados_nacional/nacional_ano_faixa.csv")
pad = pd.read_csv(f"{R}/resultados_auditoria/A2_A3_taxas_padronizadas_e_limites.csv")

# ---------- Figure 1: the transition in Brazil, 2015–2025 ----------
d1 = pd.read_csv(f"{R}/resultados_D/D1_transicao_brasil_2015_2025.csv", index_col=0)
a = nac[nac.ano.between(2015, 2025)].groupby("ano")[["TAVI_SUS", "TAVI_ANS", "SAVRaort_SUS", "SAVRaort_ANS_imput", "pop"]].sum()
pm = a[["TAVI_SUS", "TAVI_ANS", "SAVRaort_SUS", "SAVRaort_ANS_imput"]].div(a["pop"], axis=0) * 1e6
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
base = np.zeros(len(pm))
for col, cor, hat, lab in [("SAVRaort_SUS", "#7FA6D0", None, "SAVR, SUS"), ("SAVRaort_ANS_imput", "#F4A3A3", "///", "SAVR, private plans*"),
                           ("TAVI_SUS", SUS, None, "TAVI, SUS"), ("TAVI_ANS", PL, "///", "TAVI, private plans")]:
    ax[0].bar(pm.index, pm[col], bottom=base, color=cor, hatch=hat, edgecolor="white", linewidth=0.6, label=lab, width=0.75)
    base += pm[col].values
for x, v in zip(pm.index, base):
    ax[0].text(x, v + 0.8, f"{v:.0f}", ha="center", fontsize=10.5, color=INK)
ax[0].set_ylabel("Aortic valve replacements per million inhabitants")
ax[0].set_title("A  Aortic valve replacement per million", loc="left", fontweight="bold")
ax[0].set_xticks(range(2015, 2026, 2))
ax[0].set_ylim(0, base.max() * 1.15)
h, l = ax[0].get_legend_handles_labels()
ax[0].legend(h[::-1], l[::-1], fontsize=10, loc="upper left")
for col, cor, mk, ls, lab, ini in [("pct_TAVI_central", "#222222", "D", "-", "Brazil, all payers", 2015), ("pct_TAVI_planos_central", PL, "s", "-", "Private plans*", 2015),
                                   ("pct_TAVI_SUS", SUS, "o", "-", "SUS", 2023)]:
    dd = d1.loc[ini:]
    ax[1].plot(dd.index, dd[col], color=cor, marker=mk, ms=4.5, lw=1.8, ls=ls, label=lab)
ax[1].axhspan(51, 69, color=GR, alpha=0.35, lw=0)
ax[1].text(2015.2, 60, "High-income countries,\nall ages (51–69%)", fontsize=10.5, color=INK2, va="center")
for xe, txt in [(2021.25, "Plan coverage\n(Apr 2021)"), (2024.25, "SUS ordinance\n(Apr 2024)")]:
    ax[1].axvline(xe, color=INK2, lw=0.8, ls=":")
    ax[1].text(xe - 0.12, 97, txt, ha="right", va="top", fontsize=10, color=INK2)
ax[1].set_ylim(0, 100)
ax[1].set_ylabel("TAVI, % of aortic valve replacement")
ax[1].set_title("B  TAVI share of aortic valve replacement", loc="left", fontweight="bold")
ax[1].set_xticks(range(2015, 2026, 2))
ax[1].legend(fontsize=10, loc="center left", bbox_to_anchor=(0, 0.3))
fig.tight_layout()
fig.savefig(f"{O}/Figure1.png", dpi=300)

# ---------- Figure 2: international comparison ----------
d2 = pd.read_csv(f"{R}/resultados_D/D2_internacional_TAVI_SAVR.csv").sort_values("AVR_pm")
rot = [f"{p} ({a})" for p, a in zip(d2.pais, d2.ano)]
fig, ax = plt.subplots(figsize=(7.5, 3.8))
y = np.arange(len(d2))
isbr = d2.pais.eq("Brazil").values
ax.barh(y, d2.TAVI_pm, color=["#222222" if b else "#5B6770" for b in isbr], height=0.62, label="TAVI")
ax.barh(y, d2.SAVR_pm, left=d2.TAVI_pm, color=["#8C8C8C" if b else GR for b in isbr], edgecolor=["#222222" if b else "none" for b in isbr], linewidth=0.8, height=0.62, label="SAVR")
for yi, (t, s, pc) in enumerate(zip(d2.TAVI_pm, d2.SAVR_pm, d2.pct_TAVI)):
    ax.text(t + s + 4, yi, f"{int(t + s + 0.5)}  (TAVI {int(pc + 0.5)}%)", va="center", fontsize=8.5, color=INK, bbox=dict(fc="white", ec="none", pad=0.5))
ax.axvline(339, color=INK2, ls="--", lw=1)
ax.text(345, 0.2, "12 European\ncountries, 2020:\n339 (all AVR)", fontsize=7.5, color=INK2, ha="left", va="center")
ax.set_yticks(y, rot, fontsize=9)
ax.set_xlabel("Aortic valve replacements per million inhabitants (total population)")
ax.grid(axis="y", visible=False)
ax.grid(axis="x", visible=True)
ax.set_xlim(0, 420)
from matplotlib.patches import Patch as _P
ax.legend(handles=[_P(color="#5B6770", label="TAVI"), _P(color=GR, label="SAVR"), _P(color="#222222", label="TAVI, Brazil"), _P(fc="#8C8C8C", ec="#222222", label="SAVR, Brazil")], fontsize=8, loc="center right", bbox_to_anchor=(1, 0.55))
fig.tight_layout()
fig.savefig(f"{O}/Figure2.png", dpi=300)

# ---------- Figure 3: payer ----------
F = ["60-69", "70-79", "80+"]
n25 = nac[(nac.ano == 2025) & nac.faixa.isin(F)].set_index("faixa")
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
p = pad[pad.ano.between(2021, 2025)]
ax[0].plot(p.ano, p.TAVI_SUS_por_sem_plano_padr60mais, color=SUS, lw=2, marker="o", ms=5, label="SUS")
ax[0].plot(p.ano, p.TAVI_ANS_por_beneficiario_padr60mais, color=PL, lw=2, marker="s", ms=5, label="Private plans")
d3 = pd.read_csv(f"{R}/resultados_D/D3_taxas_padronizadas_2025_nacional.csv")
for i_, cor in [(0, SUS), (1, PL)]:
    rr = d3.iloc[i_]
    ax[0].errorbar(2025, rr.valor, yerr=[[rr.valor - rr.ic_inf], [rr.ic_sup - rr.valor]], fmt="none", ecolor=cor, capsize=3, lw=1.2)
for v in [p.TAVI_SUS_por_sem_plano_padr60mais.iloc[-1], p.TAVI_ANS_por_beneficiario_padr60mais.iloc[-1]]:
    ax[0].annotate(f"{int(v + 0.5)}", (2025, v), xytext=(6, 0), textcoords="offset points", va="center", color=INK, fontweight="bold")
ax[0].set_title("A  Age ≥60 years, age-standardized", loc="left", fontweight="bold")
ax[0].set_ylabel("TAVI per million")
ax[0].set_xticks(range(2021, 2026))
ax[0].set_xlim(2020.7, 2025.7)
ax[0].legend(fontsize=10, loc="upper left")
x = np.arange(3)
for i, (col, cor, hat, lab) in enumerate([("TAVI_SUS_pm_dep", SUS, None, "SUS"), ("TAVI_ANS_pm_benef", PL, "///", "Private plans")]):
    b = ax[1].bar(x + (i - 0.5) * 0.38, n25[col].values, 0.36, color=cor, hatch=hat, edgecolor="white", label=lab)
    ax[1].bar_label(b, labels=[f"{int(v + 0.5)}" for v in n25[col].values], fontsize=10, padding=2, color=INK)
ax[1].set_xticks(x, ["60–69", "70–79", "≥80"])
ax[1].set_xlabel("Age (years)")
ax[1].set_title("B  By age, 2025", loc="left", fontweight="bold")
ax[1].set_ylabel("TAVI per million")
ax[1].legend(fontsize=10)
fig.tight_layout()
fig.savefig(f"{O}/Figure3.png", dpi=300)

# ---------- Supplementary Figure S1: age distribution of TAVI ----------
F = ["60-69", "70-79", "80+"]
dist = pd.read_csv(f"{R}/resultados_nacional/distribuicao_etaria_pct.csv")
fig, ax2 = plt.subplots(figsize=(7, 4))
d = dist[dist.grupo.eq("TAVI") & ((dist.fonte.eq("ANS") & dist.ano.between(2021, 2025)) | (dist.fonte.eq("SUS") & dist.ano.between(2024, 2025)))]
rot = [f"Plans\n{a}" if f == "ANS" else f"SUS\n{a}" for f, a in zip(d.fonte, d.ano)]
base = np.zeros(len(d))
cores = {"<60": "#E4E4E4", "60-69": "#B0B0B0", "70-79": "#707070", "80+": "#2B2B2B"}
for k, lab in [("<60", "<60"), ("60-69", "60–69"), ("70-79", "70–79"), ("80+", "≥80")]:
    vals = 100 * d[k].values / d[["<60", "60-69", "70-79", "80+"]].sum(axis=1).values
    bb = ax2.bar(range(len(d)), vals, bottom=base, color=cores[k], label=lab, edgecolor="white", linewidth=1)
    if k in ("70-79", "80+"):
        ax2.bar_label(bb, labels=[f"{v:.0f}" for v in vals], label_type="center", fontsize=7.5, color="white")
    base += vals
ax2.set_xticks(range(len(d)), rot, fontsize=8)
ax2.set_ylabel("% of TAVI")
ax2.legend(fontsize=8, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.16), title="Age (years)", title_fontsize=8)
ax2.grid(False)
fig.tight_layout()
fig.savefig(f"{O}/FigureS1.png", dpi=300)


# ---------- Figure 4: maps ----------
uf = pd.read_csv(f"{R}/resultados_geografia/taxas_uf_residencia_2025_padronizadas.csv").set_index("uf")
gj = json.load(open(f"{R}/dados_ref/br_states.geojson"))


from matplotlib.colors import BoundaryNorm, ListedColormap
BOUNDS = [0.001, 5, 25, 100, 200, 400, 2000]
CMAP = ListedColormap(["#F0F0F0", "#D0D0D0", "#A8A8A8", "#7A7A7A", "#4D4D4D", "#222222"])
NORM = BoundaryNorm(BOUNDS, CMAP.N)


def mapa(ax, valores, titulo):
    patches, cores, zeros = [], [], []
    for ft in gj["features"]:
        g = ft["geometry"]
        v = valores.get(ft["properties"]["sigla"], np.nan)
        for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            p = np.array(poly[0])
            (zeros if v == 0 else patches).append(Polygon(p, closed=True))
            if v != 0:
                cores.append(v)
    pc = PatchCollection(patches, cmap=CMAP, norm=NORM, edgecolor="white", linewidth=0.6)
    pc.set_array(np.array(cores, dtype=float))
    ax.add_collection(pc)
    if zeros:
        ax.add_collection(PatchCollection(zeros, facecolor="#EEF0F1", edgecolor="white", linewidth=0.6, hatch="////"))
    ax.set_xlim(-74.5, -34)
    ax.set_ylim(-34.5, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, loc="left", fontweight="bold", fontsize=10.5)
    return pc


fig, ax = plt.subplots(1, 2, figsize=(10, 5.3))
mapa(ax[0], uf.TAVI_SUS_pm_padr.to_dict(), "A  SUS (per million without plan coverage)")
pc = mapa(ax[1], uf.TAVI_Planos_pm_padr.to_dict(), "B  Private plans (per million beneficiaries)")
ncent = pd.read_csv(f"{R}/resultados_geografia/hospitais_por_uf.csv").set_index("uf").hosp_TAVI
ncent = ncent[ncent > 0]
for ft in gj["features"]:
    uf_ = ft["properties"]["sigla"]
    if uf_ not in ncent:
        continue
    g_ = ft["geometry"]
    polys = g_["coordinates"] if g_["type"] == "MultiPolygon" else [g_["coordinates"]]
    pts = max((np.array(p_[0]) for p_ in polys), key=len)
    cx, cy = pts[:, 0].mean(), pts[:, 1].mean()
    ax[0].text(cx, cy, str(ncent[uf_]), ha="center", va="center", fontsize=7.5, fontweight="bold", color="white",
               bbox=dict(boxstyle="circle,pad=0.18", fc=SUS, ec="white", lw=0.6))
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
chave = [Line2D([], [], ls="", marker="o", mfc=SUS, mec=SUS, ms=10, label="Number of hospitals with SUS TAVI, 2024–2025")]
ax[0].legend(handles=chave + [Patch(facecolor="#EEF0F1", hatch="////", edgecolor="#8A949A", label="No TAVI in residents")],
             loc="upper left", bbox_to_anchor=(0.0, 0.02), fontsize=10, frameon=False, ncol=1)
cb = fig.colorbar(pc, ax=ax, shrink=0.6, spacing="uniform")
cb.set_ticks([(a_ + b_) / 2 for a_, b_ in zip(BOUNDS[:-1], BOUNDS[1:])])
cb.ax.set_yticklabels(["<5", "5–24", "25–99", "100–199", "200–399", "≥400"])
cb.ax.minorticks_off()
cb.set_label("TAVI per million, age ≥60, age-standardized, 2025")
fig.savefig(f"{O}/Figure4.png", dpi=300, bbox_inches="tight")

print("ok")
