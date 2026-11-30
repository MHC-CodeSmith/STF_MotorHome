from pathlib import Path
import json,hashlib
base=Path('/home/hipolito/stf-aero-cache')
for phase in ['precision_v1_quality','precision_v2_quality']:
 for c in sorted((base/phase).iterdir()):
  if not (c/'entrada_comparacao.json').exists():continue
  p=c/'system/snappyHexMeshDict';s=p.read_text().replace('maxNonOrtho 65;','maxNonOrtho 60;').replace('maxBoundarySkewness 4; maxInternalSkewness 4;','maxBoundarySkewness 2; maxInternalSkewness 2;').replace('minFaceWeight .02;','minFaceWeight .1;').replace('minVolRatio .01;','minVolRatio .05;').replace('minDeterminant .001;','minDeterminant .01;')
  if phase=='precision_v1_quality':s=s.replace('addLayers true;','addLayers false;')
  else:s=s.replace('nGrow 0;','nGrow 1;').replace('nBufferCellsNoExtrude 1;','nBufferCellsNoExtrude -1;').replace('minThickness .1;','minThickness .2;')
  p.write_text(s)
  q=s.split('meshQualityControls {',1)[1].split('writeFlags',1)[0];q=q[:q.rfind('}')]
  (c/'system/meshQualityDict').write_text('FoamFile {version 2.0; format ascii; class dictionary; object meshQualityDict;}\n'+q+'\n')
  p=c/'system/fvSolution';s=p.read_text().replace('p .3;','p 1;').replace('SIMPLE {','SIMPLE {consistent yes;').replace('U .7; k .7; omega .7;','U .5; k .5; omega .5;').replace('solvers {','solvers {\n Phi {solver GAMG; tolerance 1e-8; relTol 0; smoother GaussSeidel;}')
  p.write_text(s+'\npotentialFlow {nNonOrthogonalCorrectors 10;}\n')
  p=c/'system/fvSchemes';p.write_text(p.read_text().replace('default Gauss linear;','default cellLimited Gauss linear 1;'))
  p=c/'system/controlDict';s=p.read_text().replace('endTime 2000;','endTime 3000;').replace('writeInterval 200;','writeInterval 100;')
  s=s.replace('functions {','functions { fieldExtrema {type fieldMinMax; libs ("libfieldFunctionObjects.so"); fields (U p k omega nut); mode magnitude; log yes; writeToFile true; executeControl timeStep; executeInterval 25; writeControl timeStep; writeInterval 25;} ',1)
  p.write_text(s)
  r=json.loads((c/'entrada_comparacao.json').read_text());r['requested_layers']=0 if phase=='precision_v1_quality' else 5;r['wall_layer_protocol']='none: initial wall-function comparison' if phase=='precision_v1_quality' else 'relative layers; nGrow=1; minimum thickness=.2; normal truncation disabled with buffer=-1; achieved layers must be inspected';r['mesh_max_skewness']=2;r['mesh_min_face_weight']=.1;r['mesh_max_nonorthogonality_deg']=60;r['pressure_relaxation']=1.;r['pressure_velocity_coupling']='SIMPLEC';r['minimum_layer_stack_relative']=.2 if phase=='precision_v2_quality' else None;r['U_k_omega_relaxation']=.5
  (c/'entrada_comparacao.json').write_text(json.dumps(r,indent=2)+'\n')
  (c/'quality_recovery_protocol.json').write_text(json.dumps({'origin':'Same v6 geometry and physical inputs; stronger mesh quality, no layers on initial grid, relative layers on finer grid with stricter quality and no normal truncation','physical_validation':False,'validated_cd':None},indent=2)+'\n')
