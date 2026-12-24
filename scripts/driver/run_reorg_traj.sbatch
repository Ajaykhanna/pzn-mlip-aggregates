#!/bin/bash
#SBATCH -J pzn_reorgtraj
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1 -c 8 -t 00:40:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_reorg_traj.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_reorg_traj.%j.log
set -x; export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $PROJECT_ROOT/PZn_Data
G=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F, '{gsub(/ /,"");if($2<2000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${G:-0}
echo "reorg trajectory on GPU $CUDA_VISIBLE_DEVICES $(hostname) $(date)"
# adiabatic eclipsed compression WITH trajectories (now default)
$PY relax_driver.py --seed seeds/PZn_dimer_phenyl76.xyz --nlayers 2 --mode eclipsed \
   --targets 5.0,4.5,4.0,3.6,3.4 --out results/TRAJ_dimer_reorg --device cuda --model polar-1-l --dtype float32 --fmax 0.05 --steps 300
echo "=== post-process: concatenate traj -> movie xyz + per-frame E & phenyl angle ==="
$PY - <<'PYEOF'
import numpy as np, glob, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from ase.io import read, write
# fixed meso-phenyl indices from monomer
els=[];x0=[]
for line in open("PZN_Monomer_Optimized.com"):
    p=line.split()
    if len(p)==4:
        try:c=list(map(float,p[1:]))
        except:continue
        els.append(p[0]);x0.append(c)
els=np.array(els);x0=np.array(x0);mN=len(els)
zn=int(np.where(els=="Zn")[0][0]);Nidx=np.where(els=="N")[0]
pyr=list(Nidx[np.argsort(np.linalg.norm(x0[Nidx]-x0[zn],axis=1))[:4]])
core=np.vstack([x0[zn],x0[pyr]]);_,_,V=np.linalg.svd(core-core.mean(0));nn=V[2]
z=np.array([0,0,1.]);v=np.cross(nn,z);s=np.linalg.norm(v);c=np.dot(nn,z)
K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);R=np.eye(3)+K+K@K*((1-c)/s**2)
cl=(x0-x0[zn])@R.T
phen=[[i for i in range(mN) if els[i]=="C" and abs(cl[i,0])<2.6 and sgn*cl[i,1]>4 and abs(cl[i,1])<9] for sgn in (1,-1)]
def cnorm(x,off):
    idx=[zn+off]+[i+off for i in pyr]; cc=x[idx]-x[idx].mean(0);_,_,V=np.linalg.svd(cc);return V[2]
def meanphenyl(x):
    a=[]
    for off in (0,mN):
        cn=cnorm(x,off)
        for ph in phen:
            idx=[i+off for i in ph]; rc=x[idx]-x[idx].mean(0);_,_,V=np.linalg.svd(rc)
            a.append(np.degrees(np.arccos(min(1,abs(np.dot(V[2],cn))))))
    return np.mean(a)
frames=[]; E=[]; ph=[]
for d in ["5.00","4.50","4.00","3.60","3.40"]:
    for at in read(f"results/TRAJ_dimer_reorg/traj_{d}.traj", index=":"):
        frames.append(at); E.append(at.get_potential_energy()); ph.append(meanphenyl(at.get_positions()))
write("results/TRAJ_dimer_reorg/reorg_movie.xyz", frames)   # multi-frame, view in VMD/OVITO/ase gui
E=np.array(E); ph=np.array(ph)
fig,ax1=plt.subplots(figsize=(7,4.4))
ax1.plot((E-E.min())*23.06,color="#1b9e77"); ax1.set_xlabel("trajectory frame (5.0->3.4 A compression)")
ax1.set_ylabel("energy above final (kcal/mol)",color="#1b9e77"); ax1.set_ylim(0,None)
ax2=ax1.twinx(); ax2.plot(ph,color="#d95f02"); ax2.set_ylabel("mean meso-phenyl tilt (deg)",color="#d95f02")
plt.title("Eclipsed dimer nucleus: energy drop + meso-phenyl reorganization"); plt.tight_layout()
plt.savefig("figures/phenyl_reorg_trajectory.png",dpi=150)
print(f"movie: {len(frames)} frames -> results/TRAJ_dimer_reorg/reorg_movie.xyz")
print(f"phenyl tilt: start {ph[0]:.0f} deg -> end {ph[-1]:.0f} deg; energy dropped {(E[0]-E[-1])*23.06:.0f} kcal/mol over run")
PYEOF
echo done $(date)
