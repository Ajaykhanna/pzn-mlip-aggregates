#!/usr/bin/env python
"""Build a concise 2-page Supporting Information .docx (ground-state-prose, --ajay_style)."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

FIG4 = "COLLAB_DELIVERY/figures/manuscript_4panel.png"
FIGSLIP = "COLLAB_DELIVERY/figures/slip_angle_diagram.png"
OUT = "COLLAB_DELIVERY/SI_computational_methods_2page.docx"
W_FIG4, W_SLIP = 4.4, 3.4   # figure widths (in)

doc = Document()
sd = doc.styles["Normal"]; sd.font.name = "Calibri"; sd.font.size = Pt(10)
for sec in doc.sections:
    sec.top_margin = sec.bottom_margin = Inches(0.7)
    sec.left_margin = sec.right_margin = Inches(0.75)

def body(text):
    p = doc.add_paragraph(); r = p.add_run(text); r.font.size = Pt(10)
    p.paragraph_format.space_after = Pt(4); p.paragraph_format.line_spacing = 1.05
    return p

def h(text):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = True; r.font.size = Pt(11)
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(2)
    return p

def eq(text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text); r.italic = True; r.font.size = Pt(10)
    p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(3)
    return p

def cap(label, text):
    p = doc.add_paragraph()
    p.add_run(label).bold = True; p.add_run(text)
    for r in p.runs: r.font.size = Pt(8.5)
    p.paragraph_format.space_after = Pt(4); p.paragraph_format.line_spacing = 1.0
    return p

# ---- title ----
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Supporting Information"); r.bold = True; r.font.size = Pt(14)
t.paragraph_format.space_after = Pt(1)
s = doc.add_paragraph(); s.alignment = WD_ALIGN_PARAGRAPH.CENTER
rs = s.add_run("Stacking energetics of cofacial PZn aggregates from two machine learning "
               "interatomic potentials")
rs.bold = True; rs.font.size = Pt(11)
s.paragraph_format.space_after = Pt(6)

body("The packing geometry that a chromophore adopts in the solid state sets the sign of its "
     "excitonic coupling and therefore whether it behaves as an H or a J aggregate. Hybrid density "
     "functional theory resolves the energetics that select this geometry, yet its cost scales too "
     "steeply to relax stacks of several hundred atoms across many separations. We therefore "
     "modeled the cofacial stacking of the zinc porphyrin (PZn) chromophore with two machine "
     "learning interatomic potentials trained on the same hybrid reference, and we evaluated both "
     "potentials on one common set of geometries so that any residual difference reports the energy "
     "model rather than the structure it prefers. Sections 1 to 4 cover the structural models, the "
     "compression and binding energetics, the hydrogen bonding test, and the inter plane geometry.")

# ---- 1 ----
h("1. Structural models and potentials")
body("We built each stack from one PZn repeat unit and truncated its peripheral solubilizing "
     "chains to methoxy groups, which yields a 155 atom monomer of composition C78H60N8O8Zn and "
     "keeps the systems tractable across many geometries. We assembled stacks of two, three, and "
     "four monomers, containing 310, 465, and 620 atoms, in two registries: a slipped registry in "
     "which each successive core is offset by 1.5 Å transverse to the long molecular axis, and an "
     "eclipsed registry with no offset. Both registries are H aggregates, because the offset lies "
     "perpendicular to the long axis transition dipole, so the direction of the slip and not its "
     "magnitude dictates the aggregate type. We evaluated two foundation potentials trained on the "
     "Open Molecules 2025 dataset [3,4], whose reference labels come from hybrid density functional "
     "theory at the ωB97M-V/def2-TZVPD level [5]: MACE-POLAR-1 in its large variant (polar-1-l), "
     "an equivariant message passing model augmented with explicit electrostatics and polarisation "
     "[1,2], and UMA-S through its molecular head (uma-s-1p2) [3]. Every evaluation used a neutral "
     "singlet with zero external field, ran gas phase and athermal, and passed through the Atomic "
     "Simulation Environment [6] in double precision on NVIDIA A100 and V100 graphics processing "
     "units. Because both potentials target the same underlying potential energy surface, their "
     "comparison isolates the energy functional rather than the training data.")

# ---- 2 ----
h("2. Compression and binding energetics")
body("The compression profiles (Figure S1a,b) quantify how the stacking energy stiffens as the "
     "cores approach. We fixed the N zinc centers at a target interplanar separation and the "
     "registry offset, relaxed all remaining atoms with the fast inertial relaxation engine [7] to "
     "a maximum force of 0.05 eV/Å, stepped the separation over the grid 5.0 to 3.0 Å, and "
     "referenced each curve to its own minimum per interface:")
eq("ΔE_rel(d) = [ E(d) − E_min ] / ( N − 1 )")
body("Here E(d) is the relaxed stack energy at interplanar separation d, E_min is the minimum over "
     "the scanned grid, N is the number of monomers, and N minus one counts the stacking "
     "interfaces. Both potentials place the slipped minimum near 3.4 Å and the eclipsed minimum "
     "near 3.6 Å, and the dimer, trimer, and tetramer curves collapse onto one another, which "
     "shows that the cost of compression is set locally at each interface rather than by the length "
     "of the stack.")
body("The binding energies (Figure S1c,d) measure the stabilization released as isolated monomers "
     "assemble into a column. We relaxed each stack tightly, holding the zinc centers at the "
     "registry minimum, 3.4 Å for slipped and 3.6 Å for eclipsed, to a maximum force of 0.02 eV/Å, "
     "relaxed the isolated monomer to 0.03 eV/Å, and formed a binding energy per interface:")
eq("E_bind(N) = [ E_stack(N) − N · E_mono ] / ( N − 1 )")
body("where E_stack(N) is the energy of the relaxed N monomer stack and E_mono the energy of the "
     "relaxed monomer, so this quantity carries the deformation penalty each monomer pays on "
     "entering the stack. To compare the two potentials without confounding the energy model with "
     "the geometry it prefers, we single pointed both on the same MACE-POLAR-1 structures. The "
     "binding saturates by the trimer for both registries, the slipped registry binds 12 to 18 "
     "kcal/mol per interface more strongly than the eclipsed one, and on identical geometries UMA-S "
     "binds about 8 to 9 kcal/mol per interface more than MACE-POLAR-1 for the slipped stacks, a "
     "residual we attribute to the density functional. Extended to the pentamer at 775 atoms, "
     "relaxed in single precision with its energy recovered from a double precision single point, "
     "the slipped binding stays on the same plateau near minus 66 kcal/mol per interface for "
     "MACE-POLAR-1 and minus 76 for UMA-S, so a single stacked pair already carries the "
     "thermodynamics of the extended aggregate.")

doc.add_picture(FIG4, width=Inches(W_FIG4))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.paragraphs[-1].paragraph_format.space_after = Pt(2)
cap("Figure S1. ",
    "Stacking energetics of the methoxy truncated PZn model from MACE-POLAR-1 (solid) and UMA-S "
    "(dashed), both evaluated on identical MACE-POLAR-1 geometries. Panels a and b give the "
    "relative energy per interface against inter core separation, each curve referenced to its own "
    "minimum and colored by stack size, with minima at 3.4 Å (slipped) and 3.6 Å (eclipsed). "
    "Panels c and d give the monomer relaxed binding energy per interface against the number of "
    "molecules N; the binding saturates by the trimer, and the slipped stack (c) is carried to the "
    "pentamer while the eclipsed stack (d) reaches the tetramer.")

# ---- 3 ----
h("3. Hydrogen bonding")
body("The methoxy model carries no hydrogen bond donors on its side chains, so it cannot report "
     "whether the hydroxyl terminated chains of the real chromophore bridge adjacent monomers. We "
     "extended each methoxy group to a hydroxymethyl ether, a 159 atom monomer, relaxed the slipped "
     "stacks with the zinc centers fixed at 3.4 Å, and identified hydrogen bonds with the "
     "Baker-Hubbard geometric criterion [9], which counts a bond when a hydrogen bound to nitrogen "
     "or oxygen approaches an acceptor nitrogen or oxygen on a different monomer within 2.5 Å at a "
     "donor angle of at least 120 degrees. The slipped dimer, trimer, and tetramer form 3, 5, and "
     "3 inter monomer bonds under MACE-POLAR-1 and 4, 5, and 3 under UMA-S. Two independent "
     "networks contribute, a hydroxyl network in which an OH donates to a neighboring hydroxyl or "
     "ether oxygen at every stack size, and an amide network in which a backbone NH donates to a "
     "carbonyl oxygen from the trimer onward. We report these counts as lower bounds, because the "
     "flexible chains sample many nearly degenerate patterns that a single relaxation cannot "
     "exhaust, and we treat the network as indicative rather than quantitative; a quantitative "
     "account requires finite temperature molecular dynamics in explicit solvent, which we defer to "
     "future work. For the stacking energetics above we therefore retain the rigid methoxy model, "
     "whose side chains carry no conformational noise.")

# ---- 4 ----
h("4. Inter plane geometry and slip angle")
body("We resolved the relative orientation of adjacent cores in the relaxed tetramers. For each "
     "pair we defined the porphyrin core plane normal from the singular value decomposition of the "
     "zinc atom and its four pyrrole nitrogens, and we decomposed the zinc to zinc vector v into a "
     "perpendicular spacing d_perp equal to the projection of v on the mean normal, a lateral slip "
     "equal to the in plane remainder, and a slip angle equal to arccos(d_perp/|v|), which is zero "
     "for a perfectly cofacial stack; the inter plane tilt is the angle between adjacent normals "
     "(Table S1, Figure S2). Three separations differ and we keep them distinct. The stacking axis "
     "rise, the component of the zinc to zinc vector along the column, is 3.4 Å and is the registry "
     "we scanned and matched to the diffraction spacing. The perpendicular plane to plane spacing "
     "d_perp is shorter at 3.3 Å, because the relaxed cores tilt by about four degrees from the "
     "stacking axis. The straight line zinc to zinc distance is 3.72 Å, the rise combined with the "
     "1.7 Å slip. In the eclipsed stack the cores neither tilt nor slip, so all three separations "
     "coincide at 3.60 Å, which confirms that the slip alone lengthens the metal to metal contact "
     "while preserving the close cofacial approach.")

doc.add_picture(FIGSLIP, width=Inches(W_SLIP))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.paragraphs[-1].paragraph_format.space_after = Pt(2)
cap("Figure S2. ",
    "Side view of the relaxed tetramers along the long molecular axis, with the porphyrin cores "
    "drawn edge on and to scale. The slipped stack on the left offsets successive cores by 1.7 Å "
    "transverse to the transition dipole, giving a 27 degree slip angle at a 3.3 Å perpendicular "
    "spacing and a 3.72 Å zinc to zinc distance, while the eclipsed stack on the right is cofacial "
    "at 3.60 Å with no slip.")

# ---- Table S1 ----
cap("Table S1. ",
    "Inter plane geometry of the relaxed tetramers, averaged over the three interfaces, which "
    "agree to within one degree and 0.02 Å. The tilt is the angle between adjacent core normals, "
    "d_perp the perpendicular spacing, the rise the stacking axis separation, and the slip angle "
    "the tilt of the zinc to zinc vector from the plane normal.")
cols = ["registry", "tilt (°)", "d_perp (Å)", "slip (Å)", "Zn to Zn (Å)", "rise (Å)", "slip angle (°)"]
rows = [("slipped (stable)", "1.5", "3.30", "1.71", "3.72", "3.40", "27.4"),
        ("eclipsed (metastable)", "0.0", "3.60", "0.00", "3.60", "3.60", "0.1")]
tb = doc.add_table(rows=1, cols=len(cols)); tb.style = "Table Grid"
for i, c in enumerate(cols):
    cell = tb.rows[0].cells[i]; cell.paragraphs[0].text = ""
    run = cell.paragraphs[0].add_run(c); run.bold = True; run.font.size = Pt(8.5)
for row in rows:
    cells = tb.add_row().cells
    for i, val in enumerate(row):
        cells[i].paragraphs[0].text = ""
        run = cells[i].paragraphs[0].add_run(str(val)); run.font.size = Pt(8.5)

# ---- references (own page) ----
doc.add_page_break()
h("References")
refs = [
 "Batatia, I.; Kovács, D. P.; et al. MACE: Higher Order Equivariant Message Passing Neural "
 "Networks. NeurIPS 2022. DOI: 10.48550/arXiv.2206.07697.",
 "Batatia, I.; Baldwin, W. J.; et al. MACE-POLAR-1: A Polarisable Electrostatic Foundation Model "
 "for Molecular Chemistry. arXiv:2602.19411 (2026). DOI: 10.48550/arXiv.2602.19411.",
 "Wood, B. M.; Shuaibi, M.; et al. UMA: A Family of Universal Models for Atoms. arXiv:2506.23971 "
 "(2025). DOI: 10.48550/arXiv.2506.23971.",
 "Levine, D. S.; Shuaibi, M.; et al. The Open Molecules 2025 (OMol25) Dataset, Evaluations, and "
 "Models. arXiv:2505.08762 (2025). DOI: 10.48550/arXiv.2505.08762.",
 "Mardirossian, N.; Head-Gordon, M. ωB97M-V. J. Chem. Phys. 2016, 144, 214110. "
 "DOI: 10.1063/1.4952647.",
 "Hjorth Larsen, A.; et al. The atomic simulation environment. J. Phys.: Condens. Matter 2017, "
 "29, 273002. DOI: 10.1088/1361-648X/aa680e.",
 "Bitzek, E.; et al. Structural Relaxation Made Simple. Phys. Rev. Lett. 2006, 97, 170201. "
 "DOI: 10.1103/PhysRevLett.97.170201.",
 "Hunter, J. D. Matplotlib. Comput. Sci. Eng. 2007, 9, 90-95. DOI: 10.1109/MCSE.2007.55.",
 "Baker, E. N.; Hubbard, R. E. Hydrogen bonding in globular proteins. Prog. Biophys. Mol. Biol. "
 "1984, 44, 97-179. DOI: 10.1016/0079-6107(84)90007-5.",
]
for i, rtext in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4); p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.left_indent = Inches(0.28); p.paragraph_format.first_line_indent = Inches(-0.28)
    rr = p.add_run(f"[{i}] "); rr.bold = True; rr.font.size = Pt(9)
    run = p.add_run(rtext); run.font.size = Pt(9)

doc.save(OUT)
print("wrote", OUT)
