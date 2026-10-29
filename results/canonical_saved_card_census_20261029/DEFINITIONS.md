# Step 172 canonical definition sheet — preparation

Written before implementation. Scope: informed saved-only computational validation,
18 original cohorts (2944 records), separately the 256 step166 records; no new
source/key/cipher draws, search, Eye arrays, pair tables, caches or target fits.
Historical decisions and current interpretations are separate columns. Step165's
quarantined census is forbidden and will not be read. Source-clone caches disabled.

Historical onset121/141/148 = (b >=110.904) AND (S2<=66) AND
(C6>=32.5091324) AND (E8 defined AND E8<=.227).
Historical onset134 = (b>=110.904) AND (S2<=66) AND
(E8 defined AND E8<=15/66), omitting C6. Preserve this convention even where
captions suggest “adds”. Current common onset uses121's full four-part rule;
15/66 sensitivity is a separate field. Corner = b>=110.904 AND S2<=66;
triple=corner AND C6>=32.5091324. D66 geometric region <=7.814727903251179
with positive first-four-bin returns; onset+shape is a raw descriptive count.

All 36 pairs require nonempty common prefix; first mismatch is d. For k=1..64,
count equality at d+k only if both positions exist; exclude mismatch tick,
identical/prefix-only and zero-prefix pairs. Five bins1–4,5–8,9–16,17–32,33–64.
C_i and O_i are pooled counts/opportunities. S2=sum first4 C_i; E8=(C1+C2)/S2,
undefined if S2=0. Do not interpret rising occupancy as first-return hazard.

155 marginals: F_early=C1/S2, F_late=C4/S2. If S2=0 or any first-four O_i=0,
all four missing. Slope is opportunity-weighted OLS of log((C_i+.5)/O_i)
against midpoints(2.5,6.5,12.5,24.5); no opportunity smoothing.
Early=(C1/O1)/(sum(C2:C4)/sum(O2:O4)); flat=(C4/O4)/(sum(C2:C3)/sum(O2:O3)).
Follow exact155 counter semantics: zero component denominators produce missing;
if early and flat are defined and flat!=0, ratio=early/flat; positive early with
flat=0 gives +infinity; otherwise missing. Infinity is valid in order statistics.
Published constants=(.06060606060606061,.5151515151515151,
.010473108393564188,.4958886780518659). These marginals were selected with Eye
knowledge; reuse is not a fresh target or independent population sample.

Central95 = inclusive sorted observations at ceil(.025*n_valid),ceil(.975*n_valid),
one-based; omit missing separately for each statistic and report n/missing/infinity.
Inclusive ranks are (1+#<=published)/(n_valid+1) and (1+#>=published)/(n_valid+1).
Containment is low<=published<=high. No significance tests or new menu.
Current card: all six v2 scalar containments separately; S2 containment; E8
containment at .227 (and historical15/66 separately); six structure floors
ceil(.1*n) separately; zero ciphertext doubles. v3=all six scalar+S2+E8
(15/66)+six structure+zero-doubles. Provisional cohort-v5 adds all four155
marginal containments to v3. It defines no per-packet box. Onset counts alongside
v5 do not acquire per-packet acceptance. No128-screen >=5/256 extrapolation.
No within-cohort box is needed for results; contrastive fixture only.
D66=132 sum_i p_i log(p_i/q_i), p_i=C_i/S2 and q proportional O_i*(14/31,1,1,1).
Zero S2 gets1000000 and fails. D66 is Eye-templated descriptive geometry,
not a calibrated Eye probability. Non-rejection is not equivalence.

Read allowlist: the five task-named lane9 producer receipts; original exact
packet/score paths listed in INPUT_HASHES; their exact named cohort manifests
and protocols, including step140 saved_shape_scores; the five task-named lane6
receipts plus original main_packets/main_scores only. Finished155 counter.py,
protocol.json and its note; finished140 shape.py/HAND_FIXTURE.json and note.
Read-only156/171 note definitions only. No runtime imports from165 or166.
For all-six scalar and structure recounts, only exact scorer/detector definition
dependencies named in original protocol pins may be inspected lazily; each actual
path/hash recorded before import. No generators, source factories, corpora or
source-clone cache imports. Runtime is new step172 standard-library code only,
except an explicitly pinned definition-only detector if the detector is shared
(and this limitation will be reported). No bulk script/protocol copy.
Ledger: fixed START_AND_FOLD_INVENTORY only, completed/published<=171; preserve
pending bytes and content-hash history, defer already integrated/unpublished;
no172+ outputs, RESEARCH_STATE/STATUS, scoreboard weights, new strategy or gate edits.

Exact lazy definition reads (inspection only; no historical runtime imports):
- lane2/scripts/marathon8b_card_20261029.py and marathon8b_detector_20261029.cjs
- lane2/results/marathon8b_20261029/FINGERPRINT_CARD_V2.json
- lane2/results/tc_late_onset_20261029/independent.py
- lane2/results/marathon13_20261029/independent.py and encoders.cjs
- lane1/scripts/b_decomposition_20261029.cjs
These are the named original-protocol scoring/codec dependencies. Their generators,
main routines, dynamic imports, old caches and all corpus paths are never executed.
Scoring constants: flatness155.4469328140214,b110.9041095890411,
bc92.26900584795321,T_b7116.508650519031,T_bc6863.093117408906,
EW_b.08782557042401293. Pearson uniform flatness = B*sum counts^2/n-n,
B83 for labels,6806 for ordered distinct adjacent pairs. b removes opening lengths
(24,24,24,5,9,5,20,20,20); bc additionally masks both sides of every detected
canonical passage. Adjacent pairs require both sites unmasked; EW_b is Spearman
correlation of83 east/west label histograms after opening masks, midpoint ties.
C6=83/N * sum_{i<j,a}2(c_ia-n_i/83)(c_ja-n_j/83), same b mask.

Detector: remove longest common prefix with earlier body; each directed pair and
offset, enumerate maximal bijective windows, length>=24, literal equalities<=L/4,
L-distinct>=3; canonical i<j. Structure thresholds=(18,13,4,69,119,25).
Extras exclude exact five historical coordinates (6,7,67,70,34),
(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30).
Max offsets is maximum distinct offsets for a body pair. Noncommuting counts
well-defined two-order map disagreements, excluding pairs both in those five.
Closures count time-overlapping zero-net-offset simple message cycles length2..8,
lexical-root/orientation representative, stopping at69 as AT_LEAST; UNKNOWN earns
no hit. Triangles report maximum distinct aligned labels agreeing under three
maps for three distinct bodies, nonempty overlap/zero offset; any failure vetoes hit.

156 and171 diagnostics use R_bin/R_1–32 and index(0,1,2,3) slope, so late fraction
can exceed1; they are distinct from155. 171's conditional66-return multinomial
packet box is its declared extra geometry and is not adopted packet-v5.
Access-scope deviation: an incorrectly selected step173 note was displayed before
implementation. ACCESS_DEVIATION.json records it; no data or code from it is used.
Thus numeric census validity and full task access compliance must be reported separately.

Preparation clarification before freeze: historical-v3 keeps15/66 E8 containment;
current_card_primary uses .227. Provisional-v5 is current_card_primary AND all four
155 containments. Both E8 containments are published, so any boundary difference
is visible rather than harmonized. No v5 per-packet count is invented.
