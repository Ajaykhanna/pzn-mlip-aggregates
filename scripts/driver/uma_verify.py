#!/usr/bin/env python
"""UMA-omol cross-check vs MACE-POLAR + max-size memory probe.
Part A: peak GPU memory for UMA single-points on eclipsed stacks N=1..12 -> biggest size.
Part B: UMA single-point energy curves on the IDENTICAL MACE-relaxed geometries -> PES agreement."""
import os, re, glob, warnings, numpy as np, torch
warnings.filterwarnings("ignore")
from ase import Atoms
from ase.io import read
from fairchem.core import pretrained_mlip, FAIRChemCalculator
K=23.06
pred=pretrained_mlip.get_predict_unit("uma-s-1p2", device="cuda")
calc=FAIRChemCalculator(pred, task_name="omol")

def prep(at):
    at.info["charge"]=0; at.info["spin"]=1; at.calc=calc; return at

# ---- reoriented monomer for on-the-fly stacks ----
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
core=np.vstack([xyz[zn],xyz[pyr]]);_,_,Vt=np.linalg.svd(core-core.mean(0));n=Vt[2]/np.linalg.norm(Vt[2])
z=np.array([0,0,1.]);v=np.cross(n,z);s=np.linalg.norm(v);c=np.dot(n,z)
vx=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);R=np.eye(3)+vx+vx@vx*((1-c)/s**2)
mono=(xyz-xyz[zn])@R.T

print("=== PART A: UMA-S-1p2 peak GPU memory vs stack size (eclipsed, 3.6 A, float32) ===")
for N in [1,2,3,4,5,6,8,10,12]:
    coords=np.vstack([mono+np.array([0,0,k*3.6]) for k in range(N)])
    at=prep(Atoms(symbols=np.concatenate([els]*N), positions=coords))
    torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
    try:
        E=at.get_potential_energy(); F=at.get_forces()
        print(f"  N={N:2d} atoms={len(at):4d}  E={E:12.2f} eV  |Fmax|={np.abs(F).max():.3f}  peakGPU={torch.cuda.max_memory_allocated()/1e9:.2f} GB")
    except torch.cuda.OutOfMemoryError:
        print(f"  N={N:2d} atoms={len(at):4d}  OOM (>40GB)"); break

def mace_curve(log):
    d2e={}
    for ln in open(log):
        m=re.search(r"d=([\d.]+).*E=(-?[\d.]+) eV",ln)
        if m: d2e[float(m[1])]=float(m[2])
    return d2e

print("\n=== PART B: cross-check on identical MACE-relaxed geometries (UMA single-points) ===")
for label, srcdir in [("dimer eclipsed","results/VERIFY_eclipsed_phenyl76"),
                      ("trimer y-slip","results/STACK_trimer_yslip"),
                      ("tetramer y-slip","results/STACK_tetramer_yslip")]:
    mc=mace_curve(f"{srcdir}/relax.log")
    rows=[]
    for f in sorted(glob.glob(f"{srcdir}/relaxed_d*.xyz")):
        d=float(re.search(r"relaxed_d([\d.]+)\.xyz",f).group(1))
        at=prep(read(f)); Eu=at.get_potential_energy()
        rows.append((d, mc.get(d,np.nan), Eu))
    if not rows: continue
    ni=1 if "dimer" in label else (2 if "trimer" in label else 3)
    mmin=min(r[1] for r in rows); umin=min(r[2] for r in rows)
    print(f"\n  {label} (dE per interface, kcal/mol):")
    print(f"  {'d(A)':>5} {'MACE':>7} {'UMA':>7}   (0 = each model's own min)")
    for d,Em,Eu in sorted(rows,reverse=True):
        print(f"  {d:5.2f} {(Em-mmin)*K/ni:7.1f} {(Eu-umin)*K/ni:7.1f}")
    dopt_m=min(rows,key=lambda r:r[1])[0]; dopt_u=min(rows,key=lambda r:r[2])[0]
    print(f"  -> optimum spacing: MACE={dopt_m:.2f} A,  UMA={dopt_u:.2f} A")
