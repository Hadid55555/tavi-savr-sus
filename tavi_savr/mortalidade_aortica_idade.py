#!/usr/bin/env python3
"""D5: óbito hospitalar bruto 2024–2025 por procedimento (TAVI, SAVR aórtica), pagador e faixa etária, com as mesmas
definições da Tabela 1 (tabela1.py). Descritivo, sem ajuste. Saída: tavi_savr/resultados_D/D5_mortalidade_2024_2025.csv"""
import glob
import os

import numpy as np
import pandas as pd

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
AORT = r"^(I35|I06|Q23[01])"
rd = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in glob.glob("saida_tavi/parciais/RD*.csv*")
                if os.path.getsize(f) > 0], ignore_index=True).apply(lambda s: s.str.strip())
rd = rd[rd.IDENT.eq("1")]
i = pd.to_numeric(rd.IDADE, errors="coerce")
rd["idade"] = np.where(rd.COD_IDADE.eq("4"), i, np.where(rd.COD_IDADE.eq("5"), 100 + i, np.nan))
rd["ano"] = rd.DT_INTER.str[:4].astype(int)
sp = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False, usecols=["SP_NAIH", "SP_PROCREA", "SP_ATOPROF"])
                for f in glob.glob("saida_tavi/sp/parciais/SP*.csv*") if os.path.getsize(f) > 0]).apply(lambda s: s.str.strip())
mult = set(sp.loc[sp.SP_PROCREA.isin(["0415010012", "0415020034"]) & sp.SP_ATOPROF.eq("0406010692"), "SP_NAIH"])
p = rd.PROC_REA
aort = rd.DIAG_PRINC.str.match(AORT)
rd["g"] = np.select([p.isin(["0406011524", "0406030162"]),
                     aort & (p.eq("0406010692") | (p.isin(["0415010012", "0415020034"]) & rd.N_AIH.isin(mult)))], ["TAVI", "Aortic SAVR"], "")
s = rd[rd.g.ne("") & rd.ano.isin([2024, 2025])].copy()
s["faixa"] = pd.cut(s.idade, [-1, 59.9, 69.9, 79.9, 200], labels=["<60", "60–69", "70–79", "≥80"]).astype(str)
s["obito"] = pd.to_numeric(s.MORTE, errors="coerce").fillna(0).eq(1)
s["pagador"] = "SUS"
ti = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in glob.glob("saida_tavi/tiss/parciais/*.csv*")
                if os.path.getsize(f) > 0]).drop_duplicates("ID_EVENTO_ATENCAO_SAUDE")
c = ti.cods_tuss
ti_aort = ti[["CID_1", "CID_2", "CID_3", "CID_4"]].apply(lambda x: x.str.strip().str.upper().str.match(AORT)).any(axis=1)
ti["g"] = np.select([c.str.contains("30912296"), c.str.contains("30902053") & ~c.str.contains("30903033|30902029") & ti_aort],
                    ["TAVI", "Aortic SAVR"], "")
ti = ti[ti.g.ne("") & ti.ANO_MES_EVENTO.str[:4].isin(["2024", "2025"])].copy()
fx = ti.FAIXA_ETARIA.str.extract(r"^(\d+)")[0].astype(float)
ti["faixa"] = np.select([fx >= 80, fx >= 70, fx >= 60, fx.notna()], ["≥80", "70–79", "60–69", "<60"], "missing")
ti["obito"] = ti.CD_MOTIVO_SAIDA.str.strip().isin(["41", "42", "43"])
ti["pagador"] = "Plans"
x = pd.concat([s[["g", "pagador", "faixa", "obito"]], ti[["g", "pagador", "faixa", "obito"]]])
x = x[x.faixa.ne("missing") & x.faixa.ne("nan")]
o = x.groupby(["g", "pagador", "faixa"]).obito.agg(["size", "sum"]).reset_index()
o.columns = ["procedimento", "pagador", "faixa", "n", "obitos"]
o["pct"] = (100 * o.obitos / o.n).round(1)
o["faixa"] = pd.Categorical(o.faixa, ["<60", "60–69", "70–79", "≥80"], ordered=True)
o = o.sort_values(["procedimento", "pagador", "faixa"])
o.to_csv("tavi_savr/resultados_D/D5_mortalidade_2024_2025.csv", index=False)
print(o.to_string())
