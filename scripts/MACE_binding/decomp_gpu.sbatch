#!/bin/bash
#SBATCH -J pzn_decomp
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1
#SBATCH -c 8
#SBATCH -t 00:20:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/MACE_binding/decomp_gpu.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/MACE_binding/decomp_gpu.%j.log
set -x
BASE=$PROJECT_ROOT/PZn_Data
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $BASE
FREE_GPU=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | awk -F',' '{gsub(/ /,"");if($2<1000){print $1; exit}}')
export CUDA_VISIBLE_DEVICES=${FREE_GPU:-0}
$PY - <<'PYEOF'
import numpy as np, collections
from ase.io import read
from ase import Atoms
from ase.neighborlist import natural_cutoffs, NeighborList
from mace.calculators import mace_polar
K=23.060612; NAT=155
calc=mace_polar(model="polar-1-l", device="cuda", default_dtype="float64")
def setinfo(a): a.info["charge"]=0;a.info["spin"]=1;a.info["external_field"]=[0.,0.,0.];return a
def peratom(a):
    setinfo(a); a.calc=calc; a.get_potential_energy()
    return np.array(a.get_potential_energies())   # per-atom eV
def core_mask(a):
    cut=natural_cutoffs(a, mult=1.2); nl=NeighborList(cut,self_interaction=False,bothways=True); nl.update(a)
    adj=[[] for _ in range(len(a))]
    for i in range(len(a)):
        idx,_=nl.get_neighbors(i)
        for j in idx: adj[i].append(int(j))
    zn=[i for i,s in enumerate(a.get_chemical_symbols()) if s=='Zn'][0]
    dist={zn:0}; q=collections.deque([zn])
    while q:
        u=q.popleft()
        for v in adj[u]:
            if v not in dist: dist[v]=dist[u]+1; q.append(v)
    return set(i for i,d in dist.items() if d<=3)   # Zn+N4+Ca+Cb+Cmeso = macrocycle
dim=read("results/VERIFY_yslip_dimer/relaxed_d3.40.xyz")
def sub(at,a,b):
    s=at[a:b]; return Atoms(numbers=s.get_atomic_numbers(),positions=s.get_positions())
edim=peratom(dim)
mA=sub(dim,0,NAT); mB=sub(dim,NAT,2*NAT)
eA=peratom(mA); eB=peratom(mB)
dA=edim[:NAT]-eA; dB=edim[NAT:]-eB
inter=(dA.sum()+dB.sum())*K
cA=core_mask(mA); cB=core_mask(mB)
core=(sum(dA[i] for i in cA)+sum(dB[i] for i in cB))*K
peri=inter-core
print(f"RESULT n_core_atoms_per_monomer = {len(cA)} (expect 25 = Zn+4N+20C macrocycle)")
print(f"RESULT interaction_total = {inter:.1f} kcal/mol")
print(f"RESULT core_macrocycle_contribution = {core:.1f} kcal/mol ({100*core/inter:.0f}%)")
print(f"RESULT periphery_contribution = {peri:.1f} kcal/mol ({100*peri/inter:.0f}%)")
PYEOF
echo "DONE $(date)"
