#!/usr/bin/env python
"""Relax the OH-extended slipped dimer with a chosen MLIP, Zn fixed, then report
inter-monomer H-bonds (connectivity-based). Usage: oh_relax.py --model polar-1-l|uma-s-1p2 --inp X --out Y"""
import argparse, numpy as np
from ase.io import read, write
from ase.optimize import FIRE
from ase.constraints import FixAtoms
ap=argparse.ArgumentParser()
ap.add_argument("--model",default="polar-1-l"); ap.add_argument("--inp"); ap.add_argument("--out")
ap.add_argument("--device",default="cuda"); ap.add_argument("--dtype",default="float64")
a=ap.parse_args()
def get_calc(model,device,dtype):
    if model.startswith("uma") or model.startswith("esen"):
        from fairchem.core import pretrained_mlip, FAIRChemCalculator
        return FAIRChemCalculator(pretrained_mlip.get_predict_unit(model,device=device),task_name="omol")
    from mace.calculators import mace_polar
    return mace_polar(model=model,device=device,default_dtype=dtype)
at=read(a.inp); at.info["charge"]=0; at.info["spin"]=1; at.info["external_field"]=[0.,0.,0.]
zn=[i for i,s in enumerate(at.get_chemical_symbols()) if s=="Zn"]
at.set_constraint(FixAtoms(indices=zn))
at.calc=get_calc(a.model,a.device,a.dtype)
print(f"model={a.model} natoms={len(at)} fixedZn={zn}")
FIRE(at,logfile="-",maxstep=0.1).run(fmax=0.05,steps=1000)
write(a.out,at)
# H-bond analysis on relaxed geometry
e=np.array(at.get_chemical_symbols()); x=at.get_positions(); n=len(e)
COV={"H":0.31,"C":0.76,"N":0.71,"O":0.66,"Zn":1.22}
adj=[[] for _ in range(n)]
for i in range(n):
    d=np.linalg.norm(x-x[i],axis=1)
    for j in range(i+1,n):
        if d[j]<1.3*(COV[e[i]]+COV[e[j]]): adj[i].append(j);adj[j].append(i)
comp=[-1]*n;c=0
for s in range(n):
    if comp[s]<0:
        st=[s];comp[s]=c
        while st:
            u=st.pop()
            for v in adj[u]:
                if comp[v]<0: comp[v]=c;st.append(v)
        c+=1
don=[]
for h in [i for i in range(n) if e[i]=='H']:
    d=np.linalg.norm(x-x[h],axis=1);d[h]=9;j=int(np.argmin(d))
    if d[j]<1.3 and e[j] in ('N','O'): don.append((h,j))
acc=[i for i in range(n) if e[i] in ('N','O')]
hb=[]
for h,D in don:
    for A in acc:
        if A==D or comp[A]==comp[D]: continue
        dHA=np.linalg.norm(x[h]-x[A])
        if dHA>3.0: continue
        v1=x[D]-x[h];v2=x[A]-x[h]
        ang=np.degrees(np.arccos(np.clip(np.dot(v1,v2)/(np.linalg.norm(v1)*np.linalg.norm(v2)),-1,1)))
        if ang>=120: hb.append((e[D],e[A],dHA,ang))
print(f"RESULT {a.model}: E={at.get_potential_energy():.4f} eV  inter-monomer H-bonds(<=3.0A,>=120deg)={len(hb)}")
strong=[z for z in hb if z[2]<=2.5]
print(f"RESULT   strong(<=2.5A)={len(strong)}")
for D,A,d,ang in sorted(hb,key=lambda z:z[2]): print(f"RESULT   {D}-H...{A}  H..A={d:.2f}A angle={ang:.0f}")
