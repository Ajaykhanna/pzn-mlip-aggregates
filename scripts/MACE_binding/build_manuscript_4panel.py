#!/usr/bin/env python
"""Single 4-panel manuscript figure (methoxy energetics, up to tetramer).

APPLE-TO-APPLE: both MACE-Polar and UMA-S are single-pointed on the SAME MACE-Polar
geometries (OH_stacks/xeval_{mace,uma}.*.log), so the model-to-model difference is the
energy functional alone, not different relaxed geometries.

Layout (2 columns x 2 rows):
              SLIPPED (stable)              ECLIPSED (metastable)
  top row   (a) binding energy /interface  (b) binding energy /interface  vs N
  bottom    (c) rel. energy /interface     (d) rel. energy /interface     vs inter-core sep

Binding/interface(N) = [E(stack) - N*E(monomer)] / (N-1), all on MACE-Polar geometry.
Slipped column annotated with the -OH (H-bonded) inter-monomer H-bond counts.
Run from PZn_Data/:  python MACE_binding/build_manuscript_4panel.py
"""
import re, os, glob
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

# user-rendered tetramer aggregate images (methoxy; slipped 3.4 A, eclipsed 3.6 A)
IMG = {"slipped": "COLLAB_DELIVERY/figures/tightgeom_slipped_4_converted.png",
       "eclipsed": "COLLAB_DELIVERY/figures/tightgeom_eclipsed_4_converted.png"}
from matplotlib.lines import Line2D

KCAL = 23.060612
NLAB = {2: "Dimer", 3: "Trimer", 4: "Tetramer"}
MODNAME = {"MACE": "MACE-Polar", "UMA": "UMA-S"}
COLN = {2: "#1f77b4", 3: "#ff7f0e", 4: "#2ca02c"}
DREF = {"slipped": 3.40, "eclipsed": 3.60}          # registry minimum separation (MACE)
OH_HB = {2: "3 / 4", 3: "5 / 5", 4: "3 / 3"}         # -OH inter-monomer H-bonds, Baker-Hubbard, MACE / UMA

def read_eval(logglob):
    """Return (E_mono, {(reg,N,sep): E_stack}) in eV from a cross-eval log."""
    emono = None; E = {}
    for f in glob.glob(logglob):
        for ln in open(f):
            m = re.search(r"EVAL \[\S+\] (\S+) E=(-?[\d.]+) eV", ln)
            if not m: continue
            tag, e = m.group(1), float(m.group(2))
            if tag == "mono":
                emono = e
            else:
                reg, N, sep = tag.split("_")
                E[(reg, int(N), round(float(sep.rstrip(".")), 2))] = e
    return emono, E

# compression panels: scan-grid geometries (all separations), both models on MACE geom
EMONO, ESTACK = {}, {}
EMONO["MACE"], ESTACK["MACE"] = read_eval("OH_stacks/xeval_mace.*.log")
EMONO["UMA"],  ESTACK["UMA"]  = read_eval("OH_stacks/xeval_uma.*.log")

# binding panels: TIGHTLY-relaxed MACE geometries (fmax 0.02), both models single-pointed
def read_tight(logglob):
    emono = {}; E = {}
    for f in glob.glob(logglob):
        for ln in open(f):
            m = re.search(r"TIGHTBIND \[(\w+)\] (\S+) E=(-?[\d.]+) eV", ln)
            if not m: continue
            mod, tag, e = m.group(1), m.group(2), float(m.group(3))
            if tag == "mono":
                emono[mod] = e
            else:
                reg, N = tag.split("_"); E[(mod, reg, int(N))] = e
    return emono, E

EMONO_T, ESTACK_T = read_tight("OH_stacks/tsave_mace.*.log")
_em, _es = read_tight("OH_stacks/tsp_uma.*.log")
EMONO_T.update(_em); ESTACK_T.update(_es)

# pentamer (slipped only): same tight basis, from the main-text binding run
# (MACE tight relax + f64 CPU single-point; UMA single-point on the same geometry)
for f in glob.glob("main_fig_binding/logs_tight/*"):
    for ln in open(f):
        m = re.search(r"(MACE|UMA) slipped_5 E=(-?[\d.]+) eV", ln)
        if m: ESTACK_T[(m.group(1), "slipped", 5)] = float(m.group(2))

def binding(mod, reg, N):
    e = ESTACK_T.get((mod, reg, N))
    if e is None or mod not in EMONO_T: return None
    return (e - N * EMONO_T[mod]) / (N - 1) * KCAL

def comp_curve(mod, reg, N):
    d = {sep: e for (r, n, sep), e in ESTACK[mod].items() if r == reg and n == N}
    return dict(sorted(d.items()))

