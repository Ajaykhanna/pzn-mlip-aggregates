#!/bin/bash
#SBATCH -J pzn_env
#SBATCH -A <account>
#SBATCH -p shared-<gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1
#SBATCH -c 8
#SBATCH -t 02:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/setup_env.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/setup_env.%j.log
set -x
echo "HOST=$(hostname) ARCH=$(uname -m) DATE=$(date)"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader || true
echo "--- internet check ---"; timeout 10 curl -sI https://pypi.org | head -1
echo "--- pytorch index check ---"; timeout 10 curl -sI https://download.pytorch.org | head -1

export MAMBA_ROOT_PREFIX=$HOME/micromamba
MM=$MAMBA_ROOT_PREFIX/micromamba
ENV=$MAMBA_ROOT_PREFIX/envs/pzn_mace
PY=$ENV/bin/python
PIP=$ENV/bin/pip

if [ ! -x "$PY" ]; then
  $MM create -y -p $ENV python=3.11 pip
fi
$PY --version
$PIP install --upgrade pip setuptools wheel

# --- PyTorch (aarch64 + CUDA for GH200 sm_90). Try cu126, fall back to cu124 ---
if ! $PIP install "torch" --index-url https://download.pytorch.org/whl/cu126 ; then
  echo "cu126 failed, trying cu124"
  $PIP install "torch" --index-url https://download.pytorch.org/whl/cu124
fi

$PIP install numpy scipy ase
$PIP install mace-torch
$PIP install "git+https://github.com/WillBaldwin0/graph_electrostatics.git@v0.4.0"

echo "=== VERIFY TORCH/GPU ==="
$PY - <<'PYEOF'
import torch, platform
print("arch", platform.machine(), "torch", torch.__version__)
print("cuda available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("device:", torch.cuda.get_device_name(0), "cc", torch.cuda.get_device_capability(0))
    x=torch.randn(1000,1000,device="cuda"); print("matmul ok:", float((x@x).sum())!=0.0)
PYEOF

echo "=== VERIFY MACE-POLAR single point on monomer ==="
$PY - <<'PYEOF'
import numpy as np, ase
from ase import Atoms
els=[]; xyz=[]
for line in open("$PROJECT_ROOT/PZn_Data/PZN_Monomer_Optimized.com"):
    p=line.split()
    if len(p)==4:
        try: c=list(map(float,p[1:]))
        except: continue
        els.append(p[0]); xyz.append(c)
at=Atoms(symbols=els, positions=xyz)
at.info["charge"]=0; at.info["spin"]=1
try:
    from mace.calculators import mace_polar
    calc=mace_polar(model="polar-1-l", device="cuda", default_dtype="float64")
    at.calc=calc
    e=at.get_potential_energy(); f=at.get_forces()
    print("MACE-POLAR-1-L OK. E=%.4f eV  |Fmax|=%.4f eV/A  natoms=%d"%(e, np.abs(f).max(), len(at)))
except Exception as ex:
    import traceback; traceback.print_exc()
    print("MACE-POLAR load/eval FAILED:", ex)
PYEOF
echo "=== DONE $(date) ==="
