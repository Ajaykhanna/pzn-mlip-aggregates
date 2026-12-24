#!/usr/bin/env python
"""Meso-phenyl reorganization vs inter-core separation.

Twin-axis plot for a compression trajectory: (left) stacking energy above minimum,
(right) mean meso-phenyl tilt, both vs the inter-core (plane) separation in Angstrom.
This replaces the older 'trajectory frame' x-axis with a physical distance axis.

The tilt is the angle between each meso-phenyl ring plane and the porphyrin core plane
(90 deg = edge-on/perpendicular, 0 deg = coplanar). Meso-phenyls are identified BY
CONNECTIVITY (their benzene ring is mono-substituted and its ipso carbon attaches to a
3-coordinate meso carbon), which distinguishes them from the near-coplanar arylethynyl
arm rings (ipso attaches to a 2-coordinate ethynyl carbon). Do NOT use a spatial box for
this: the porphyrin's 4-fold symmetry lets a box grab the arm rings and give ~30 deg
instead of the correct ~53-76 deg. Validated: isolated monomer -> 75.9 deg (known 76).

Usage (run from PZn_Data/):
    python MACE_binding/phenyl_reorg_vs_distance.py \
        --trajdir results/TRAJ_dimer_reorg \
        --out figures/phenyl_reorg_vs_distance.png [--validate PZN_Monomer_Optimized.com]

Inputs expected in --trajdir: relaxed_d<sep>.xyz per distance stage, and relax.log with
'd=<sep> ... E=<eV>' lines (the driver's per-distance energies).
"""
import re, glob, argparse, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

KCAL = 23.060612               # eV -> kcal/mol
NAT = 155                      # atoms per PZn monomer (C78 H60 N8 O8 Zn1)
COV = {"H":0.31,"C":0.76,"N":0.71,"O":0.66,"Zn":1.22}

def read_any(f):
    """Read element/xyz from an .xyz or a Gaussian .com (any line: sym x y z)."""
    els, xyz = [], []
    for ln in open(f):
        p = ln.split()
        if len(p) >= 4 and p[0] in COV:
            try: c = list(map(float, p[1:4]))
            except ValueError: continue
            els.append(p[0]); xyz.append(c)
    return np.array(els), np.array(xyz)

def adjacency(e, x):
    n = len(e); adj = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i+1, n):
            if np.linalg.norm(x[i]-x[j]) < 1.3*(COV[e[i]]+COV[e[j]]):
                adj[i].append(j); adj[j].append(i)
    return adj

def find_C6(adj, e):
    """All 6-membered all-carbon rings (benzene rings)."""
    Cs = [i for i in range(len(e)) if e[i]=="C"]; rings=set()
    for s in Cs:
        stack=[(s,[s])]
        while stack:
            u,path=stack.pop()
            if len(path) > 6: continue
            for v in adj[u]:
                if e[v] != "C": continue
                if v==s and len(path)==6: rings.add(frozenset(path))
                elif v not in path and len(path)<6: stack.append((v,path+[v]))
    return [sorted(r) for r in rings]

def core_normal(e, x):
    zn = int(np.where(e=="Zn")[0][0]); Nidx = np.where(e=="N")[0]
    pyr = list(Nidx[np.argsort(np.linalg.norm(x[Nidx]-x[zn],axis=1))[:4]])
    cc = np.vstack([x[zn], x[pyr]]); cc = cc-cc.mean(0)
    _,_,V = np.linalg.svd(cc); return V[2]

