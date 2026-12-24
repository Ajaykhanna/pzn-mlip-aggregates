#!/usr/bin/env python
"""Apple-to-apple: single-point a given model on a COMMON set of geometries.
The MACE job relaxes+saves the monomer; both jobs then single-point the identical
MACE-relaxed monomer and MACE-relaxed stack geometries."""
import argparse
from ase.io import read, write
from ase.optimize import FIRE
ap=argparse.ArgumentParser()
ap.add_argument("--model"); ap.add_argument("--monogeom"); ap.add_argument("--save",default="")
ap.add_argument("--relax_mono",action="store_true"); ap.add_argument("--dtype",default="float64")
ap.add_argument("files",nargs="*")   # tokens "tag=path"
a=ap.parse_args()
def get_calc():
    if a.model.startswith("uma"):
        from fairchem.core import pretrained_mlip, FAIRChemCalculator
        return FAIRChemCalculator(pretrained_mlip.get_predict_unit(a.model,device="cuda"),task_name="omol")
    from mace.calculators import mace_polar
    return mace_polar(model=a.model,device="cuda",default_dtype=a.dtype)
calc=get_calc()
def prep(at): at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc; return at
mono=prep(read(a.monogeom))
if a.relax_mono:
    FIRE(mono,logfile=None).run(fmax=0.03,steps=600)
    if a.save: write(a.save,mono)
print(f"EVAL [{a.model}] mono E={mono.get_potential_energy():.6f} eV",flush=True)
for tok in a.files:
    tag,path=tok.split("=")
    at=prep(read(path))
    print(f"EVAL [{a.model}] {tag} E={at.get_potential_energy():.6f} eV  ({len(at)} atoms)",flush=True)
    try:
        import torch; torch.cuda.empty_cache()
    except Exception: pass
