#!/usr/bin/env python
"""Main-text 2-panel figure (Sergei restructure):
   (a) two renders of the slipped tetramer, angled side view + in-plane top view,
   (b) slipped binding energy per interface vs N (N=2..5), MACE-Polar + UMA-S.
The full 4-panel compression + eclipsed figure moves to the SI."""
import re, glob, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
KCAL = 23.060612
BASE = "$PROJECT_ROOT/PZn_Data/main_fig_binding"
RENDER = "COLLAB_DELIVERY/figures/slipped_stack_render.png"          # angled side view
RENDER_TOP = "COLLAB_DELIVERY/figures/tetramer_slipped_top_view_wt_H.png"  # in-plane top view

def load_render(path):
    """Load an RGBA render, trust genuine alpha (else knock out a white bg), autocrop margins."""
    if not os.path.exists(path):
        return None
    img = np.array(mpimg.imread(path), dtype=float)
    if img.max() > 1.5: img /= 255.0
    if img.ndim == 2: img = np.dstack([img] * 3)
    if img.shape[2] == 3: img = np.dstack([img, np.ones(img.shape[:2])])
    if (img[:, :, 3] < 0.1).mean() < 0.02:      # no real alpha -> knock out a white background
        white = (img[:, :, 0] > 0.95) & (img[:, :, 1] > 0.95) & (img[:, :, 2] > 0.95)
        img[white, 3] = 0.0
    a = img[:, :, 3] > 0.1                        # autocrop to opaque bounding box
    if a.any():
        ys, xs = np.where(a)
        pad = int(0.02 * max(img.shape[:2]))
        y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, img.shape[0])
        x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, img.shape[1])
        img = img[y0:y1, x0:x1]
    return img

def load(suffix):
    E = {}; emono = None
    for f in glob.glob(f"{BASE}/logs_tight/slipped_*{suffix}"):
        m = re.search(r"(?:MACE|UMA) slipped_(\w+) E=(-?[\d.]+) eV", open(f).read())
        if not m: continue
        tag, e = m.group(1), float(m.group(2))
        if tag == "mono": emono = e
        else: E[int(tag)] = e
    return emono, E

EM, ES = {}, {}
EM["MACE"], ES["MACE"] = load(".E")
EM["UMA"],  ES["UMA"]  = load(".Euma")
def binding(mod, N):
    if N not in ES[mod] or EM[mod] is None: return None
    return (ES[mod][N] - N * EM[mod]) / (N - 1) * KCAL

img_side = load_render(RENDER)
img_top = load_render(RENDER_TOP)
def ar(im, fallback):  # width/height aspect
    return im.shape[1] / im.shape[0] if im is not None else fallback
h_side = 1.0 / ar(img_side, 2.1)
h_top = 1.0 / ar(img_top, 2.3)

fig = plt.figure(figsize=(5.4, 8.5))
gs = fig.add_gridspec(3, 1, height_ratios=[h_side, h_top, 0.82], hspace=0.42)

# ---- (a) slipped tetramer: angled side view (top) + in-plane top view (bottom) ----
def show(ax, im, placeholder):
    ax.set_axis_off()
    if im is not None:
        ax.imshow(im)
    else:
        ax.text(0.5, 0.5, placeholder, ha="center", va="center", fontsize=11, color="#999",
                bbox=dict(boxstyle="round", fc="#f4f4f4", ec="#cccccc"))

ax_side = fig.add_subplot(gs[0]); show(ax_side, img_side, "[ angled side view ]")
ax_side.set_title("(a) Slipped tetramer (stable H aggregate)", fontsize=12)
ax_side.text(0.5, -0.02, "angled side view", transform=ax_side.transAxes,
             ha="center", va="top", fontsize=9, style="italic", color="#555")

ax_top = fig.add_subplot(gs[1]); show(ax_top, img_top, "[ top view ]")
ax_top.text(0.5, -0.02, "in-plane top view", transform=ax_top.transAxes,
            ha="center", va="top", fontsize=9, style="italic", color="#555")

# ---- (b) slipped binding vs N ----
axb = fig.add_subplot(gs[2])
for mod, mk, ls, col, lab in (("MACE", "o", "-", "#333333", "MACE-Polar"),
                              ("UMA", "s", "--", "#c0392b", "UMA-S")):
    Ns = [n for n in (2, 3, 4, 5) if binding(mod, n) is not None]
    ys = [binding(mod, n) for n in Ns]
    axb.plot(Ns, ys, ls=ls, marker=mk, ms=8, lw=2.0, color=col, label=lab)
axb.set_xticks([2, 3, 4, 5]); axb.set_xlim(1.8, 5.2)
axb.set_xlabel("Number of molecules in stack, N", fontsize=11)
axb.set_ylabel("Binding energy per interface\n[kcal/mol]  (monomer-relaxed)", fontsize=11)
axb.set_title("(b) Slipped binding energy", fontsize=12, pad=10)
axb.legend(fontsize=9, frameon=False, loc="best")

for out in ("figures/main_2panel.png", "COLLAB_DELIVERY/figures/main_2panel.png"):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, dpi=300, bbox_inches="tight"); print("wrote", out)
print("slipped binding per interface [kcal/mol]:")
for mod in ("MACE", "UMA"):
    print(" ", mod, ["N=%d %.1f" % (n, binding(mod, n)) if binding(mod, n) is not None else "N=%d --" % n
                     for n in (2, 3, 4, 5)])
