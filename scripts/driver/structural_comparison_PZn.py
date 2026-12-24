## Structural analysis of stacked PZn assemblies at 3.4 A: rigid-before vs relaxed-after
# Adapted from structural_comparison_3D_PDIs_production.py (Ajay Khanna).
# Scope (this version): dimer and trimer, eclipsed and slipped, at 3.4 A only.
#   BEFORE = rigid stack placed at 3.4 A (seed monomers translated along the stacking
#            normal to a 3.4 A plane separation, registry slip preserved, NO optimization).
#            Geometry only, so it is model independent.
#   AFTER  = the relaxed geometry at 3.4 A, for MACE-POLAR-1-L and UMA-S-1p2.
# Method: split each stack into contiguous 155-atom monomers (whole monomer, no core
#   index specs), fit a PCA plane to each, take the central monomer as reference, and
#   report per neighbor d_perp, slip (+ x,y), tilt, twist, and COM distance.
# CAVEATS (whole-monomer first pass):
#   - PZn is near four-fold symmetric, so the in-plane major axis is nearly degenerate;
#     twist and the slip_x/slip_y split are set by the meso-phenyls and are not reliable.
#     Total slip magnitude and d_perp are robust.
#   - Out-of-plane meso-phenyls slightly bias the fitted normal, hence tilt. d_perp and
#     COM distance are unaffected.

import os
import numpy as np
import pandas as pd

DATA_ROOT = "$PROJECT_ROOT/PZn_Data"
ATOMS_PER_MONOMER = 155  # C78 H60 N8 O8 Zn1
SPACING = 3.4
masses = {"H": 1.00784, "C": 12.0107, "N": 14.0067, "O": 15.999, "Zn": 65.38}

SEEDS = {
    ("eclipsed", "dimer"): "seeds/PZn_dimer_phenyl76.xyz",
    ("eclipsed", "trimer"): "seeds/PZn_trimer_eclipsed_exp.xyz",
    ("slipped", "dimer"): "seeds/PZn_dimer_yslip15.xyz",
    ("slipped", "trimer"): "seeds/PZn_trimer_yslip15.xyz",
}
RELAXED_340 = {
    ("MACE", "eclipsed", "dimer"): "results/VERIFY_eclipsed_phenyl76/relaxed_d3.40.xyz",
    ("MACE", "eclipsed", "trimer"): "results/STACK_trimer/relaxed_d3.40.xyz",
    ("MACE", "slipped", "dimer"): "results/VERIFY_yslip_dimer/relaxed_d3.40.xyz",
    ("MACE", "slipped", "trimer"): "results/STACK_trimer_yslip/relaxed_d3.40.xyz",
    ("UMA", "eclipsed", "dimer"): "results/UMA_dimer_eclipsed/relaxed_d3.40.xyz",
    ("UMA", "eclipsed", "trimer"): "results/UMA_trimer_eclipsed/relaxed_d3.40.xyz",
    ("UMA", "slipped", "dimer"): "results/UMA_dimer_yslip/relaxed_d3.40.xyz",
    ("UMA", "slipped", "trimer"): "results/UMA_trimer_yslip/relaxed_d3.40.xyz",
}

# -------------------- Helpers --------------------


def parse_xyz(filename):
    E, P = [], []
    with open(filename) as f:
        lines = f.readlines()
    n = int(lines[0].split()[0])
    for line in lines[2 : 2 + n]:
        s = line.split()
        if len(s) >= 4:
            E.append(s[0])
            P.append([float(s[1]), float(s[2]), float(s[3])])
    return np.array(E, dtype=object), np.vstack(P)


def write_xyz(path, E, P, comment=""):
    with open(path, "w") as f:
        f.write(f"{len(E)}\n{comment}\n")
        for s, (a, b, c) in zip(E, P):
            f.write(f"{s:2s} {a:14.8f} {b:14.8f} {c:14.8f}\n")


def centroid(P):
    return P.mean(axis=0)


def com(P, E):
    w = np.array([masses[e] for e in E], dtype=float)
    return (w[:, None] * P).sum(axis=0) / w.sum()


def fit_plane_pca(P):
    c = centroid(P)
    _, _, Vt = np.linalg.svd(P - c, full_matrices=False)
    a1, a2, n = Vt[0], Vt[1], Vt[2]
    if np.dot(np.cross(a1, a2), n) < 0:
        a2 = -a2
    return c, n / np.linalg.norm(n), a1 / np.linalg.norm(a1), a2 / np.linalg.norm(a2)


def angle_between(u, v):
    u = u / np.linalg.norm(u)
    v = v / np.linalg.norm(v)
    return np.degrees(np.arccos(np.clip(np.dot(u, v), -1.0, 1.0)))


def signed_angle_in_plane(u, v, n_ref):
    n_ref = n_ref / np.linalg.norm(n_ref)
    u = u - np.dot(u, n_ref) * n_ref
    v = v - np.dot(v, n_ref) * n_ref
    if np.linalg.norm(u) < 1e-12 or np.linalg.norm(v) < 1e-12:
        return 0.0
    u = u / np.linalg.norm(u)
    v = v / np.linalg.norm(v)
    s = np.clip(np.dot(np.cross(u, v), n_ref), -1.0, 1.0)
    c = np.clip(np.dot(u, v), -1.0, 1.0)
    return np.degrees(np.arctan2(s, c))


