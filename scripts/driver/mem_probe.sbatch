#!/bin/bash
#SBATCH -J pzn_mem
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1
#SBATCH -c 8
#SBATCH -t 00:40:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/mem_probe.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/mem_probe.%j.log
set -x
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $PROJECT_ROOT/PZn_Data
FREE_GPU=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | awk -F, '{gsub(/ /,"");if($2<2000){print $1; exit}}')
export CUDA_VISIBLE_DEVICES=${FREE_GPU:-1}
echo "Using GPU $CUDA_VISIBLE_DEVICES"
$PY - <<'PYEOF'
import torch, numpy as np
from ase.io import read
from mace.calculators import mace_polar
print("== MACE-POLAR-1-L peak GPU memory (single-point energy+forces) ==")
def run(path, dtype):
    at=read(path); at.info["charge"]=0; at.info["spin"]=1; at.info["external_field"]=[0.,0.,0.]
    calc=mace_polar(model="polar-1-l", device="cuda", default_dtype=dtype)
    at.calc=calc
    torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
    try:
        at.get_potential_energy(); at.get_forces()
        return torch.cuda.max_memory_allocated()/1e9
    except torch.OutOfMemoryError:
        return None
for name in ["trimer","tetramer","pentamer"]:
    p=f"seeds/PZn_{name}_rot90.xyz"; n=len(read(p))
    for dt in ["float32","float64"]:
        m=run(p, dt)
        print(f"{name:9s} n={n:4d} {dt}: {'OOM(>40GB)' if m is None else f'{m:.2f} GB'}")
PYEOF
echo "=== done $(date) ==="
