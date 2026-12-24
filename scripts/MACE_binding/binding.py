import sys, numpy as np
from ase.io import read
from ase import Atoms
from mace.calculators import mace_polar
EV2KCAL=23.060612
NAT=155
calc = mace_polar(model="polar-1-l", device="cpu", default_dtype="float64")
def E(atoms):
    atoms.calc = calc
    return atoms.get_potential_energy()
def frag(atoms, i):
    s=atoms[i*NAT:(i+1)*NAT]
    return Atoms(numbers=s.get_atomic_numbers(), positions=s.get_positions())
def interaction(path):
    at=read(path); n=len(at)//NAT
    Estack=E(at)
    Emono=[E(frag(at,i)) for i in range(n)]
    Eint=Estack-sum(Emono)
    return n, Eint, Eint/(n-1), Emono
TARGETS={
 "slipped":{"dimer":"VERIFY_yslip_dimer","trimer":"STACK_trimer_yslip","tetramer":"STACK_tetramer_yslip","pentamer":"STACK_pentamer_yslip"},
 "eclipsed":{"dimer":"VERIFY_eclipsed_phenyl76","trimer":"STACK_trimer","tetramer":"STACK_tetramer","pentamer":"STACK_pentamer"}}
print("MACE-POLAR interaction energy (E_stack - sum E_monomer_in_place) at 3.4 A, kcal/mol")
print(f"{'reg':9s} {'size':9s} {'interfaces':10s} {'E_int_total':>12s} {'per_interface':>14s}")
for reg,d in TARGETS.items():
    for name,rdir in d.items():
        try:
            n,tot,per,_=interaction(f"results/{rdir}/relaxed_d3.40.xyz")
            print(f"{reg:9s} {name:9s} {n-1:<10d} {tot*EV2KCAL:12.1f} {per*EV2KCAL:14.1f}")
        except Exception as e:
            print(f"{reg:9s} {name:9s} ERROR {e}")
# middle dimer of the slipped pentamer: central adjacent pair (monomers 2,3 0-based)
at=read("results/STACK_pentamer_yslip/relaxed_d3.40.xyz")
mid=at[2*NAT:4*NAT]; mid=Atoms(numbers=mid.get_atomic_numbers(),positions=mid.get_positions())
Emid=E(mid); Ea=E(frag(at,2)); Eb=E(frag(at,3))
print(f"\nMIDDLE dimer (slipped pentamer, monomers 3-4): E_int = {(Emid-Ea-Eb)*EV2KCAL:.1f} kcal/mol")
