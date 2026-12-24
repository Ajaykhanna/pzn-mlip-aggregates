import sys
from ase.io import read, write
from ase.optimize import FIRE
from ase.constraints import FixAtoms
from mace.calculators import mace_polar
calc=mace_polar(model="polar-1-l",device="cuda",default_dtype="float64")
def prep(at): at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc; return at
mono=prep(read("OH_stacks/mono_mace_geom.xyz"))
print(f"TIGHTBIND [MACE] mono E={mono.get_potential_energy():.6f} eV",flush=True)
for it in sys.argv[1:]:
    tag,inp,out=it.split("=")
    at=prep(read(inp))
    at.set_constraint(FixAtoms(indices=[i for i,s in enumerate(at.get_chemical_symbols()) if s=="Zn"]))
    FIRE(at,logfile=None,maxstep=0.1).run(fmax=0.02,steps=800)
    write(out,at)
    print(f"TIGHTBIND [MACE] {tag} E={at.get_potential_energy():.6f} eV  saved {out}",flush=True)
    try:
        import torch; torch.cuda.empty_cache()
    except Exception: pass
