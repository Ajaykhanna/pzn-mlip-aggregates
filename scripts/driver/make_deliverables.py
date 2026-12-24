#!/usr/bin/env python
"""Build referee figures + package relaxed geometries for the coupling handoff."""
import re, glob, os, shutil, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
BASE=os.path.dirname(os.path.abspath(__file__)); K=23.06
FIG=os.path.join(BASE,"figures"); os.makedirs(FIG,exist_ok=True)
HAND=os.path.join(BASE,"COUPLING_HANDOFF"); os.makedirs(HAND,exist_ok=True)

def curve(log):
    d2=[]
    for ln in open(log):
        m=re.search(r"\[eclipsed d=([\d.]+).*E=(-?[\d.]+) eV.*ZnNmax=\[([^\]]*)\]",ln)
        if m: d2.append((float(m[1]),float(m[2]),max(float(x) for x in re.findall(r'[\d.]+',m[3]))))
    return sorted(d2)

# ---------- Fig 1: compression curves ----------
plt.figure(figsize=(7,5))
series=[("dimer","results/VERIFY_eclipsed_phenyl76/relax.log","eclipsed",1,"#1b9e77","-","o"),
        ("trimer","results/STACK_trimer/relax.log","eclipsed",2,"#1b9e77","-","s"),
        ("tetramer","results/STACK_tetramer/relax.log","eclipsed",3,"#1b9e77","-","^"),
        ("pentamer","results/STACK_pentamer/relax.log","eclipsed",4,"#1b9e77","-","d"),
        ("trimer","results/STACK_trimer_yslip/relax.log","y-slip",2,"#d95f02","--","s"),
        ("tetramer","results/STACK_tetramer_yslip/relax.log","y-slip",3,"#d95f02","--","^"),
        ("pentamer","results/STACK_pentamer_yslip/relax.log","y-slip",4,"#d95f02","--","d")]
for name,log,reg,ni,col,ls,mk in series:
    c=curve(log)
    if not c: continue
    ds=[x[0] for x in c]; emin=min(x[1] for x in c)
    de=[(x[1]-emin)*K/ni for x in c]
    plt.plot(ds,de,ls=ls,marker=mk,color=col,ms=5,label=f"{name} ({reg})",alpha=0.85)
plt.axvline(3.4,color="k",ls=":",lw=1.2); plt.text(3.42,plt.ylim()[1]*0.82,"assumed\n3.4 Å",fontsize=9)
plt.xlabel("porphyrin-plane separation (Å)"); plt.ylabel("relative energy per interface (kcal/mol)")
plt.title("PZn H-stack compression (MACE-POLAR-1-L, gas phase)\ngreen=eclipsed  orange=y-slip 1.5 Å")
plt.ylim(-1,20); plt.gca().invert_xaxis(); plt.legend(fontsize=8,ncol=2); plt.tight_layout()
plt.savefig(f"{FIG}/compression_curves.png",dpi=150); plt.close()

# ---------- Fig 2: slip-map heatmap at 3.4 A with H/J boundary ----------
def load_slip(*files):
    g={}
    for f in files:
        if not os.path.exists(f): continue
        for ln in open(f):
            m=re.match(r"\s*([\d.]+)\s+([\d.]+)\s+(-?[\d.]+)\s+([\d.]+)",ln)
            if m:
                sx,sy,e,mc=float(m[1]),float(m[2]),float(m[3]),float(m[4])
                if mc>0.5: g[(sx,sy)]=e
    return g
g=load_slip("results/slipmap_d3.4/slipmap.log","results/xslip_ext_d3.4/slipmap.log")
sxs=sorted(set(k[0] for k in g)); sys_=sorted(set(k[1] for k in g))
ref=g[(0.0,0.0)]
Z=np.full((len(sys_),len(sxs)),np.nan)
for i,sy in enumerate(sys_):
    for j,sx in enumerate(sxs):
        if (sx,sy) in g: Z[i,j]=(g[(sx,sy)]-ref)*K
plt.figure(figsize=(7,4.5))
im=plt.imshow(Z,origin="lower",aspect="auto",cmap="viridis_r",
              extent=[min(sxs)-0.5,max(sxs)+0.5,min(sys_)-0.5,max(sys_)+0.5])
plt.colorbar(im,label="ΔE vs eclipsed (kcal/mol)")
d=3.4; xx=np.linspace(0,max(sxs),100); yb=np.sqrt(np.maximum(2*xx**2-d**2,0))  # cos^2=1/3 boundary
plt.plot(xx,yb,"w--",lw=2,label="H/J boundary (magic angle)")
plt.text(0.3,3.5,"H",color="w",fontsize=14,weight="bold"); plt.text(5.5,0.3,"J",color="w",fontsize=14,weight="bold")
plt.xlabel("slip along long/x axis (Å)  [dipole → J]"); plt.ylabel("slip along short/y axis (Å)  [⊥ → H]")
plt.title("PZn dimer slip-energy map at 3.4 Å plane separation"); plt.legend(fontsize=8,loc="upper right")
plt.tight_layout(); plt.savefig(f"{FIG}/slipmap_3.4A.png",dpi=150); plt.close()

# ---------- package geometries ----------
def copybest(srcdir, name):
    fs=glob.glob(f"{srcdir}/relaxed_d*.xyz")
    if not fs: return
    # 3.4 A structure
    for tgt in ["3.40"]:
        p=f"{srcdir}/relaxed_d{tgt}.xyz"
        if os.path.exists(p): shutil.copy(p,f"{HAND}/{name}_d3.40.xyz")
    # optimum (lowest E from log)
    c=curve(f"{srcdir}/relax.log")
    if c:
        dopt=min(c,key=lambda x:x[1])[0]
        p=f"{srcdir}/relaxed_d{dopt:.2f}.xyz"
        if os.path.exists(p): shutil.copy(p,f"{HAND}/{name}_opt_d{dopt:.2f}.xyz")
pkg=[("results/VERIFY_eclipsed_phenyl76","dimer_eclipsed"),
     ("results/STACK_trimer","trimer_eclipsed"),("results/STACK_tetramer","tetramer_eclipsed"),
     ("results/STACK_pentamer","pentamer_eclipsed"),
     ("results/STACK_trimer_yslip","trimer_yslip"),("results/STACK_tetramer_yslip","tetramer_yslip"),
     ("results/STACK_pentamer_yslip","pentamer_yslip")]
for src,name in pkg: copybest(src,name)
print("figures ->",FIG); print("packaged geometries:",len(glob.glob(f"{HAND}/*.xyz")))
EOF_MARKER=1
