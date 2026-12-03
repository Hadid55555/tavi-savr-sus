#!/usr/bin/env python3
"""Números da mensagem central D (v1.15): Brasil atrás da transição para TAVI, sem compensação cirúrgica.
D1  série 2015–2025: TAVI e SAVR aórtica (SUS + planos, planos na estimativa central e nos limites), % TAVI entre as
    AVR aórticas e taxas por milhão de habitantes (total e ≥70 anos).
D2  comparação internacional de TAVI, SAVR e AVR total por milhão de habitantes (valores publicados; Tabela 2).
D3  taxas padronizadas 2025 (≥60) e razão planos/SUS com IC 95% (Fay–Feuer; delta), denominadores NACIONAIS
    (mesma base das figuras e do S2/S3), e taxas específicas por idade.
D4  estados sem TAVI SUS em 2025 × hospitais habilitados pela Portaria GM/MS 3.414/2024.
Fonte única: resultados_nacional/nacional_ano_faixa.csv (contagens e denominadores), R5, taxas por UF.
Saída: tavi_savr/resultados_D/."""
import glob
import os

import numpy as np
import pandas as pd
from scipy import stats

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
S = "tavi_savr/resultados_D"
os.makedirs(S, exist_ok=True)
n = pd.read_csv("tavi_savr/resultados_nacional/nacional_ano_faixa.csv")

# ---------- D1 ----------
cols = ["TAVI_SUS", "TAVI_ANS", "SAVRaort_SUS", "SAVRaort_ANS_cid", "SAVRaort_ANS_imput", "pop"]
g = n.groupby("ano")[cols].sum()
g70 = n[n.faixa.isin(["70-79", "80+"])].groupby("ano")[cols].sum()
# TAVI de planos: todos os eventos (inclui faixa etária ignorada/incorreta), para contagens e proporções
ti = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False, usecols=["ID_EVENTO_ATENCAO_SAUDE", "cods_tuss", "ANO_MES_EVENTO"])
                for f in sorted(glob.glob("saida_tavi/tiss/parciais/*.csv*")) if os.path.getsize(f) > 0]).drop_duplicates("ID_EVENTO_ATENCAO_SAUDE")
ti = ti[ti.cods_tuss.str.contains("30912296")]
tavi_ans_tot = ti.ANO_MES_EVENTO.str[:4].astype(int).value_counts().reindex(g.index, fill_value=0)
g["TAVI_ANS"] = tavi_ans_tot
d1 = pd.DataFrame(index=g.index)
d1["TAVI_SUS"] = g.TAVI_SUS
d1["TAVI_planos"] = g.TAVI_ANS
d1["TAVI"] = g.TAVI_SUS + g.TAVI_ANS
d1["SAVR_central"] = g.SAVRaort_SUS + g.SAVRaort_ANS_imput
d1["SAVR_inferior"] = g.SAVRaort_SUS + g.SAVRaort_ANS_cid
d1["pct_TAVI_central"] = 100 * d1.TAVI / (d1.TAVI + d1.SAVR_central)
d1["pct_TAVI_SUS"] = 100 * g.TAVI_SUS / (g.TAVI_SUS + g.SAVRaort_SUS)
d1["pct_TAVI_planos_central"] = 100 * g.TAVI_ANS / (g.TAVI_ANS + g.SAVRaort_ANS_imput)
d1["TAVI_pm"] = 1e6 * d1.TAVI / g["pop"]
d1["SAVR_pm_central"] = 1e6 * d1.SAVR_central / g["pop"]
d1["SAVR_pm_inferior"] = 1e6 * d1.SAVR_inferior / g["pop"]
d1["AVR_pm_central"] = d1.TAVI_pm + d1.SAVR_pm_central
t70 = g70.TAVI_SUS + g70.TAVI_ANS
s70 = g70.SAVRaort_SUS + g70.SAVRaort_ANS_imput
d1["AVR_70mais_pm"] = 1e6 * (t70 + s70) / g70["pop"]
d1["pct_TAVI_70mais"] = 100 * t70 / (t70 + s70)
for f in ["70-79", "80+"]:
    h = n[n.faixa.eq(f)].set_index("ano")
    d1[f"AVR_{f}_pm"] = 1e6 * (h.TAVI_SUS + h.TAVI_ANS + h.SAVRaort_SUS + h.SAVRaort_ANS_imput) / h["pop"]
d1 = d1.loc[2015:2025].round(1)
d1.to_csv(f"{S}/D1_transicao_brasil_2015_2025.csv")

# ---------- D2 (valores publicados; SAVR da Dinamarca = AVR − TAVI) ----------
d2 = pd.DataFrame([
    ["England", "2022/23", 136.0, 60.0, "aktaa2024"],
    ["Canada", "2024", 136.9, 66.5, "servito2026"],
    ["Denmark", "2020", 155.8, 242.5 - 155.8, "graversen2023"],
    ["Australia", "2021/22", 153.0, 149.0, "ryan2024hlc"],
    ["Brazil", "2025", d1.loc[2025, "TAVI_pm"], d1.loc[2025, "SAVR_pm_central"], "this study"],
], columns=["pais", "ano", "TAVI_pm", "SAVR_pm", "fonte"])
d2["AVR_pm"] = d2.TAVI_pm + d2.SAVR_pm
d2["pct_TAVI"] = 100 * d2.TAVI_pm / d2.AVR_pm
d2.round(1).to_csv(f"{S}/D2_internacional_TAVI_SAVR.csv", index=False)

