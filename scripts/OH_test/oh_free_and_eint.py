#!/usr/bin/env python
"""From the (Zn-fixed) relaxed OH-dimer: report interaction energy + Zn-Zn at the 3.4 registry,
then FREE-relax (no constraint) and report new Zn-Zn / plane-sep / energy / H-bonds / interaction.
Answers: does the H-bond network stabilize more, and does Zn-Zn decrease?"""
import argparse, numpy as np
from ase.io import read, write
from ase import Atoms
from ase.optimize import FIRE
KCAL=23.060612; COV={"H":0.31,"C":0.76,"N":0.71,"O":0.66,"Zn":1.22}
ap=argparse.ArgumentParser(); ap.add_argument("--model"); ap.add_argument("--inp"); ap.add_argument("--out")
a=ap.parse_args()
def get_calc(m):
    if m.startswith("uma"):
        from fairchem.core import pretrained_mlip, FAIRChemCalculator
        return FAIRChemCalculator(pretrained_mlip.get_predict_unit(m,device="cuda"),task_name="omol")
    from mace.calculators import mace_polar
    return mace_polar(model=m,device="cuda",default_dtype="float64")
calc=get_calc(a.model)
def prep(at): at.info["charge"]=0;at.info["spin"]=1;at.info["external_field"]=[0.,0.,0.];at.calc=calc;return at
def comps(at):
    e=at.get_chemical_symbols();x=at.get_positions();n=len(e);adj=[[] for _ in range(n)]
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
    return comp,adj
def eint(at):
    comp,_=comps(at); Es=[]
    for c in set(comp):
        idx=[i for i in range(len(comp)) if comp[i]==c]
        m=prep(Atoms(numbers=at.numbers[idx],positions=at.positions[idx]))
        Es.append(m.get_potential_energy())
    return (at.get_potential_energy()-sum(Es))*KCAL
def znmetrics(at):
    e=at.get_chemical_symbols();x=at.get_positions();zn=[i for i,s in enumerate(e) if s=="Zn"]
    znzn=np.linalg.norm(x[zn[0]]-x[zn[1]])
    # plane sep: perpendicular via mean core normal (Zn+4 nearest N per monomer)
    normals=[]
    for z in zn:
        Ns=[i for i,s in enumerate(e) if s=="N"]; Ns=sorted(Ns,key=lambda i:np.linalg.norm(x[i]-x[z]))[:4]
        cc=np.vstack([x[z],x[Ns]]);cc=cc-cc.mean(0);_,_,V=np.linalg.svd(cc);normals.append(V[2])
    nrm=normals[0]/np.linalg.norm(normals[0])
    psep=abs(np.dot(x[zn[1]]-x[zn[0]],nrm))
    return znzn,psep
def hbonds(at):
    e=at.get_chemical_symbols();x=at.get_positions();n=len(e);comp,_=comps(at)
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
            if ang>=120: hb.append(dHA)
    return len(hb),sum(d<=2.5 for d in hb)
at=prep(read(a.inp))
zz0,ps0=znmetrics(at); ei0=eint(at)
print(f"RESULT [{a.model}] FIXED-Zn (3.4 registry): Zn-Zn={zz0:.2f}A plane-sep={ps0:.2f}A  E_int={ei0:.1f} kcal/mol")
FIRE(at,logfile="-",maxstep=0.1).run(fmax=0.05,steps=1000)   # FREE relax
write(a.out,at)
zz1,ps1=znmetrics(at); ei1=eint(at); nhb,nstr=hbonds(at)
print(f"RESULT [{a.model}] FREE relax:            Zn-Zn={zz1:.2f}A plane-sep={ps1:.2f}A  E_int={ei1:.1f} kcal/mol  Hbonds={nhb}(strong {nstr})")
print(f"RESULT [{a.model}] => dZn-Zn={zz1-zz0:+.2f}A  dE_int={ei1-ei0:+.1f} kcal/mol on releasing constraint")