fig, ax = plt.subplots(2, 2, figsize=(9.6, 8.2), gridspec_kw=dict(hspace=0.32, wspace=0.28))

# ---------- top row (a, b): rel. energy / interface vs inter-core separation ----------
for j, reg in enumerate(("slipped", "eclipsed")):
    a = ax[0, j]
    for mod, ls in (("MACE", "-"), ("UMA", "--")):
        for N in (2, 3, 4):
            c = {d: e for d, e in comp_curve(mod, reg, N).items() if d <= 5.05}
            if not c: continue
            xs = np.array(list(c)); E = np.array(list(c.values()))
            a.plot(xs, (E - E.min()) * KCAL / (N - 1), ls=ls, color=COLN[N], lw=1.8, alpha=0.9)
    a.axvline(DREF[reg], ls=":", color="grey", alpha=0.7)
    a.set_xlim(5.05, 3.0)   # compression -> right
    a.set_xlabel("Inter-core separation [Å]   (compression →)", fontsize=11)
    a.set_title("(a) Slipped (Stable)" if j == 0 else "(b) Eclipsed (Metastable)", fontsize=12)
    # tetramer aggregate image inset (white background -> transparent) in the upper-right
    try:
        img = np.array(mpimg.imread(IMG[reg]), dtype=float)
        if img.max() > 1.5: img /= 255.0
        if img.shape[2] == 3:
            img = np.dstack([img, np.ones(img.shape[:2])])
        white = (img[:, :, 0] > 0.95) & (img[:, :, 1] > 0.95) & (img[:, :, 2] > 0.95)
        img[white, 3] = 0.0
        axins = a.inset_axes([0.45, 0.60, 0.55, 0.38])
        axins.imshow(img, interpolation="bilinear")
        axins.set_axis_off()
        axins.set_title("tetramer", fontsize=7.5, color="#555", pad=1)
    except Exception as ex:
        print("inset failed for", reg, ex)
ax[0, 0].set_ylabel("Rel. energy per interface\n[kcal/mol]  (vs own minimum)", fontsize=11)
# combined size + model legend in the empty lower-left of panel (a); shared by (a) and (b)
sh = [Line2D([0], [0], color=COLN[n], lw=2, label=NLAB[n]) for n in (2, 3, 4)]
mh = [Line2D([0], [0], color="dimgray", ls="-", label="MACE-Polar"),
      Line2D([0], [0], color="dimgray", ls="--", label="UMA-S")]
ax[0, 0].legend(handles=sh + mh, fontsize=7.5, frameon=False, loc="lower left")

# ---------- bottom row (c, d): binding energy / interface vs N ----------
for j, reg in enumerate(("slipped", "eclipsed")):
    a = ax[1, j]
    Nset = (2, 3, 4, 5) if reg == "slipped" else (2, 3, 4)   # pentamer: slipped only
    for mod, mk, ls in (("MACE", "o", "-"), ("UMA", "s", "--")):
        Ns = [n for n in Nset if binding(mod, reg, n) is not None]
        ys = [binding(mod, reg, n) for n in Ns]
        a.plot(Ns, ys, ls=ls, marker=mk, ms=8, lw=2.0,
               color="#333333" if mod == "MACE" else "#c0392b", label=MODNAME[mod])
    a.set_xticks([2, 3, 4, 5]); a.set_xlim(1.8, 5.2)
    a.set_xlabel("Number of molecules in stack, N", fontsize=11)
    a.text(0.045, 0.94, "(c)" if j == 0 else "(d)", transform=a.transAxes, fontsize=12, va="top")
    if j == 1:   # model legend on panel (d); panel (c) shares it
        a.legend(fontsize=9, frameon=False, loc="center right")
ax[1, 0].set_ylabel("Binding energy per interface\n[kcal/mol]  (monomer-relaxed)", fontsize=11)

# (H-bond counts, criterion, and the apple-to-apple note now live in the figure CAPTION,
#  not on the figure itself, to keep the plot clean.)

for out in ("figures/manuscript_4panel.png", "COLLAB_DELIVERY/figures/manuscript_4panel.png"):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, dpi=300, bbox_inches="tight"); print("wrote", out)

print("\nApple-to-apple binding per interface [kcal/mol] (on MACE-Polar geometry):")
for reg in ("slipped", "eclipsed"):
    for mod in ("MACE", "UMA"):
        print(f"  {reg:8s} {MODNAME[mod]:10s}: " + "  ".join(
            f"N={n} {binding(mod,reg,n):.1f}" if binding(mod,reg,n) is not None else f"N={n} --"
            for n in (2, 3, 4, 5)))
