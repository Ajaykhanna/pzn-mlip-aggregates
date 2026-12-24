#!/usr/bin/env python
"""2D slip-energy map at FIXED plane separation for the eclipsed H-dimer.
Bottom Zn fixed at (0,0,0); top Zn fixed at (sx,sy,d) -- both fully constrained --
everything else (phenyls, core, arms) relaxes. Maps E(sx,sy) at given d.
sx = slip along long/arylethynyl axis (Q-dipole -> J-tending);
sy = slip along short axis (perp to dipole -> H-preserving).
STRONG TEST of whether a lateral slip gives a favorable ~3.4 A minimum, and if it stays H."""
import argparse, numpy as np, os, time
from ase.io import read, write
from ase.optimize import FIRE
from ase.constraints import FixCartesian

ap=argparse.ArgumentParser()
ap.add_argument("--seed", required=True)          # eclipsed dimer seed (phenyls as desired)
ap.add_argument("--d", type=float, default=3.4)   # plane separation
ap.add_argument("--sx", default="0,1,2,3,4")
ap.add_argument("--sy", default="0,1,2,3,4")
ap.add_argument("--out", required=True)
ap.add_argument("--dtype", default="float32")
ap.add_argument("--model", default="polar-1-l")
ap.add_argument("--fmax", type=float, default=0.05)
ap.add_argument("--steps", type=int, default=250)
a=ap.parse_args(); os.makedirs(a.out, exist_ok=True)
from mace.calculators import mace_polar
calc=mace_polar(model=a.model, device="cuda", default_dtype=a.dtype)
base=read(a.seed); base.info["charge"]=0; base.info["spin"]=1; base.info["external_field"]=[0.,0.,0.]
sym=np.array(base.get_chemical_symbols()); zns=[i for i,s in enumerate(sym) if s=="Zn"]
assert len(zns)==2, "slipmap expects a dimer"
m=len(base)//2
VDW={"H":1.20,"C":1.70,"N":1.55,"O":1.52,"Zn":1.39}; sr=np.array([VDW[s] for s in sym[:m]])
logf=open(os.path.join(a.out,"slipmap.log"),"w",buffering=1)
def log(*x): print(*x); print(*x,file=logf)
log(f"# slip map d={a.d} A  seed={os.path.basename(a.seed)}  dtype={a.dtype}")
log(f"# sx(long/J)  sy(short/H)  E(eV)  minContact(A)  ZnNmax(A)")
results=[]
sxs=[float(v) for v in a.sx.split(",")]; sys_=[float(v) for v in a.sy.split(",")]
for sx in sxs:
    for sy in sys_:
        at=base.copy(); at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc
        p=at.get_positions()
        # place bottom Zn at origin, top layer so top Zn -> (sx,sy,d)
        p[:m]-=p[zns[0]]
        p[m:]-= p[zns[1]]; p[m:]+=np.array([sx,sy,a.d])
        at.set_positions(p)
        at.set_constraint(FixCartesian(zns, mask=[True,True,True]))  # both Zn fully fixed
        t0=time.time()
        FIRE(at, maxstep=0.1, logfile=os.path.join(a.out,f"fire_{sx:.1f}_{sy:.1f}.log")).run(fmax=a.fmax, steps=a.steps)
        e=at.get_potential_energy(); pp=at.get_positions()
        A,B=pp[:m],pp[m:]
        dm=np.linalg.norm(A[:,None,:]-B[None,:,:],axis=2); mind=float(dm.min())
        Nidx=np.where(sym=="N")[0]
        znnmax=max(np.sort(np.linalg.norm(pp[Nidx]-pp[zi],axis=1))[:4].max() for zi in zns)
        log(f"{sx:5.1f} {sy:6.1f} {e:14.4f} {mind:8.2f} {znnmax:8.3f}  t={time.time()-t0:.0f}s")
        write(os.path.join(a.out,f"slip_{sx:.1f}_{sy:.1f}.xyz"), at)
        results.append((sx,sy,e,mind,znnmax))
emin=min(r[2] for r in results)
best=min(results,key=lambda r:r[2])
log(f"# MIN at sx={best[0]} sy={best[1]}  E={best[2]:.4f}  (dE range {(max(r[2] for r in results)-emin)*23.06:.1f} kcal/mol)")
log("# dE grid (kcal/mol vs min), rows=sx cols=sy")
log("       "+" ".join(f"{sy:6.1f}" for sy in sys_))
for sx in sxs:
    row=[(next(r[2] for r in results if r[0]==sx and r[1]==sy)-emin)*23.06 for sy in sys_]
    log(f"sx{sx:4.1f} "+" ".join(f"{v:6.1f}" for v in row))
