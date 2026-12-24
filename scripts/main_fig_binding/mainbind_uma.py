"""UMA single-point on the MACE-relaxed slipped geometries (apple-to-apple)."""
import glob,os
from ase.io import read
from fairchem.core import pretrained_mlip, FAIRChemCalculator
BASE="$PROJECT_ROOT/PZn_Data/main_fig_binding"
calc=FAIRChemCalculator(pretrained_mlip.get_predict_unit("uma-s-1p2",device="cuda"),task_name="omol")
def prep(at): at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc; return at
for f in sorted(glob.glob(f"{BASE}/geom/slipped_*.xyz")):
    t=os.path.basename(f)[:-4]
    at=prep(read(f)); E=at.get_potential_energy()
    open(f"{BASE}/logs/{t}.Euma","w").write(f"UMA {t} E={E:.6f} eV\n"); print("UMA",t,round(E,4),flush=True)
print("UMA mainbind done",flush=True)
