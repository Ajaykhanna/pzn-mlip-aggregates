#!/usr/bin/env python
"""Extend each methoxy (-O-CH3 -> -O-CH2-CH2-OH) on a relaxed slipped dimer, checking
clashes against the WHOLE dimer (both monomers + atoms added so far), searching over
methyl direction AND rotation about it. Monomers kept contiguous. MACE/xtb relaxes after."""
import numpy as np
COV={"H":0.31,"C":0.76,"N":0.71,"O":0.66,"Zn":1.22}; NAT=155
def read(f):
    e,x=[],[]
    for ln in open(f):
        p=ln.split()
        if len(p)>=4 and p[0] in COV:
            try:c=list(map(float,p[1:4]))
            except:continue
            e.append(p[0]);x.append(np.array(c))
    return e,x
def adjac(e,x):
    x=np.array(x); n=len(e);adj=[[] for _ in range(n)]
    for i in range(n):
        d=np.linalg.norm(x-x[i],axis=1)
        for j in range(i+1,n):
            if d[j]<1.3*(COV[e[i]]+COV[e[j]]): adj[i].append(j);adj[j].append(i)
    return adj
def rot(v,axis,ang):
    axis=axis/np.linalg.norm(axis); a=np.radians(ang)
    return v*np.cos(a)+np.cross(axis,v)*np.sin(a)+axis*np.dot(axis,v)*(1-np.cos(a))
def chain(cme,u,twist):
    perp=np.cross(u,[0,0,1.])
    if np.linalg.norm(perp)<0.1: perp=np.cross(u,[0,1.,0.])
    perp=rot(perp/np.linalg.norm(perp),u,twist)
    C2=cme+1.52*u
    Ohyd=C2+1.42*(0.5*u+0.87*perp)          # bent (tetrahedral-ish), not colinear
    Ho=Ohyd+0.97*(u)
    H1=C2+1.09*(-0.6*u+0.8*np.cross(u,perp)); H2=C2+1.09*(-0.6*u-0.8*np.cross(u,perp))
    return [("C",C2),("H",H1),("H",H2),("O",Ohyd),("H",Ho)]
e,x=read("results/VERIFY_yslip_dimer/relaxed_d3.40.xyz")
adj=adjac(e,x); n0=len(e); mono=[i//NAT for i in range(n0)]
methoxy=[]   # (o, cme, monomer)
for o in range(n0):
    if e[o]=="O" and len(adj[o])==2:
        cme=next((j for j in adj[o] if e[j]=="C" and sum(e[k]=="H" for k in adj[j])==3),None)
        if cme is not None: methoxy.append((o,cme,mono[o]))
allpos=[np.array(p) for p in x]                      # grows as we add
add_by_mono={0:[],1:[]}; remove=set()
for o,cme,mo in methoxy:
    Hs=[k for k in adj[cme] if e[k]=="H"]
    best=None
    for Hrep in Hs:
        u=x[Hrep]-x[cme]; u=u/np.linalg.norm(u)
        for tw in range(0,360,30):
            ch=chain(x[cme],u,tw)
            ref=[allpos[i] for i in range(len(allpos)) if i not in (cme,Hrep)]
            score=min(min(np.linalg.norm(q-p) for q in ref) for _,p in ch)
            if best is None or score>best[0]: best=(score,Hrep,ch)
    score,Hrep,ch=best
    remove.add(Hrep); add_by_mono[mo]+=ch
    allpos+=[p for _,p in ch]
# reassemble contiguous
out_e,out_x=[],[]
for m in range(2):
    keep=[i for i in range(m*NAT,(m+1)*NAT) if i not in remove]
    out_e+=[e[i] for i in keep]+[a for a,_ in add_by_mono[m]]
    out_x+=[x[i] for i in keep]+[p for _,p in add_by_mono[m]]
    print(f"monomer{m}: {len([i for i in keep])+len(add_by_mono[m])} atoms, {len(add_by_mono[m])//5} OH chains added")
out_x=np.array(out_x); n=len(out_e)
mind=min(min(np.linalg.norm(out_x-out_x[i],axis=1)[np.arange(n)!=i]) for i in range(n))
print(f"dimer: {n} atoms | min interatomic dist = {mind:.2f} A")
with open("OH_test/OH_slipped_dimer_seed.xyz","w") as f:
    f.write(f"{n}\nOH-extended slipped PZn dimer seed (hydroxyethoxy) q0 s1\n")
    for s,p in zip(out_e,out_x): f.write(f"{s} {p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n")
print("wrote OH_test/OH_slipped_dimer_seed.xyz ; per-monomer NAT =", n//2)
