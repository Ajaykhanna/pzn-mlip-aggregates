#!/bin/bash
#SBATCH -J pzn_deform
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1
#SBATCH -c 8
#SBATCH -t 00:20:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/MACE_binding/deform_gpu.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/MACE_binding/deform_gpu.%j.log
set -x
BASE=$PROJECT_ROOT/PZn_Data
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $BASE
FREE_GPU=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | awk -F',' '{gsub(/ /,"");if($2<1000){print $1; exit}}')
export CUDA_VISIBLE_DEVICES=${FREE_GPU:-0}
echo "HOST=$(hostname) GPU=$CUDA_VISIBLE_DEVICES $(date)"
$PY - <<'PYEOF'
from ase.io import read
from ase import Atoms
from ase.optimize import FIRE
from mace.calculators import mace_polar
import torch
K=23.060612; NAT=155
print("cuda", torch.cuda.is_available(), torch.cuda.get_device_name(0))
calc=mace_polar(model="polar-1-l", device="cuda", default_dtype="float64")
def setinfo(a): a.info["charge"]=0; a.info["spin"]=1; a.info["external_field"]=[0.,0.,0.]; return a
dimer=read("results/VERIFY_yslip_dimer/relaxed_d3.40.xyz"); Edim=-317155.3547
m=dimer[:NAT]; mono=Atoms(numbers=m.get_atomic_numbers(), positions=m.get_positions())
setinfo(mono); mono.calc=calc
E_inplace=mono.get_potential_energy()
FIRE(mono, logfile=None).run(fmax=0.05, steps=2000)
E_relaxed=mono.get_potential_energy()
defo=(E_inplace-E_relaxed)*K
print(f"RESULT E_mono_in_place = {E_inplace:.4f} eV")
print(f"RESULT E_mono_relaxed  = {E_relaxed:.4f} eV")
print(f"RESULT deformation_per_monomer = {defo:.1f} kcal/mol")
print(f"RESULT dimer_interaction_frozen = {(Edim-2*E_inplace)*K:.1f} kcal/mol")
print(f"RESULT dimer_binding_vs_relaxed = {(Edim-2*E_relaxed)*K:.1f} kcal/mol")
PYEOF
echo "DONE $(date)"
