#!/bin/bash
#SBATCH -J pzn_bindcorr
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1
#SBATCH -c 8
#SBATCH -t 00:30:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/MACE_binding/corrected_gpu.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/MACE_binding/corrected_gpu.%j.log
set -x
BASE=$PROJECT_ROOT/PZn_Data
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $BASE
FREE_GPU=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | awk -F',' '{gsub(/ /,"");if($2<1000){print $1; exit}}')
export CUDA_VISIBLE_DEVICES=${FREE_GPU:-0}
$PY - <<'PYEOF'
from ase.io import read
from ase import Atoms
from ase.optimize import FIRE
from mace.calculators import mace_polar
import numpy as np, torch
K=23.060612; NAT=155
calc=mace_polar(model="polar-1-l", device="cuda", default_dtype="float64")
def setinfo(a): a.info["charge"]=0;a.info["spin"]=1;a.info["external_field"]=[0.,0.,0.];return a
def E(a): setinfo(a); a.calc=calc; return a.get_potential_energy()
def mono_from(at,i):
    s=at[i*NAT:(i+1)*NAT]; return Atoms(numbers=s.get_atomic_numbers(),positions=s.get_positions())
dimer=read("results/VERIFY_yslip_dimer/relaxed_d3.40.xyz")
mono=mono_from(dimer,0); setinfo(mono); mono.calc=calc
FIRE(mono,logfile=None).run(fmax=0.05,steps=3000)
fmax=float(np.abs(mono.get_forces()).max()); Erel=mono.get_potential_energy()
print(f"RESULT relaxed_mono E={Erel:.4f} eV final_fmax={fmax:.4f} converged={fmax<0.05}")
STK={"slipped":[("dimer","VERIFY_yslip_dimer"),("trimer","STACK_trimer_yslip"),("tetramer","STACK_tetramer_yslip"),("pentamer","STACK_pentamer_yslip")],
     "eclipsed":[("dimer","VERIFY_eclipsed_phenyl76"),("trimer","STACK_trimer"),("tetramer","STACK_tetramer")]}
print("RESULT  reg      size      N  inter/if  bind/if  inter/mol  bind/mol  defo/mono")
for reg,items in STK.items():
    for name,rdir in items:
        at=read(f"results/{rdir}/relaxed_d3.40.xyz"); n=len(at)//NAT
        Estk=E(at); Einpl=[E(mono_from(at,i)) for i in range(n)]
        inter=(Estk-sum(Einpl))*K; bind=(Estk-n*Erel)*K
        defo=(sum(Einpl)-n*Erel)*K/n
        print(f"RESULT  {reg:8s} {name:8s} {n:>2} {inter/(n-1):8.1f} {bind/(n-1):8.1f} {inter/n:9.1f} {bind/n:9.1f} {defo:8.1f}")
PYEOF
echo "DONE $(date)"
