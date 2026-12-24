#!/bin/bash
#SBATCH -J uma_rerun
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1 -c 12 -t 02:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/uma_rerun.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/uma_rerun.%j.log
set -x; export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_uma/bin/python
cd $PROJECT_ROOT/PZn_Data
G=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F, '{gsub(/ /,"");if($2<2000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${G:-0}
echo "UMA rerun on GPU $CUDA_VISIBLE_DEVICES $(hostname) $(date)"

echo "===== #1: UMA single-points on pentamer y-slip (identical MACE geoms) ====="
$PY - <<'PYEOF'
import re,glob,warnings,numpy as np; warnings.filterwarnings("ignore")
from ase.io import read
from fairchem.core import pretrained_mlip, FAIRChemCalculator
calc=FAIRChemCalculator(pretrained_mlip.get_predict_unit("uma-s-1p2",device="cuda"),task_name="omol")
mc={}
for ln in open("results/STACK_pentamer_yslip/relax.log"):
    m=re.search(r"d=([\d.]+).*E=(-?[\d.]+) eV",ln)
    if m: mc[float(m[1])]=float(m[2])
rows=[]
for f in sorted(glob.glob("results/STACK_pentamer_yslip/relaxed_d*.xyz")):
    d=float(re.search(r"relaxed_d([\d.]+)",f).group(1))
    at=read(f); at.info["charge"]=0; at.info["spin"]=1; at.calc=calc
    rows.append((d, mc.get(d,np.nan), at.get_potential_energy()))
mmin=min(r[1] for r in rows); umin=min(r[2] for r in rows); K=23.06; ni=4
print("  pentamer y-slip (dE/interface kcal/mol):  d  MACE  UMA")
for d,Em,Eu in sorted(rows,reverse=True): print(f"   {d:.2f}  {(Em-mmin)*K/ni:6.1f}  {(Eu-umin)*K/ni:6.1f}")
print(f"  -> optimum: MACE={min(rows,key=lambda r:r[1])[0]:.2f}  UMA={min(rows,key=lambda r:r[2])[0]:.2f}")
PYEOF

echo "===== #2: INDEPENDENT UMA re-relaxation (from seeds, same eclipsed-column protocol) ====="
T="5.0,4.5,4.0,3.6,3.4,3.2,3.0"
$PY relax_driver.py --seed seeds/PZn_dimer_phenyl76.xyz  --nlayers 2 --mode eclipsed --targets $T --out results/UMA_dimer_eclipsed --device cuda --model uma-s-1p2 --fmax 0.05 --steps 400 || echo FAIL uma-dimer
$PY relax_driver.py --seed seeds/PZn_trimer_yslip15.xyz  --nlayers 3 --mode eclipsed --targets $T --out results/UMA_trimer_yslip   --device cuda --model uma-s-1p2 --fmax 0.05 --steps 400 || echo FAIL uma-trimer
echo "=== UMA independent optima ==="
for s in UMA_dimer_eclipsed UMA_trimer_yslip; do echo "## $s"; grep "^\[eclipsed" results/$s/relax.log; done
echo done $(date)
