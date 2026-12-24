#!/usr/bin/env python
"""Build the Supporting Information .docx for the 4-panel stacking-energetics figure."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

FIG = "COLLAB_DELIVERY/figures/manuscript_4panel.png"
OUT = "COLLAB_DELIVERY/SI_computational_methods.docx"

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
doc.styles["Heading 1"].font.color.rgb = RGBColor(0x1a, 0x1a, 0x1a)
doc.styles["Heading 2"].font.color.rgb = RGBColor(0x1a, 0x1a, 0x1a)

def body(text):
    p = doc.add_paragraph(text); p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.15; return p

def eq(text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text); r.italic = True; r.font.size = Pt(11)
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(6); return p

def steps(items):
    for it in items:
        p = doc.add_paragraph(it, style="List Number")
        p.paragraph_format.space_after = Pt(2)

# ---- title ----
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Supporting Information"); r.bold = True; r.font.size = Pt(15)
s = doc.add_paragraph(); s.alignment = WD_ALIGN_PARAGRAPH.CENTER
rs = s.add_run("Stacking energetics of cofacial PZn aggregates from two machine learning interatomic potentials")
rs.bold = True; rs.font.size = Pt(12)
doc.add_paragraph()

# ---- intro + section map ----
body("The packing motif that a chromophore adopts in the condensed phase sets the sign and "
     "magnitude of its excitonic coupling, and therefore whether it behaves as an H or a J "
     "aggregate. Hybrid density functional theory resolves the energetics that select this "
     "motif accurately, but its cost scales too steeply to relax stacks of several hundred "
     "atoms across a range of geometries. We instead evaluated the cofacial stacking of the "
     "zinc porphyrin (PZn) chromophore with two machine learning interatomic potentials that "
     "were trained on the same hybrid density functional theory reference, and we then "
     "evaluated both potentials on one common set of geometries so that any residual "
     "difference reflects the energy model rather than the structure it prefers. This section "
     "describes the structural models (S1), the potentials and their reference level (S2), the "
     "software and hardware (S3), the compression protocol behind the top panels (S4), the "
     "binding energies behind the bottom panels (S5), the common geometry evaluation (S6), the "
     "hydrogen bond analysis annotated on the slipped column (S7), the construction of the "
     "composite figure (S8), and the inter plane geometry and slip angle (S9).")

doc.add_heading("S1. Structural models", level=1)
body("We built every stack from a single PZn repeat unit. To keep the systems tractable across "
     "many geometries, we truncated the peripheral solubilizing chains to methoxy groups, which "
     "gives a 155 atom monomer with composition C78H60N8O8Zn. We assembled stacks of two, "
     "three, and four monomers, containing 310, 465, and 620 atoms, in two registries. In the "
     "slipped registry each successive monomer is displaced laterally by 1.5 Å perpendicular to "
     "the long molecular axis; in the eclipsed registry the monomers sit directly cofacial with "
     "no lateral offset. Both registries are H aggregates, because the lateral offset lies "
     "perpendicular to the long axis transition dipole; a displacement along that axis would "
     "instead produce a J aggregate, so the direction of the slip, not its magnitude, dictates "
     "the aggregate type. For the hydrogen bond test in S7 we extended each methoxy group to a "
     "hydroxymethyl ether unit (OCH2OH), which gives a 159 atom monomer and a 318 atom slipped "
     "dimer.")

doc.add_heading("S2. Interatomic potentials and reference level", level=1)
body("We used two foundation potentials. The first is MACE-POLAR-1 in its large variant, "
     "invoked as polar-1-l, an equivariant message passing model in the MACE family [1] "
     "augmented with explicit long range electrostatics and polarisation [2]. The second is "
     "UMA-S, the small member of the Universal Model for Atoms family, invoked as uma-s-1p2 "
     "through its molecular (omol) task head [3]. Both potentials were trained on the Open "
     "Molecules 2025 (OMol25) dataset [4], whose reference labels come from hybrid density "
     "functional theory at the ωB97M-V/def2-TZVPD level [5], so the two models target the "
     "same underlying potential energy surface. Every evaluation used a net charge of zero, a "
     "singlet spin state, and zero external electric field, the last required by the "
     "polarisable formulation of MACE-POLAR-1. All calculations are gas phase and athermal, so "
     "the energies we report are electronic values at zero temperature without zero point, "
     "thermal, or entropic corrections.")

doc.add_heading("S3. Software and hardware", level=1)
body("We drove all relaxations and single point evaluations through the Atomic Simulation "
     "Environment (ASE, version 3.29.0) [6]. MACE-POLAR-1 ran under mace version 0.3.16 with "
     "PyTorch 2.13.0 and CUDA 12.6; UMA-S ran under fairchem.core version 2.21.0 with PyTorch "
     "2.8.0 and CUDA 12.8. Both used Python 3.11.5. We executed the calculations on NVIDIA A100 and V100 "
     "graphics processing units, in double precision (float64) except for the pentamer noted in "
     "Section S5.")

doc.add_heading("S4. Compression scans (top panels, a and b)", level=1)
body("The top panels (a and b) trace how the stacking energy responds to compression along the "
     "stacking axis. We generated each curve in four steps.")
steps([
 "We fixed the N zinc centers at a target interplanar separation and at the registry lateral "
 "offset, which pins the stack spacing and the slip while leaving every other atom free.",
 "We relaxed all remaining atoms with the fast inertial relaxation engine (FIRE) [7] to a "
 "maximum force of 0.05 eV/Å, using a maximum step of 0.1 Å.",
 "We repeated the relaxation across the separation grid 5.0, 4.5, 4.0, 3.6, 3.4, and 3.2 Å, "
 "extended to 3.0 Å where the well remained open.",
 "We referenced each curve to its own minimum and divided by the number of interfaces to "
 "report a relative energy per interface.",
])
body("The relative energy per interface is")
eq("ΔE_rel(d) = [ E(d) − E_min ] / ( N − 1 )")
body("where E(d) is the relaxed stack energy at interplanar separation d, E_min is the minimum "
     "of E over the scanned grid, N is the number of monomers, and N − 1 is the number of "
     "stacking interfaces. Both potentials place the slipped minimum near 3.4 Å and the "
     "eclipsed minimum near 3.6 Å, and the dimer, trimer, and tetramer curves collapse onto "
     "one another, which shows that the cost of compression is set locally at each interface "
     "rather than by the length of the stack.")

doc.add_heading("S5. Binding energies (bottom panels, c and d)", level=1)
body("The bottom panels (c and d) report the binding energy released when isolated monomers assemble into "
     "a stack, with the monomers free to relax. We computed it in three steps.")
steps([
 "We relaxed each stack tightly, holding the zinc centers at the registry minimum separation, "
 "3.4 Å for slipped and 3.6 Å for eclipsed, to a maximum force of 0.02 eV/Å.",
 "We relaxed the isolated monomer to a maximum force of 0.03 eV/Å.",
 "We formed the binding energy per interface from the stack and monomer energies.",
])
eq("E_bind(N) = [ E_stack(N) − N · E_mono ] / ( N − 1 )")
body("Here E_stack(N) is the energy of the relaxed N monomer stack, E_mono is the energy of the "
     "relaxed isolated monomer, and N − 1 is the number of interfaces. Because both terms "
     "use fully relaxed monomers, this quantity carries the deformation penalty each monomer "
     "pays on entering the stack, which distinguishes it from a frozen fragment interaction "
     "energy. Binding per interface saturates by the trimer for both registries and both "
     "potentials, and the slipped registry binds roughly 12 to 18 kcal/mol per interface more "
     "strongly than the eclipsed registry, which identifies the slipped arrangement as the "
     "thermodynamically preferred stack.")
body("We extended the slipped binding curve to the pentamer, five molecules (panel c), while the "
     "eclipsed curve (panel d) reaches the tetramer. Because a double precision evaluation of the 775 atom pentamer exceeds the "
     "memory of a single graphics processing unit, we relaxed its geometry in single precision, "
     "recovered the stack energy from a double precision single point on a central processing "
     "unit, and single pointed UMA-S on the same geometry; the pentamer point falls on the same "
     "saturated plateau as the smaller stacks, near minus 66 kcal/mol per interface for "
     "MACE-POLAR-1 and minus 76 for UMA-S.")

doc.add_heading("S6. Common geometry evaluation", level=1)
body("A comparison of two potentials is meaningful only when they read the same structure. A "
     "native comparison, in which each potential relaxes its own geometry, entangles the energy "
     "functional with the geometry that functional prefers. We removed the geometric degree of "
     "freedom by single pointing both potentials on one common set of structures, the "
     "MACE-POLAR-1 geometries. For the binding panels we single pointed both models on the "
     "tightly relaxed MACE-POLAR-1 minima and on the MACE-POLAR-1 monomer. For the compression "
     "panels we single pointed UMA-S on the MACE-POLAR-1 relaxed structure at every separation, "
     "while the MACE-POLAR-1 curve already rests on its own geometry. With the geometry held "
     "fixed, the residual gap between the two models, close to 8 to 9 kcal/mol per interface for "
     "the slipped stacks and 1 to 5 kcal/mol per interface for the eclipsed stacks, is "
     "attributable to the energy functional alone. UMA-S binds systematically more strongly "
     "than MACE-POLAR-1 on identical geometries.")

doc.add_heading("S7. Hydrogen bond analysis", level=1)
body("The truncated methoxy model carries no hydrogen bond donors on its side chains. To ask "
     "whether the hydroxyl terminated chains of the real chromophore can bridge adjacent "
     "monomers, we extended each methoxy group to a hydroxymethyl ether and relaxed the slipped "
     "stacks with the zinc centers fixed at the 3.4 Å registry. We identified hydrogen bonds "
     "with the Baker-Hubbard geometric criterion [9]: a hydrogen covalently bound to nitrogen "
     "or oxygen is a donor, any nitrogen or oxygen in a different monomer is an acceptor, and a "
     "bond is counted when the hydrogen to acceptor distance is at or below 2.5 Å and the donor "
     "hydrogen acceptor angle is at least 120 degrees. On this criterion the slipped dimer, "
     "trimer, and tetramer form 3, 5, and 3 inter monomer bonds under MACE-POLAR-1 and 4, 5, "
     "and 3 under UMA-S, and the pentamer forms 10 and 8. Two networks contribute: a hydroxyl "
     "network, in which a hydroxyl O-H donates to a neighboring hydroxyl or ether oxygen, "
     "present at every size, and an amide network, in which a backbone N-H donates to a carbonyl "
     "oxygen, that engages from the trimer onward. The count per interface is sampling limited, "
     "because the hydroxyl network is flexible and a single relaxation locates one of many "
     "nearly degenerate patterns, so we report these counts as lower bounds. The energetic "
     "weight of the network, estimated on an interaction energy basis, is of order tens of "
     "kcal/mol per interface, 15 to 30 in the static estimate.")
body("We stress that these hydrogen bond results are gas phase, zero temperature, and drawn from "
     "single relaxed structures, and we present them as indicative rather than quantitative. The "
     "flexible hydroxyl side chains carry a conformational energy landscape of tens of kcal/mol "
     "that samples many nearly degenerate hydrogen bonding patterns, and in solution these bonds "
     "compete with the solvent, which hydrogen bonds to the hydroxyls in a donor solvent such as "
     "tetrahydrofuran and does not in a nonpolar solvent such as methylcyclohexane. A reliable "
     "account of the hydrogen bond network, and of its net stabilization, therefore requires "
     "finite temperature molecular dynamics in an explicit solvent, which we defer to future "
     "work. For the stacking energetics reported above we retain the methoxy model, whose rigid "
     "side chains avoid this conformational noise.")

doc.add_heading("S8. Construction of the composite figure", level=1)
body("The composite figure combines the two panel families on shared axes. The upper row plots "
     "binding energy per interface against the number of monomers N for the slipped (panel a) "
     "and eclipsed (panel b) registries, and the lower row plots relative energy per interface "
     "against interplanar separation for the same two registries (panels c and d). Solid curves "
     "denote MACE-POLAR-1 and dashed curves denote UMA-S, while color encodes stack size. We "
     "produced the figure with Matplotlib [8] from the single point energies described above, "
     "and the footnote records that the binding panels rest on the tightly relaxed minima while "
     "the compression panels rest on the relaxation grid.")

# ---- figure ----
doc.add_picture(FIG, width=Inches(6.3))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph()
rc = cap.add_run("Figure S1. ")
rc.bold = True
cap.add_run(
    "Stacking energetics of the PZn chromophore (methoxy-truncated model) from MACE-POLAR-1 "
    "(solid) and UMA-S (dashed), with both potentials evaluated on identical MACE-POLAR-1 "
    "geometries (binding on the tightly relaxed minima, compression on the relaxation grid). "
    "(a, b) Relative energy per interface against inter-core separation for the slipped and "
    "eclipsed registries, each curve referenced to its own minimum; color encodes stack size "
    "(dimer, trimer, tetramer). (c, d) Binding energy per interface (monomer-relaxed) against "
    "the number of molecules N for the same registries; the slipped curve (c) reaches the pentamer "
    "and the eclipsed curve (d) the tetramer. Vertical dotted lines mark the registry "
    "minima at 3.4 Å (slipped) and 3.6 Å (eclipsed). Restoring the terminal hydroxyl groups "
    "(–OH model, Section S7) forms inter-monomer hydrogen bonds absent in the methoxy model; on "
    "the Baker-Hubbard criterion the slipped dimer, trimer, and tetramer form 3, 5, and 3 bonds "
    "under MACE-POLAR-1 and 4, 5, and 3 under UMA-S. Insets in (a) and (b) show the "
    "tetramer geometry in each registry (edge-on; slipped offset, eclipsed aligned).")
cap.runs[-1].font.size = Pt(9.5)
for r_ in cap.runs: r_.font.size = Pt(9.5)

# ---- S9. inter-plane geometry / slip angle ----
doc.add_heading("S9. Inter-plane geometry and slip angle", level=1)
body(
    "We characterized the inter-plane geometry of the relaxed tetramers in each registry. For "
    "every adjacent monomer pair the porphyrin core-plane normal is the third right singular "
    "vector of the mean-centered coordinate set of the zinc atom together with its four nearest "
    "pyrrole nitrogens; the four donor nitrogens are unambiguous, lying at 2.03 to 2.05 Å from "
    "the metal, and the next nearest nitrogen is more than 17 Å away. Writing v for the "
    "zinc-to-zinc vector between adjacent cores and n for the mean of the two core normals, the "
    "interplanar spacing is the projection d_perp = |v·n|, the lateral slip is the in-plane "
    "remainder sqrt(|v|^2 − d_perp^2), the slip angle is arccos(d_perp/|v|), which is zero for a "
    "perfectly cofacial stack, and the inter-plane tilt is the angle between the two core "
    "normals. We validated the estimator against analytic synthetic stacks of known geometry, "
    "reproducing the imposed spacing and angle to better than 0.01 Å and 0.01 degrees.")
body(
    "Three separations should not be conflated. The stacking-axis rise, the component of the "
    "zinc-to-zinc vector along the column, is 3.4 Å for the slipped stack; this is the registry "
    "we scanned and the value matched to the powder diffraction spacing. The perpendicular "
    "plane-to-plane spacing d_perp is slightly smaller, 3.3 Å, because the relaxed cores tilt by "
    "roughly four degrees from the stacking axis, so the true normal separation is shorter than "
    "the axial rise. The straight-line zinc-to-zinc distance is 3.72 Å, which combines the 3.4 Å "
    "rise with the 1.7 Å lateral slip. In the eclipsed stack there is no tilt and no slip, so all "
    "three separations coincide at 3.60 Å. The slip is transverse to the long-axis transition "
    "dipole, so the assembly is an H-aggregate for any slip magnitude, distinct from the 54.7 "
    "degree magic angle that marks the H to J crossover for slip along the dipole.")

doc.add_picture("COLLAB_DELIVERY/figures/slip_angle_diagram.png", width=Inches(6.3))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
scap = doc.add_paragraph()
scap.add_run("Figure S2. ").bold = True
scap.add_run(
    "Side view of the relaxed tetramers along the long molecular axis, porphyrin cores shown "
    "edge-on and to scale. The slipped stack (left) offsets successive cores by 1.7 Å transverse "
    "to the transition dipole, giving a 27 degree slip angle at a 3.3 Å perpendicular spacing and "
    "a 3.72 Å zinc-to-zinc distance; the eclipsed stack (right) is cofacial with a 3.60 Å "
    "separation and no slip.")
for r_ in scap.runs: r_.font.size = Pt(9.5)

def geomtable(subtitle, data):
    p = doc.add_paragraph(); r = p.add_run(subtitle); r.bold = True; r.font.size = Pt(10)
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(2)
    cols = ["interface", "tilt (°)", "d⊥ (Å)", "slip (Å)",
            "Zn–Zn (Å)", "z-sep (Å)", "slip angle (°)"]
    tb = doc.add_table(rows=1, cols=len(cols)); tb.style = "Table Grid"
    for i, c in enumerate(cols):
        cell = tb.rows[0].cells[i]; cell.paragraphs[0].text = ""
        run = cell.paragraphs[0].add_run(c); run.bold = True; run.font.size = Pt(8.5)
    for row in data:
        cells = tb.add_row().cells
        for i, val in enumerate(row):
            cells[i].paragraphs[0].text = ""
            run = cells[i].paragraphs[0].add_run(str(val)); run.font.size = Pt(9)

SLIP = [("1-2", "1.5", "3.29", "1.73", "3.72", "3.40", "27.7"),
        ("2-3", "1.3", "3.31", "1.69", "3.72", "3.40", "27.0"),
        ("3-4", "1.9", "3.29", "1.72", "3.72", "3.40", "27.6"),
        ("mean", "1.5", "3.30", "1.71", "3.72", "3.40", "27.4")]
ECL = [("1-2", "0.0", "3.60", "0.00", "3.60", "3.60", "0.0"),
       ("2-3", "0.0", "3.60", "0.00", "3.60", "3.60", "0.1"),
       ("3-4", "0.0", "3.60", "0.00", "3.60", "3.60", "0.1"),
       ("mean", "0.0", "3.60", "0.00", "3.60", "3.60", "0.1")]

tcap = doc.add_paragraph()
tcap.add_run("Table S1. ").bold = True
tcap.add_run(
    "Per-interface inter-plane geometry of the relaxed tetramers. Interfaces are numbered from "
    "one end of the column; tilt is the angle between adjacent core normals, d⊥ the "
    "perpendicular plane-to-plane spacing, slip the lateral offset, z-sep the stacking-axis rise, "
    "and the slip angle the tilt of the zinc-to-zinc vector from the plane normal.")
for r_ in tcap.runs: r_.font.size = Pt(9.5)
geomtable("Slipped tetramer (stable H-aggregate)", SLIP)
geomtable("Eclipsed tetramer (metastable)", ECL)

# ---- references ----
doc.add_heading("References", level=1)
refs = [
 "Batatia, I.; Kovács, D. P.; Simm, G. N. C.; Ortner, C.; Csányi, G. MACE: Higher Order "
 "Equivariant Message Passing Neural Networks for Fast and Accurate Force Fields. Advances in "
 "Neural Information Processing Systems 35 (NeurIPS 2022). DOI: 10.48550/arXiv.2206.07697.",
 "Batatia, I.; Baldwin, W. J.; Kuryla, D.; Hart, J.; Kasoar, E.; Elena, A. M.; Moore, H.; "
 "Gawkowski, M. J.; Shi, B. X.; Kapil, V.; Kourtis, P.; Magdău, I.-B.; Csányi, G. "
 "MACE-POLAR-1: A Polarisable Electrostatic Foundation Model for Molecular Chemistry. "
 "arXiv:2602.19411 (2026). DOI: 10.48550/arXiv.2602.19411.",
 "Wood, B. M.; Shuaibi, M.; et al. UMA: A Family of Universal Models for Atoms. "
 "arXiv:2506.23971 (2025). DOI: 10.48550/arXiv.2506.23971.",
 "Levine, D. S.; Shuaibi, M.; Spotte-Smith, E. W. C.; Taylor, M. G.; Hasyim, M. R.; Michel, K.; "
 "et al. The Open Molecules 2025 (OMol25) Dataset, Evaluations, and Models. arXiv:2505.08762 "
 "(2025). DOI: 10.48550/arXiv.2505.08762.",
 "Mardirossian, N.; Head-Gordon, M. ωB97M-V: A combinatorially optimized, range-separated "
 "hybrid, meta-GGA density functional with VV10 nonlocal correlation. J. Chem. Phys. 2016, 144, "
 "214110. DOI: 10.1063/1.4952647.",
 "Hjorth Larsen, A.; et al. The atomic simulation environment: a Python library for working "
 "with atoms. J. Phys.: Condens. Matter 2017, 29, 273002. DOI: 10.1088/1361-648X/aa680e.",
 "Bitzek, E.; Koskinen, P.; Gähler, F.; Moseler, M.; Gumbsch, P. Structural Relaxation Made "
 "Simple. Phys. Rev. Lett. 2006, 97, 170201. DOI: 10.1103/PhysRevLett.97.170201.",
 "Hunter, J. D. Matplotlib: A 2D Graphics Environment. Comput. Sci. Eng. 2007, 9, 90–95. "
 "DOI: 10.1109/MCSE.2007.55.",
 "Baker, E. N.; Hubbard, R. E. Hydrogen bonding in globular proteins. Prog. Biophys. Mol. Biol. "
 "1984, 44, 97-179. DOI: 10.1016/0079-6107(84)90007-5.",
]
for i, rtext in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5); p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.first_line_indent = Inches(-0.3)
    p.add_run(f"[{i}] ").bold = True
    run = p.add_run(rtext); run.font.size = Pt(10)

doc.save(OUT)
print("wrote", OUT)
