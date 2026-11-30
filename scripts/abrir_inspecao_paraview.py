"""Build a read-only ParaView state from complete 0.1 s CFD snapshots.

Run with pvpython. The snapshots are illustrative, not converged solutions.
"""

import argparse
from pathlib import Path

from paraview.simple import (
    Calculator,
    ColorBy,
    CreateLayout,
    CreateView,
    GetAnimationScene,
    GetColorTransferFunction,
    GetScalarBar,
    Hide,
    OpenFOAMReader,
    RenderAllViews,
    SaveScreenshot,
    SaveState,
    Show,
    Slice,
    Text,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshots", type=Path, required=True)
    parser.add_argument("--destino", type=Path, required=True)
    args = parser.parse_args()
    args.destino.mkdir(parents=True, exist_ok=True)
    layout = CreateLayout(name="Motorhome — inspeção CFD, t=0.1 s")
    layout.SplitHorizontal(0, 0.5)
    layout.SplitVertical(1, 0.5)
    # Left upper: no panels; left lower: panels; right: velocity slice.
    views = [CreateView("RenderView") for _ in range(3)]
    layout.AssignView(3, views[0])
    layout.AssignView(4, views[1])
    layout.AssignView(2, views[2])
    for view in views:
        view.UseColorPaletteForBackground = 0
        view.Background = [0.96, 0.97, 0.98]
        view.ViewTime = 0.1
        view.OrientationAxesVisibility = 1
    for index, name in enumerate(
        ["02_modificado_a_sem_paineis", "02_modificado_b_com_paineis"]
    ):
        reader = OpenFOAMReader(
            registrationName=name, FileName=str(args.snapshots / name / "caso.foam")
        )
        reader.CaseType = "Decomposed Case"
        reader.MeshRegions = ["patch/aurora"] + (["patch/pv"] if index else [])
        reader.CellArrays = ["p", "U"]
        reader.UpdatePipeline(0.1)
        pressure = Calculator(registrationName="Cp — " + name, Input=reader)
        pressure.AttributeType = "Cell Data"
        pressure.ResultArrayName = "Cp"
        pressure.Function = "p / 246.913575308642"
        display = Show(pressure, views[index])
        display.Representation = "Surface"
        ColorBy(display, ("CELLS", "Cp"))
        lut = GetColorTransferFunction("Cp")
        lut.ApplyPreset("Cool to Warm (Extended)", True)
        lut.RescaleTransferFunction(-2, 1)
        display.SetScalarBarVisibility(views[index], True)
        bar = GetScalarBar(lut, views[index])
        bar.TitleColor = [0.1, 0.15, 0.2]
        bar.LabelColor = [0.1, 0.15, 0.2]
        view = views[index]
        view.CameraPosition = [10, -13, 8]
        view.CameraFocalPoint = [-0.5, 0, 1.25]
        view.CameraViewUp = [0, 0, 1]
        view.ResetCamera()
        label = Text()
        label.Text = (
            "COM PAINEIS" if index else "SEM PAINEIS"
        ) + " | Cp | t=0.1 s\nDiagnostico: nao convergido"
        text = Show(label, view)
        text.FontSize = 13
        text.Color = [0.1, 0.15, 0.2]
        if index:
            body_display = Show(pressure, views[2])
            ColorBy(body_display, None)
            body_display.DiffuseColor = [0.25, 0.3, 0.35]
    volume = OpenFOAMReader(
        registrationName="Escoamento com paineis",
        FileName=str(args.snapshots / "02_modificado_b_com_paineis/caso.foam"),
    )
    volume.CaseType = "Decomposed Case"
    volume.MeshRegions = ["internalMesh"]
    volume.CellArrays = ["U", "p"]
    section = Slice(registrationName="Corte longitudinal da velocidade", Input=volume)
    section.SliceType = "Plane"
    section.SliceType.Origin = [0, 0, 1]
    section.SliceType.Normal = [0, 1, 0]
    section.UpdatePipeline(0.1)
    display = Show(section, views[2])
    ColorBy(display, ("POINTS", "U", "Magnitude"))
    speed = GetColorTransferFunction("U")
    speed.ApplyPreset("Viridis (matplotlib)", True)
    speed.RescaleTransferFunction(0, 45)
    display.SetScalarBarVisibility(views[2], True)
    bar = GetScalarBar(speed, views[2])
    bar.TitleColor = [0.1, 0.15, 0.2]
    bar.LabelColor = [0.1, 0.15, 0.2]
    Hide(volume, views[2])
    views[2].CameraPosition = [-1.5, -22, 1.7]
    views[2].CameraFocalPoint = [-1.5, 0, 1.7]
    views[2].CameraViewUp = [0, 0, 1]
    views[2].CameraParallelProjection = 1
    views[2].CameraParallelScale = 5.8
    label = Text()
    label.Text = "VELOCIDADE [m/s] — CORTE CENTRAL\nEscoamento da direita para a esquerda\nSnapshot completo: t=0.1 s; nao e media final"
    display = Show(label, views[2])
    display.FontSize = 12
    display.Color = [0.1, 0.15, 0.2]
    layout.SetSize(1600, 900)
    GetAnimationScene().AnimationTime = 0.1
    RenderAllViews()
    SaveState(str(args.destino / "inspecao_cfd_modificado.pvsm"))
    SaveScreenshot(
        str(args.destino / "inspecao_cfd_modificado.png"),
        layout,
        ImageResolution=[1600, 900],
    )


if __name__ == "__main__":
    main()
