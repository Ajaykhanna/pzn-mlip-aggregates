#!/usr/bin/env python
"""Relax an OH-substituted stack (trimer/tetramer/pentamer) with Zn fixed at the slipped
3.4 registry, then report inter-monomer H-bonds, interaction energy per interface, and
adjacent Zn-Zn distances. get_calc dispatches MACE-POLAR vs UMA. float32 OOM fallback."""
import argparse, numpy as np
from ase.io import read, write
from ase import Atoms
from ase.optimize import FIRE
from ase.constraints import FixAtoms
KCAL=23.060612; COV={"H":0.31,"C":0.76,"N":0.71,"O":0.66,"Zn":1.22}
ap=argparse.ArgumentParser()
ap.add_argument("--model"); ap.add_argument("--inp"); ap.add_argument("--out"); ap.add_argument("--dtype",default="float64")
a=ap.parse_args()
def get_calc(m,dt):
    if m.startswith("uma"):
        from fairchem.core import pretrained_mlip, FAIRChemCalculator
        return FAIRChemCalculator(pretrained_mlip.get_predict_unit(m,device="cuda"),task_name="omol")
    from mace.calculators import mace_polar
    return mace_polar(model=m,device="cuda",default_dtype=dt)
def prep(at,calc): at.info["charge"]=0;at.info["spin"]=1;at.info["external_field"]=[0.,0.,0.];at.calc=calc;return at
def comps(e,x):
    n=len(e);adj=[[] for _ in range(n)]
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
                    if comp[v]<0:comp[v]=c;st.append(v)
            c+=1
    return np.array(comp)
def eint(at,calc):
    e=at.get_chemical_symbols();x=at.get_positions();comp=comps(e,x);Es=[]
    for c in range(comp.max()+1):
        idx=np.where(comp==c)[0]
        m=prep(Atoms(numbers=at.numbers[idx],positions=x[idx]),calc)
        Es.append(m.get_potential_energy())
    return (at.get_potential_energy()-sum(Es))*KCAL, comp.max()+1
def hbonds(e,x,comp):
    n=len(e)
    don=[]
    for h in [i for i in range(n) if e[i]=='H']:
        d=np.linalg.norm(x-x[h],axis=1);d[h]=9;j=int(np.argmin(d))
        if d[j]<1.3 and e[j] in ('N','O'): don.append((h,j))
    acc=[i for i in range(n) if e[i] in ('N','O')];hb=[]
    for h,D in don:
        for A in acc:
            if A==D or comp[A]==comp[D]: continue
            dHA=np.linalg.norm(x[h]-x[A])
            if dHA>3.0: continue
            v1=x[D]-x[h];v2=x[A]-x[h]
            ang=np.degrees(np.arccos(np.clip(np.dot(v1,v2)/(np.linalg.norm(v1)*np.linalg.norm(v2)),-1,1)))
            if ang>=120: hb.append((min(comp[D],comp[A]),dHA))
    return hb
def znz(e,x):
    zn=[i for i in range(len(e)) if e[i]=="Zn"]; zn=sorted(zn,key=lambda i:x[i][2])
    return [round(float(np.linalg.norm(x[zn[k+1]]-x[zn[k]])),2) for k in range(len(zn)-1)]
def run(dt):
    at=read(a.inp); calc=get_calc(a.model,dt); prep(at,calc)
    at.set_constraint(FixAtoms(indices=[i for i,s in enumerate(at.get_chemical_symbols()) if s=="Zn"]))
    FIRE(at,logfile="-",maxstep=0.1).run(fmax=0.05,steps=1500)
    write(a.out,at)
    e=at.get_chemical_symbols();x=at.get_positions();comp=comps(e,x)
    ei,N=eint(at,calc); hb=hbonds(e,x,comp)
    nstr=sum(1 for c,d in hb if d<=2.5)
    perif={k:sum(1 for c,d in hb if c==k) for k in range(N-1)}
    print(f"RESULT [{a.model}] N={N} ({dt}): Hbonds={len(hb)}(strong {nstr})  per-interface={perif}  "
          f"E_int/iface={ei/(N-1):.1f} kcal/mol  E_int_total={ei:.1f}  adj-ZnZn={znz(e,x)}")
try:
    run(a.dtype)
except RuntimeError as ex:
    if "out of memory" in str(ex).lower() and a.dtype!="float32":
        import torch; torch.cuda.empty_cache(); print("[OOM -> retry float32]"); run("float32")
    else: raise
