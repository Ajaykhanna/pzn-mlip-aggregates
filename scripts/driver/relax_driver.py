#!/usr/bin/env python
"""Relax PZn cofacial stacks with MACE-POLAR-1, and run adiabatic compression scans
to answer: is ~3.4 A inter-porphyrin plane spacing achievable, at what registry/energy?

Modes:
  free  : restrained relaxation to the nearest minimum (equilibrium spacing).
  scan  : adiabatic compression -- fix each layer's Zn z at k*d for a descending
          list of target spacings d, relax everything else, record E(d) and geometry.
Zn z-fixing controls the inter-layer plane separation while allowing in-plane slip,
rotation, and meso-phenyl libration to find the best registry at each spacing.
"""
import argparse, numpy as np, os, sys, time
from ase import Atoms
from ase.io import read, write
from ase.optimize import FIRE
from ase.constraints import FixCartesian

def load_xyz(path):
    at = read(path)
    at.info["charge"] = 0; at.info["spin"] = 1
    at.info["external_field"] = [0.0, 0.0, 0.0]
    return at

def get_calc(device, dtype, model):
    if model.startswith("uma") or model.startswith("esen"):   # UMA / fairchem (run with pzn_uma env)
        from fairchem.core import pretrained_mlip, FAIRChemCalculator
        pred = pretrained_mlip.get_predict_unit(model, device=device)
        return FAIRChemCalculator(pred, task_name="omol")
    from mace.calculators import mace_polar
    return mace_polar(model=model, device=device, default_dtype=dtype)

def zn_indices(at):
    return [i for i,s in enumerate(at.get_chemical_symbols()) if s=="Zn"]

def layer_bounds(natoms, nlayers):
    m = natoms//nlayers
    return m, [(k*m,(k+1)*m) for k in range(nlayers)]

def report(at, zns, tag=""):
    p = at.get_positions()
    zgap = [abs(p[zns[k+1],2]-p[zns[k],2]) for k in range(len(zns)-1)]   # plane separation (controlled)
    slip = [float(np.hypot(p[zns[k+1],0]-p[zns[k],0], p[zns[k+1],1]-p[zns[k],1]))
            for k in range(len(zns)-1)]                                   # lateral slip
    sym = np.array(at.get_chemical_symbols()); Nidx = np.where(sym=="N")[0]
    znn=[]  # MAX Zn-N over 4 nearest N per Zn (catches core distortion)
    for zi in zns:
        d=np.sort(np.linalg.norm(p[Nidx]-p[zi],axis=1))[:4]; znn.append(d.max())
    return zgap, slip, znn

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", required=True)
    ap.add_argument("--nlayers", type=int, required=True)
    ap.add_argument("--mode", choices=["free","scan","eclipsed"], default="free")
    ap.add_argument("--targets", default="5.0,4.5,4.0,3.8,3.6,3.4")
    ap.add_argument("--out", required=True)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--dtype", default="float64")
    ap.add_argument("--model", default="polar-1-l")
    ap.add_argument("--fmax", type=float, default=0.05)
    ap.add_argument("--steps", type=int, default=400)
    ap.add_argument("--notraj", action="store_true", help="disable saving optimizer trajectories (default: save)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    at = load_xyz(args.seed)
    zns = zn_indices(at)
    assert len(zns)==args.nlayers, f"{len(zns)} Zn != nlayers {args.nlayers}"
    m, bounds = layer_bounds(len(at), args.nlayers)
    calc = get_calc(args.device, args.dtype, args.model)
    at.calc = calc
    logf = open(os.path.join(args.out,"relax.log"),"w",buffering=1)
    def log(*a): print(*a); print(*a,file=logf)

    if args.mode=="free":
        # anchor bottom Zn fully (remove translation); allow all else to relax
        at.set_constraint(FixCartesian(zns[0], mask=[True,True,True]))
        opt = FIRE(at, maxstep=0.1, logfile=os.path.join(args.out,"fire.log"),
                   trajectory=None if args.notraj else os.path.join(args.out,"traj.traj"))
        t0=time.time(); opt.run(fmax=args.fmax, steps=args.steps)
        zgap,slip,znn = report(at, zns)
        e = at.get_potential_energy()
        log(f"[free] E={e:.4f} eV  planesep={['%.2f'%x for x in zgap]}  slip={['%.2f'%x for x in slip]}  ZnNmax={['%.3f'%x for x in znn]}  t={time.time()-t0:.0f}s")
        write(os.path.join(args.out,"relaxed.xyz"), at)
    else:
        targets=[float(x) for x in args.targets.split(",")]
        results=[]
        for d in targets:
            at.set_constraint()          # CLEAR previous iteration's constraint FIRST,
                                          # else set_positions() reverts the z-shift (bug fix)
            p = at.get_positions()
            if args.mode=="eclipsed":
                # Lock the H-stack column: rigid z-shift of each layer so its Zn z = k*d, PRESERVING
                # the seed's in-plane xy registry (0 slip -> aligned eclipsed; uniform y-slip seed ->
                # y-slipped H-column). ALL Zn fully fixed; only phenyls/core/arms relax.
                for k,(a,b) in enumerate(bounds):
                    p[a:b,2] += k*d - p[zns[k],2]
                at.set_positions(p)
                at.set_constraint(FixCartesian(zns, mask=[True,True,True]))
            else:  # scan: fix z of every Zn (controls spacing); anchor bottom Zn xy, allow slip
                for k,(a,b) in enumerate(bounds):
                    dz = k*d - p[zns[k],2]
                    p[a:b,2] += dz
                at.set_positions(p)
                at.set_constraint([FixCartesian(zns, mask=[False,False,True]),
                                   FixCartesian(zns[0], mask=[True,True,False])])
            pv=at.get_positions(); zg_set=abs(pv[zns[1],2]-pv[zns[0],2]) if len(zns)>1 else 0.0
            opt=FIRE(at, maxstep=0.1, logfile=os.path.join(args.out,f"fire_{d:.2f}.log"),
                     trajectory=None if args.notraj else os.path.join(args.out,f"traj_{d:.2f}.traj"))
            t0=time.time(); opt.run(fmax=args.fmax, steps=args.steps)
            e=at.get_potential_energy(); zgap,slip,znn=report(at,zns)
            log(f"[{args.mode} d={d:.2f}|set={zg_set:.2f}] E={e:.4f} eV  planesep={['%.2f'%x for x in zgap]}  "
                f"slip={['%.2f'%x for x in slip]}  ZnNmax={['%.3f'%x for x in znn]}  t={time.time()-t0:.0f}s")
            write(os.path.join(args.out,f"relaxed_d{d:.2f}.xyz"), at)
            results.append((d,e))
        log("# summary d(A)  E(eV)  dE_vs_min(kcal/mol)")
        emin=min(e for _,e in results)
        for d,e in results:
            log(f"{d:.2f}  {e:.4f}  {(e-emin)*23.06:.2f}")
    logf.close()

if __name__=="__main__":
    main()
