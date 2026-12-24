import sys,numpy as np
from ase import Atoms
from ase.optimize import FIRE
model=sys.argv[1]
els=[];xyz=[]
for ln in open("PZN_Monomer_Optimized.com"):
    p=ln.split()
    if len(p)==4:
        try:c=list(map(float,p[1:]))
        except:continue
        els.append(p[0]);xyz.append(c)
if model.startswith("uma"):
    from fairchem.core import pretrained_mlip, FAIRChemCalculator
    calc=FAIRChemCalculator(pretrained_mlip.get_predict_unit(model,device="cuda"),task_name="omol")
else:
    from mace.calculators import mace_polar
    calc=mace_polar(model=model,device="cuda",default_dtype="float64")
at=Atoms(symbols=els,positions=xyz); at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc
FIRE(at,logfile="-").run(fmax=0.03,steps=600)
print(f"RESULT E_mono [{model}] = {at.get_potential_energy():.6f} eV  ({len(els)} atoms)")
