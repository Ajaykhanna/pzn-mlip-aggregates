# PZn H-stack geometries for excitonic-coupling calculations

Relaxed MLIP geometries of the PZn (PZn-OTEG-OH, truncated model) H-aggregates, for you to
compute excitonic couplings (TDDFT Davydov splitting / Frenkel-Hamiltonian, your PDI-paper method).

## How they were made
- Potential: **MACE-POLAR-1-L**, gas phase (no THF PCM), OMol25/ωB97M-V level.
- Adiabatic compression with **all Zn locked in the H-stack column** (plane separation fixed per run;
  no whole-monomer rotation), only meso-phenyls / core / arms relaxed (FIRE, fmax 0.05).
- dtype float32 (dimer curve was float64). Charge 0, singlet, per structure.

## Files  ({system}_{registry}_{spacing}.xyz)
- registry **eclipsed** = perfectly aligned cofacial H-stack (paper's ideal model).
- registry **yslip** = uniform 1.5 Å lateral slip along the SHORT axis (⊥ to the Q-transition dipole,
  so still H-type); this is the more realistic H-registry and is slightly lower in energy.
- `_d3.40.xyz` = at the paper's assumed 3.4 Å plane separation.
- `_opt_d{X}.xyz` = at the MLIP energy-minimum spacing.

## Key results (why these geometries)
- **y-slip H-stacks optimize at 3.4 Å for trimer, tetramer, AND pentamer** (clean shallow well,
  uniform interfaces, Zn-N ~2.06 — no core distortion). Directly supports the paper's 0.34 nm.
- **eclipsed** H-stacks optimize a bit looser (~3.6 Å; 3.4 Å only ~3-4 kcal/mol/interface up).
  NOTE: the eclipsed *pentamer* float32 curve is a bit rugged (min landed at 3.2 Å) — treat the
  y-slip pentamer as the cleaner reference; re-check eclipsed pentamer in float64 if needed.
- The bare gas-phase dimer's GLOBAL minimum is a J-type x-slip (~4 Å slip); the observed H-aggregate
  is assembly-templated (H-bond amides + OTEG side chains) — consistent with cooperative polymerization.

## For the coupling calculations
- Q-transition dipole is along the long arylethynyl (x) axis; eclipsed & small y-slip are H (blue),
  large x-slip is J (red) — see ../figures/slipmap_3.4A.png.
- Recommend TDDFT wB97X-D/cc-pVDZ/IEFPCM(THF) (paper level) on the dimer/trimer.
- Caveats to carry: gas-phase geometries; truncated monomer (OTEG→methoxy); MLIP not yet DFT-validated
  (one DFT/PCM spot-check recommended).

Figures: ../figures/compression_curves.png , ../figures/slipmap_3.4A.png
