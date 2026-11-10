# COMMUTEBB — step1252, lane3

**Neither backbone can have commuting copy maps or maps that are powers of
one permutation.** All 48 S3 maximal survivors and all 736 U maximal survivors
has a failed square. The **same four observed arrows from flags 0/1** suffice
in all of them. This is a hard consequence **if those copies are literal**,
not an unconditional exclusion of abelian/cyclic Eye ciphers. No readable
Eye text appeared; no Eye key was fitted or decoder run.

| Copy hypothesis | Closed classes/arrows | Failed/defined squares | Commuting extensions | Common-H extensions |
|---|---:|---:|---|---|
| S3 maximum,12 windows |63/3,426|108/68,198|INFEASIBLE|INFEASIBLE|
| All48 S3 maximal sets,9–12 windows |per-set receipts|78–124 failures|all INFEASIBLE|all INFEASIBLE|
| U maximum,16 windows |205/3,890|302/85,140|INFEASIBLE|INFEASIBLE|
| All736 U maximal sets |direct scan|146–302 failures|all ruled out by(a)|all ruled out by(a)|

All feasible-H sets here are empty, cardinality0; no smallest feasible cycle
type exists. Full permutation searches are unnecessary once a square fails.
[Per-set results](../results/commute_backbone_1252_20261110/EYE_RESULTS.json),
[all-U scan](../results/commute_backbone_1252_20261110/ALL_U_DIRECT.json).
Counts include dependent implied/opening maps; they are not independent trials.

The common certificate needs only common reset and literal windows0/1:
`F:(0,52)->(2,64), length25`; `G:(1,61)->(2,36), length25`.
Coordinates are zero based, header removed, in body order
E1,W1,E2,W2,E3,W3,E4,W4,E5.

| Arrow | Observed source -> target cell |
|---|---|
|F(33)=15|(0,57) -> (2,69)|
|G(15)=77|(1,85) -> (2,60)|
|G(33)=19|(1,65) -> (2,40)|
|F(19)=65|(0,73) -> (2,85)|

Thus **F(G(33))=65 !=77=G(F(33))**. No trimming, chart composition,
nonopening mask or naming fit enters this certificate. One arrow uses copy 1's
last offset24; literal equality remains a premise. Exhausting subsets of the
flags common to all survivors finds9 S3 and13 U minimum two-flag square
obstructions. These are not a complete commuting-family conflict census.
[Certificates and coordinates](../results/commute_backbone_1252_20261110/COMMON_OBSTRUCTIONS.json).

For(d), the S3/U maxima have3,003/3,027 fixed arrows across classes and **no
closed nontrivial cycles**. Open chains have at most6/5 edges, giving a
completed-map order lower bound7/6 respectively. Closed-cycle order divisors
are1 throughout these two backbones. Full per-class cycle/chain histograms
are in `EYE_SHAPES_00..06.json`; explicit paths/arrows are authenticated bulk.

The implementation applies1251 source closure, retains every arrow, closes
constant alignment classes and inverse charts, and composes only at identical
middle states. Exact(b) uses permutation arrays and commuting element equations;
exact(c) uses cycle positions, lengths and shared integer exponents with all
CRT compatibilities. Sound propagation/verified constructions precede capped
CP-SAT. Twelve 7/8-card exhaustive cases agree with both raw encodings and the
final pipeline; four additional cases distinguish abelian from cyclic groups.
Twelve full-size supplied-witness controls pass, with12,324 physical characters
checked. All 240 final pilot packets independently encode/decode with their known
puzzle keys: **246,480 characters**, and every returned extension/H is verified.
[Law](../results/commute_backbone_1252_20261110/LAW.md),
[replay](../results/commute_backbone_1252_20261110/REPLAY.json).

The paired prose pilot has10 EN and10 FI plants per layout/kind: free random,
noncyclic abelian C2²×C3², and powers of a random permutation; each has a
closure-undetected one-letter-edit companion. Sources impose all 36 exact
opening forks before key generation. Free plants are rejected10/10 by(a–c)
in every arm. Counts below are cyclic acceptances out of10; remaining noiseless
extension calls are CAPPED, never rejected.

| Layout/language |(a) literal/edit|(b) literal/edit|(c) literal/edit|Nominal rate-matched(a)|
|---|---:|---:|---:|---:|
|S3 EN|10/2|1/0|0/0|10|
|S3 FI|10/0|3/0|3/0|9|
|U EN|10/2|5/0|4/0|9|
|U FI|10/1|5/0|4/0|9|

Noiseless abelian(a) accepts10/10 throughout; (b) accepts4/5/2/6, with the
rest capped. Edited abelian(a) accepts0/4/3/3; (b)0/1/0/0; (c)0 throughout.
[Every status/rate](../results/commute_backbone_1252_20261110/POWER.json).

The requested nominal mixtures use1251 miss rates separately by language/region
(pooled S3.025/U.125). Only(a) passes8/10 in both languages; (b)/(c) are
unpowered. Eye failures108/302 sit within free ranges78–168/165–318 and above
nominal cyclic maxima0/3 and19/3 (EN/FI). These are small prior-conditioned
comparisons, not a predeclared significance test. The all-undetected arm accepts
only 5/40 cyclic packets under(a), and0/40 under(b)/(c): **no test passes the
strong contamination challenge**. Miss probability is not posterior contamination
after survivor selection. Broader Eye-family use remains descriptive.
[Mixtures](../results/commute_backbone_1252_20261110/RATE_MATCHED.json).

Lanes1–2 should post **moves_commute => not(copy0 and copy1)** and the other
guarded pair cuts in [HANDOFF](../results/commute_backbone_1252_20261110/HANDOFF.json).
Keep1251's generic TC/K0 cuts separately. Maximality does not authenticate
copies: smaller/empty true-copy sets can commute. Any edit branch must rebuild
all source/map closure jointly. No information-count decoder hand-off is made
under these contradictory backbones; the recovery gate stays unchanged.

Start **2026-11-10T11:54:48Z**; all elapsed UTC is charged against 3 hours, with
6GiB disk checks and at most two single-thread numerical processes. Pins include
1251 commit `e993ae0e5`, the original survivor lists and1164/1247 code.
[Reproduction, source qualification and repairs](../results/commute_backbone_1252_20261110/REPRODUCE.md)
preserve the development attempts and one completed edit-menu extension.
All bulk/temp/cache is owned under ignored `generated/cb1252`. No protected input,
other-lane write, shared-ledger/map edit, external post or recovery-gate credit.

NEXT: Enumerate maximal commuting-compatible copy subsets and validate joint edit explanations on fresh prose.
