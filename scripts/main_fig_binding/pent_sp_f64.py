from ase.io import read
from mace.calculators import mace_polar
B="$PROJECT_ROOT/PZn_Data"
calc=mace_polar(model="polar-1-l",device="cpu",default_dtype="float64")
at=read(f"{B}/main_fig_binding/tight_pent.xyz"); at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc
E=at.get_potential_energy()
open(f"{B}/main_fig_binding/logs_tight/slipped_5.E","w").write(f"MACE slipped_5 E={E:.6f} eV\n"); print(f"MACE slipped_5 tight-f64 E={E:.4f}",flush=True)
