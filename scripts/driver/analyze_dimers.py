#!/usr/bin/env python
"""Analyze dimer compression scans: plane separation, lateral slip, core distortion,
energy penalty vs plane separation. Produces a table, CSV, and the referee figure."""
import numpy as np, os, re, glob
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE=os.path.dirname(os.path.abspath(__file__))
REGS=["rot90","rot45diag","eclipsed_exp","yslip"]
VDW={"H":1.20,"C":1.70,"N":1.55,"O":1.52,"Zn":1.39}
EV2KCAL=23.060

def read_xyz(path):
    lines=open(path).read().splitlines()
    n=int(lines[0]); els=[]; xyz=[]
    for ln in lines[2:2+n]:
        p=ln.split(); els.append(p[0]); xyz.append(list(map(float,p[1:4])))
    return np.array(els), np.array(xyz)

def parse_energies(reg):
    d2e={}
    log=os.path.join(BASE,"results",f"dimer_{reg}","relax.log")
    if not os.path.exists(log): return d2e
    for m in re.finditer(r"\[scan d=([\d.]+)\] E=(-?[\d.]+) eV", open(log).read()):
        d2e[float(m.group(1))]=float(m.group(2))
    return d2e

def metrics(els,xyz):
    zn=np.where(els=="Zn")[0]
    m=len(els)//len(zn)
    A=xyz[:m]; B=xyz[m:2*m]
    za,zb=xyz[zn[0]],xyz[zn[1]]
    zgap=abs(zb[2]-za[2])
    slip=np.hypot(zb[0]-za[0], zb[1]-za[1])
    dm=np.linalg.norm(A[:,None,:]-B[None,:,:],axis=2)
    sums=np.array([[VDW[a]+VDW[b] for b in els[m:2*m]] for a in els[:m]])
    overlap=int((dm<sums).sum()); mind=float(dm.min())
    # Zn-N core: 4 nearest N to each Zn
    Nidx=np.where(els=="N")[0]
    znn=[np.sort(np.linalg.norm(xyz[Nidx]-xyz[zi],axis=1))[:4].max() for zi in zn]
    return zgap, slip, mind, overlap, max(znn)

rows=[]
for reg in REGS:
    d2e=parse_energies(reg)
    for f in sorted(glob.glob(os.path.join(BASE,"results",f"dimer_{reg}","relaxed_d*.xyz"))):
        d=float(re.search(r"relaxed_d([\d.]+)\.xyz",f).group(1))
        els,xyz=read_xyz(f)
        zgap,slip,mind,overlap,znnmax=metrics(els,xyz)
        rows.append(dict(reg=reg,target=d,E=d2e.get(d,np.nan),zgap=zgap,slip=slip,
                         mind=mind,overlap=overlap,znnmax=znnmax))

if not rows:
    print("No relaxed geometries found yet."); raise SystemExit

Emin=min(r["E"] for r in rows if not np.isnan(r["E"]))
print(f"{'reg':12s} {'target':>6s} {'zgap':>5s} {'slip':>5s} {'minC':>5s} {'overlap':>7s} {'ZnNmax':>6s} {'dE(kcal)':>9s}")
for r in rows:
    r["dE"]=(r["E"]-Emin)*EV2KCAL
    print(f"{r['reg']:12s} {r['target']:6.2f} {r['zgap']:5.2f} {r['slip']:5.2f} {r['mind']:5.2f} "
          f"{r['overlap']:7d} {r['znnmax']:6.3f} {r['dE']:9.1f}")

# CSV
import csv
with open(os.path.join(BASE,"results","dimer_scan_summary.csv"),"w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["reg","target","E","zgap","slip","mind","overlap","znnmax","dE"]); w.writeheader()
    for r in rows: w.writerow(r)

# Figure: dE vs plane separation (zgap), one line per registry
plt.figure(figsize=(6.5,4.6))
colors={"rot90":"#1b9e77","rot45diag":"#d95f02","eclipsed_exp":"#7570b3","yslip":"#e7298a"}
labels={"rot90":"90 rot/layer","rot45diag":"45 rot + diag slip","eclipsed_exp":"eclipsed","yslip":"y-slip"}
for reg in REGS:
    rr=sorted([r for r in rows if r["reg"]==reg], key=lambda x:x["zgap"])
    if not rr: continue
    plt.plot([r["zgap"] for r in rr],[r["dE"] for r in rr],"o-",color=colors[reg],label=labels[reg])
plt.axvline(3.4,ls="--",color="k",lw=1); plt.text(3.42,plt.ylim()[1]*0.9,"assumed 3.4 Å",fontsize=9)
plt.xlabel("Porphyrin-plane separation (Å)"); plt.ylabel("Relative energy (kcal/mol)")
plt.title("PZn dimer: energy vs cofacial plane separation (MACE-POLAR-1-L, gas phase)")
plt.legend(); plt.tight_layout()
out=os.path.join(BASE,"results","dimer_compression_curve.png")
plt.savefig(out,dpi=150); print("wrote",out)
