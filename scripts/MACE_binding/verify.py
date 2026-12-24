import re
from ase.io import read
from ase import Atoms
from mace.calculators import mace_polar
K=23.060612; NAT=155
calc=mace_polar(model="polar-1-l", device="cpu", default_dtype="float64")
def E(a): a.calc=calc; return a.get_potential_energy()
def frag(a,i):
    s=a[i*NAT:(i+1)*NAT]; return Atoms(numbers=s.get_atomic_numbers(),positions=s.get_positions())
def logE(rdir):
    for ln in open(f"results/{rdir}/relax.log"):
        m=re.search(r"d=3.40.*E=(-?[\d.]+) eV",ln)
        if m: last=float(m.group(1))
    return last
CASES=[("slipped dimer","VERIFY_yslip_dimer"),("eclipsed dimer","VERIFY_eclipsed_phenyl76"),
       ("slipped pentamer","STACK_pentamer_yslip"),("eclipsed pentamer","STACK_pentamer")]
for name,rdir in CASES:
    at=read(f"results/{rdir}/relaxed_d3.40.xyz"); n=len(at)//NAT
    Es=E(at); Em=[E(frag(at,i)) for i in range(n)]
    Eint=Es-sum(Em); ref=logE(rdir)
    print(f"\n{name} (n={n})")
    print(f"  E_stack(SP float64) = {Es:.4f} eV | relax.log E(3.40) = {ref:.4f} eV | diff = {(Es-ref)*1000:.1f} meV")
    print(f"  E_mono (eV): "+", ".join(f"{x:.3f}" for x in Em))
    print(f"  sum E_mono = {sum(Em):.4f} eV")
    print(f"  E_int = {Eint:.4f} eV = {Eint*K:.1f} kcal/mol | per interface = {Eint*K/(n-1):.1f}")
# middle dimer of slipped pentamer (monomers 2,3 0-based)
at=read("results/STACK_pentamer_yslip/relaxed_d3.40.xyz")
mid=at[2*NAT:4*NAT]; mid=Atoms(numbers=mid.get_atomic_numbers(),positions=mid.get_positions())
Emid=E(mid); Ea=E(frag(at,2)); Eb=E(frag(at,3))
print(f"\nMIDDLE dimer (pentamer monomers idx2,3): E_int = {(Emid-Ea-Eb)*K:.1f} kcal/mol")
