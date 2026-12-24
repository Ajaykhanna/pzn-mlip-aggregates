#!/usr/bin/env python
"""Tightly re-relax methoxy stacks (Zn fixed at registry minimum separation) for clean
E_stack -> binding energy. Consistent dtype with the monomer energies."""
import sys, numpy as np
from ase.io import read
from ase.optimize import FIRE
from ase.constraints import FixAtoms
model=sys.argv[1]; dtype=sys.argv[2]; items=sys.argv[3:]   # tokens "N=path"
def get_calc():
    if model.startswith("uma"):
        from fairchem.core import pretrained_mlip, FAIRChemCalculator
        return FAIRChemCalculator(pretrained_mlip.get_predict_unit(model,device="cuda"),task_name="omol")
    from mace.calculators import mace_polar
    return mace_polar(model=model,device="cuda",default_dtype=dtype)
calc=get_calc()
for it in items:
    N,path=it.split("=")
    at=read(path); at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc
    at.set_constraint(FixAtoms(indices=[i for i,s in enumerate(at.get_chemical_symbols()) if s=="Zn"]))
    FIRE(at,logfile=None,maxstep=0.1).run(fmax=0.02,steps=800)
    print(f"RESULT E_stack [{model}] N={N} E={at.get_potential_energy():.6f} eV  ({len(at)} atoms)",flush=True)
    try:
        import torch; torch.cuda.empty_cache()
    except Exception: pass
