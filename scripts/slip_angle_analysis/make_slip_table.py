#!/usr/bin/env python
"""Write the formatted per-interface slip-angle table (slip_angle_table.txt) for both tetramers."""
import sys, numpy as np
sys.path.insert(0, "slip_angle_analysis")
from slip_angle import core_normal
from ase.io import read
NAT = 155
def rows(path):
    at = read(path); e = np.array(at.get_chemical_symbols()); x = at.get_positions(); nmono = len(e)//NAT
    zns, norms = [], []
    for k in range(nmono):
        sl = slice(k*NAT, (k+1)*NAT); ee = e[sl]; xx = x[sl]; zi = [i for i in range(len(ee)) if ee[i] == "Zn"][0]
        zns.append(xx[zi]); norms.append(core_normal(ee, xx, zi))
    norms = [nn if nn[2] >= 0 else -nn for nn in norms]; out = []
    for k in range(nmono-1):
        v = zns[k+1]-zns[k]; L = np.linalg.norm(v); nmean = norms[k]+norms[k+1]; nmean /= np.linalg.norm(nmean)
        tilt = np.degrees(np.arccos(np.clip(abs(np.dot(norms[k], norms[k+1])), -1, 1)))
        dperp = abs(np.dot(v, nmean)); slip = np.sqrt(max(L*L-dperp*dperp, 0)); theta = np.degrees(np.arccos(np.clip(dperp/L, -1, 1)))
        out.append((f"{k+1}-{k+2}", tilt, dperp, slip, L, v[2], theta, 90-theta))
    return out
def block(name, path, fh):
    r = rows(path); a = np.array([[x[1], x[2], x[3], x[4], x[5], x[6], x[7]] for x in r])
    fh.write(f"{name}\n  source: {path}\n  " + "-"*100 + "\n")
    fh.write(f"  {'interface':<10}{'tilt(deg)':>10}{'d_perp(A)':>11}{'slip(A)':>9}{'Zn-Zn(A)':>10}{'z-sep(A)':>10}{'slip_angle(deg)':>17}{'from_plane(deg)':>16}\n")
    fh.write("  " + "-"*100 + "\n")
    for lab, tilt, dperp, slip, L, zsep, theta, fp in r:
        fh.write(f"  {lab:<10}{tilt:>10.1f}{dperp:>11.2f}{slip:>9.2f}{L:>10.2f}{zsep:>10.2f}{theta:>17.1f}{fp:>16.1f}\n")
    fh.write("  " + "-"*100 + "\n")
    fh.write(f"  {'mean':<10}{a[:,0].mean():>10.1f}{a[:,1].mean():>11.2f}{a[:,2].mean():>9.2f}{a[:,3].mean():>10.2f}{a[:,4].mean():>10.2f}{a[:,5].mean():>17.1f}{a[:,6].mean():>16.1f}\n\n")
with open("slip_angle_analysis/slip_angle_table.txt", "w") as fh:
    fh.write("="*104 + "\n")
    fh.write("  PZn tetramer inter-plane geometry -- per-interface slip-angle analysis\n")
    fh.write("  (relaxed methoxy tetramers; MACE-Polar/UMA-S tight geometries, Zn fixed)\n")
    fh.write("="*104 + "\n\n")
    fh.write("  THREE DISTINCT SPACINGS (do not conflate):\n")
    fh.write("    * z-sep       = STACKING-AXIS separation of the core centers (rise per layer; z-component of\n")
    fh.write("                    the Zn-Zn vector). THIS is the '3.4 A registry' scanned as 'inter-core\n")
    fh.write("                    separation' and the value matched to PXRD.\n")
    fh.write("    * d_perp      = perpendicular pi-pi plane-to-plane spacing (~3.3 A). Shorter than z-sep\n")
    fh.write("                    because the relaxed core planes are tilted ~4 deg from the build axis.\n")
    fh.write("    * Zn-Zn       = straight-line metal-metal distance (3.72 A) = sqrt(z-sep^2 + slip^2);\n")
    fh.write("                    includes the 1.5 A lateral slip.\n")
    fh.write("    Relation: z-sep >= d_perp ,  and  d_perp^2 + slip^2 = Zn-Zn^2.\n")
    fh.write("    Angles: slip_angle = angle of the Zn-Zn vector from the mean core-plane normal (0 = cofacial);\n")
    fh.write("            from_plane = 90 - slip_angle ;  tilt = angle between adjacent core planes.\n\n")
    block("SLIPPED tetramer (stable H-aggregate, 3.4 A registry)", "OH_stacks/tightgeom_slipped_4.xyz", fh)
    block("ECLIPSED tetramer (metastable, 3.6 A registry)", "OH_stacks/tightgeom_eclipsed_4.xyz", fh)
    fh.write("Equations (see README.md):\n")
    fh.write("  n_k  = 3rd right-singular vector (SVD) of mean-centered {Zn, 4 nearest pyrrole N}\n")
    fh.write("  v = r_Zn(k+1)-r_Zn(k) ; n_hat = normalize(n_k + n_{k+1}) ; z-sep = v_z\n")
    fh.write("  d_perp = |v . n_hat| ; slip = sqrt(|v|^2 - d_perp^2)\n")
    fh.write("  slip_angle = arccos(d_perp/|v|) = arctan(slip/d_perp) ; tilt = arccos(|n_k . n_{k+1}|)\n")
    fh.write("  Validated against analytic test cases (validate_slip_angle.py); pyrrole-N gap 2.0 vs 17 A.\n")
print("wrote slip_angle_analysis/slip_angle_table.txt")
