#!/usr/bin/env python
"""Quantify the meso-phenyl torsional-reorganization penalty for nucleus (dimer) formation.
(A) isolated-monomer phenyl-torsion profile E(theta);
(B) nucleus distortion penalty = sum over the 2 dimer monomers of [E(monomer@dimer-geom, isolated) - E(relaxed monomer)];
(C) phenyl-only share: monomer with ONLY phenyls set to the dimer angle, rest at monomer optimum."""
import numpy as np
from ase import Atoms
from ase.io import read
from ase.optimize import FIRE
from mace.calculators import mace_polar
KCAL=23.060612
calc=mace_polar(model="polar-1-l", device="cuda", default_dtype="float64")
def prep(at): at.info["charge"]=0; at.info["spin"]=1; at.info["external_field"]=[0.,0.,0.]; at.calc=calc; return at

# ---- load monomer ----
els=[];xyz=[]
for line in open("PZN_Monomer_Optimized.com"):
    p=line.split()
    if len(p)==4:
        try:c=list(map(float,p[1:]))
        except:continue
        els.append(p[0]);xyz.append(c)
els=np.array(els);xyz0=np.array(xyz);nat=len(els)

# ---- connectivity + phenyl identification (indices fixed) ----
cov={"H":0.31,"C":0.76,"N":0.71,"O":0.66,"Zn":1.22}
def build_adj(x):
    adj=[[] for _ in range(nat)]
    for i in range(nat):
        for j in range(i+1,nat):
            if np.linalg.norm(x[i]-x[j])<1.3*(cov[els[i]]+cov[els[j]]): adj[i].append(j);adj[j].append(i)
    return adj
zn=int(np.where(els=="Zn")[0][0]);Nidx=np.where(els=="N")[0]
pyr=list(Nidx[np.argsort(np.linalg.norm(xyz0[Nidx]-xyz0[zn],axis=1))[:4]])
core=np.vstack([xyz0[zn],xyz0[pyr]]);_,_,V=np.linalg.svd(core-core.mean(0));pn0=V[2]
z=np.array([0,0,1.]);v=np.cross(pn0,z);s=np.linalg.norm(v);c=np.dot(pn0,z)
Kx=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);Rref=np.eye(3)+Kx+Kx@Kx*((1-c)/s**2)
cl=(xyz0-xyz0[zn])@Rref.T
adj=build_adj(xyz0)
phenyls=[]
for sgn in (+1,-1):
    ringC=[i for i in range(nat) if els[i]=="C" and abs(cl[i,0])<2.6 and sgn*cl[i,1]>4.0 and abs(cl[i,1])<9]
    ipso=min(ringC,key=lambda i:abs(cl[i,1]))
    meso=[j for j in adj[ipso] if j not in ringC and els[j]=="C"][0]
    group=set(ringC)
    for r in ringC:
        for j in adj[r]:
            if els[j]=="H": group.add(j)
    group.discard(meso)
    phenyls.append((sorted(group),ipso,meso,ringC))
def core_normal(x):
    cc=np.vstack([x[zn],x[pyr]]);cc=cc-cc.mean(0);_,_,VV=np.linalg.svd(cc);return VV[2]
def tilt(x,ring):
    rc=x[ring]-x[ring].mean(0);_,_,VV=np.linalg.svd(rc);return np.degrees(np.arccos(min(1,abs(np.dot(VV[2],core_normal(x))))))
def rot_about(x,group,p0,axis,ang):
    axis=axis/np.linalg.norm(axis);a=np.radians(ang)
    Kk=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]]);Rm=np.eye(3)+np.sin(a)*Kk+(1-np.cos(a))*Kk@Kk
    o=x.copy()
    for i in group: o[i]=p0+(x[i]-p0)@Rm.T
    return o
def set_phenyls(x,target):
    for group,ipso,meso,ringC in phenyls:
        cur=tilt(x,ringC);axis=x[ipso]-x[meso];best=None
        for tr in (target-cur,-(target-cur),(target-cur)+180,-(target-cur)-180):
            t=rot_about(x,group,x[ipso],axis,tr);g=tilt(t,ringC)
            if best is None or abs(g-target)<best[0]: best=(abs(g-target),t)
        x=best[1]
    return x

# ---- A: relax isolated monomer ----
at=prep(Atoms(symbols=els,positions=xyz0)); FIRE(at,logfile=None).run(fmax=0.03,steps=400)
xopt=at.get_positions(); Eopt=at.get_potential_energy()
th_opt=np.mean([tilt(xopt,ph[3]) for ph in phenyls])
print(f"[A] relaxed monomer: E0={Eopt:.4f} eV, preferred phenyl tilt={th_opt:.1f} deg")

# ---- A: rigid phenyl-torsion profile on the optimal monomer ----
print("\n[A] phenyl-torsion strain profile (rigid rotation of BOTH meso-phenyls on the relaxed monomer):")
print(f"    {'theta(deg)':>10} {'dE(kcal/mol)':>12}   (0 = relaxed monomer)")
prof={}
for target in [90,80,70,th_opt,60,55,52,45,35,20,0]:
    x=set_phenyls(xopt.copy(),target)
    a2=prep(Atoms(symbols=els,positions=x)); E=a2.get_potential_energy()
    got=np.mean([tilt(x,ph[3]) for ph in phenyls]); prof[round(got)] = (E-Eopt)*KCAL
    print(f"    {got:10.1f} {(E-Eopt)*KCAL:12.2f}")

# ---- C: phenyl-only penalty at the stacked angle (~52 deg) ----
x52=set_phenyls(xopt.copy(),52.0)
E52=prep(Atoms(symbols=els,positions=x52)).get_potential_energy()
print(f"\n[C] phenyl-only strain at stacked angle (~52 deg): {(E52-Eopt)*KCAL:.2f} kcal/mol per monomer")

# ---- B: nucleus distortion penalty from the ACTUAL relaxed dimer@3.4 ----
dim=read("results/VERIFY_eclipsed_phenyl76/relaxed_d3.40.xyz").get_positions()
print("\n[B] nucleus (dimer@3.4A) distortion penalty (each monomer frozen at dimer geom, isolated):")
tot=0
for k in range(2):
    xk=dim[k*nat:(k+1)*nat]
    Ek=prep(Atoms(symbols=els,positions=xk)).get_potential_energy()
    thk=np.mean([tilt(xk,ph[3]) for ph in phenyls])
    print(f"    monomer{k}: dE_distortion={(Ek-Eopt)*KCAL:.2f} kcal/mol  (phenyl tilt {thk:.0f} deg)")
    tot+=(Ek-Eopt)*KCAL
print(f"    => TOTAL nucleus distortion penalty = {tot:.2f} kcal/mol  (phenyl-torsion share ~ {2*(E52-Eopt)*KCAL:.2f})")
print("\nNOTE: gas-phase MACE-POLAR, truncated monomer, 2 of 4 aryl fragments (plain meso-phenyls). Enthalpic (dE), not full dG.")
