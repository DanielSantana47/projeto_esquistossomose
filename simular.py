"""Executa experimentos, exporta CSVs, métricas e três figuras."""
import argparse
import csv
import json
from dataclasses import replace
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from modelo import BASE, INICIAL, CENARIOS, simular, reproducao

CORES = ["#334155", "#B45309", "#2563A6", "#087F65"]
LINHAS = ["-", "--", "-.", "-"]

def csv_escrever(path, headers, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)

def executar(out, dias=1825):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":10,
                         "axes.spines.top":False, "axes.spines.right":False,
                         "axes.labelcolor":"#24313f", "axes.titleweight":"bold",
                         "axes.grid":True, "grid.alpha":0.2,
                         "figure.dpi":160, "savefig.dpi":220})
    metricas, series = {}, {}
    for nome, p in CENARIOS.items():
        t, y = simular(p, dias)
        ph, pm = y[1] + y[2], y[4] + y[5]
        series[nome] = (t, ph, pm, y[6])
        metricas[nome] = {"rc": reproducao(p), "prevalencia_humana_final_pct": 100*ph[-1],
                         "prevalencia_caramujos_final_pct": 100*pm[-1],
                         "episodios_por_1000": 1000*y[6,-1],
                         "prevalencia_humana_pico_pct": 100*ph.max(),
                         "dia_pico": int(t[ph.argmax()])}
        slug = {"Referência":"referencia","Tratamento":"tratamento","Água e saneamento":"agua_saneamento","Combinado":"combinado"}[nome]
        csv_escrever(out/f"serie_{slug}.csv",
                     ["dia","S_h","E_h","I_h","S_m","E_m","I_m","C_h"],
                     zip(t.astype(int), *y))
    base = metricas["Referência"]["episodios_por_1000"]
    for m in metricas.values():
        m["episodios_evitados_pct"] = 100*(1-m["episodios_por_1000"]/base) if base else 0.
    csv_escrever(out/"metricas.csv", ["cenario", *next(iter(metricas.values())).keys()],
                 ([nome, *m.values()] for nome, m in metricas.items()))

    fig, axs = plt.subplots(1, 2, figsize=(9.1, 3.55), sharex=True, layout="constrained")
    for (nome, (t, ph, pm, c)), cor, ls in zip(series.items(), CORES, LINHAS):
        axs[0].plot(t/365, 100*ph, color=cor, ls=ls, lw=2, label=nome)
        axs[1].plot(t/365, 100*pm, color=cor, ls=ls, lw=2, label=nome)
    for ax, title in zip(axs, ["A  Infecção humana (E + I)", "B  Infecção em caramujos (E + I)"]):
        ax.set(title=title, xlabel="Tempo (anos)", ylabel="Prevalência (%)", ylim=(0,None), xlim=(0,dias/365))
        ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    axs[0].legend(loc="upper left", frameon=False, fontsize=8)
    fig.savefig(out/"prevalencia.png", facecolor="white")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.9, 2.65), layout="constrained")
    for (nome, (t, ph, pm, c)), cor, ls in zip(series.items(), CORES, LINHAS):
        ax.plot(t/365, 1000*c, color=cor, ls=ls, lw=2, label=nome)
    ax.set(xlabel="Tempo (anos)", ylabel="Episódios por mil habitantes", xlim=(0,dias/365), ylim=(0,None))
    ax.legend(loc="upper left", frameon=False, fontsize=8, ncol=2)
    fig.savefig(out/"incidencia_acumulada.png", facecolor="white")
    plt.close(fig)

    # Sensibilidade: multiplica simultaneamente ambas as taxas de transmissão.
    sens = []
    for fator in np.linspace(0.8, 1.2, 9):
        for nome, p in CENARIOS.items():
            q = replace(p, beta_h=p.beta_h*fator, beta_m=p.beta_m*fator)
            _, y = simular(q,dias)
            sens.append([fator, nome, reproducao(q), 100*(y[1,-1]+y[2,-1]),1000*y[6,-1]])
    csv_escrever(out/"sensibilidade.csv", ["fator_transmissao","cenario","rc","prevalencia_humana_final_pct","episodios_por_1000"],sens)

    # Mapa de limiar para reduções iguais nas duas vias (independentes dos 4 cenários).
    w = np.linspace(0, 0.8, 81)
    tx = np.linspace(0, 0.003, 81)
    W, T = np.meshgrid(w, tx)
    R = reproducao(BASE)*(1-W)*np.sqrt(BASE.gamma/(BASE.gamma+T))
    fig, ax = plt.subplots(figsize=(8.9,3.65), layout="constrained")
    levels = np.linspace(0.2,2.0,19)
    cf = ax.contourf(100*W, 1000*T, R, levels=levels, cmap="RdYlGn_r", extend="both")
    cs = ax.contour(100*W,1000*T,R,levels=[1.0],colors="#172033",linewidths=2)
    ax.clabel(cs,fmt={1.0:"Rc = 1"},inline=True,fontsize=9)
    ax.set(xlabel="Redução igual em cada via de transmissão (%)",
           ylabel="Taxa adicional de remoção (× 10⁻³/dia)")
    ax.grid(False)
    fig.colorbar(cf, ax=ax, label="Rc")
    fig.savefig(out/"limiar_controle.png",facecolor="white")
    plt.close(fig)
    csv_escrever(out/"grade_limiar.csv", ["reducao_igual","tau_dia","rc"],
                 zip(W.ravel(),T.ravel(),R.ravel()))
    with (out/"resumo.json").open("w",encoding="utf-8") as f:
        json.dump({"dias":dias,"inicial":INICIAL,"cenarios":metricas,
                   "sensibilidade":[dict(zip(["fator","cenario","rc","prevalencia_final_pct","episodios_por_1000"],row)) for row in sens]},
                  f,ensure_ascii=False,indent=2)
    return metricas

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dias",type=int,default=1825,help="Horizonte de simulação em dias")
    parser.add_argument("--saida",type=Path,default=Path(__file__).resolve().parent/"resultados")
    args=parser.parse_args()
    for nome,m in executar(args.saida,args.dias).items():
        print(f"{nome:18s} Rc={m['rc']:.3f}  prevalência final={m['prevalencia_humana_final_pct']:.2f}%  episódios/1000={m['episodios_por_1000']:.1f}")