def meso_tilt(e, x):
    """Mean meso-phenyl tilt (deg) over all monomers (155-atom blocks) in the structure."""
    tilts = []
    for m in range(len(e)//NAT):
        ee = e[m*NAT:(m+1)*NAT]; xx = x[m*NAT:(m+1)*NAT]
        adj = adjacency(ee, xx); cn = core_normal(ee, xx)
        for ring in find_C6(adj, ee):
            rs = set(ring)
            exoC = [(r,nb) for r in ring for nb in adj[r] if nb not in rs and ee[nb]=="C"]
            if len(exoC) != 1: continue                       # meso-phenyl is mono-substituted
            att = exoC[0][1]
            deg = sum(1 for nb in adj[att] if ee[nb] in ("C","N","O"))
            if deg != 3: continue                             # meso C: 3-coord (arm ethynyl C: 2-coord)
            rc = xx[ring]-xx[ring].mean(0); _,_,W = np.linalg.svd(rc)
            tilts.append(np.degrees(np.arccos(min(1.0, abs(np.dot(W[2], cn))))))
    return (float(np.mean(tilts)) if tilts else float("nan")), len(tilts)

def energies(relax_log):
    E = {}
    if os.path.exists(relax_log):
        for ln in open(relax_log):
            m = re.search(r"d=([\d.]+).*E=(-?[\d.]+) eV", ln)
            if m: E[round(float(m.group(1)),2)] = float(m.group(2))
    return E

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trajdir", default="results/TRAJ_dimer_reorg")
    ap.add_argument("--out", default="figures/phenyl_reorg_vs_distance.png")
    ap.add_argument("--title", default="Meso-phenyls reorganize as the stack tightens")
    ap.add_argument("--validate", default=None, help="monomer geometry; should give ~76 deg")
    args = ap.parse_args()

    if args.validate:
        e,x = read_any(args.validate); t,n = meso_tilt(e,x)
        print(f"[validate] {args.validate}: meso-phenyl tilt={t:.1f} deg ({n} phenyls)  [expect ~76]")

    E = energies(os.path.join(args.trajdir, "relax.log"))
    rows = []
    for f in sorted(glob.glob(os.path.join(args.trajdir, "relaxed_d*.xyz"))):
        d = round(float(re.search(r"relaxed_d(\d+\.\d+)", f).group(1)), 2)
        e,x = read_any(f); t,_ = meso_tilt(e,x)
        rows.append((d, t, E.get(d)))
        print(f"d={d}  tilt={t:.1f} deg  E={E.get(d)}")
    rows.sort()
    ds  = [r[0] for r in rows]
    tl  = [r[1] for r in rows]
    Ev  = [r[2] for r in rows if r[2] is not None]
    Emin = min(Ev) if Ev else 0.0
    de  = [((r[2]-Emin)*KCAL if r[2] is not None else float("nan")) for r in rows]

    fig, ax1 = plt.subplots(figsize=(6.8, 5.0))
    ax1.plot(ds, de, "-o", color="#2ca02c", lw=2.2, ms=8)
    ax1.set_xlabel("Inter-core separation [Å]  (compression →)", fontsize=13)
    ax1.set_ylabel("Stacking energy above minimum [kcal/mol]", fontsize=12, color="#2ca02c")
    ax1.tick_params(axis="y", labelcolor="#2ca02c", labelsize=11); ax1.tick_params(axis="x", labelsize=11)
    ax1.invert_xaxis()                                        # 5.0 left -> 3.4 right
    ax2 = ax1.twinx(); ax2.plot(ds, tl, "-s", color="#d95f02", lw=2.2, ms=8)
    ax2.set_ylabel("Mean meso-phenyl tilt [deg]   (90 = perpendicular, 0 = coplanar)",
                   fontsize=10.5, color="#d95f02")
    ax2.tick_params(axis="y", labelcolor="#d95f02", labelsize=11)
    ax2.axhline(75.9, ls=":", color="#d95f02", alpha=0.6)
    ax2.text(max(ds), 76.6, "isolated monomer (76°)", fontsize=8.5, color="#d95f02", ha="left")
    if 3.4 in ds:
        ax1.axvline(3.4, ls=":", color="grey", alpha=0.6)
    ax1.set_title(args.title, fontsize=12)
    fig.tight_layout()
    outs = [args.out]
    cd = "COLLAB_DELIVERY/figures"
    if os.path.isdir(cd):
        outs.append(os.path.join(cd, os.path.basename(args.out)))
    for p in outs:
        fig.savefig(p, dpi=300); print("wrote", p)

if __name__ == "__main__":
    main()
