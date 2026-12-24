#!/usr/bin/env python
"""Build y-slip 1.5 A/layer H-registry seeds for trimer/tetramer/pentamer.
Uniform lateral slip along the SHORT (y) axis (perp to Q-dipole -> stays H-type),
phenyls at their DFT orientation, start plane separation 5.0 A. (Reproduces seeds/PZn_*_yslip15.xyz)"""
import numpy as np, os
SRC="PZN_Monomer_Optimized.com"; OUT="seeds"; os.makedirs(OUT, exist_ok=True)
els=[];xyz=[]
for line in open(SRC):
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
d0=5.0; slipy=1.5
for N,tag in [(3,"trimer"),(4,"tetramer"),(5,"pentamer")]:
    coords=np.vstack([mono+np.array([0,k*slipy,k*d0]) for k in range(N)])
    e=np.concatenate([els]*N)
    with open(f"{OUT}/PZn_{tag}_yslip15.xyz","w") as f:
        f.write(f"{len(e)}\nPZn {tag} y-slip 1.5A/layer H-stack start d={d0}\n")
        for sym,(x,y,zc) in zip(e,coords): f.write(f"{sym:2s} {x:14.8f} {y:14.8f} {zc:14.8f}\n")
    print(f"wrote PZn_{tag}_yslip15.xyz ({len(e)} atoms)")