# ---------- D3 ----------
F = ["60-69", "70-79", "80+"]
a = n[(n.ano == 2025) & n.faixa.isin(F)].set_index("faixa")
padrao = n[(n.ano == 2022) & n.faixa.isin(F)].set_index("faixa")["pop"]
W = padrao / padrao.sum()


def dsr(c, p):
    wi = W / p
    y, v, wm = float((wi * c).sum()), float((wi ** 2 * c).sum()), float(wi.max())
    lo = stats.gamma.ppf(0.025, y ** 2 / v, scale=v / y)
    hi = stats.gamma.ppf(0.975, (y + wm) ** 2 / (v + wm ** 2), scale=(v + wm ** 2) / (y + wm))
    return y, lo, hi, v


s, p = dsr(a.TAVI_SUS, a.sus_dependentes), dsr(a.TAVI_ANS, a.beneficiarios)
r = p[0] / s[0]
se = np.sqrt(s[3] / s[0] ** 2 + p[3] / p[0] ** 2)
cr_s = a.TAVI_SUS.sum() / a.sus_dependentes.sum()
cr_p = a.TAVI_ANS.sum() / a.beneficiarios.sum()
d3 = pd.DataFrame([
    {"medida": "SUS, por milhão sem plano (≥60, padronizada)", "valor": 1e6 * s[0], "ic_inf": 1e6 * s[1], "ic_sup": 1e6 * s[2]},
    {"medida": "Planos, por milhão de beneficiários (≥60, padronizada)", "valor": 1e6 * p[0], "ic_inf": 1e6 * p[1], "ic_sup": 1e6 * p[2]},
    {"medida": "Razão planos/SUS (padronizada)", "valor": r, "ic_inf": r * np.exp(-1.96 * se), "ic_sup": r * np.exp(1.96 * se)},
    {"medida": "Razão planos/SUS (bruta, ≥60)", "valor": cr_p / cr_s},
    {"medida": "% da diferença absoluta bruta removida pela padronização",
     "valor": 100 * (1 - (p[0] - s[0]) / (cr_p - cr_s))},
] + [{"medida": f"SUS {f}, por milhão sem plano", "valor": 1e6 * a.TAVI_SUS[f] / a.sus_dependentes[f]} for f in F]
  + [{"medida": f"Planos {f}, por milhão de beneficiários", "valor": 1e6 * a.TAVI_ANS[f] / a.beneficiarios[f]} for f in F])
d3[["valor", "ic_inf", "ic_sup"]] = d3[["valor", "ic_inf", "ic_sup"]].round(1)
d3.loc[d3.medida.str.startswith("Razão"), ["valor", "ic_inf", "ic_sup"]] = \
    d3.loc[d3.medida.str.startswith("Razão"), ["valor", "ic_inf", "ic_sup"]].astype(float)
d3.to_csv(f"{S}/D3_taxas_padronizadas_2025_nacional.csv", index=False)

# ---------- D4: habilitação pelo CNES (Portarias GM/MS 3.414/2024 e 5.345/2024), situação em 2025 ----------
cn = pd.read_csv("tavi_savr/resultados_carga_capacidade/CNES_hospitais_0815.csv", dtype=str)
hs = pd.read_csv("tavi_savr/resultados_geografia/hospitais_sus_tavi_savr.csv", dtype={"CNES": str})
hs["CNES"] = hs.CNES.str.zfill(7)
cn = cn.merge(hs[["CNES", "TAVI_2024_2025"]], on="CNES", how="left").fillna({"TAVI_2024_2025": 0})
uf = pd.read_csv("tavi_savr/resultados_geografia/taxas_uf_residencia_2025_padronizadas.csv").set_index("uf")
hab = cn.groupby("uf").size()
oper = cn.groupby("uf").TAVI_2024_2025.apply(lambda x: int((x > 0).sum()))
d4 = pd.DataFrame({"TAVI_SUS_residentes_2025": uf.TAVI_SUS_n, "hospitais_habilitados": hab, "habilitados_com_TAVI_2024_25": oper}).fillna(0).astype(int)
d4["grupo"] = np.select([d4.TAVI_SUS_residentes_2025.eq(0) & d4.hospitais_habilitados.eq(0),
                         d4.TAVI_SUS_residentes_2025.eq(0), d4.hospitais_habilitados.eq(0)],
                        ["sem TAVI, sem habilitado", "sem TAVI, com habilitado", "com TAVI, sem habilitado"], "com TAVI, com habilitado")
d4.index.name = "uf"
d4.to_csv(f"{S}/D4_estados_habilitacao.csv")
nao_hab = hs[(hs.TAVI_2024_2025 > 0) & ~hs.CNES.isin(cn.CNES)]
print("habilitados:", len(cn), "| com TAVI 2024-25:", int((cn.TAVI_2024_2025 > 0).sum()), "| não habilitados com TAVI:", len(nao_hab), int(nao_hab.TAVI_2024_2025.sum()))
print(d1.loc[[2015, 2019, 2021, 2023, 2025]].T.to_string())
print(d2.round(1).to_string())
print(d3.to_string())
print(d4.groupby("grupo").apply(lambda x: ", ".join(x.index)).to_string())
