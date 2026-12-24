#!/usr/bin/env python
"""Build clash-relieved cofacial stacking seeds for the PZn monomer.
Registries chosen to relieve the perpendicular meso-phenyl clash while keeping
a cofacial (H-type) arrangement. Output: xyz + gjf, plus clash diagnostics."""
import numpy as np, os

SRC = os.path.join(os.path.dirname(__file__), "PZN_Monomer_Optimized.com")
OUT = os.path.join(os.path.dirname(__file__), "seeds")
os.makedirs(OUT, exist_ok=True)

els, xyz = [], []
for line in open(SRC):
    p = line.split()
    if len(p) == 4:
        try: c = list(map(float, p[1:]))
        except ValueError: continue
        els.append(p[0]); xyz.append(c)
els = np.array(els); xyz = np.array(xyz)
zn = int(np.where(els == "Zn")[0][0])
Nidx = np.where(els == "N")[0]
pyr = Nidx[np.argsort(np.linalg.norm(xyz[Nidx]-xyz[zn], axis=1))[:4]]
core = np.vstack([xyz[zn], xyz[pyr]])
_, _, Vt = np.linalg.svd(core - core.mean(0)); n = Vt[2]/np.linalg.norm(Vt[2])
z = np.array([0,0,1.]); v = np.cross(n, z); s = np.linalg.norm(v); c = np.dot(n, z)
vx = np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
R = np.eye(3)+vx+vx@vx*((1-c)/s**2)
mono = (xyz - xyz[zn]) @ R.T            # Zn at origin, core plane = xy, normal = z
vdw = {"H":1.20,"C":1.70,"N":1.55,"O":1.52,"Zn":1.39}
sr = np.array([vdw[e] for e in els]); m = len(els)

def rotz(a):
    a=np.radians(a); ca,sa=np.cos(a),np.sin(a)
    return np.array([[ca,-sa,0],[sa,ca,0],[0,0,1.]])

def build(N, d, rot_step=0.0, slip=(0.0,0.0)):
    """N layers, plane spacing d, cumulative rotation rot_step/layer, cumulative in-plane slip/layer."""
    parts=[]
    for k in range(N):
        c = mono @ rotz(k*rot_step).T + np.array([k*slip[0], k*slip[1], k*d])
        parts.append(c)
    return np.concatenate([els]*N), np.vstack(parts)

def diagnostics(e, coords, N):
    zns=[k*m+zn for k in range(N)]
    zz=[np.linalg.norm(coords[zns[k+1]]-coords[zns[k]]) for k in range(N-1)]
    worst_over=0; worst_min=99
    for k in range(N-1):
        A=coords[k*m:(k+1)*m]; B=coords[(k+1)*m:(k+2)*m]
        dm=np.linalg.norm(A[:,None,:]-B[None,:,:],axis=2)
        sums=sr[:,None]+sr[None,:]
        worst_over=max(worst_over,int((dm<sums).sum())); worst_min=min(worst_min,dm.min())
    return zz, worst_min, worst_over

def write(tag, e, coords):
    with open(f"{OUT}/{tag}.xyz","w") as f:
        f.write(f"{len(e)}\n{tag}\n")
        for sym,(x,y,zc) in zip(e,coords): f.write(f"{sym:2s} {x:14.8f} {y:14.8f} {zc:14.8f}\n")
    with open(f"{OUT}/{tag}.gjf","w") as f:
        f.write("%mem=64GB\n%nprocshared=16\n#p wb97xd/cc-pvdz scrf=(iefpcm,solvent=thf)\n\n")
        f.write(f"{tag}\n\n0 1\n")
        for sym,(x,y,zc) in zip(e,coords): f.write(f" {sym:2s} {x:14.8f} {y:14.8f} {zc:14.8f}\n")
        f.write("\n")

# registry catalog: (name, spacing, rot_step_deg, slip_xy)  -- Zn-Zn along z equals spacing when slip=0
REG = {
    "eclipsed_exp": dict(d=5.0, rot_step=0.0,  slip=(0.0,0.0)),   # control: same registry, clash-free spacing
    "rot90":        dict(d=4.5, rot_step=90.0, slip=(0.0,0.0)),   # phenyls off-register
    "yslip":        dict(d=3.8, rot_step=0.0,  slip=(0.0,4.0)),   # slip along short(y) axis -> interdigitate phenyls, keep H
    "rot45diag":    dict(d=4.5, rot_step=45.0, slip=(1.0,1.0)),   # intermediate registry
}
print("Seeds (Zn-Zn adjacent / min interlayer contact A / #vdW-overlap pairs, worst interface):")
for rname, kw in REG.items():
    for N, sz in [(2,"dimer"),(3,"trimer"),(4,"tetramer"),(5,"pentamer")]:
        e, coords = build(N, **kw)
        zz, wmin, wover = diagnostics(e, coords, N)
        tag = f"PZn_{sz}_{rname}"
        write(tag, e, coords)
        print(f"  {tag:26s} Zn-Zn={np.mean(zz):.2f}  min={wmin:.2f}  overlap={wover}")
print(f"\nWrote seeds to {OUT}")
