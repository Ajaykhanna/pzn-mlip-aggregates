#!/bin/bash
#SBATCH -J pzn_eclbind
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1
#SBATCH -c 8
#SBATCH -t 00:20:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/MACE_binding/eclipsed_bind_gpu.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/MACE_binding/eclipsed_bind_gpu.%j.log
set -x
BASE=$PROJECT_ROOT/PZn_Data
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $BASE
FREE_GPU=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | awk -F',' '{gsub(/ /,"");if($2<1000){print $1; exit}}')
export CUDA_VISIBLE_DEVICES=${FREE_GPU:-0}
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
$PY - <<'PYEOF'
from ase.io import read
from mace.calculators import mace_polar
K=23.060612; NAT=155; Erel=-158576.3132   # converged isolated monomer (float64)
calc=mace_polar(model="polar-1-l", device="cuda", default_dtype="float64")
def E(a): a.info["charge"]=0;a.info["spin"]=1;a.info["external_field"]=[0.,0.,0.];a.calc=calc;return a.get_potential_energy()
for name,rdir in [("dimer","VERIFY_eclipsed_phenyl76"),("trimer","STACK_trimer"),("tetramer","STACK_tetramer")]:
    at=read(f"results/{rdir}/relaxed_d3.40.xyz"); n=len(at)//NAT
    Estk=E(at); bind=(Estk-n*Erel)*K
    print(f"RESULT eclipsed {name:8s} N={n} E_stack={Estk:.4f} binding/if={bind/(n-1):.1f} binding/mol={bind/n:.1f}")
PYEOF
echo "DONE $(date)"
