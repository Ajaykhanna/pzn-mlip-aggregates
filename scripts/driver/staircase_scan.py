#!/usr/bin/env python
"""#1: Uniform x-staircase slip scan of an N-stack at fixed plane separation.
Zn of layer k fixed at (k*sx, 0, k*d) -- a coherent staircase along the long/x axis --
everything else relaxed. Tests whether the dimer's per-interface x-slip (J) preference
tiles/persists/frustrates in a longer stack. Compare E/interface to the dimer slip map."""
import argparse, numpy as np, os, time
from ase import Atoms
from ase.io import write
from ase.optimize import FIRE
from ase.constraints import FixCartesian

ap=argparse.ArgumentParser()
ap.add_argument("--nlayers", type=int, default=3)
ap.add_argument("--d", type=float, default=3.4)
ap.add_argument("--sx", default="0,1,2,3,4,5,6")
ap.add_argument("--out", required=True)
ap.add_argument("--model", default="polar-1-l")
ap.add_argument("--dtype", default="float32")
ap.add_argument("--fmax", type=float, default=0.05)
ap.add_argument("--steps", type=int, default=350)
a=ap.parse_args(); os.makedirs(a.out, exist_ok=True)

def get_calc():
    if a.model.startswith("uma"):
        from fairchem.core import pretrained_mlip, FAIRChemCalculator
        return FAIRChemCalculator(pretrained_mlip.get_predict_unit(a.model,device="cuda"),task_name="omol")
    from mace.calculators import mace_polar
    return mace_polar(model=a.model, device="cuda", default_dtype=a.dtype)
calc=get_calc()

# reoriented monomer
els=[];xyz=[]
for line in open("PZN_Monomer_Optimized.com"):
    p=line.split()
    if len(p)==4:
        try:c=list(map(float,p[1:]))
        except:continue
        els.append(p[0]);xyz.append(c)
els=np.array(els);xyz=np.array(xyz)
zn=int(np.where(els=="Zn")[0][0]);Nidx=np.where(els=="N")[0]
pyr=Nidx[np.argsort(np.linalg.norm(xyz[Nidx]-xyz[zn],axis=1))[:4]]
core=np.vstack([xyz[zn],xyz[pyr]]);_,_,Vt=np.linalg.svd(core-core.mean(0));nrm=Vt[2]/np.linalg.norm(Vt[2])
z=np.array([0,0,1.]);v=np.cross(nrm,z);s=np.linalg.norm(v);c=np.dot(nrm,z)
vx=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);R=np.eye(3)+vx+vx@vx*((1-c)/s**2)
mono=(xyz-xyz[zn])@R.T
m=len(els); VDW={"H":1.20,"C":1.70,"N":1.55,"O":1.52,"Zn":1.39}
logf=open(f"{a.out}/staircase.log","w",buffering=1)
def log(*x): print(*x); print(*x,file=logf)
log(f"# uniform x-staircase, N={a.nlayers}, d={a.d} A, model={a.model}")
log(f"# sx(A/layer)  E(eV)  dE/interface(kcal vs sx=0)  minContact(A)  ZnNmax")
res=[]
sxs=[float(x) for x in a.sx.split(",")]
for sx in sxs:
    coords=np.vstack([mono+np.array([k*sx,0,k*a.d]) for k in range(a.nlayers)])
    at=Atoms(symbols=np.concatenate([els]*a.nlayers), positions=coords)
    at.info["charge"]=0; at.info["spin"]=1; at.info["external_field"]=[0.,0.,0.]; at.calc=calc
    zns=[k*m+zn for k in range(a.nlayers)]
    at.set_constraint(FixCartesian(zns, mask=[True,True,True]))
    t0=time.time(); FIRE(at, maxstep=0.1, logfile=f"{a.out}/fire_sx{sx:.1f}.log").run(fmax=a.fmax, steps=a.steps)
    E=at.get_potential_energy(); p=at.get_positions()
    # worst adjacent-interface min contact
    mind=99
    for k in range(a.nlayers-1):
        A=p[k*m:(k+1)*m]; B=p[(k+1)*m:(k+2)*m]
        mind=min(mind, float(np.linalg.norm(A[:,None,:]-B[None,:,:],axis=2).min()))
    znn=max(np.sort(np.linalg.norm(p[Nidx if False else np.where(np.concatenate([els]*a.nlayers)=='N')[0]]-p[zi],axis=1))[:4].max() for zi in zns)
    res.append((sx,E,mind,znn)); write(f"{a.out}/stair_sx{sx:.1f}.xyz", at)
    log(f"  {sx:4.1f} {E:14.3f}   {'':4}   mc={mind:.2f}  ZnN={znn:.3f}  t={time.time()-t0:.0f}s")
E0=[e for sx,e,_,_ in res if sx==0][0]; ni=a.nlayers-1; K=23.06
log("# summary: sx  dE/interface(kcal/mol vs sx=0)  minC  ZnNmax")
for sx,E,mind,znn in res: log(f"  {sx:4.1f}  {(E-E0)*K/ni:+7.1f}  {mind:.2f}  {znn:.3f}")
best=min(res,key=lambda r:r[1]); log(f"# MIN at sx={best[0]:.1f}  dE/interface={ (best[1]-E0)*K/ni:+.1f} kcal/mol")
