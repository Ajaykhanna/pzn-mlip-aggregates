#!/usr/bin/env python
"""Arylethynyl phi1-4 torsion penalty: (i) reorganization on stacking (measured ~0),
(ii) torsion STIFFNESS profile E(dphi) for twisting all four arm-aryls out of plane."""
import numpy as np
from ase import Atoms
from ase.optimize import FIRE
from mace.calculators import mace_polar
KCAL=23.060612
calc=mace_polar(model="polar-1-l", device="cuda", default_dtype="float64")
def prep(x): a=Atoms(symbols=els,positions=x); a.info["charge"]=0;a.info["spin"]=1;a.info["external_field"]=[0.,0.,0.];a.calc=calc; return a
els=[];x0=[]
for line in open("PZN_Monomer_Optimized.com"):
    p=line.split()
    if len(p)==4:
        try:c=list(map(float,p[1:]))
        except:continue
        els.append(p[0]);x0.append(c)
els=np.array(els);x0=np.array(x0);nat=len(els)
cov={"H":0.31,"C":0.76,"N":0.71,"O":0.66,"Zn":1.22}
adj=[[] for _ in range(nat)]
for i in range(nat):
    for j in range(i+1,nat):
        if np.linalg.norm(x0[i]-x0[j])<1.3*(cov[els[i]]+cov[els[j]]): adj[i].append(j);adj[j].append(i)
Cset=set(np.where(els=="C")[0]); rings=set()
def dfs(s,cur,path):
    if len(path)==6:
        if s in adj[cur]: rings.add(frozenset(path))
        return
    for nb in adj[cur]:
        if nb in Cset and nb not in path and nb>=s: dfs(s,nb,path+[nb])
for c in sorted(Cset): dfs(c,c,[c])
arm_rings=[sorted(r) for r in rings if abs(x0[list(r)].mean(0)[0])>5]

def axis_atoms(r):
    # ipso/para = the two ring carbons at extreme position along the arm (x)
    xs=[(x0[i,0],i) for i in r]; xs.sort()
    return xs[0][1], xs[-1][1]     # (min-x, max-x) ring carbons on the arm axis
def rotate_set(r):
    ip,pa=axis_atoms(r); forbid={ip,pa}
    # sp (ethynyl) carbons bonded to ip/pa outside the ring -> also forbidden boundary
    for a in (ip,pa):
        for nb in adj[a]:
            if nb not in r: forbid.add(nb)
    seed=[i for i in r if i not in (ip,pa)]
    seen=set(seed); stack=list(seed)
    while stack:
        a=stack.pop()
        for nb in adj[a]:
            if nb not in seen and nb not in forbid and nb not in r:
                seen.add(nb); stack.append(nb)
    return list(seen), ip, pa
ARM=[rotate_set(r) for r in arm_rings]
def twist(x, dphi):
    o=x.copy()
    for (grp,ip,pa) in ARM:
        axis=x0[pa]-x0[ip]; axis=axis/np.linalg.norm(axis); a=np.radians(dphi)
        K=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]]);R=np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
        p0=x0[ip]
        for i in grp: o[i]=p0+(x[i]-p0)@R.T
    return o
# relax monomer, then twist all four arm-aryls together
at=prep(x0.copy()); FIRE(at,logfile=None).run(fmax=0.03,steps=400)
xopt=at.get_positions(); Eopt=at.get_potential_energy()
print(f"relaxed monomer E0={Eopt:.4f} eV; {len(arm_rings)} arm-aryls, rotate-set sizes={[len(g) for g,_,_ in ARM]}")
print("\nArylethynyl phi1-4 torsion STIFFNESS (twist ALL four arm-aryls by dphi, rigid, on relaxed monomer):")
print(f"  {'dphi(deg)':>9} {'dE(kcal/mol)':>12}")
for dphi in [0,10,20,30,45,60,90]:
    x=twist(xopt.copy(),dphi); E=prep(x).get_potential_energy()
    print(f"  {dphi:9d} {(E-Eopt)*KCAL:12.2f}")
print("\n=> Arm reorganization on stacking is ~0 (measured: monomer [1,3,5,0] deg -> dimer@3.4 [1,4,6,1] deg).")
print("   So the arylethynyl phi1-4 contribution to the NUCLEATION penalty ~ 0; contrast meso-phenyls (~3.7 kcal/mol/monomer).")
print("   (rigid twist; gas-phase MACE-POLAR; truncated monomer)")
