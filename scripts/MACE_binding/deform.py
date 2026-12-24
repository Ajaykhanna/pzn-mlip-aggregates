from ase.io import read
from ase import Atoms
from ase.optimize import FIRE
from mace.calculators import mace_polar
K=23.060612; NAT=155
calc=mace_polar(model="polar-1-l", device="cpu", default_dtype="float64")
dimer=read("results/VERIFY_yslip_dimer/relaxed_d3.40.xyz")     # slipped dimer, E=-317155.3547 eV
Edim=-317155.3547
m=dimer[:NAT]; mono=Atoms(numbers=m.get_atomic_numbers(), positions=m.get_positions())
mono.calc=calc
E_inplace=mono.get_potential_energy()
FIRE(mono, logfile=None).run(fmax=0.05, steps=800)
E_relaxed=mono.get_potential_energy()
defo=(E_inplace-E_relaxed)*K
E_int=(Edim-2*E_inplace)*K
E_bind=(Edim-2*E_relaxed)*K
print(f"E_monomer in-place (in dimer)  = {E_inplace:.4f} eV")
print(f"E_monomer relaxed (isolated)   = {E_relaxed:.4f} eV")
print(f"deformation per monomer        = {defo:.1f} kcal/mol")
print(f"--- slipped DIMER (1 interface) ---")
print(f"interaction energy (frozen)    = {E_int:.1f} kcal/mol")
print(f"binding energy (vs relaxed)    = {E_bind:.1f} kcal/mol   [= interaction + 2*deformation]")