def perp_and_slip(r_other, r_ref, n_ref, a1_ref, a2_ref):
    d = r_other - r_ref
    dp = np.dot(d, n_ref)
    s = d - dp * n_ref
    sx, sy = np.dot(s, a1_ref), np.dot(s, a2_ref)
    return abs(dp), np.hypot(sx, sy), sx, sy


def split_monomers(E, P, n_per=ATOMS_PER_MONOMER):
    n = len(E) // n_per
    assert len(E) % n_per == 0
    return [(E[i * n_per:(i + 1) * n_per], P[i * n_per:(i + 1) * n_per]) for i in range(n)]


# -------------------- Rigid placement at a target spacing --------------------


def build_rigid(seedpath, spacing=SPACING):
    """Translate seed monomers along the monomer-0 normal so consecutive plane
    separations equal `spacing`, preserving in-plane slip and internal geometry."""
    E, P = parse_xyz(seedpath)
    mono = split_monomers(E, P)
    _, n0, _, _ = fit_plane_pca(mono[0][1])
    zn = [Pm[np.where(Em == "Zn")[0][0]] for Em, Pm in mono]
    perp1 = np.dot(zn[1] - zn[0], n0)          # seed plane separation (~5.0), signed
    scale = spacing / perp1
    Pnew = P.copy()
    for i, (Em, Pm) in enumerate(mono):
        perp_i = np.dot(zn[i] - zn[0], n0)
        shift = (perp_i * scale - perp_i) * n0  # move only along the normal
        Pnew[i * ATOMS_PER_MONOMER:(i + 1) * ATOMS_PER_MONOMER] = Pm + shift
    return E, Pnew


# -------------------- Analysis --------------------


def analyze_stack(E, P):
    mono = split_monomers(E, P)
    ref = len(mono) // 2
    planes = [fit_plane_pca(Pm) for _, Pm in mono]
    coms = [com(Pm, Em) for Em, Pm in mono]
    c_ref, n_ref, a1_ref, a2_ref = planes[ref]
    rows = []
    for j in range(len(mono)):
        if j == ref:
            continue
        c_j, n_j, a1_j, _ = planes[j]
        if np.dot(n_j, n_ref) < 0:
            n_j, a1_j = -n_j, -a1_j
        dp, sl, sx, sy = perp_and_slip(c_j, c_ref, n_ref, a1_ref, a2_ref)
        rows.append({
            "pair": f"m{ref}-m{j}", "offset": j - ref,
            "d_perp": dp, "slip": sl, "slip_x": sx, "slip_y": sy,
            "tilt": angle_between(n_j, n_ref),
            "twist": signed_angle_in_plane(a1_ref, a1_j, n_ref),
            "com_dist": float(np.linalg.norm(coms[j] - coms[ref])),
        })
    return rows


def rows_for(system, registry, model, stage, E, P, src):
    return [{**r, "system": system, "registry": registry, "model": model,
             "stage": stage, "file": src} for r in analyze_stack(E, P)]


def main():
    os.chdir(DATA_ROOT)
    outdir = "COLLAB_DELIVERY/structural"
    rigid_dir = os.path.join(outdir, "rigid_before_3.4")
    os.makedirs(rigid_dir, exist_ok=True)

    all_rows = []
    # BEFORE: rigid stack at 3.4 A (one per registry/system, model independent)
    for (registry, system), seed in SEEDS.items():
        E, P = build_rigid(seed, SPACING)
        rp = os.path.join(rigid_dir, f"{registry}_{system}_rigid_d3.40.xyz")
        write_xyz(rp, E, P, f"PZn {system} {registry} rigid 3.4 A (unrelaxed, from {os.path.basename(seed)})")
        all_rows += rows_for(system, registry, "rigid", "before_rigid_3.4", E, P,
                             os.path.relpath(rp, DATA_ROOT))
    # AFTER: relaxed at 3.4 A per model
    for (model, registry, system), rel in RELAXED_340.items():
        E, P = parse_xyz(rel)
        all_rows += rows_for(system, registry, model, "after_relaxed_3.4", E, P, rel)

    df = pd.DataFrame(all_rows)
    cols = ["system", "registry", "model", "stage", "offset", "pair",
            "d_perp", "slip", "slip_x", "slip_y", "tilt", "twist", "com_dist", "file"]
    order_stage = {"before_rigid_3.4": 0, "after_relaxed_3.4": 1}
    df["_s"] = df["stage"].map(order_stage)
    df = df[cols + ["_s"]].sort_values(["system", "registry", "_s", "model", "offset"]).drop(columns="_s").reset_index(drop=True)
    df_r = df.round({"d_perp": 3, "slip": 3, "slip_x": 3, "slip_y": 3,
                     "tilt": 1, "twist": 1, "com_dist": 3})
    out_csv = os.path.join(outdir, "PZn_structural_3.4.csv")
    df_r.to_csv(out_csv, index=False)

    for (system, registry), g in df_r.groupby(["system", "registry"]):
        print(f"\n===== {system.upper()} / {registry.upper()} at 3.4 A =====")
        print(g[["stage", "model", "pair", "d_perp", "slip", "slip_x", "slip_y",
                 "tilt", "twist", "com_dist"]].to_string(index=False))
    print(f"\nWrote {out_csv}  ({len(df_r)} rows); rigid-before geometries in {rigid_dir}/")


if __name__ == "__main__":
    main()
