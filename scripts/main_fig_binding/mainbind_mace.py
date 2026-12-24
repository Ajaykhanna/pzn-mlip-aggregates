"""Slipped methoxy binding N=2..5, consistent float32, Zn fixed at 3.4; MACE relax + save."""
import sys
from ase.io import read, write
from ase.optimize import FIRE
from ase.constraints import FixAtoms
from mace.calculators import mace_polar
BASE="$PROJECT_ROOT/PZn_Data/main_fig_binding"
calc=mace_polar(model="polar-1-l",device="cuda",default_dtype="float32")
def prep(at): at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc; return at
TASKS=[("mono","$PROJECT_ROOT/PZn_Data/OH_stacks/mono_mace_geom.xyz"),
       ("2","$PROJECT_ROOT/PZn_Data/results/VERIFY_yslip_dimer/relaxed_d3.40.xyz"),
       ("3","$PROJECT_ROOT/PZn_Data/results/STACK_trimer_yslip/relaxed_d3.40.xyz"),
       ("4","$PROJECT_ROOT/PZn_Data/results/STACK_tetramer_yslip/relaxed_d3.40.xyz"),
       ("5","$PROJECT_ROOT/PZn_Data/results/STACK_pentamer_yslip/relaxed_d3.40.xyz")]
for tag,path in TASKS:
    at=prep(read(path)); at.set_constraint(FixAtoms(indices=[i for i,s in enumerate(at.get_chemical_symbols()) if s=="Zn"]))
    FIRE(at,logfile=None,maxstep=0.1).run(fmax=0.03,steps=1200)
    E=at.get_potential_energy(); write(f"{BASE}/geom/slipped_{tag}.xyz",at)
    open(f"{BASE}/logs/slipped_{tag}.E","w").write(f"MACE slipped_{tag} E={E:.6f} eV natoms={len(at)}\n")
    print(f"MACE slipped_{tag} E={E:.4f} n={len(at)}",flush=True)
print("MACE mainbind done",flush=True)
