# Step 2267 — pending Tier 1 rows (lane 3)

Lane 3, 2026-12-02, step 2267, read-only gathering ("How copies of one text agree: stemmatics,
agreement blocks and correction"). Full note: `notes/gather/GATHER_2267.md`; receipts:
`results/gather_2267_20261202/receipts.md`. Lane 1 folds these into `notes/IDEAS.md`; this file is the
only pending file this step touched.

**Two-sentence summary.** I read twenty-four bodies on textual criticism and stemmatology — how scholars
measure agreement between hand-copied texts, how much of it is expected by chance, and how they detect a
copy that was corrected against a second book — and found the published thresholds (about 60% of a
group's distinctive readings means descent, about 20% contamination, about 7% chance), an operational
filter that discards 95–99% of recorded differences, a statistic that locates an exemplar switch to a
single character, and a published limit case in which six of forty-six copies of one poem share almost
no informative readings at all. Nothing was tested and no readable text appeared; the fourteen ideas
below are unrun and stay in the reading lane.

Gathering mode: no test, script, score, simulation, fit, family narrowing or key was run; no Eye input
file was opened.

| # | Hypothesis | Test | Result | Numerical line |
| --- | --- | --- | --- | --- |
| G2267-1 | Raw agreement between witnesses is a poor guide to descent because most readings are coincidental or borrowed. | Read one quantitative stemmatic study and record how many variants it discards and why. | **NOTHING** (record only) | Robinson removed 2,217 of 6,748 variants as coincidental or contaminated; 15 of 58 witnesses were unstable across eight section-trees |
| G2267-2 | A block of apparent agreement can be produced by a shared habit rather than a shared exemplar. | Read the punctuation case in the same study. | **NOTHING** (record only) | 108 of 112 shared readings were virgules, "better than one line in eight of the 830 lines"; four survived removal |
| G2267-3 | A copy made from two exemplars switches family at a detectable point. | Read three traditions that document an exemplar switch. | **NOTHING** (record only) | El: 44/79 E-variants before line 400, 2/93 after; Gl: 26/42 CD-variants in the first 200 lines, 4/111 later; Reykjabók: parts 1 and 3 from *x3, parts 2 and 4 from *X |
| G2267-4 | Chance agreement has a published floor. | Read the scoring scale and the sampling experiment. | **NOTHING** (record only) | 50% of a stemma score is "achieved simply through random inputs", 60% average, 75% best achieved; a 123-character subset already beat chance |
| G2267-5 | A witness's own affiliation, not a single agreement, is the baseline for judging any one reading. | Read the coherence-based method's diagnostic on Mark 1:1. | **NOTHING** (record only) | Θ's closest relative is 565 at 64% (125/195), then 700 at 51%; the nearest sharer of Sinaiticus's short reading sits at 37% |
| G2267-6 | Copies converge on a standard text, erasing block structure. | Read the Hebrew Bible abstract and the 'variant drift' section. | **NOTHING** (record only) | "Controlled transmission" suppresses deviant readings; CD-variant presence falls from 122/153 in Cp to 38 in Ra1 |
| G2267-7 | A faithful copy of a known exemplar still diverges in blocks, at hand-changes in the exemplar. | Read the Hadewijch A→B comparison. | **NOTHING** (record only) | Copy stays close, spikes at the exemplar's second scribe (~8,000 words), converges, then diverges at the third; genre changes had no effect |
| G2267-8 | A usable variant place must split the copies exactly two ways, with at least two copies on each side. | Read Salemans's type-2 limitation and its rationale (Greg 1927). | **NOTHING** (record only) | Type-2 needs ≥4 copies; places with three or more readings "cannot be used immediately for chain development"; the implementation passes "less than five percent" of formulas |
| G2267-9 | Significance decided a priori by the kind of change can discard the variants that carry the signal. | Read the disagreement between Salemans's eleven characteristics and Bordalejo–Robinson's distributional definition. | **NOTHING** (record only) | "significant variants are defined entirely by how the variants are distributed"; Commedia 31 of 110,382 variants meet an exemplar test, 67 on a relaxed query |
| G2267-10 | A mixed copy can be found by deleting it and watching the overall contradictions fall. | Read the PCC.contam routine in Camps and Cafiero's package. | **NOTHING** (record only) | A witness whose removal "induces a significant decrease in conflictuality" is labelled "plausibly contaminated"; the tree algorithm opposes ≥2 witnesses to ≥2 |
| G2267-11 | A block boundary can be located by a statistic, not only noticed. | Read the maximum chi-squared method and its Wife of Bath result. | **NOTHING** (record only) | Peak at character 3384 = line 404; the test "is not directly applicable" to mosaics or to more than one switch |
| G2267-12 | Copies that share almost nothing are invisible to every tree method. | Read the six unassignable Svipdagsmál copies and the CBGM reversal. | **NOTHING** (record only) | 6 of 46 copies in no group, no variant shared by any three; flow diagrams reverse the documented 0141→821 relation on 27 versus 28 differences from the base text |
| G2267-13 | Agreement can be scored by shares of a group's readings rather than by absolute counts. | Read the 1993 group-profile thresholds and one profile table. | **NOTHING** (record only) | Under 7% = coincidence, 7% to a third = contamination, over half = membership; NkS 1109 fol. has 13 of 53 Stockholm readings in the margin |
| G2267-14 | A repeated formula can make unrelated copies look like a family. | Read the J/Gu/11/682 case in the Svipdagsmál cladogram. | **NOTHING** (record only) | A question formula repeated eighteen times is spelled out in full by four copies; J's agreement is "simple accident" (6 of 28 St variants against 25, 16 and 25) |
| G2267-15 | Agreement in spelling and punctuation is itself genealogical evidence when it is dense. | Read the El/Hg spelling counts. | **NOTHING** (record only) | 958 agreements against four other early copies over 856 lines; 47 of the first 50 are spelling, 3 punctuation; Cp/Ha4 777, next pairs 203/154/49/47/46 |

Unrun ideas proposed (all in the note, none run): I2267-1 one-class concentration test; I2267-2
independence weighting of the East–West split; I2267-3 boundary-at-a-clean-point test; I2267-4 chance
floor for block length; I2267-5 counter-affiliation scan; I2267-6 drift prediction; I2267-7
hand-versus-exemplar partition; I2267-8 filter-first block count; I2267-9 easy-versus-hard divergence;
I2267-10 single-variant leverage; I2267-11 detection by removal; I2267-12 network before tree;
I2267-13 repeated-formula artifact check; I2267-14 script as a phylogenetic object.
