#!/usr/bin/env python3
"""Sensibilidade (post hoc): troca valvar aórtica estendida, 2015–2025, somando ao caso-base (SAVR aórtica isolada,
inclusive cirurgias múltiplas com CID aórtico) as trocas aórticas combinadas e as feitas com cirurgia da aorta.
SUS (SIH RD + SP):
  C1 troca valvar + CRVM (0406011206) com CID aórtico (I35/I06/Q23.0/Q23.1) no principal ou em secundário;
  C2 plástica/troca multivalvar (0406010820) com CID aórtico no principal ou secundário (inclui plásticas: limite superior);
  A1 tubo valvado/Bentall (0406010846), qualquer CID (a valva aórtica é sempre trocada);
  A2 cirurgias múltiplas (SP) com ato 0406010692 e ato de cirurgia da aorta (0406010986 aorta ascendente,
     0406010137 toracoabdominal, 0406010838 raiz) ainda não contadas no caso-base.
Planos (TISS): CRVM + cirurgia valvar (30903033) e cirurgia multivalvar (30902029) com CID aórtico em qualquer dos 4
campos. Cirurgia da aorta nos planos não está na extração do TISS (limitação).
Saída: tavi_savr/resultados_D/D6_avr_estendida.csv"""
import glob
import os

import numpy as np
import pandas as pd

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
AORT = r"^(I35|I06|Q23[01])"
rd = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in glob.glob("saida_tavi/parciais/RD*.csv*")
                if os.path.getsize(f) > 0], ignore_index=True).apply(lambda s: s.str.strip())
rd = rd[rd.IDENT.eq("1")].copy()
rd["ano"] = rd.DT_INTER.str[:4].astype(int)
dx = rd[["DIAG_PRINC"] + [f"DIAGSEC{i}" for i in range(1, 10)]]
rd["aort_princ"] = rd.DIAG_PRINC.str.match(AORT)
rd["aort_qq"] = dx.apply(lambda s: s.str.match(AORT)).any(axis=1)
sp = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in glob.glob("saida_tavi/sp/parciais/SP*.csv*")
                if os.path.getsize(f) > 0]).apply(lambda s: s.str.strip())
sp = sp[sp.SP_PROCREA.isin(["0415010012", "0415020034"])]
atos = sp.groupby("SP_NAIH").SP_ATOPROF.apply(set)
ano_sp = sp.groupby("SP_NAIH").SP_DTINTER.first().str[:4].astype(int)
cid_sp = sp.groupby("SP_NAIH").SP_CIDPRI.first()
p = rd.PROC_REA
mult_troca = set(atos[atos.apply(lambda a: "0406010692" in a)].index)
base_ids = set(rd.loc[rd.aort_princ & (p.eq("0406010692") | (p.isin(["0415010012", "0415020034"]) & rd.N_AIH.isin(mult_troca))), "N_AIH"])
c1 = rd[p.eq("0406011206") & rd.aort_qq]
c2 = rd[p.eq("0406010820") & rd.aort_qq]
a1 = rd[p.eq("0406010846")]
aorta = {"0406010986", "0406010137", "0406010838", "0406010846"}
a2_ids = [n for n, a in atos.items() if "0406010692" in a and (a & aorta) and n not in base_ids]
a2 = pd.Series(ano_sp.reindex(a2_ids).values)
anos = range(2015, 2026)
d = pd.DataFrame(index=anos)
n = pd.read_csv("tavi_savr/resultados_nacional/nacional_ano_faixa.csv").groupby("ano")[["SAVRaort_SUS", "SAVRaort_ANS_imput", "pop"]].sum()
d["SAVR_base_SUS"] = n.SAVRaort_SUS
d["SUS_troca_CRVM"] = c1.groupby("ano").size()
d["SUS_multivalvar"] = c2.groupby("ano").size()
d["SUS_Bentall"] = a1.groupby("ano").size()
d["SUS_troca_aorta_multiplas"] = a2.value_counts()
ti = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in glob.glob("saida_tavi/tiss/parciais/*.csv*")
                if os.path.getsize(f) > 0]).drop_duplicates("ID_EVENTO_ATENCAO_SAUDE")
ti_aort = ti[["CID_1", "CID_2", "CID_3", "CID_4"]].apply(lambda s: s.str.strip().str.upper().str.match(AORT)).any(axis=1)
ti["ano"] = pd.to_numeric(ti.ANO_MES_EVENTO.str[:4], errors="coerce")
c = ti.cods_tuss
d["SAVR_base_planos"] = n.SAVRaort_ANS_imput
d["planos_CRVM_valvar"] = ti[c.str.contains("30903033") & ~c.str.contains("30912296") & ti_aort].groupby("ano").size()
d["planos_multivalvar"] = ti[c.str.contains("30902029") & ~c.str.contains("30903033|30912296") & ti_aort].groupby("ano").size()
d = d.fillna(0)
d1 = pd.read_csv("tavi_savr/resultados_D/D1_transicao_brasil_2015_2025.csv", index_col=0)
d["TAVI"] = d1.TAVI
d["pop"] = n["pop"]
d["SAVR_base"] = d.SAVR_base_SUS + d.SAVR_base_planos
d["SAVR_combinada"] = d.SAVR_base + d.SUS_troca_CRVM + d.SUS_multivalvar + d.planos_CRVM_valvar + d.planos_multivalvar
d["SAVR_combinada_aorta"] = d.SAVR_combinada + d.SUS_Bentall + d.SUS_troca_aorta_multiplas
for k in ["base", "combinada", "combinada_aorta"]:
    s = d[f"SAVR_{k}"]
    d[f"AVR_pm_{k}"] = 1e6 * (s + d.TAVI) / d["pop"]
    d[f"SAVR_pm_{k}"] = 1e6 * s / d["pop"]
    d[f"pct_TAVI_{k}"] = 100 * d.TAVI / (s + d.TAVI)
d = d.drop(columns="pop").round(1)
d.index.name = "ano"
d.to_csv("tavi_savr/resultados_D/D6_avr_estendida.csv")
print(d.loc[[2015, 2019, 2021, 2024, 2025]].T.to_string())
