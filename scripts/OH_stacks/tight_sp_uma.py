import sys
from ase.io import read
from fairchem.core import pretrained_mlip, FAIRChemCalculator
calc=FAIRChemCalculator(pretrained_mlip.get_predict_unit("uma-s-1p2",device="cuda"),task_name="omol")
def prep(at): at.info.update(charge=0,spin=1,external_field=[0.,0.,0.]); at.calc=calc; return at
mono=prep(read("OH_stacks/mono_mace_geom.xyz"))
print(f"TIGHTBIND [UMA] mono E={mono.get_potential_energy():.6f} eV",flush=True)
for it in sys.argv[1:]:
    tag,path=it.split("=")
    at=prep(read(path))
    print(f"TIGHTBIND [UMA] {tag} E={at.get_potential_energy():.6f} eV",flush=True)
