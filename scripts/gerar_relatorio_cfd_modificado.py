"""Generate a short evidence-based CFD report; never label unfinished runs final."""

import argparse
import json
import re
import textwrap
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages


def history(path):
    text = path.read_text(errors="replace")
    rows = []
    for block in re.split(r"^Time = ", text, flags=re.MULTILINE)[1:]:
        match = re.search(r"^\s*Cd:\s+(\S+)\s+(\S+)\s+(\S+)", block, re.MULTILINE)
        if match:
            residuals = {}
            for field, value in re.findall(
                r"Solving for (\w+), Initial residual = (\S+),", block
            ):
                residuals[field] = float(value)
            rows.append(
                (float(block.splitlines()[0]), *map(float, match.groups()), residuals)
            )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--destino", type=Path, required=True)
    args = parser.parse_args()
    args.destino.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y %H:%M BRT")
    cases = sorted(
        (args.cache / "modified_recovery_v1_20261129").glob("02_modificado_*")
    )
    records = []
    for case in cases:
        spec = json.loads((case / "entrada_comparacao.json").read_text())
        rows = history(case / "log.steady_verification")
        tail = rows[-500:]
        values = [r[1] for r in tail]
        mean = sum(values) / len(values)
        cda = mean * spec["area_referencia_m2"]
        drag = 0.5 * 1.1 * spec["velocity_m_s"] ** 2 * cda
        records.append(
            {
                "case": case.name,
                "panels": spec["panel_present"],
                "cd_mean_500": mean,
                "cd_min_500": min(values),
                "cd_max_500": max(values),
                "cda_m2": cda,
                "drag_n": drag,
                "aero_power_kw": drag * spec["velocity_m_s"] / 1000,
                "pressure_cd_mean_500": sum(r[2] for r in tail) / len(tail),
                "viscous_cd_mean_500": sum(r[3] for r in tail) / len(tail),
                "steady_converged": False,
                "history": rows,
            }
        )
    result = {
        "generated": stamp,
        "status": "PRELIMINARY_NOT_CONVERGED",
        "physical_validation": False,
        "grid_independence": False,
        "records": [{k: v for k, v in r.items() if k != "history"} for r in records],
    }
    (args.destino / "dados_relatorio.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )

    def page(title, number):
        fig = plt.figure(figsize=(8.27, 11.69), facecolor="white")
        fig.text(0.085, 0.945, title, fontsize=18, weight="bold", color="#173b57")
        fig.text(
            0.085,
            0.917,
            "Carroceria modificada • com e sem painéis • OpenFOAM",
            fontsize=10,
        )
        fig.text(
            0.085,
            0.035,
            f"Aurora Solar | {stamp} | Resultado preliminar, sem validação física",
            fontsize=8,
            color="#555555",
        )
        fig.text(0.92, 0.035, str(number), fontsize=9)
        return fig

    def paragraph(fig, y, text, width=94, size=10):
        lines = textwrap.fill(text, width=width)
        fig.text(0.085, y, lines, va="top", fontsize=size, linespacing=1.5)
        return y - (lines.count("\n") + 1) * 0.020 - 0.018

    with PdfPages(args.destino / "relatorio_cfd_modificado.pdf") as pdf:
        fig = page("Resultado disponível e seus limites", 1)
        y = paragraph(
            fig,
            0.865,
            "As simulações estacionárias da carroceria modificada produziram valores de arrasto, mas não satisfizeram os critérios de convergência das equações. Os números abaixo são médias das últimas 500 iterações da verificação estacionária; não são médias de tempo físico nem resultados validados da van real.",
        )
        table_rows = []
        for r in records:
            table_rows.append(
                [
                    "Com painéis" if r["panels"] else "Sem painéis",
                    f"{r['cd_mean_500']:.4f}",
                    f"{r['cd_min_500']:.4f}–{r['cd_max_500']:.4f}",
                    f"{r['cda_m2']:.3f}",
                    f"{r['drag_n']:.1f}",
                    f"{r['aero_power_kw']:.2f}",
                ]
            )
        ax = fig.add_axes([0.085, y - 0.155, 0.83, 0.14])
        ax.axis("off")
        table = ax.table(
            cellText=table_rows,
            colLabels=[
                "Condição",
                "Cd médio",
                "Faixa de Cd",
                "CdA [m²]",
                "D [N]",
                "P aero [kW]",
            ],
            loc="center",
            cellLoc="center",
        )
        table.auto_set_font_size(False)
        table.set_fontsize(8.4)
        table.scale(1, 1.8)
        y -= 0.19
        y = paragraph(
            fig,
            y,
            "Cd é a força de arrasto dividida pela pressão dinâmica e pela área de referência: Cd = D/(0,5 ρ U² A). CdA é a área de arrasto. A área usada nos dois casos é 5,014946 m², a velocidade é 22,222222 m/s (80 km/h) e a densidade é 1,1 kg/m³. P aero = D U inclui somente a potência mecânica para vencer o arrasto.",
        )
        delta = records[1]["cda_m2"] - records[0]["cda_m2"]
        y = paragraph(
            fig,
            y,
            f"Nessa média iterativa, a diferença com painéis é {delta:.3f} m² em CdA e {records[1]['drag_n'] - records[0]['drag_n']:.1f} N. É uma diferença diagnóstica deste modelo e desta montagem, não uma medição do acréscimo real de consumo. A faixa da tabela descreve a oscilação das iterações; não é intervalo de confiança.",
        )
        y = paragraph(
            fig,
            y,
            "A carroceria escolhida é a adaptação já usada no motorhome equipado: 5,998 m de comprimento, 2,612 m de altura e 4,035 m entre eixos. Ela deriva de um ativo visual Ducato 2014, alongado e elevado; não é CAD de fábrica da E-Ducato. A largura externa sem espelhos é aproximadamente 2,107 m. O ajuste dimensional alternativo foi retirado do escopo por decisão do usuário.",
        )
        paragraph(
            fig,
            y,
            "As figuras e os cálculos canônicos de energia do relatório principal não foram substituídos por estes valores preliminares. A cama e os equipamentos internos permanecem no projeto; o CFD externo usa a superfície da carroceria e os painéis.",
        )
        pdf.savefig(fig)
        fig.savefig(args.destino / "pagina_1.png", dpi=110)
        plt.close(fig)

        fig = page("O que os históricos demonstram", 2)
        axes = [
            fig.add_axes([0.12, 0.57, 0.78, 0.27]),
            fig.add_axes([0.12, 0.20, 0.78, 0.26]),
        ]
        colors = ["#2166ac", "#b24b24"]
        for r, color in zip(records, colors):
            rows = r["history"]
            label = "Com painéis" if r["panels"] else "Sem painéis"
            axes[0].plot(
                [v[0] for v in rows],
                [v[1] for v in rows],
                label=label,
                color=color,
                lw=1,
            )
            axes[1].semilogy(
                [v[0] for v in rows],
                [v[4].get("Uy", float("nan")) for v in rows],
                label=label,
                color=color,
                lw=1,
            )
        axes[0].set(
            xlabel="Iteração da verificação estacionária",
            ylabel="Cd instantâneo da iteração",
        )
        axes[0].legend(fontsize=9)
        axes[0].grid(alpha=0.2)
        axes[1].axhline(1e-6, color="#333333", ls="--", label="Limite Uy: 10⁻⁶")
        axes[1].set(
            xlabel="Iteração da verificação estacionária",
            ylabel="Resíduo inicial de Uy",
        )
        axes[1].legend(fontsize=8)
        axes[1].grid(alpha=0.2)
        paragraph(
            fig,
            0.515,
            "O total de arrasto oscila em uma faixa limitada enquanto o resíduo da velocidade lateral mantém um patamar. Pequenos resíduos finais de cada sistema linear não significam que o acoplamento completo de pressão, velocidade e turbulência chegou a uma solução estacionária.",
            width=98,
            size=9,
        )
        paragraph(
            fig,
            0.13,
            "Os limites exigidos foram p<10⁻⁵, U/k/omega<10⁻⁶ e faixa relativa de Cd<1% nas últimas 50 iterações. SIMPLEC, SIMPLE padrão e continuação localEuler não produziram aceitação. A causa ainda não foi isolada; não se demonstrou que o escoamento seja estacionário.",
            width=98,
            size=9,
        )
        pdf.savefig(fig)
        fig.savefig(args.destino / "pagina_2.png", dpi=110)
        plt.close(fig)

        fig = page("Execução, desempenho e próximos resultados", 3)
        y = paragraph(
            fig,
            0.865,
            "Os dois casos na malha inicial têm 1.475.108 e 1.602.799 células. As duas malhas finas da carroceria modificada foram verificadas e estão em execução. As malhas usam funções de parede sem camadas extrudadas, solo móvel, rodas paradas, simetria lateral/superior e kOmegaSST. A revisão de parede e a comparação de malha limitam o uso quantitativo do resultado.",
        )
        y = paragraph(
            fig,
            y,
            "A montagem inclui quatro painéis de 1,046 × 1,690 × 0,040 m, intervalos de 20 mm e afastamento de 40 mm do teto. Os suportes não foram modelados e a instalação física não foi validada. A superfície visual precisou de reparação para CFD, preservando dimensões gerais; isso não comprova fidelidade local de para-brisa, espelhos e assoalho.",
        )
        y = paragraph(
            fig,
            y,
            "Uma comparação de 20 iterações da malha fina mediu 371 s entre as iterações 1 e 20 no OpenFOAM nativo com quatro processos CPU e 622 s no OGL/CUDA com dois processos. O fator observado foi 1,68. A diferença máxima do Cd inicial foi 1,77%, acima da triagem de 0,5%; a carga compartilhada e a mudança de decomposição impedem tratar o ensaio como aceleração validada da solução final.",
        )
        y = paragraph(
            fig,
            y,
            "Uma investigação em tempo físico foi iniciada a partir dos campos completos da verificação estacionária, exclusivamente como aproximação inicial. Usa PIMPLE/backward, passo adaptativo, Courant-alvo 2 e duração-alvo de 2,7 s. A pressão usa GAMG na CPU; velocidade e turbulência usam CUDA. O intervalo anterior a 0,54 s será descartado da média temporal. Esse método é diferente do pseudo-tempo localEuler.",
        )
        y = paragraph(
            fig,
            y,
            "O monitor grava as forças em tempo físico e calcula médias com pesos dos passos variáveis. Quatro blocos de 0,54 s permitem uma triagem da estabilidade da média, somente após completar a janela. Uma média estável não substitui a comparação de passos de tempo, a sensibilidade de malha e a validação física. Até isso ser demonstrado, nenhum valor é denominado Cd real ou solução final validada.",
        )
        y = paragraph(
            fig,
            y,
            "As fontes reproduzíveis estão nos scripts recuperar_convergencia_modificado.py, executar_transiente_modificado.py e acompanhar_transiente_modificado.py. Os diretórios recuperacao_modificado_2026-11-29 e transiente_fisico_2026-11-29 conservam o estado e os resultados. Os campos e malhas volumosos ficam no cache local da Precision, fora do Git.",
        )
        paragraph(
            fig,
            y,
            "Referências de método: documentação OpenFOAM de case-termination, localEuler e fieldAverage; código-fonte local OpenFOAM v2412/patch260127 e OGL. As três frentes de dados — iteração estacionária, pseudo-tempo e tempo físico — permanecem identificadas separadamente.",
        )
        pdf.savefig(fig)
        fig.savefig(args.destino / "pagina_3.png", dpi=110)
        plt.close(fig)
    print(args.destino / "relatorio_cfd_modificado.pdf")


if __name__ == "__main__":
    main()
