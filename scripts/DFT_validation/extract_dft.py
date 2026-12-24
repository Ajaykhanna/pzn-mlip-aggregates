import glob, re, os
H2KCAL=627.5095
def final_scf(logglob):
    fs=sorted(glob.glob(logglob))
    if not fs: return None
    E=None
    for ln in open(fs[-1]):
        m=re.search(r"SCF Done:\s+E\(\S+\)\s+=\s+(-?\d+\.\d+)",ln)
        if m: E=float(m.group(1))
    norm=any("Normal termination" in l for l in open(fs[-1]))
    return E, norm, fs[-1]
print("=== PART 1: monomer meso-phenyl torsion (DFT wB97X-D/cc-pVDZ/IEFPCM-THF) ===")
ref=final_scf("mono_ref_opt_*.log")
if ref and ref[0]:
    E0=ref[0]; print(f"  ref (phenyls~76): E={E0:.6f} Ha  [{ 'OK' if ref[1] else 'NOT converged'}]")
    for t in ["60","52","45"]:
        r=final_scf(f"mono_phenyl{t}_opt_*.log")
        if r and r[0]: print(f"  phenyl~{t}: dE = {(r[0]-E0)*H2KCAL:+.2f} kcal/mol  [{'OK' if r[1] else 'running/not converged'}]")
    print("  (compare to MLIP: ~4 kcal/mol per monomer=2 phenyls at 52 deg)")
print("=== PART 2: dimer plane-sep (DFT/PCM single points) ===")
Es={}
for d in ["3.40","3.60","4.00"]:
    r=final_scf(f"dimer_sp_d{d}_*.log")
    if r and r[0]: Es[d]=r[0]; print(f"  d={d} A: E={r[0]:.6f} Ha [{'OK' if r[1] else '...'}]")
if Es:
    mn=min(Es.values()); print("  dE vs min (kcal/mol):", {d:round((e-mn)*H2KCAL,1) for d,e in Es.items()})
    print("  (compare to MLIP: shallow well, min ~3.4-3.6 A)")
