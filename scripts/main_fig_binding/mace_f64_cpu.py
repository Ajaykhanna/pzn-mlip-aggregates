"""MACE-Polar float64 single-points on CPU (avoids pentamer GPU OOM) for a clean binding curve."""
from ase.io import read
from mace.calculators import mace_polar
BASE="$PROJECT_ROOT/PZn_Data"
calc=mace_polar(model="polar-1-l",device="cpu",default_dtype="float64")
for line in open(f"{BASE}/main_fig_binding/geomlist.txt"):
    tag,path=line.split()
    at=read(f"{BASE}/{path}"); at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc
    E=at.get_potential_energy()
    open(f"{BASE}/main_fig_binding/logs2/slipped_{tag}.E","w").write(f"MACE slipped_{tag} E={E:.6f} eV natoms={len(at)}\n")
    print(f"MACE slipped_{tag} E={E:.4f} n={len(at)}",flush=True)
print("MACE f64 CPU done",flush=True)
