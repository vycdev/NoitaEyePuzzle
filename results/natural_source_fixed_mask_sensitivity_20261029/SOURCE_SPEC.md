# Step 306 frozen source factorial

Synthetic only. Start 2026-10-29 20:57:50 UTC; all elapsed UTC time is charged
against 10,800 seconds, with 1,200 seconds reserved for delivery. One serial
worker, numerical pools one. Owned paths are this result directory, the named
report and notes/pending/step306_IDEAS_ROWS.md. Historical inputs are read-only.

The nine cells are L=8/24/48 crossed with additional copy quota Q=0/1/2.
Use 271's Q.source(trial,'A') unchanged as the underlying natural draw: nine
pinned books, normalization, lengths 98/102/117/101/136/123/118/119/113,
opening tree and inherited .6 motif membership. Thus Q means *additional*
events, not total motifs. The first three books are EN, the other six FI.
Protect each body's positions 0 through OPEN[i] inclusive, where
OPEN=[24,24,24,5,9,5,20,20,20]. This conservatively protects every opening
and mandatory fork. No target equality/inequality mask enters source generation.

Enumerate tree splits in ascending absolute coordinate then first member,
using PREFIX from related_text_models_20261025.cjs. At every split f, sample
one length-48 substring uniformly from the normalized *same book*, using an
owned RNG seeded by SHA256(JSON([306000000,'fork',trial,index])) first LE32
and the inherited mulberry generator. Copy its first L characters to every
parent member at f+1; skip protected or out-of-length sites. Earlier split
copies are overwritten by later split copies. These are attempts at sharing,
not guarantees of L final shared characters: report final surviving tokens,
overwritten assignments, and realized shared prefixes/equalities per split.

Pre-sample two additional events, independently tagged ['extra',trial,index].
Each draws a uniform 24-character same-book substring, chooses a uniformly
shuffled pair (probability 3/4) or triple (1/4), then a common absolute start
uniformly from max(OPEN[members])+1 through min(length[members])-24 inclusive.
Apply the first Q events after all split copies, in event order. Overlap is
allowed and recorded, including damage to inherited motif copies. No resampling
for natural phrase duplicates or accidental equalities. Random draws, members,
coordinates and first-L substrings are nested across all cells of a replicate.

No source seed search, source rejection or output-dependent rejection. Illegal
geometry or changed opening tree is a hard source-only failure, to be diagnosed
before any ciphertext. The selected fixture/pilot/main source grids are fully
checked first; any replacement cell must be sealed before ciphertext. Source
and base key are identical across arms; base draws and base keys are paired
across cells. Use TC109.makeKey(m=16,level=3,c=.015673386,trial) unchanged;
encoders.key/engine TB3,FA16,SR12 unchanged, including salts, guard order and
history initialization. Only source input, identifiers and destination change.

Select 32 main IDs from 306100000 upward: take first 16 trial%9<3 and first
16 others, interleaved EN/FI. Pilot independently takes two of each from
306010000; fixtures one of each from 306000000. Each selected ID appears in
all nine cells and all three arms. Replay first EN and FI main ID in every cell.
Preselected negative audit pairs are (0,1) for the first EN and FI ID of each
cell/arm, whether positive or negative; report their classification honestly.

Primary: group-any mask at the pair's *first* ciphertext mismatch d>0:
four unequal, four equal, four unequal, at least thirteen equal, with positions
d..d+24 present. Never slide; last equality block need not be maximal.
Separately report d=24 eligibility/hits; returns at d+1..min(d+64,last), maximal
run histogram, any >=13, N4/N8 and RF (equalities in runs>=2 / all returns).
Report EN/FI and balanced totals, exact two-sided 95% Clopper-Pearson reference
intervals at group level, and all paired arm and cell discordances. Pair counts
are descriptive; no independent-pair intervals. Balanced totals are conditional
common-binomial references, not proof of a common probability. No pooled cells,
old/new draws, physical power claim, Eye probability or mechanism selection.

Before main: exhaust short masks and all named boundaries; serialized unchanged,
positive/broken instrument masks, valid-hash scientific corruption, report/CI
and clean reconstruction. Disjoint 108-packet pilot must physically replay,
regenerate and detect an artificial 0/32 versus 32/32 mask effect through the
real report. This checks attainable resolution, not power for a rare unknown
rate. Twice the full pilot runtime scaled for main, whole clean reconstruction,
seed replays and controls must fit before the delivery reserve. Stop on failure.
Seal complete code, source law, selectors and summaries before main ciphertext.
Close per-pair/source-damage/state audit files before aggregation. Independently
decode/re-encrypt every original and audit all positive runs/masks and fixed
pairs using plaintext, FIFO, previous output, guards and deck/chart. Finite
agreement does not prove permanent state merger.
