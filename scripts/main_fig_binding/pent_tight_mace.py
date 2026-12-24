from ase.io import read, write
from ase.optimize import FIRE
from ase.constraints import FixAtoms
from mace.calculators import mace_polar
B="$PROJECT_ROOT/PZn_Data"
calc=mace_polar(model="polar-1-l",device="cpu",default_dtype="float64")
at=read(f"{B}/results/STACK_pentamer_yslip/relaxed_d3.40.xyz"); at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc
at.set_constraint(FixAtoms(indices=[i for i,s in enumerate(at.get_chemical_symbols()) if s=="Zn"]))
FIRE(at,logfile="-",maxstep=0.1).run(fmax=0.02,steps=600)
E=at.get_potential_energy(); write(f"{B}/main_fig_binding/tight_pent.xyz",at)
open(f"{B}/main_fig_binding/logs_tight/slipped_5.E","w").write(f"MACE slipped_5 E={E:.6f} eV\n")
print(f"MACE slipped_5 tight E={E:.4f}",flush=True)
