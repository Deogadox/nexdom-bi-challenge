"""
Figuras do relatório técnico e dos insights executivos, na paleta NEXDOM.

Lê só os resultados versionados em data/processed/analises/*.csv (gerados por src/analysis/analises.py),
então roda sem banco. Saída: reports/figures/rel_*.png (300 dpi).

Uso:  python -m src.reports.figuras_relatorio
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

ROOT = Path(__file__).resolve().parents[2]
ANA = ROOT / "data" / "processed" / "analises"
OUT = ROOT / "reports" / "figures"

VERDE, LARANJA, ROXO, TEXTO = "#045F51", "#FF7F40", "#1F1645", "#06262D"
CINZA, CINZA2, GRADE, TXT2 = "#8A8590", "#B8B2BA", "#ECEAED", "#5C5A63"
COB_MED = 1

plt.rcParams.update({
    "font.family": "Inter", "font.size": 8, "axes.titlesize": 9, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.edgecolor": CINZA2, "axes.labelcolor": TXT2, "text.color": TEXTO,
    "xtick.color": TXT2, "ytick.color": TXT2, "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300, "savefig.bbox": "tight",
})


def _br(x: float, casas: int = 0) -> str:
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _num(v, _pos=None) -> str:
    """Rótulo de eixo em português, sem notação científica (1 mil, 10 mil, 1 mi…)."""
    if v >= 1e6:
        return _br(v / 1e6, 0) + " mi"
    if v >= 1e3:
        return _br(v / 1e3, 0) + " mil"
    return _br(v, 1 if v < 1 else 0)


FMT = FuncFormatter(_num)


def serie_igr(ax) -> None:
    s = pd.read_csv(ANA / "serie_igr_mensal.csv")
    s = s[s.SkCobertura == COB_MED].copy()
    s["Data"] = pd.to_datetime(s.AnoMes + "-01")
    for serie, cor, rot in (("CONGELADA", CINZA, "série congelada (até abr/2019)"), ("VIGENTE", VERDE, "série vigente (desde mai/2021)")):
        d = s[s.SerieIGR == serie]
        ax.plot(d.Data, d.IGR, color=cor, lw=1.4, label=rot)
    ax.axvspan(pd.Timestamp("2019-05-01"), pd.Timestamp("2021-04-30"), color=GRADE, lw=0)
    ax.text(pd.Timestamp("2020-05-01"), 66, "sem\npublicação", ha="center", va="top", color=TXT2, fontsize=7)
    ax.set_title("IGR mensal — assistência médica")
    ax.set_ylabel("reclamações / 100 mil beneficiários")
    ax.legend(frameon=False, loc="upper left", fontsize=7)


def dispersao_igr_tr(ax) -> None:
    r = pd.read_csv(ANA / "r1_operadoras_igr_tr.csv")
    e = r[(r.SkCobertura == COB_MED) & r.Elegivel]
    cores = {"Crítico: IGR alto e TR baixa": LARANJA, "Referência: IGR baixo e TR alta": VERDE,
             "IGR alto, TR alta": CINZA, "IGR baixo, TR baixa": CINZA2}
    for q, cor in cores.items():
        d = e[e.Quadrante == q]
        ax.scatter(d.IGR, d.TR_Geral, s=14, color=cor, alpha=0.85, lw=0, label=f"{q} ({len(d)})")
    ax.axvline(e.IGR.median(), color=CINZA, ls="--", lw=0.8)
    ax.axhline(e.TR_Geral.median(), color=CINZA, ls="--", lw=0.8)
    ax.set_xscale("log")
    ax.set_xlabel("IGR (escala log)")
    ax.set_ylabel("TR (%)")
    ax.set_title("IGR × TR por operadora — mai/2018 a abr/2019")
    ax.xaxis.set_major_formatter(FMT)
    m = e.loc[e.TR_Geral.idxmin()]
    ax.annotate("MEDICAL BRASIL", (m.IGR, m.TR_Geral), xytext=(-72, 3), textcoords="offset points", fontsize=7, color=TEXTO)
    ax.legend(frameon=False, fontsize=6.5, loc="center left", bbox_to_anchor=(0, 0.42))


def funil(ax) -> None:
    d = pd.read_csv(ANA / "r2_operadoras_igr_12m.csv")
    e = d[(d.SkCobertura == COB_MED) & d.Elegivel & (d.IGR > 0)]
    for f, cor, z in (("Dentro", CINZA2, 1), ("Abaixo (melhor)", VERDE, 2), ("Acima (pior)", LARANJA, 3)):
        g = e[e.Funil == f]
        ax.scatter(g.BenefMedio, g.IGR, s=10, color=cor, alpha=0.85, lw=0, zorder=z, label=f"{f} ({len(g)})")
    lim = e.sort_values("BenefMedio")
    ax.plot(lim.BenefMedio, lim.LimSupIGR, color=CINZA, lw=0.8, ls="--")
    inf = lim[lim.LimInfIGR > 0.3]
    ax.plot(inf.BenefMedio, inf.LimInfIGR, color=CINZA, lw=0.8, ls="--")
    for nome in ("SELECT (358053)", "AMPLA (422720)", "GEAP (323080)"):
        p = e[e.NomeExibicao == nome].iloc[0]
        ax.annotate(nome.split(" (")[0], (p.BenefMedio, p.IGR), xytext=(5, 2), textcoords="offset points", fontsize=7)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("beneficiários médios (log)")
    ax.set_ylabel("IGR (log)")
    ax.set_title("Funil de Poisson — nov/2025 a out/2026")
    ax.xaxis.set_major_formatter(FMT); ax.yaxis.set_major_formatter(FMT)
    ax.legend(frameon=False, fontsize=6.5, loc="lower right")


def segmentos(ax) -> None:
    s = pd.read_csv(ANA / "r2_segmentos.csv")
    s = s[s.Cobertura == "Assistência médica"].sort_values("IGR_Agregado")
    y = np.arange(len(s))
    ax.barh(y + 0.19, s.IGR_Agregado, height=0.36, color=VERDE, label="agregado (visão do beneficiário)")
    ax.barh(y - 0.19, s.IGR_Mediana, height=0.36, color=ROXO, label="mediana (operadora típica)")
    for i, (a, m) in enumerate(zip(s.IGR_Agregado, s.IGR_Mediana)):
        ax.text(a + 1, i + 0.19, _br(a, 1), va="center", fontsize=6.5)
        ax.text(m + 1, i - 0.19, _br(m, 1), va="center", fontsize=6.5)
    ax.set_yticks(y, [x.replace("Seguradora Especializada em Saúde", "Seguradora") for x in s.Segmento])
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("IGR")
    ax.set_xlim(0, 112)
    ax.set_title("IGR por segmento — nov/2025 a out/2026")
    ax.legend(frameon=False, fontsize=6.5, loc="lower right", bbox_to_anchor=(1.0, 0.16))


def excesso(ax) -> None:
    d = pd.read_csv(ANA / "r2_operadoras_igr_12m.csv")
    e = d[(d.SkCobertura == COB_MED) & d.Elegivel].copy()
    e["Exc"] = e.Reclamacoes - e.Esperado
    t = e.nlargest(10, "Exc").iloc[::-1]
    ax.barh(t.NomeExibicao.str.replace(r" \(\d+\)$", "", regex=True).str.slice(0, 28), t.Exc, color=LARANJA, height=0.6)
    for i, v in enumerate(t.Exc):
        ax.text(v + 120, i, _br(v), va="center", fontsize=6.5)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("reclamações acima do esperado")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _p: _br(v)))
    ax.set_title("Reclamações acima do esperado — 10 maiores")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    figs = {
        "rel_01_serie_igr.png": ((7.2, 2.4), serie_igr),
        "rel_02_igr_tr.png": ((3.6, 3.0), dispersao_igr_tr),
        "rel_03_funil.png": ((3.6, 3.0), funil),
        "rel_04_segmentos.png": ((3.6, 2.6), segmentos),
        "rel_05_excesso.png": ((3.6, 2.6), excesso),
    }
    for nome, (tam, fn) in figs.items():
        fig, ax = plt.subplots(figsize=tam)
        fn(ax)
        fig.savefig(OUT / nome)
        plt.close(fig)
        print("OK", OUT / nome)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
