"""Executar com pvpython: exporta geometria e campos da iteração 8500.

Não renderiza, não altera os campos e não calcula uma média em tempo físico.
"""
from pathlib import Path
import numpy as np
from paraview.simple import OpenFOAMReader, ExtractSurface, Triangulate, MergeBlocks, Slice
from paraview import servermanager
from vtkmodules.util.numpy_support import vtk_to_numpy

DEST = Path('/tmp/tibira_review/STF_MotorHome/relatorio/dados_revisao/cfd_forcas_reintegradas')
CASES = Path('/tmp/tibira_review/cfd_posprocessamento')


def export(proxy, filename):
    merged = MergeBlocks(Input=proxy)
    surface = ExtractSurface(Input=merged)
    tri = Triangulate(Input=surface)
    tri.UpdatePipeline(8500)
    data = servermanager.Fetch(tri)
    arrays = dict(points=vtk_to_numpy(data.GetPoints().GetData()),
                  faces=vtk_to_numpy(data.GetPolys().GetData()).reshape(-1, 4)[:, 1:])
    for key in ['p', 'U']:
        array = data.GetCellData().GetArray(key)
        if array is not None:
            arrays[key] = vtk_to_numpy(array)
    np.savez_compressed(DEST/filename, **arrays)
    print(filename, {k: v.shape for k, v in arrays.items()}, flush=True)


for label in ['02_modificado_a_sem_paineis', '02_modificado_b_com_paineis']:
    marker = CASES/label/'caso.foam'
    marker.touch()
    reader = OpenFOAMReader(FileName=str(marker))
    reader.CaseType = 'Decomposed Case'
    reader.UpdatePipelineInformation()
    reader.MeshRegions = ['patch/aurora'] + (['patch/pv'] if '_b_' in label else [])
    reader.CellArrays = ['p', 'U']
    reader.UpdatePipeline(8500)
    export(reader, label+'_superficie.npz')
    if '_b_' in label:
        volume = OpenFOAMReader(FileName=str(marker))
        volume.CaseType = 'Decomposed Case'
        volume.UpdatePipelineInformation()
        volume.MeshRegions = ['internalMesh']
        volume.CellArrays = ['p', 'U']
        cut = Slice(Input=volume)
        cut.SliceType = 'Plane'
        cut.SliceType.Origin = [0, 0, 1]
        cut.SliceType.Normal = [0, 1, 0]
        export(cut, 'equipado_corte_y0.npz')
