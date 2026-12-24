#!/bin/bash
#SBATCH -J uma_penta
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1 -c 8 -t 00:30:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/uma_penta.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/uma_penta.%j.log
set -x; export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_uma/bin/python
cd $PROJECT_ROOT/PZn_Data
G=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F, '{gsub(/ /,"");if($2<2000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${G:-0}
$PY - <<'PYEOF'
import re,glob,warnings,numpy as np; warnings.filterwarnings("ignore")
from ase.io import read
from fairchem.core import pretrained_mlip, FAIRChemCalculator
calc=FAIRChemCalculator(pretrained_mlip.get_predict_unit("uma-s-1p2",device="cuda"),task_name="omol")
mc={}
for ln in open("results/STACK_pentamer_yslip/relax.log"):
    m=re.search(r"d=([\d.]+)\|",ln)
    m2=re.search(r"E=(-?[\d.]+) eV",ln)
    if m and m2: mc[float(m.group(1))]=float(m2.group(1))
rows=[]
for f in sorted(glob.glob("results/STACK_pentamer_yslip/relaxed_d*.xyz")):
    d=float(re.search(r"relaxed_d([\d.]+)\.xyz",f).group(1))
    at=read(f); at.info["charge"]=0; at.info["spin"]=1; at.calc=calc
    rows.append((d, mc.get(d,np.nan), at.get_potential_energy()))
K=23.06; ni=4; mmin=min(r[1] for r in rows); umin=min(r[2] for r in rows)
print("PENTAMER y-slip (dE/interface kcal/mol):   d    MACE    UMA")
for d,Em,Eu in sorted(rows,reverse=True): print(f"   {d:.2f}   {(Em-mmin)*K/ni:6.1f}  {(Eu-umin)*K/ni:6.1f}")
print(f"-> optimum: MACE={min(rows,key=lambda r:r[1])[0]:.2f}  UMA={min(rows,key=lambda r:r[2])[0]:.2f}")
PYEOF
echo done $(date)
