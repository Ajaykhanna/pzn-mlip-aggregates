#!/usr/bin/env python
"""Detect inter-monomer hydrogen bonds in relaxed PZn stacks (dimer->pentamer).
Donor D-H (D in N,O; D-H<1.3A); acceptor A in N,O. H-bond if the donor and acceptor
are on DIFFERENT 155-atom monomers, H...A distance <= cutoff, and angle(D-H...A) >= 120 deg.
Reports a strong set (H...A<=2.5) and a looser set (H...A<=3.0)."""
import numpy as np, glob, os, sys
NAT=155; COV={"H":0.31,"C":0.76,"N":0.71,"O":0.66,"Zn":1.22}
def read_xyz(f):
    els,xyz=[],[]
    for ln in open(f):
        p=ln.split()
        if len(p)>=4 and p[0] in COV:
            try:c=list(map(float,p[1:4]))
            except:continue
            els.append(p[0]);xyz.append(c)
    return np.array(els),np.array(xyz)
def analyze(f,dHAmax=3.0,ang_min=120.0):
    e,x=read_xyz(f); n=len(e); mono=np.arange(n)//NAT
    # covalent bonds
    Hbond_to={}
    Hs=[i for i in range(n) if e[i]=="H"]
    for h in Hs:
        d=np.linalg.norm(x-x[h],axis=1); d[h]=9
        j=int(np.argmin(d))
        if d[j]<1.3 and e[j] in ("N","O"): Hbond_to[h]=j     # donor H (bonded to N/O)
    acc=[i for i in range(n) if e[i] in ("N","O")]
    donors=list(Hbond_to.items())                             # (H, D)
    ndon_NH=sum(1 for h,D in donors if e[D]=="N"); ndon_OH=sum(1 for h,D in donors if e[D]=="O")
    hits=[]
    for h,D in donors:
        for A in acc:
            if A==D or mono[A]==mono[D]: continue              # inter-monomer only
            dHA=np.linalg.norm(x[h]-x[A])
            if dHA>dHAmax: continue
            v1=x[D]-x[h]; v2=x[A]-x[h]
            ang=np.degrees(np.arccos(np.clip(np.dot(v1,v2)/(np.linalg.norm(v1)*np.linalg.norm(v2)),-1,1)))
            if ang>=ang_min:
                hits.append((e[D],mono[D],e[A],mono[A],dHA,ang))
    return len(e)//NAT, ndon_NH, ndon_OH, hits
SL={"MACE":{"dimer":"VERIFY_yslip_dimer","trimer":"STACK_trimer_yslip","tetramer":"STACK_tetramer_yslip","pentamer":"STACK_pentamer_yslip"},
    "UMA": {"dimer":"UMA_dimer_yslip","trimer":"UMA_trimer_yslip","tetramer":"UMA_tetramer_yslip","pentamer":"UMA_pentamer_yslip"}}
print("=== donor inventory (per monomer) from slipped MACE dimer ===")
_,nNH,nOH,_=analyze("results/VERIFY_yslip_dimer/relaxed_d3.40.xyz")
print(f"  N-H donors: {nNH//2} per monomer   O-H donors: {nOH//2} per monomer  (x2 = dimer total {nNH} N-H, {nOH} O-H)")
for model,dd in SL.items():
    print(f"\n=== {model}: inter-monomer H-bonds (slipped, relaxed 3.4 A) ===")
    for name,rdir in dd.items():
        f=f"results/{rdir}/relaxed_d3.40.xyz"
        if not os.path.exists(f): print(f"  {name}: MISSING"); continue
        N,_,_,hits=analyze(f,3.0,120.0)
        strong=[h for h in hits if h[4]<=2.5]
        print(f"  {name:9s} (N={N}): strong(H..A<=2.5A)={len(strong)}  loose(<=3.0A)={len(hits)}")
        for D,mD,A,mA,d,a in sorted(strong,key=lambda z:z[4])[:6]:
            print(f"      {D}{mD}-H...{A}{mA}   H..A={d:.2f}A  angle={a:.0f}deg")
