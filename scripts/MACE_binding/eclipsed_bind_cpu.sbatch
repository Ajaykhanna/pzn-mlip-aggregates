#!/bin/bash
#SBATCH -J pzn_eclbind_cpu
#SBATCH -A <account>
#SBATCH -p general
#SBATCH --qos=normal
#SBATCH -N 1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=64G
#SBATCH -t 00:30:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/MACE_binding/eclipsed_bind_cpu.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/MACE_binding/eclipsed_bind_cpu.%j.log
BASE=$PROJECT_ROOT/PZn_Data
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $BASE; export OMP_NUM_THREADS=32
$PY - <<'PYEOF'
from ase.io import read
from mace.calculators import mace_polar
K=23.060612; NAT=155; Erel=-158576.3132
calc=mace_polar(model="polar-1-l", device="cpu", default_dtype="float64")
def E(a): a.info["charge"]=0;a.info["spin"]=1;a.info["external_field"]=[0.,0.,0.];a.calc=calc;return a.get_potential_energy()
for name,rdir in [("trimer","STACK_trimer"),("tetramer","STACK_tetramer")]:
    at=read(f"results/{rdir}/relaxed_d3.40.xyz"); n=len(at)//NAT
    Estk=E(at); bind=(Estk-n*Erel)*K
    print(f"RESULT eclipsed {name:8s} N={n} binding/if={bind/(n-1):.1f} binding/mol={bind/n:.1f}",flush=True)
print("ALLDONE",flush=True)
PYEOF
