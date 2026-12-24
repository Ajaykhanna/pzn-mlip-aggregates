#!/usr/bin/env python
"""Annotated side-view schematic of the slipped vs eclipsed PZn tetramer geometry.
Draws the four porphyrin core planes edge-on (to scale, aspect equal) with the
interplanar spacing d_perp, the lateral slip, the Zn-Zn vector, and the slip angle."""
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc

# measured means (from slip_angle.py on the relaxed methoxy tetramers)
CFG = {
 "slipped":  dict(dperp=3.30, slip=1.71, znzn=3.72, angle=27.4, tilt=1.5,
                  title="Slipped tetramer (stable H-aggregate)"),
 "eclipsed": dict(dperp=3.60, slip=0.00, znzn=3.60, angle=0.0,  tilt=0.0,
                  title="Eclipsed tetramer (metastable)"),
}
CORE_W = 8.0   # porphyrin core width (A), edge-on

def draw(ax, c):
    z = [k * c["dperp"] for k in range(4)]
    y = [k * c["slip"] for k in range(4)]
    for k in range(4):                      # core planes (edge-on) + Zn
        ax.plot([y[k]-CORE_W/2, y[k]+CORE_W/2], [z[k], z[k]], lw=7,
                color="#6cae6c", solid_capstyle="round", alpha=0.85, zorder=2)
        ax.plot(y[k], z[k], 'o', ms=13, mfc="#9aa0c8", mec='k', mew=1.2, zorder=5)
    # --- annotate the lowest interface (0-1) ---
    ax.plot([y[0], y[0]], [z[0], z[1]+1.0], color='0.4', ls='--', lw=1.2, zorder=1)   # plane normal
    ax.annotate("", xy=(y[1], z[1]), xytext=(y[0], z[0]),
                arrowprops=dict(arrowstyle="-", color="#c0392b", lw=2.5), zorder=4)   # Zn-Zn
    # d_perp (left, vertical double arrow)
    xo = -CORE_W/2 - 1.4
    ax.annotate("", xy=(xo, z[1]), xytext=(xo, z[0]), arrowprops=dict(arrowstyle="<->", color="navy", lw=1.6))
    ax.text(xo-0.5, c["dperp"]/2, f"$d_\\perp$ = {c['dperp']:.1f} Å", ha="right", va="center",
            color="navy", rotation=90, fontsize=12)
    # slip (top, horizontal double arrow) + Zn-Zn label + angle arc, only if slipped
    if c["slip"] > 0.05:
        zt = z[1] + 1.4
        ax.annotate("", xy=(y[1], zt), xytext=(y[0], zt), arrowprops=dict(arrowstyle="<->", color="#1a7a1a", lw=1.6))
        ax.text((y[0]+y[1])/2, zt+0.5, f"slip = {c['slip']:.1f} Å", ha="center", color="#1a7a1a", fontsize=12)
        ax.text(y[1]+1.4, (z[0]+z[1])/2-0.2, f"Zn–Zn = {c['znzn']:.2f} Å", ha="left", va="center",
                color="#c0392b", fontsize=10)
        arc = Arc((y[0], z[0]), 3.2, 3.2, angle=0, theta1=90-c["angle"], theta2=90, color='k', lw=1.8)
        ax.add_patch(arc)
        ax.text(y[0]+0.85, z[0]+1.9, f"{c['angle']:.0f}° slip angle", fontsize=11, fontweight="bold")
    else:
        ax.text(y[0]+0.6, (z[0]+z[1])/2, f"Zn–Zn\n{c['znzn']:.2f} Å\n(no slip)", ha="left", va="center",
                color="#c0392b", fontsize=10)
    ax.text(0, z[3]+2.6, f"inter-plane tilt ≈ {c['tilt']:.1f}°", ha="center", fontsize=10, color='0.35')
    ax.set_title(c["title"], fontsize=13); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-CORE_W/2-3.5, CORE_W/2+max(y)+2.5); ax.set_ylim(-2, z[3]+4)

fig, axes = plt.subplots(1, 2, figsize=(11.5, 6.4))
draw(axes[0], CFG["slipped"]); draw(axes[1], CFG["eclipsed"])
fig.suptitle("PZn tetramer inter-plane geometry (side view along the long molecular axis)\n"
             "porphyrin cores shown edge-on, to scale; slip is transverse to the transition dipole (H-aggregate)",
             fontsize=12)
fig.tight_layout(rect=[0, 0, 1, 0.94])
for out in ("slip_angle_analysis/slip_angle_diagram.png",
            "COLLAB_DELIVERY/figures/slip_angle_diagram.png"):
    fig.savefig(out, dpi=300, bbox_inches="tight"); print("wrote", out)
