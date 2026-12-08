# Step 2298 — pending IDEAS rows (lane 2, gathering only)

**Six rows offered, none tested.** The step read an 4 h 25 min delta (2026-12-07 23:10 → 2026-12-08 03:52
UTC) on this lane's surfaces and then the record-absent 2026 bodies those surfaces turned up; a second session
kept reading to 110 minutes and added the last two rows from bodies the record did not hold. Nothing readable
appeared and no named-property fact changed; what changed is what a test of those properties must satisfy, which
is what the six rows below carry. Full argument, sources, information items and clock:
`notes/gather/GATHER_2298.md`.

## Rows to fold

| id | hypothesis | expected observation | test | result | numerical line |
|---|---|---|---|---|---|
| I2298-1 | The first glyph's splits at 2, 5, 9, 20 and 24 are a maker's *positional* constraint, so label entropy is depressed at fixed offsets from label 66 in all nine bodies. | Nine per-offset entropy profiles that agree in shape, and that differ from a null permuting labels within each offset class; no profile that tracks label frequency instead. | Positional histograms and a within-offset permutation null; no key, no search. | not run | — |
| I2298-2 | The eighteen windows are a *boundary* claim, not an equality claim: cross-row equality is null under an interior-shift null, while a boundary score transfers between bodies. | The 246 pairs show no equality excess against a null keeping endpoints, inventories and cyclic interior order; window-start offsets relative to the splits cluster under a score learned on one body and applied to another (AUC ≤ ~0.86); any lag/phase statistic collapses when the windows are masked. | Offset distribution, a transferred boundary score, and a mask-out ablation reported under at least two estimators. | not run | — |
| I2298-3 | The residual non-letter class of I2295-3 is a nomenclator class, which is separable from a repetition-sign class by *spacing* alone. | Unmapped labels show an inter-occurrence gap mode in the word-length band with zero self-adjacency (nomenclator), or the tightest adjacency at the doubled-letter rate (repetition sign); neither = no residual class. | Label positions only; gap histogram and adjacency count per residual label. | not run | — |
| I2298-4 | The eighteen windows can be closed by *contradiction* rather than scored: the 246 aligned pairs generate a phase system, and one falsifying pair kills a rule family with no plaintext. | Either the phase system is satisfiable for a declared window rule (and its phase classes are the rule's states), or a single pair contradicts it; and the number of distinct phases covered is an upper bound on the states any admissible rule can have. | Equations over published positions; satisfiability of the pair-generated phase system per rule family. | not run | — |
| I2298-6 | The no-repeat rule's anchor (a displayed line or the absolute stream) is separable by re-casting the line width, using the 19th-century Moustier altar pair where a maker's per-line suppression was argued from exactly that count (7 lines with a repeat, 11 when re-cast at 7 characters, 9 at 6). | Repeat counts and their offsets relative to row starts are invariant under re-casting if the rule is stream-anchored, and move if it is line-anchored; a third outcome (anchored on a page or panel) looks invariant and must then be argued from the panels. | Positions only: repeat count and offset distribution at the published width and at least two re-castings. | not run | — |
| I2298-5 | Reading direction is testable without plaintext from line-margin alignment plus an initial-to-terminal entropy gradient, and the two panels per body make it a four-way test. | Exactly one of the four panel arrangements shows a consistent margin alignment and a monotone entropy gradient across all nine bodies; the split offsets carry an initial-entropy excess if I2298-1's positional story holds. | Margin agreement and initial/terminal entropy per arrangement per body; no key, no search. | not run | — |

## Two-sentence summary for the ledger

The five and a half hours after the last sweep held no new paper on any reachable index, no new question on
either Stack Exchange site and no substantive commit anywhere this lane watches, but the record-absent material
those surfaces turned up was real: four 2026 *Cryptologia* bodies, a 2026 reproduction harness with a per-family
unicity gate and a 61-trial negative campaign on Kryptos K4, and — most pointedly — an outside party's published
acceptance protocol for this very puzzle, so no named-property fact changed but the standard a test must meet did.
Nothing readable appeared and nothing was tested, so the five rows offered change what the accepted 2295 items
would have to satisfy — a position axis for the splits, a boundary-and-ablation test for the windows, a spacing
test for the residual label class, a plaintext-free contradiction close on the aligned pairs, and a four-way
direction test — rather than claiming a result.

## Record corrections (not ideas)

- **DataCite, not Crossref or the publisher, is the reachable index for the 2027-dated cipher-key deposits.** The
  two in-window solved-cipher records (Rákóczi 1659, SBi 1918) are indexed by DataCite at creation time; Crossref
  returns them only when their issue date arrives. Any future delta on "new solved ciphers" should query
  `api.datacite.org/dois?query=cipher&sort=-created`.
- **OpenAlex's `abstract_inverted_index` is the working route to *Cryptologia* abstracts.** Crossref deposits no
  abstracts for ISSN 0161-1194, and the T&F body refuses (403, 2289), but OpenAlex serves the deposited abstract
  for every 2026 item checked, which converts 2289's "largest unread body" (DescryptTool) into an abstract read.
- **`dspace.ut.ee` is a host-level refusal, not a path-level one.** Both bitstream paths and the handle resolve to
  a TCP connect failure at 75 s, so no 2026 HistoCrypt body is reachable from here by any path on that host; the
  OpenAlex location records are useful for provenance only.
- **The Crossref created-date filter is not stable within one hour.** `works?filter=from-created-date:2026-12-08`
  returned 0 at 03:40 and 20 at 04:20 on the same day; the note records both readings and drops the "nothing was
  created after the cut" claim. Any future delta should quote the count with its read time.
- **HistoCrypt is not in the Linköping ECP series and not in Crossref under its name.** `journals/1650-3740` is
  404, the ECP container query returns no cryptology volume, and `query.bibliographic=HistoCrypt` since 2025
  returns 0; CORE and OpenAlex are the only routes that resolve its 2026 papers, and only at abstract level.
- **The record holds none of these strings**, each found this step and worth a search before re-deriving them:
  `lessthanzero`, `cipher-lab`, `V3R1T4S`, `elder-plinius`, `mtc3-hutton`, `moustier-altar-inscriptions`. The last
  two are target identifiers in a 1,153-entry public bank of open problems (`bank/targets.json`), which is a
  machine-readable index this lane has never used.
