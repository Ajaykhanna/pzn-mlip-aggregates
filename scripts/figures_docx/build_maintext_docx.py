#!/usr/bin/env python
"""Build the main-text 'Computational Characterization' section (2 paragraphs + 2-panel figure).
The full 4-panel compression + eclipsed figure lives in the SI."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

FIG = "COLLAB_DELIVERY/figures/main_2panel.png"
OUT = "COLLAB_DELIVERY/MAIN_TEXT_section.docx"

doc = Document()
stl = doc.styles["Normal"]; stl.font.name = "Calibri"; stl.font.size = Pt(11)

def body(text, indent=True):
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(10); p.paragraph_format.line_spacing = 1.4
    if indent: p.paragraph_format.first_line_indent = Inches(0.3)
    return p

doc.add_heading("Computational Characterization", level=1)

P1 = ("The diffraction spacing and the H aggregate signatures reported above establish that PZn "
 "assembles into close cofacial stacks, yet neither observable reveals why this particular "
 "registry and interplanar spacing are selected. To resolve this, we modeled the cofacial "
 "stacking of PZn with two machine learning interatomic potentials, MACE-POLAR-1 [1] and "
 "UMA-S [2], both trained on the same hybrid density functional theory reference, OMol25 at "
 "the ωB97M-V/def2-TZVPD level [3], and we evaluated both potentials on one common set of "
 "geometries so that any residual difference reports the energy model rather than the "
 "structure. The stable arrangement is a slipped stack (Figure 5a) in which successive "
 "porphyrins are offset laterally, with an inter core separation near 3.4 Å that matches the "
 "powder diffraction spacing; the eclipsed cofacial arrangement is a higher energy "
 "configuration that we characterize, together with the full compression profiles, in the "
 "Supporting Information. The binding energy released as monomers assemble into the slipped "
 "column, computed with the monomers free to relax, is nearly constant per interface from the "
 "dimer through the pentamer (Figure 5b), which shows that the interaction is local and that a "
 "single stacked pair already carries the thermodynamics of the extended aggregate. Both "
 "potentials reproduce this saturation and differ only by a systematic offset that we assign to "
 "the energy functional, which places the conclusion beyond the choice of any one model.")

P2 = ("What holds the column at this close 3.4 Å spacing? The porphyrin cores alone account for "
 "the slipped minimum, because the truncated model, which carries no hydrogen bond donors on "
 "its side chains, already reproduces it. Restoring the terminal hydroxyl groups of the "
 "solubilizing chains allows an inter monomer hydrogen bond network to form that the truncated "
 "model cannot support. In fully relaxed, gas phase, zero temperature stacks the hydroxyls "
 "hydrogen bond between adjacent monomers at every stack size, on the order of three to five "
 "inter monomer contacts in the dimer and trimer, and in the trimer and larger stacks the "
 "backbone amides form an additional, separate set of N-H...O=C bonds (Supporting Information). "
 "These contacts reinforce the slipped registry without changing the 3.4 Å separation. We regard "
 "the energetic weight "
 "of this network, of order tens of kcal/mol per interface in the static estimate, as "
 "indicative rather than quantitative, because the flexible side chains sample many nearly "
 "degenerate hydrogen bonding patterns and, in solution, these bonds compete with the solvent; "
 "a reliable account will require finite temperature molecular dynamics in an explicit solvent, "
 "which we defer to future work. Within these limits the modeled spacing matches the 3.4 Å "
 "periodicity from powder diffraction, and the greater stability of the slipped registry over "
 "the eclipsed one is consistent with the H type excitonic coupling inferred from the optical "
 "response, so the calculations rationalize both the metric and the electronic character of the "
 "assembly. These results suggest that the hydroxyl groups can act as a supramolecular clamp on "
 "a stack whose close cofacial contact is set by the porphyrin π system.")

body(P1); body(P2)

doc.add_picture(FIG, width=Inches(4.2))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph()
cap.add_run("Figure 5. ").bold = True
cap.add_run(
 "Stacking of PZn from two machine learning potentials evaluated on identical geometries. "
 "(a) The stable slipped stack, shown for the tetramer as an angled side view (top) and an "
 "in-plane top view (bottom). (b) Binding energy per interface "
 "for the slipped stack against the number of molecules N, from MACE-POLAR-1 (solid) and UMA-S "
 "(dashed); the binding saturates by the dimer to trimer, so a stacked pair already captures "
 "the bulk energetics, and the two potentials differ only by a near constant offset. The "
 "eclipsed (higher energy) registry, the compression profiles, and the hydrogen bond analysis "
 "are given in the Supporting Information (Figure S1).")
for r_ in cap.runs: r_.font.size = Pt(9.5)

doc.add_paragraph()
rh = doc.add_paragraph(); rh.add_run("References").bold = True
refs = [
 "Batatia, I.; Baldwin, W. J.; Kuryla, D.; Hart, J.; Kasoar, E.; Elena, A. M.; Moore, H.; "
 "Gawkowski, M. J.; Shi, B. X.; Kapil, V.; Kourtis, P.; Magdău, I.-B.; Csányi, G. MACE-POLAR-1: "
 "A Polarisable Electrostatic Foundation Model for Molecular Chemistry. arXiv:2602.19411 "
 "(2026). DOI: 10.48550/arXiv.2602.19411.",
 "Wood, B. M.; Shuaibi, M.; et al. UMA: A Family of Universal Models for Atoms. arXiv:2506.23971 "
 "(2025). DOI: 10.48550/arXiv.2506.23971.",
 "Levine, D. S.; Shuaibi, M.; Spotte-Smith, E. W. C.; Taylor, M. G.; Hasyim, M. R.; Michel, K.; "
 "et al. The Open Molecules 2025 (OMol25) Dataset, Evaluations, and Models. arXiv:2505.08762 "
 "(2025). DOI: 10.48550/arXiv.2505.08762.",
]
for i, rtext in enumerate(refs, 1):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.left_indent = Inches(0.3); p.paragraph_format.first_line_indent = Inches(-0.3)
    p.add_run(f"[{i}] ").bold = True
    p.add_run(rtext).font.size = Pt(10)

doc.save(OUT)
print("wrote", OUT); print("P1 words:", len(P1.split()), "| P2 words:", len(P2.split()))
