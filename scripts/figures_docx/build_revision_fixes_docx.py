#!/usr/bin/env python
"""Build the revision-fixes memo (six computational-section corrections, before/after)."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT = "COLLAB_DELIVERY/Computational_section_fixes.docx"
RED = RGBColor(0xB0, 0x2A, 0x2A)
GREEN = RGBColor(0x1B, 0x6B, 0x3A)
GREY = RGBColor(0x55, 0x55, 0x55)

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
for s in doc.sections:
    s.top_margin = s.bottom_margin = Inches(0.8)
    s.left_margin = s.right_margin = Inches(0.85)

def title(txt, size=15):
    p = doc.add_paragraph(); r = p.add_run(txt); r.bold = True; r.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(3); return p

def sub(txt):
    p = doc.add_paragraph(); r = p.add_run(txt); r.font.size = Pt(10); r.font.color.rgb = GREY
    p.paragraph_format.space_after = Pt(10); return p

def item_head(n, txt):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(2)
    r = p.add_run(f"{n}.  {txt}"); r.bold = True; r.font.size = Pt(12)
    return p

def loc(txt):
    p = doc.add_paragraph(); r = p.add_run(txt); r.italic = True; r.font.size = Pt(9.5)
    r.font.color.rgb = GREY; p.paragraph_format.space_after = Pt(4); return p

def labeled(label, text, color, bold_spans=()):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.22); p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.08
    rl = p.add_run(label + " "); rl.bold = True; rl.font.size = Pt(10); rl.font.color.rgb = color
    # split text on bold_spans (verbatim substrings to render bold+colored)
    if not bold_spans:
        r = p.add_run(text); r.font.size = Pt(10)
        return p
    idx = 0
    lowered = text
    marks = []
    for span in bold_spans:
        j = lowered.find(span, idx)
        if j < 0: continue
        marks.append((j, j + len(span)))
        idx = j + len(span)
    marks.sort()
    cur = 0
    for a, b in marks:
        if a > cur:
            r = p.add_run(text[cur:a]); r.font.size = Pt(10)
        r = p.add_run(text[a:b]); r.font.size = Pt(10); r.bold = True; r.font.color.rgb = color
        cur = b
    if cur < len(text):
        r = p.add_run(text[cur:]); r.font.size = Pt(10)
    return p

def issue(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.22); p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.08
    rl = p.add_run("Issue: "); rl.bold = True; rl.font.size = Pt(10)
    r = p.add_run(text); r.font.size = Pt(10)
    return p

def rule():
    p = doc.add_paragraph(); r = p.add_run("_" * 92); r.font.color.rgb = RGBColor(0xCC,0xCC,0xCC)
    r.font.size = Pt(8); p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(2)

# ---------------- header ----------------
title("Computational Characterization: six corrections for the revised master")
sub("Before and after wording for the machine learning modeling section (main text sec. 2.3 and "
    "sec. 2.8 Discussion, and the SI computational section). Each entry gives the current master "
    "text, the problem, and drop in replacement wording. Verbatim chemical and software names "
    "(MACE-POLAR-1, UMA-S, def2-TZVPD, N-H...O=C) are kept unchanged.")

# 1
item_head(1, "“MD simulations” mislabel")
loc("Main text, sec. 2.8 Discussion (the θ = 27° slip-angle sentence).")
labeled("Current:", "…extending the conjugation along the 5,15-axis also alters how the "
        "monomers stack, as MD simulations (Fig. S64) show a slipped geometry with a mean slip "
        "angle of θ = 27°, rather than the cofacial arrangement usually assumed for pure "
        "H-type porphyrin assemblies.", RED, bold_spans=["MD simulations (Fig. S64) show"])
issue("The 27° slip angle comes from static, zero temperature machine learning potential "
      "relaxations (Fig. S64, SI computational section), not molecular dynamics. It also "
      "contradicts sec. 2.3, which defers MD to future work.")
labeled("Replace with:", "…extending the conjugation along the 5,15-axis also alters how the "
        "monomers stack, as the machine learning potential geometries relax (Fig. S64) into a "
        "slipped arrangement with a mean slip angle of θ = 27°, rather than the cofacial "
        "arrangement usually assumed for pure H-type porphyrin assemblies.", GREEN,
        bold_spans=["the machine learning potential geometries relax (Fig. S64) into"])
rule()

# 2
item_head(2, "Amide network attributed to the wrong model and wrong stack size")
loc("Main text, sec. 2.3 (opening of the hydrogen-bonding paragraph).")
labeled("Current:", "In addition to the porphyrin core interaction, the energy-minimum "
        "conformation we modeled using the truncated system also indicates the presence of a set "
        "of hydrogen bonds between the terminal amide functions, which stabilize the slipped "
        "registry in the trimer and tetramer aggregates. Furthermore, to assess whether the "
        "hydroxyl functional groups flanked on the phenyl ring adjacent to the PZn core also "
        "participate in stabilizing the supramolecular polymer, hydroxyl groups were added to the "
        "truncated PZn slipped structures. It was found that, in fully relaxed, gas-phase, "
        "zero-temperature stacks, the hydroxyls establish hydrogen bonds between adjacent "
        "monomers at every stack size, on the order of three to five inter-monomer contacts in "
        "the dimer and trimer.", RED,
        bold_spans=["using the truncated system", "trimer and tetramer"])
issue("Two mismatches with the data and the SI. (a) The amide N-H...O=C network was counted in "
      "the hydroxyl restored (-OH) structures; the truncated methoxy stacks showed no inter "
      "monomer hydrogen bonds. (b) The amide contacts appear in the trimer and pentamer, while "
      "the tetramer relaxed into a hydroxyl only minimum, so “trimer and tetramer” is "
      "not supported.")
labeled("Replace with:", "In addition to the porphyrin core interaction, we assessed whether the "
        "hydroxyl functional groups on the phenyl ring adjacent to the PZn core also stabilize the "
        "supramolecular polymer. We restored the terminal hydroxyl groups on the truncated PZn "
        "slipped stacks and relaxed them in the gas phase at zero temperature. In these fully "
        "relaxed stacks the hydroxyls form hydrogen bonds between adjacent monomers at every "
        "stack size, on the order of three to five inter monomer contacts in the dimer and trimer, "
        "and from the trimer onward the backbone amide functions contribute a separate set of "
        "N-H...O=C bonds. In the truncated model, whose side chains carry no hydroxyl donors, we "
        "found no inter monomer hydrogen bond network.", GREEN)
rule()

# 3 + 4
item_head("3 + 4", "“lane-to-plane” typo and Figure 3A miscite (same sentence)")
loc("Main text, sec. 2.3 (the compression sentence).")
labeled("Current:", "Compressing each model 1D aggregate along its stacking axis places the "
        "slipped registry at an interplanar separation near 3.4 Å as shown in Figure 3A and "
        "S63, whereas the eclipsed registry is characterized by a lane-to-plane distance of "
        "3.6 Å.", RED, bold_spans=["as shown in Figure 3A and S63", "lane-to-plane"])
issue("(3) “lane-to-plane” is a typo for “plane to plane.” (4) Figure 3A is "
      "the structural render, not a compression plot; the compression curves live only in "
      "Figure S63. As written, the compression result points at the wrong panel and leaves "
      "Figure 3A anchored to a claim it does not show.")
labeled("Replace with:", "Compressing each model 1D aggregate along its stacking axis places the "
        "slipped registry (Figure 3A) at an interplanar separation near 3.4 Å, whereas the "
        "eclipsed registry sits at a plane to plane distance of 3.6 Å; the full compression "
        "profiles for both registries appear in Figure S63.", GREEN,
        bold_spans=["(Figure 3A)", "plane to plane", "appear in Figure S63"])
rule()

# 5
item_head(5, "H versus J character tension")
loc("Main text, sec. 2.8 Discussion (immediately after the θ = 27° sentence).")
labeled("Current:", "…rather than the cofacial arrangement usually assumed for pure H-type "
        "porphyrin assemblies. Because the sign and magnitude of the excitonic coupling depend on "
        "this angle, the resulting photophysics are not purely H-type but can evidence some "
        "J-like character.", RED,
        bold_spans=["the resulting photophysics are not purely H-type but can evidence some "
                    "J-like character"])
issue("The SI computational section states that the modeled slip is transverse to the long axis "
      "transition dipole, so the assembly stays H type for any slip magnitude, distinct from the "
      "54.7° magic angle, which requires slip along the dipole. Claiming J like character "
      "from a transverse slip contradicts the SI. The rest of the paragraph (a lower state of "
      "reduced but nonzero oscillator strength) already describes an imperfect H aggregate, the "
      "consistent picture.")
labeled("Replace the last sentence with:", "Because the excitonic coupling depends on this slip, "
        "the resulting photophysics are not those of an idealized cofacial H dimer: the transverse "
        "offset leaves the lower exciton state with a reduced but nonzero oscillator strength "
        "rather than the fully dark state of a perfectly cofacial stack.", GREEN)
labeled("Meeting note:", "If the collaborators want to retain genuine J character, it has to come "
        "from a slip component along the transition dipole, which our modeled geometry does not "
        "show, so that claim would need its own geometric support and a reconciliation with "
        "Fig. S64.", GREY)
rule()

# 6
item_head(6, "SI section heading typos")
loc("SI, computational section body heading.")
labeled("Current:", "Computanional Characterization using Machine Learning Potenials", RED,
        bold_spans=["Computanional", "Potenials"])
labeled("Replace with:", "Computational Characterization using Machine Learning Potentials", GREEN,
        bold_spans=["Computational", "Potentials"])
issue("The SI table of contents already spells both correctly; only the body heading is "
      "affected.")
rule()

# reminder
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(12)
r = p.add_run("Separate SI cleanup (mechanical, not one of the six): "); r.bold = True; r.font.size = Pt(10)
r = p.add_run("the SI renumber is incomplete. The compression reference still reads "
              "“Figure S1 a,b” while the caption and the binding reference read "
              "“S63,” and the inter plane geometry table is labeled “Table S1,” "
              "which collides with the chronoamperometry Table S1. These should be reconciled on "
              "the SI merge.")
r.font.size = Pt(10)

# =====================================================================
# PART TWO: line-by-line language, grammar, and citation feedback
# =====================================================================
doc.add_page_break()
title("Language, grammar, and citations: line-by-line", size=14)
sub("Scope: the computational section (main text sec. 2.3, its cross-reference in sec. 2.8, and "
    "the SI computational section). These are wording, grammar, and citation items, separate from "
    "the six science and consistency fixes above. Each item quotes the phrase to anchor the "
    "comment; where a sentence also carries one of the six fixes, that is noted in brackets.")

def group(txt):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(2)
    r = p.add_run(txt); r.bold = True; r.font.size = Pt(11.5); return p

def li(quote, fix):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4); p.paragraph_format.line_spacing = 1.06
    rq = p.add_run(f"“{quote}” "); rq.font.size = Pt(10); rq.italic = True; rq.font.color.rgb = RED
    rf = p.add_run("→ " + fix); rf.font.size = Pt(10)
    return p

group("Main text, sec. 2.3, paragraph 1 (machine learning potential modeling)")
li("To glean further insights into the conformation…",
   "The preceding DFT paragraph opens “To gain insights into the electronic structure…”. Two "
   "adjacent computational paragraphs with the same “To [gain/glean] insights into” opener read "
   "repetitively; vary one. Also “insights into” to “insight into.”")
li("reflects the energy model rather than the structure",
   "“the structure” is vague; “rather than differences in the relaxed geometry.”")
li("each model 1D aggregate",
   "“model” as a bare adjective is ambiguous; use “each modeled 1D aggregate.”")
li("…near 3.4 Å as shown in Figure 3A and S63, whereas…",
   "missing comma before “as shown”; and see science fix 3+4 (Figure 3A miscite and the "
   "“lane-to-plane” typo) for this same sentence.")
li("is characterized by a lane-to-plane distance of 3.6 Å",
   "wordy beyond the typo; “sits at a 3.6 Å plane-to-plane distance.”")
li("computed with monomer relaxation",
   "ambiguous; “computed with the monomers free to relax” (matches the SI).")
li("favors the slipped registry over the eclipsed by 12-18 kcal/mol",
   "“the eclipsed” is missing its noun; “over the eclipsed one.” (The en dash in 12-18 is "
   "correct.)")
li("the stable arrangement over the eclipsed stack, which is best viewed as a metastable "
   "alternative",
   "“stable arrangement over” is tangled; “the stable arrangement, with the eclipsed stack a "
   "metastable alternative.”")
li("registry / conformation / arrangement / stack",
   "the paragraph uses four synonyms for the same object; settling on two would read cleaner.")

group("Main text, sec. 2.3, paragraph 2 (hydrogen bonding)")
li("indicates the presence of a set of hydrogen bonds",
   "“the presence of” is filler; “reveals a set of hydrogen bonds.” (Attribution is science fix "
   "2.)")
li("the hydroxyl functional groups flanked on the phenyl ring",
   "grammatical error: “flanked” (passive) does not take “on”; use “the hydroxyl groups on the "
   "phenyl ring” or “flanking the phenyl ring.”")
li("hydroxyl groups were added … It was found that …",
   "two passive constructions in an otherwise first person active section; “we added hydroxyl "
   "groups…” and “We find that….”")
li("amide functions  vs  hydroxyl functional groups",
   "inconsistent idiom for the same concept; standard usage is “amide groups”/“hydroxyl groups” "
   "or just “the amides”/“the hydroxyls.” “amide functions” reads as a Gallicism.")
li("Furthermore (x3 in sec. 2.3)",
   "trim to one; replace the others with content-bearing transitions.")
li("That figure is qualitative rather than quantitative",
   "in a paper full of Figures, “That figure” invites misreading; “That estimate is qualitative "
   "rather than quantitative.”")
li("the modeled stack highlights the greater stability",
   "“highlights” is weak; “confirms the greater stability” or “shows.”")
li("consistent with a dominant H-like excitonic coupling",
   "sec. 2.2 says “H-type,” here “H-like”; pick one convention (see terminology note).")
li("further validating the conformation of the simulated aggregates",
   "trailing participle that adds little, and “further” appears twice nearby; “…on thin films "
   "(Section S11), which validates the modeled geometry.”")
li("3.4 Å … agrees closely with the value of 3.405 Å",
   "for parallelism give the modeled value as “3.40 Å,” so both are compared at matching "
   "precision.")

group("Main text, sec. 2.8 Discussion (computational cross-reference)")
li("This data suggests",
   "“data” is plural in formal style; “These data suggest.”")
li("the exciton lifetime … is on average four times higher",
   "a lifetime is longer, not higher; “four times longer.”")
li("can evidence some J-like character",
   "“evidence” as a verb is awkward; “exhibit” or “show.” (The H/J contradiction is science fix "
   "5, and the “MD simulations” mislabel is science fix 1, both in this paragraph.)")
li("could delineate platforms to investigate",
   "“delineate platforms” is off idiom; “could provide platforms.”")

group("SI computational section")
li("two MLIPs",
   "the acronym MLIP is used without definition; spell out on first use, “machine learning "
   "interatomic potentials (MLIPs),” and confirm the abbreviation is wanted (the main text never "
   "abbreviates it).")
li("polarisation",
   "British spelling in an otherwise US-English manuscript; “polarization.”")
li("a 155 atom monomer; 310, 465, and 620 atoms; 775 atom pentamer; 159 atom monomer",
   "the master hyphenates compound modifiers elsewhere; use “155-atom monomer,” etc.")
li("ran gas phase and athermal",
   "“athermal” is jargon; “at zero temperature” is clearer, though athermal is defensible.")
li("Extended to the pentamer at 775 atoms, relaxed in single precision …, the slipped binding "
   "stays …",
   "dangling modifier; recast “Extending the slipped curve to the pentamer (775 atoms)…, we find "
   "the binding stays….”")
li("120 degrees / four degrees  vs  θ = 27°",
   "spelled-out degrees in the SI vs the ° symbol elsewhere; pick one convention.")
li("d_perp",
   "render as d-perp with a subscript (d⊥) for the manuscript.")
li("Sections 1 to 4 (SI intro)",
   "local subsection numbers that could be confused with main-text sections; “the four "
   "subsections below.”")

group("Missing citations")
li("Kasha exciton framework",
   "the sec. 2.8 claim that the excitonic coupling depends on the slip angle, and the SI "
   "magic-angle statement, rest on the point-dipole exciton model but cite nothing. Add Kasha "
   "(Kasha, Rawls, El-Bayoumi, Pure Appl. Chem. 1965) and/or a Spano H/J review (Spano, Acc. "
   "Chem. Res. 2010) at the coupling-angle claim. Most important gap.")
li("ωB97M-V functional in the main text",
   "sec. 2.3 names “the ωB97M-V/def2-TZVPD level” but cites only OMol25; add the functional "
   "citation (cited in the SI, Mardirossian and Head-Gordon). Optionally the def2-TZVPD basis "
   "set (Rappoport and Furche), currently uncited anywhere.")
li("Base MACE architecture in the main text",
   "the main cites MACE-POLAR-1 only; the SI also cites the base MACE method (Batatia 2022). "
   "Optional to mirror in the main.")

group("Terminology consistency (computational terms)")
li("H-type vs H-like",
   "both appear (sec. 2.2 H-type, sec. 2.3 H-like, sec. 2.8 both). If “H-like” means "
   "“predominantly but not purely H,” define it once; otherwise standardize.")
li("interplanar separation (3.4 Å) vs plane-to-plane spacing (3.3 Å, d-perp)",
   "the main calls 3.4 Å the “interplanar separation,” while the SI distinguishes 3.4 Å "
   "(stacking-axis rise, PXRD-matched) from 3.3 Å (true perpendicular d-perp). A reviewer could "
   "read a contradiction; harmonize by calling 3.4 the “stacking-axis spacing” in the main.")

group("Neighboring paragraph (out of strict scope)")
li("(porhirinato)zinc(ii), sec. 2.2",
   "should be “(porphyrinato)zinc(II)”; flag if you want the pass widened beyond the "
   "computational section.")

doc.save(OUT)
print("wrote", OUT)
