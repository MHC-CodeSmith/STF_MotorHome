"""Report two-grid sensitivity without claiming physical validation or GCI."""

import argparse
import csv
import json
import math
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inicial", type=Path, required=True)
    p.add_argument("--refinada", type=Path, required=True)
    p.add_argument("--destino", type=Path, required=True)
    p.add_argument("--modified-pair", action="store_true")
    a = p.parse_args()
    coarse = json.loads(a.inicial.read_text())
    fine = json.loads(a.refinada.read_text())
    if a.modified_pair:
        for summary in [coarse, fine]:
            cases = summary["cases"]
            if not (
                len(cases) == 2
                and all(
                    c["case"].startswith("02_modificado_") and c["completed"]
                    for c in cases
                )
                and {c["panel_present"] for c in cases} == {True, False}
            ):
                raise RuntimeError(
                    "Both modified-body solar pairs must finish before comparing grids"
                )
    elif not coarse["complete_six_cases"] or not fine["complete_six_cases"]:
        raise RuntimeError("Both six-case phases must finish before comparing grids")
    rows = []
    for c in coarse["cases"]:
        f = next(r for r in fine["cases"] if r["case"] == c["case"])
        if (
            c.get("body_surface_sha256") != f.get("body_surface_sha256")
            or not math.isclose(c["area_ref_m2"], f["area_ref_m2"], rel_tol=1e-12)
            or c.get("velocity_m_s") != f.get("velocity_m_s")
            or c["panel_present"] != f["panel_present"]
        ):
            raise ValueError(
                f"Geometry or physical inputs changed across grids: {c['case']}"
            )
        rows.append(
            {
                "case": c["case"],
                "coarse_cells": c["cells"],
                "fine_cells": f["cells"],
                "coarse_cd": c["cd_diagnostic"],
                "fine_cd": f["cd_diagnostic"],
                "coarse_cda_m2": c["cda_m2"],
                "fine_cda_m2": f["cda_m2"],
                "cda_change_percent": 100 * (f["cda_m2"] / c["cda_m2"] - 1),
                "drag_change_n": f["drag_n"] - c["drag_n"],
                "both_iterative_checks_passed": c["iterative_check_passed"]
                and f["iterative_check_passed"],
            }
        )
    panel_rows = []
    for c in coarse["panel_comparisons"]:
        f = next(r for r in fine["panel_comparisons"] if r["geometry"] == c["geometry"])
        panel_rows.append(
            {
                "geometry": c["geometry"],
                "coarse_panel_delta_cda_m2": c["delta_cda_m2"],
                "fine_panel_delta_cda_m2": f["delta_cda_m2"],
                "change_in_panel_delta_cda_m2": f["delta_cda_m2"] - c["delta_cda_m2"],
                "increment_sign_changed": f["delta_cda_m2"] * c["delta_cda_m2"] < 0,
            }
        )
    a.destino.mkdir(parents=True, exist_ok=True)
    with (a.destino / "sensibilidade_malha.csv").open("w") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (a.destino / "sensibilidade_malha.json").write_text(
        json.dumps(
            {
                "cases": rows,
                "panel_increment_sensitivity": panel_rows,
                "physical_validation": False,
                "grid_independence_claimed": False,
                "gci": None,
                "limitation": "Two grid levels alone do not establish asymptotic convergence or physical accuracy.",
            },
            indent=2,
        )
        + "\n"
    )
    accepted = (
        coarse["all_iterative_checks_passed"] and fine["all_iterative_checks_passed"]
    )
    lines = [
        "COMPARAÇÃO CFD DA CARROCERIA MODIFICADA, COM E SEM PAINÉIS"
        if a.modified_pair
        else "COMPARAÇÃO CFD DAS TRÊS CARROCERIAS, COM E SEM PAINÉIS",
        f"{len(rows) * 2} soluções aprovadas nos critérios iterativos."
        if accepted
        else "ATENÇÃO: há soluções que não cumpriram os critérios iterativos.",
        "Os coeficientes simulados não têm validação física da van real.",
        "",
        "Cd = D/(rho*U^2*A/2); CdA tem unidade m²; D tem unidade N.",
        "A área é fixa no par com/sem painéis e difere entre carrocerias.",
        "Comparar CdA e força ao comparar tamanhos diferentes.",
        "",
        "Caso | Cd inicial | Cd refinado | CdA refinado (m²) | Arrasto refinado (N) | Mudança CdA entre malhas (%)",
    ]
    for row in rows:
        f = next(r for r in fine["cases"] if r["case"] == row["case"])
        lines.append(
            f"{row['case']} | {row['coarse_cd']:.6f} | {row['fine_cd']:.6f} | "
            f"{row['fine_cda_m2']:.6f} | {f['drag_n']:.2f} | {row['cda_change_percent']:+.2f}"
        )
    lines.extend(["", "Efeito dos painéis na malha refinada:"])
    for pair in fine["panel_comparisons"]:
        lines.append(
            f"{pair['geometry']}: delta CdA = {pair['delta_cda_m2']:+.6f} m²; "
            f"delta D = {pair['delta_drag_n']:+.2f} N; variação do arrasto = {pair['drag_change_percent']:+.2f}%."
        )
    lines.extend(
        [
            "",
            "O CAD baixado tem aproximadamente 5,00 m de comprimento. A adaptação e o novo ajuste têm 5,998 m.",
            "O novo ajuste aproxima cotas publicadas da E-Ducato L3H2, sem reconstrução certificada das superfícies OEM.",
            "A montagem dos quatro painéis é uma hipótese comum; encaixe físico e suportes não foram validados.",
            "Rodas estacionárias, preparação geométrica, cobertura das camadas e y+ limitam a interpretação.",
            "Dois níveis de malha não demonstram GCI, independência de malha ou precisão física.",
            "Configurações, logs, pressão/atrito e análise de parede estão nos diretórios v1 e v2_refined.",
        ]
    )
    (a.destino / "resultado_comparacao.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
