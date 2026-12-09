#!/usr/bin/env python3
"""Graphical abstract (16:9, mesmo molde do OPCAB): três painéis com número-chave + mini-gráfico e mensagem final.
Lê só resultados já gerados. Saída: tavi_savr/manuscrito/figuras/GraphicalAbstract.png/.pdf/.tiff"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
O = os.path.join(R, "manuscrito", "figuras")
plt.rcParams["font.family"] = "Liberation Sans"
INK, MUT, OR, NAV, GR, LN = "#1B1B1B", "#5B6770", "#ED0000", "#00468B", "#ADB6B6", "#D5DADD"

pad = pd.read_csv(f"{R}/resultados_auditoria/A2_A3_taxas_padronizadas_e_limites.csv")
pad = pad[pad.ano.between(2021, 2025)]
d1 = pd.read_csv(f"{R}/resultados_D/D1_transicao_brasil_2015_2025.csv", index_col=0)
d2 = pd.read_csv(f"{R}/resultados_D/D2_internacional_TAVI_SAVR.csv")

fig = plt.figure(figsize=(12.8, 7.2), dpi=300)
fig.text(0.04, 0.915, "Aortic valve replacement in Brazil, 2015–2025", fontsize=25, weight="bold", color=INK)
fig.text(0.04, 0.866, "Nationwide SUS and private-plan data · 57,165 SAVR (central estimate) and 7,346 TAVI hospitalizations · 27 federative units",
         fontsize=13, color=MUT)
fig.add_artist(plt.Line2D([0.04, 0.96], [0.835, 0.835], color=INK, lw=2.2))
for x in (0.34, 0.66):
    fig.add_artist(plt.Line2D([x, x], [0.21, 0.80], color=LN, lw=1))


def cab(x, letra, titulo, num, cor, sub):
    fig.text(x, 0.765, f"{letra} · {titulo}", fontsize=16, weight="bold", color=INK)
    fig.text(x, 0.655, num, fontsize=40, weight="bold", color=cor)
    fig.text(x, 0.615, sub, fontsize=11.5, color=INK)


def limpa(ax):
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.spines["left"].set_color(MUT)
    ax.spines["bottom"].set_color(MUT)
    ax.tick_params(colors=MUT, labelsize=10.5)


# ---------- A: delayed transition ----------
cab(0.04, "A", "Early transition", "29%", "#222222", "of aortic valve replacement was TAVI in 2025")
ax = fig.add_axes([0.075, 0.335, 0.19, 0.22])
ax.axhspan(51, 69, color=GR, alpha=0.45, lw=0)
ax.text(2015.3, 60, "High-income countries", fontsize=10, color=MUT, va="center")
ax.plot(d1.index, d1.pct_TAVI_central, color="#222222", lw=2.4)
ax.text(2025.2, d1.loc[2025, "pct_TAVI_central"], "Brazil", color="#222222", fontsize=11, weight="bold", va="center")
ax.set_xticks([2015, 2020, 2025]); ax.set_ylim(0, 80); ax.set_yticks([0, 25, 50, 75]); ax.set_xlim(2015, 2025)
limpa(ax)
fig.text(0.04, 0.215, "TAVI share of aortic valve replacement, %;\nhigh-income countries 51–69%", fontsize=10.5, color=MUT, style="italic")

# ---------- B: no surgical compensation ----------
cab(0.36, "B", "Surgery did not fill the gap", "43 / million", "#222222", "aortic valve replacements in Brazil, 2025")
ax = fig.add_axes([0.45, 0.335, 0.17, 0.22])
dd = d2.sort_values("AVR_pm")
y = list(range(len(dd)))
br = dd.pais.eq("Brazil").values
ax.barh(y, dd.TAVI_pm, color=["#222222" if b else "#5B6770" for b in br], height=0.6)
ax.barh(y, dd.SAVR_pm, left=dd.TAVI_pm, color=["#8C8C8C" if b else GR for b in br], edgecolor=["#222222" if b else "none" for b in br], height=0.6)
for yi, v in zip(y, dd.AVR_pm):
    ax.text(v + 6, yi, f"{int(v + 0.5)}", va="center", fontsize=10.5, color=INK)
ax.set_yticks(y, dd.pais, fontsize=10.5, color=INK)
ax.set_xlim(0, 360); ax.set_xticks([0, 150, 300])
limpa(ax)
fig.text(0.36, 0.215, "TAVI (dark) + SAVR (light) per million inhabitants;\nSAVR rose from 19 to 31 per million but stayed low", fontsize=10.5, color=MUT, style="italic")

# ---------- C: largest gap in the SUS ----------
cab(0.68, "C", "Largest gap in the SUS", "6.8×", OR, "higher TAVI rate in private plans than in the SUS")
ax = fig.add_axes([0.715, 0.335, 0.19, 0.22])
ax.plot(pad.ano, pad.TAVI_ANS_por_beneficiario_padr60mais, color=OR, lw=2.4)
ax.plot(pad.ano, pad.TAVI_SUS_por_sem_plano_padr60mais, color=NAV, lw=2.4)
u = pad.iloc[-1]
ax.text(2025.15, u.TAVI_ANS_por_beneficiario_padr60mais, f"Plans {int(u.TAVI_ANS_por_beneficiario_padr60mais + 0.5)}", color=OR, fontsize=11, weight="bold", va="center")
ax.text(2025.15, u.TAVI_SUS_por_sem_plano_padr60mais + 6, f"SUS {int(u.TAVI_SUS_por_sem_plano_padr60mais + 0.5)}", color=NAV, fontsize=11, weight="bold", va="center")
ax.set_xticks([2021, 2023, 2025]); ax.set_ylim(0, 230); ax.set_yticks([0, 100, 200]); ax.set_xlim(2020.8, 2025)
limpa(ax)
fig.text(0.68, 0.215, "Per million, ≥60 y, age-standardized; SUS covers only\ninoperable patients · 10 of 27 units without SUS TAVI", fontsize=10.5, color=MUT, style="italic")

# ---------- message ----------
fig.add_artist(FancyBboxPatch((0.04, 0.03), 0.92, 0.135, boxstyle="square,pad=0", fc="#EEF2F6", ec="none"))
t1 = fig.text(0.06, 0.112, "Brazil lags the shift to TAVI — ", fontsize=15.5, weight="bold", color=INK)
fig.canvas.draw()
bb = t1.get_window_extent().transformed(fig.transFigure.inverted())
fig.text(bb.x1, 0.112, "and surgery has not filled the gap", fontsize=15.5, weight="bold", color="#222222")
fig.text(0.06, 0.058, "Total aortic valve replacement is a fifth to a seventh of high-income levels; the shortfall is largest in the SUS "
         "and where no centre is accredited.", fontsize=12.5, color=INK)
os.makedirs(O, exist_ok=True)
for ext in ("png", "pdf", "tiff"):
    fig.savefig(f"{O}/GraphicalAbstract.{ext}", dpi=300, facecolor="white")
print("ok")
