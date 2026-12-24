#!/usr/bin/env python
"""Eclipsed (aligned, H-preserving) dimer seeds where ONLY the two meso-phenyl rings
are rotated about their meso-ipso bond to a target tilt vs the porphyrin plane.
Tests whether phenyl libration (not whole-monomer rotation) lets an H-aggregate reach
close cofacial spacing."""
import numpy as np, os
SRC="$PROJECT_ROOT/PZn_Data/PZN_Monomer_Optimized.com"
OUT="$PROJECT_ROOT/PZn_Data/seeds"
os.makedirs(OUT, exist_ok=True)

els=[];xyz=[]
for line in open(SRC):
    p=line.split()
    if len(p)==4:
        try:c=list(map(float,p[1:]))
        except:continue
        els.append(p[0]);xyz.append(c)
els=np.array(els);xyz=np.array(xyz)
zn=int(np.where(els=="Zn")[0][0]); Nidx=np.where(els=="N")[0]
pyr=Nidx[np.argsort(np.linalg.norm(xyz[Nidx]-xyz[zn],axis=1))[:4]]
core=np.vstack([xyz[zn],xyz[pyr]]);_,_,Vt=np.linalg.svd(core-core.mean(0));n=Vt[2]/np.linalg.norm(Vt[2])
z=np.array([0,0,1.]);v=np.cross(n,z);s=np.linalg.norm(v);c=np.dot(n,z)
vx=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);R=np.eye(3)+vx+vx@vx*((1-c)/s**2)
mono=(xyz-xyz[zn])@R.T
pn=np.array([0,0,1.])  # porphyrin normal after reorient

# connectivity (covalent) for atom-group identification
cov={"H":0.31,"C":0.76,"N":0.71,"O":0.66,"Zn":1.22}
def bonded(i,j):
    return np.linalg.norm(mono[i]-mono[j]) < 1.3*(cov[els[i]]+cov[els[j]])
nat=len(els)
adj=[[] for _ in range(nat)]
for i in range(nat):
    for j in range(i+1,nat):
        if bonded(i,j): adj[i].append(j); adj[j].append(i)

def find_phenyl(sgn):
    # 6 ring carbons: |x|<2.5, sgn*y>4, |y|<9
    ringC=[i for i in range(nat) if els[i]=="C" and abs(mono[i,0])<2.5 and sgn*mono[i,1]>4.0 and abs(mono[i,1])<9]
    ipso=min(ringC, key=lambda i: abs(mono[i,1]))              # closest to core
    meso=[j for j in adj[ipso] if j not in ringC and els[j]=="C"][0]
    # full phenyl group = ring C + attached H (exclude meso and beyond)
    group=set(ringC)
    for r in ringC:
        for j in adj[r]:
            if els[j]=="H": group.add(j)
    group.discard(meso)
    return sorted(group), ipso, meso, ringC

def ring_dihedral(coords, ringC):
    c=coords[ringC]-coords[ringC].mean(0);_,_,V=np.linalg.svd(c);rn=V[2]
    return np.degrees(np.arccos(abs(np.dot(rn,pn))))

def rotate_about(coords, group, p0, axis, ang):
    axis=axis/np.linalg.norm(axis); a=np.radians(ang)
    K=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
    Rm=np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
    out=coords.copy()
    for i in group:
        out[i]=p0+(coords[i]-p0)@Rm.T
    return out

def set_phenyls(coords, target):
    for sgn in (+1,-1):
        group,ipso,meso,ringC=find_phenyl(sgn)
        axis=coords[ipso]-coords[meso]
        cur=ring_dihedral(coords, ringC)
        # try both rotation signs, pick the one that lands closest to target
        best=None
        for trial in (target-cur, -(target-cur), (target-cur)+180, -(target-cur)-180):
            t=rotate_about(coords, group, coords[ipso], axis, trial)
            got=ring_dihedral(t, ringC)
            if best is None or abs(got-target)<best[0]: best=(abs(got-target),t,got)
        coords=best[1]
    return coords

def write(tag, coords):
    with open(f"{OUT}/{tag}.xyz","w") as f:
        f.write(f"{len(els)*2}\n{tag}\n")
        for lay in range(2):
            for sym,(x,y,zc) in zip(els, coords+np.array([0,0,lay*5.0])):  # start eclipsed at 5.0
                f.write(f"{sym:2s} {x:14.8f} {y:14.8f} {zc:14.8f}\n")

# sanity: report current dihedral + bond preservation
_,_,_,ringCp=find_phenyl(+1)
print("current +y phenyl dihedral: %.1f deg"%ring_dihedral(mono, ringCp))
maxbond0=max(np.linalg.norm(mono[i]-mono[j]) for i in range(nat) for j in adj[i])
for target in [76,45,20,0]:
    coords=set_phenyls(mono.copy(), target)
    d1=ring_dihedral(coords, find_phenyl(+1)[3]); d2=ring_dihedral(coords, find_phenyl(-1)[3])
    # bond-length integrity check
    maxbond=max(np.linalg.norm(coords[i]-coords[j]) for i in range(nat) for j in adj[i])
    tag=f"PZn_dimer_phenyl{target:02d}"
    write(tag, coords)
    print(f"{tag}: set phenyl tilt -> +y {d1:.0f}, -y {d2:.0f} deg | max bond {maxbond:.2f} A (ref {maxbond0:.2f})")
print("wrote eclipsed phenyl-rotated dimer seeds (start spacing 5.0 A) to", OUT)
