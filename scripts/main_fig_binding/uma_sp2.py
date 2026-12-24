from ase.io import read
from fairchem.core import pretrained_mlip, FAIRChemCalculator
BASE="$PROJECT_ROOT/PZn_Data"
calc=FAIRChemCalculator(pretrained_mlip.get_predict_unit("uma-s-1p2",device="cuda"),task_name="omol")
for line in open(f"{BASE}/main_fig_binding/geomlist.txt"):
    tag,path=line.split()
    at=read(f"{BASE}/{path}"); at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc
    E=at.get_potential_energy()
    open(f"{BASE}/main_fig_binding/logs2/slipped_{tag}.Euma","w").write(f"UMA slipped_{tag} E={E:.6f} eV\n")
    print(f"UMA slipped_{tag} {E:.4f}",flush=True)
print("UMA sp2 done",flush=True)
