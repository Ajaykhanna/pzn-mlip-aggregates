#!/bin/bash
set -x
BASEPY=python3
ENV=$PROJECT_ROOT/envs/pzn_x86
PY=$ENV/bin/python
PIP=$ENV/bin/pip
LOG=$PROJECT_ROOT/PZn_Data/build_env_x86.log

if [ ! -x "$PY" ]; then
  $BASEPY -m venv $ENV
fi
$PY -m pip install --upgrade pip setuptools wheel
if ! $PIP install "torch" --index-url https://download.pytorch.org/whl/cu126 ; then
  echo "cu126 failed -> cu124"; $PIP install "torch" --index-url https://download.pytorch.org/whl/cu124
fi
$PIP install numpy scipy ase
$PIP install mace-torch
$PIP install "git+https://github.com/WillBaldwin0/graph_electrostatics.git@v0.4.0"

echo "=== VERSIONS ==="
$PY -c "import torch,ase,mace;print('torch',torch.__version__,'ase',ase.__version__,'mace',mace.__version__)"

echo "=== CPU verify + checkpoint pre-cache (polar-1-l) ==="
$PY - <<'PYEOF'
import numpy as np
from ase import Atoms
els=[];xyz=[]
for line in open("$PROJECT_ROOT/PZn_Data/PZN_Monomer_Optimized.com"):
    p=line.split()
    if len(p)==4:
        try:c=list(map(float,p[1:]))
        except:continue
        els.append(p[0]);xyz.append(c)
at=Atoms(symbols=els,positions=xyz)
at.info["charge"]=0;at.info["spin"]=1;at.info["external_field"]=[0.,0.,0.]
from mace.calculators import mace_polar
calc=mace_polar(model="polar-1-l",device="cpu",default_dtype="float32")
at.calc=calc
e=at.get_potential_energy();f=at.get_forces()
print("CPU single-point OK  E=%.4f eV |Fmax|=%.4f natoms=%d"%(e,np.abs(f).max(),len(at)))
PYEOF
echo "=== BUILD DONE $(date) ==="
