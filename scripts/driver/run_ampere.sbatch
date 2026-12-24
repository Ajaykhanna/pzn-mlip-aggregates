#!/bin/bash
#SBATCH -J pzn_dimers
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1
#SBATCH -c 16
#SBATCH -t 04:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_ampere.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_ampere.%j.log
set -x
BASE=$PROJECT_ROOT/PZn_Data
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $BASE
echo "HOST=$(hostname) $(date)"
# pick a free GPU (these nodes don't manage GPUs via SLURM)
nvidia-smi --query-gpu=index,name,memory.used,memory.total --format=csv,noheader
FREE_GPU=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | awk -F',' '{gsub(/ /,"");if($2<1000){print $1; exit}}')
export CUDA_VISIBLE_DEVICES=${FREE_GPU:-0}
echo "Using CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES"

echo "=== GPU verify + peak-memory probe (monomer, dimer, pentamer) ==="
$PY - <<'PYEOF'
import numpy as np, torch
from ase.io import read
from mace.calculators import mace_polar
print("torch", torch.__version__, "cuda", torch.cuda.is_available(), torch.cuda.get_device_name(0))
calc=mace_polar(model="polar-1-l", device="cuda", default_dtype="float64")
def probe(path, n):
    at=read(path); at.info["charge"]=0; at.info["spin"]=1; at.info["external_field"]=[0.,0.,0.]
    at.calc=calc
    torch.cuda.reset_peak_memory_stats()
    e=at.get_potential_energy(); f=at.get_forces()
    peak=torch.cuda.max_memory_allocated()/1e9
    print(f"{n:9s} natoms={len(at):4d}  E={e:.3f} eV  |Fmax|={np.abs(f).max():.3f}  peakGPU={peak:.2f} GB")
probe("PZN_Monomer_Optimized_ase.xyz" if False else "seeds/PZn_dimer_rot90.xyz", "dimer")
probe("seeds/PZn_pentamer_rot90.xyz", "pentamer(float64)")
# float32 pentamer for comparison
calc32=mace_polar(model="polar-1-l", device="cuda", default_dtype="float32")
at=read("seeds/PZn_pentamer_rot90.xyz"); at.info["charge"]=0; at.info["spin"]=1; at.info["external_field"]=[0.,0.,0.]; at.calc=calc32
torch.cuda.reset_peak_memory_stats(); at.get_potential_energy()
print(f"pentamer(float32) peakGPU={torch.cuda.max_memory_allocated()/1e9:.2f} GB")
PYEOF

echo "=== DIMER COMPRESSION SCANS (4 registries) ==="
TARGETS="5.0,4.5,4.0,3.8,3.6,3.4"
for reg in rot90 rot45diag eclipsed_exp yslip; do
  echo "---- dimer $reg ----"
  CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES $PY relax_driver.py \
     --seed seeds/PZn_dimer_${reg}.xyz --nlayers 2 --mode scan --targets $TARGETS \
     --out results/dimer_${reg} --device cuda --dtype float64 --model polar-1-l \
     --fmax 0.05 --steps 400 || echo "FAILED $reg"
done
echo "=== SUMMARY ==="
for reg in rot90 rot45diag eclipsed_exp yslip; do
  echo "## $reg"; grep -A8 "^# summary" results/dimer_${reg}/relax.log 2>/dev/null
done
echo "=== done $(date) ==="
