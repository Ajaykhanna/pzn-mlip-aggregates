#!/usr/bin/env python
"""Inter-plane tilt and slip angle per interface for a cofacial PZn stack.

For each monomer (a contiguous block of --nat atoms) the porphyrin core plane
normal is the third right-singular vector of the mean-centered set {Zn, 4 nearest
pyrrole N}. For each adjacent pair (k, k+1):
    v      = r_Zn(k+1) - r_Zn(k)           # Zn-Zn stacking vector
    n_hat  = normalize(n_k + n_{k+1})       # mean core-plane normal
    d_perp = |v . n_hat|                    # interplanar (perpendicular) spacing
    slip   = sqrt(|v|^2 - d_perp^2)         # lateral offset
    theta  = arccos(|v.n_hat| / |v|)        # slip angle FROM the plane normal
             = arctan(slip / d_perp)        #   (0 deg = perfect cofacial/eclipsed)
    tilt   = arccos(|n_k . n_{k+1}|)        # angle between adjacent core planes
The slip angle measured FROM the molecular plane is 90 - theta.

Usage:
    python slip_angle.py <stack.xyz> --nat 155      # methoxy monomer = 155, -OH = 159
"""
import argparse, numpy as np
from ase.io import read

def core_normal(e, x, zn):
    Nidx = np.array([i for i in range(len(e)) if e[i] == "N"])
    pyr = Nidx[np.argsort(np.linalg.norm(x[Nidx] - x[zn], axis=1))[:4]]  # 4 pyrrole N nearest Zn
    cc = np.vstack([x[zn], x[pyr]]); cc = cc - cc.mean(0)
    _, _, V = np.linalg.svd(cc)
    n = V[2]
    return n / np.linalg.norm(n)

def analyze(path, nat):
    at = read(path); e = np.array(at.get_chemical_symbols()); x = at.get_positions()
    nmono = len(e) // nat
    zns, norms = [], []
    for k in range(nmono):
        sl = slice(k*nat, (k+1)*nat); ee = e[sl]; xx = x[sl]
        zi = [i for i in range(len(ee)) if ee[i] == "Zn"][0]
        zns.append(xx[zi]); norms.append(core_normal(ee, xx, zi))
    norms = [nn if nn[2] >= 0 else -nn for nn in norms]   # consistent orientation
    print(f"# {path}   ({nmono} monomers, {len(e)} atoms, nat={nat})")
    print(f"# {'pair':6}{'tilt_deg':>9}{'ZnZn_A':>8}{'d_perp_A':>9}{'slip_A':>8}{'slip_angle_from_normal_deg':>28}")
    rows = []
    for k in range(nmono - 1):
        v = zns[k+1] - zns[k]; L = np.linalg.norm(v)
        nmean = norms[k] + norms[k+1]; nmean /= np.linalg.norm(nmean)
        tilt = np.degrees(np.arccos(np.clip(abs(np.dot(norms[k], norms[k+1])), -1, 1)))
        dperp = abs(np.dot(v, nmean)); slip = np.sqrt(max(L*L - dperp*dperp, 0))
        theta = np.degrees(np.arccos(np.clip(dperp / L, -1, 1)))
        rows.append((tilt, L, dperp, slip, theta))
        print(f"  {k+1}-{k+2:<4}{tilt:9.1f}{L:8.2f}{dperp:9.2f}{slip:8.2f}{theta:28.1f}")
    r = np.array(rows)
    print(f"# mean: tilt={r[:,0].mean():.1f} deg  d_perp={r[:,2].mean():.2f} A  slip={r[:,3].mean():.2f} A  "
          f"slip_angle_from_normal={r[:,4].mean():.1f} deg  (= {90-r[:,4].mean():.1f} deg from the plane)")
    return r

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("xyz"); ap.add_argument("--nat", type=int, required=True)
    a = ap.parse_args(); analyze(a.xyz, a.nat)
