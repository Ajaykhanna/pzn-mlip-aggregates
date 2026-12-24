from ase.io import read
from fairchem.core import pretrained_mlip, FAIRChemCalculator
B="$PROJECT_ROOT/PZn_Data"
calc=FAIRChemCalculator(pretrained_mlip.get_predict_unit("uma-s-1p2",device="cuda"),task_name="omol")
at=read(f"{B}/main_fig_binding/tight_pent.xyz"); at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc
E=at.get_potential_energy()
open(f"{B}/main_fig_binding/logs_tight/slipped_5.Euma","w").write(f"UMA slipped_5 E={E:.6f} eV\n")
print(f"UMA slipped_5 tight E={E:.4f}",flush=True)
