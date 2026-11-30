"""Ilustra resultados existentes, sem alterar entradas nem executar novas simulações.

Executar na raiz: python relatorio/ilustrar_revisao_visual.py
As origens e os fechamentos dos balanços ficam em dados_revisao/figuras_visuais.json.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "relatorio/figuras"
DATA = ROOT / "relatorio/dados_revisao"
E = ROOT / "entregas/integrado_maxeon1560_cfd_modificado"
BAT = ROOT / "equipe/P7_arrefecimento/I34_temperatura_da_bateria_em_carga/resultados"
SOURCES: dict[str, str] = {}

plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})


def source(path: Path) -> Path:
    SOURCES[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return path


def save(fig, name):
    fig.savefig(OUT / name, dpi=210, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def brakes():
    frame = pd.read_csv(source(E / "freios_integrados/convergencia.csv"))
    f = frame[(frame.mass_kg < 4200) & (frame.nr == 96) & (frame.nz == 32)
              & np.isclose(frame.dt_s, .01)].sort_values("regen_cap_hypothetical_kw")
    assert len(f) == 3
    terms = ["friction_total_j", "regen_mechanical_j", "aero_j", "rolling_j"]
    residual = f.kinetic_j.to_numpy() - f[terms].sum(axis=1).to_numpy()
    assert np.max(np.abs(residual)) < 1e-6
    fig, (ax, at) = plt.subplots(1, 2, figsize=(9.7, 3.5), layout="constrained",
                                 gridspec_kw={"width_ratios": [1.3, 1]})
    x = np.arange(3); bottom = np.zeros(3)
    for col, label, color in zip(terms, ["Atrito nos freios", "Regeneração", "Arrasto", "Rolamento"],
                                ["#c8553d", "#3c8d80", "#4079a5", "#b9b9b9"]):
        values = f[col].to_numpy() / 1e6
        ax.bar(x, values, bottom=bottom, color=color, label=label, width=.6)
        if col in terms[:2]:
            for i, (v, b) in enumerate(zip(values, bottom)):
                if v > .05: ax.text(i, b+v/2, f"{v:.3f}".replace(".", ","), ha="center", va="center", color="white", fontsize=9)
        bottom += values
    ax.set(xticks=x, xticklabels=["Sem regen.", "40 kW*", "80 kW*"], ylabel="Energia removida do veículo [MJ]",
           title="Destino da energia cinética", ylim=(0, 2.12))
    ax.legend(loc="upper center", ncol=2, fontsize=8, frameon=False)
    caps = f.regen_cap_hypothetical_kw.to_numpy()
    peaks = f.peak_surface_c.to_numpy()
    at.plot(caps, peaks, "o-", color="#b74732", lw=2)
    for x0, y in zip(caps, peaks): at.annotate(f"{y:.1f} °C".replace(".", ","), (x0, y), xytext=(0, 10), textcoords="offset points", ha="center")
    at.set(xlim=(-12, 92), ylim=(200, 330), xticks=caps,
           xlabel="Potência mecânica regenerativa [kW]*", ylabel="Pico superficial do disco [°C]",
           title="Resposta térmica calculada")
    at.grid(alpha=.2)
    save(fig, "revisao_freios_energia.png")
    return {"mechanical_residual_j": float(np.max(np.abs(residual))),
            "regeneration_is_hypothetical": True, "peak_surface_c": peaks.tolist()}


def battery():
    # Condutâncias do mesmo caso nominal que gerou os históricos arquivados.
    import yaml
    cfg = yaml.safe_load(source(ROOT / "config/bateria_termica_proposta.yaml").read_text())
    receipt = json.loads(source(BAT / "resumo_bateria_carga.json").read_text())
    assert SOURCES["config/bateria_termica_proposta.yaml"] == receipt["inputs_sha256"]["config/bateria_termica_proposta.yaml"]
    ua_bc = cfg["assumed"]["battery_coolant_ua_w_k"]
    ua_ca = cfg["assumed"]["cooler_ambient_ua_w_k"]
    ambient = cfg["official"]["ambient_k"]
    fig, axes = plt.subplots(1, 2, figsize=(9.7, 3.4), sharey=True, layout="constrained")
    result = {}
    for power, ax in zip([20, 80], axes):
        f = pd.read_csv(source(BAT / f"historico_{power}kw.csv"))
        generated = (f.ohmic_w + f.reversible_w) / 1000
        to_fluid = ua_bc * (f.battery_k - f.coolant_k) / 1000
        to_air = ua_ca * (f.coolant_k - ambient) / 1000
        for values, label, color, ls in [(generated, "Geração interna", "#c8553d", "-"),
                                      (to_fluid, "Bateria → fluido", "#4079a5", "--"),
                                      (to_air, "Fluido → ambiente", "#3c8d80", ":")]:
            ax.plot(100*f.soc, values, label=label, color=color, ls=ls, lw=2)
        ax.set(title=f"Recarga de {power} kW", xlabel="Estado de carga, SOC [%]", xlim=(20, 80), ylim=(0, 3.1))
        ax.grid(alpha=.2)
        result[str(power)] = {"final_battery_c": float(f.battery_k.iloc[-1]-273.15),
                              "max_generated_kw": float(generated.max()),
                              "duration_h": float(f.time_s.iloc[-1]/3600)}
    axes[0].set_ylabel("Taxa de transferência de calor [kW]")
    axes[0].legend(frameon=False, fontsize=9, loc="upper right")
    save(fig, "revisao_bateria_fluxos.png")
    return result


def mission():
    m = json.loads(source(DATA / "memorial_missao.json").read_text()); t = m["totals"]
    initial = 98+14.4
    inputs = [initial, t["pv_kwh"]]
    dest = [t["traction_used_kwh"], t["service_used_kwh"], t["loss_kwh"],
            t["curtailed_kwh"], m["final_stored_kwh"]]
    residual = sum(inputs)-sum(dest)
    assert abs(residual) < 1e-7
    assert abs((m["driving_h"]+m["parked_h"])/24-m["elapsed_days"]) < 1e-7
    colors = ["#54789d", "#40856b", "#d28c46", "#978b83", "#c3cbd4"]
    fig, (ax, cal) = plt.subplots(2, 1, figsize=(9.6, 5.5),
                                  gridspec_kw={"height_ratios": [1.8, 1]}, layout="constrained")
    number = lambda v: f"{v:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
    left = 0
    for v, color, label in zip(inputs, ["#a0afc1", "#d5b64c"], ["Carga inicial", "Geração solar"]):
        ax.barh(1, v, left=left, color=color, height=.32, label=f"{label}: {number(v)} kWh")
        left += v
    left = 0
    for v, color, label in zip(dest, colors, ["Tração", "Serviços", "Perdas", "Cortes", "Carga final"]):
        ax.barh(0, v, left=left, color=color, height=.32, label=f"{label}: {number(v)} kWh")
        if v > 200: ax.text(left+v/2, 0, number(v), ha="center", va="center", color="white", fontsize=9)
        left += v
    ax.set(yticks=[0, 1], yticklabels=["Destinos", "Entradas"], ylim=(-.4, 1.4),
           xlabel="Energia acumulada até 7000 km [kWh]", title="Balanço da missão de referência — 209,8 dias")
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.29), ncol=3, frameon=False, fontsize=8.5)
    driving, parked = m["driving_h"]/24, m["parked_h"]/24
    cal.barh(0, driving, color="#54789d", height=.4)
    cal.barh(0, parked, left=driving, color="#d8d5c9", height=.4)
    cal.text(driving+parked/2, 0, f"Parado: {number(parked)} dias equivalentes", ha="center", va="center")
    cal.annotate(f"Condução: {number(m['driving_h'])} h\n({number(driving)} dias equivalentes)",
                 (driving/2, -.2), (37, -.75), arrowprops={"arrowstyle": "->", "color": "#54789d"}, ha="center", fontsize=9)
    cal.set(yticks=[], ylim=(-.95, .9), xlim=(0, m["elapsed_days"]),
            xlabel="Tempo de calendário [dias]", title="O limite de 8 h/dia não é preenchido por falta de energia")
    save(fig, "revisao_missao_balanco.png")
    return {"global_residual_kwh": residual, "driving_equivalent_days": driving,
            "parked_equivalent_days": parked, "initial_kwh": initial, "destinations_kwh": dest}


def main():
    result = {"date": "2026-11-30", "new_simulations": False,
              "brakes": brakes(), "battery": battery(), "mission": mission()}
    import montagem_cad as M
    from renderizar_cad import banco_montado
    # Somente o interior A e as caixas de roda são necessários nesta vista.
    # Não carregar o deck nem alterar a montagem exterior.
    arcos = M.caixas_de_roda(M.exterior())
    banco_montado({"arcos": arcos, "layoutA": M.interior("A", arcos)})
    for row in json.loads((DATA / "fontes_cad_figura_banco.json").read_text()):
        source(ROOT / row["path"])
    result["input_hashes"] = SOURCES
    (DATA / "figuras_visuais.json").write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
