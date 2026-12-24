#!/usr/bin/env python
"""Package MACE- and UMA-relaxed structures (eclipsed + slipped, dimer->pentamer) at
3.4 A + each model/registry/system's OWN optimum, as clean .xyz + Gaussian .gjf.
Output: COLLAB_DELIVERY/structures/{model}_{registry}_{system}_d{spacing}[_opt].{xyz,gjf}"""
import re, os, glob, shutil, numpy as np
OUT="COLLAB_DELIVERY/structures"; os.makedirs(OUT, exist_ok=True)
SYS=[("dimer",2),("trimer",3),("tetramer",4),("pentamer",5)]
SRC={
 ("MACE","eclipsed"):{"dimer":"VERIFY_eclipsed_phenyl76","trimer":"STACK_trimer","tetramer":"STACK_tetramer","pentamer":"STACK_pentamer"},
 ("MACE","slipped"): {"dimer":"VERIFY_yslip_dimer","trimer":"STACK_trimer_yslip","tetramer":"STACK_tetramer_yslip","pentamer":"STACK_pentamer_yslip"},
 ("UMA","eclipsed"): {"dimer":"UMA_dimer_eclipsed","trimer":"UMA_trimer_eclipsed","tetramer":"UMA_tetramer_eclipsed","pentamer":"UMA_pentamer_eclipsed"},
 ("UMA","slipped"):  {"dimer":"UMA_dimer_yslip","trimer":"UMA_trimer_yslip","tetramer":"UMA_tetramer_yslip","pentamer":"UMA_pentamer_yslip"},
}
def read_extxyz(p):
    L=open(p).read().splitlines(); n=int(L[0]); e=[]; x=[]
    for ln in L[2:2+n]:
        s=ln.split(); e.append(s[0]); x.append([float(s[1]),float(s[2]),float(s[3])])
    return e,x
def opt_spacing(log):
    best=None
    for ln in open(log):
        m=re.search(r"d=([\d.]+).*E=(-?[\d.]+) eV",ln)
        if m:
            d,E=float(m.group(1)),float(m.group(2))
            if best is None or E<best[1]: best=(d,E)
    return best[0] if best else None
def write(base,e,x,title):
    with open(f"{OUT}/{base}.xyz","w") as f:
        f.write(f"{len(e)}\n{title}\n")
        for s,(a,b,c) in zip(e,x): f.write(f"{s:2s} {a:14.8f} {b:14.8f} {c:14.8f}\n")
    with open(f"{OUT}/{base}.gjf","w") as f:
        f.write(f"%mem=64GB\n%nprocshared=32\n# wb97xd/cc-pVDZ scrf=(iefpcm,solvent=thf)\n\n{title}\n\n0 1\n")
        for s,(a,b,c) in zip(e,x): f.write(f" {s:2s} {a:14.8f} {b:14.8f} {c:14.8f}\n")
        f.write("\n")
count=0
for (model,reg),dirs in SRC.items():
    for name,nl in SYS:
        d=dirs.get(name); logp=f"results/{d}/relax.log"
        if not d or not os.path.exists(logp): print(f"  MISSING {model} {reg} {name}"); continue
        dopt=opt_spacing(logp)
        want={"3.40":False}
        if dopt is not None: want[f"{dopt:.2f}"]=True   # mark optimum
        for spac,is_opt in want.items():
            f=f"results/{d}/relaxed_d{spac}.xyz"
            if not os.path.exists(f): print(f"  no geom {model} {reg} {name} d={spac}"); continue
            e,x=read_extxyz(f)
            tag="opt" if is_opt else ""
            base=f"{model}_{reg}_{name}_d{spac}"+("_opt" if is_opt else "")
            write(base,e,x,f"PZn {name} {reg} {model}-relaxed plane-sep {spac} A{' (optimum)' if is_opt else ''} q0 s1")
            count+=1
print(f"wrote {count} structures (xyz+gjf) to {OUT}")
