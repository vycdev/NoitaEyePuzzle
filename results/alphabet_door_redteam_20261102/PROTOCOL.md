# Step 886: alphabet door red team — protocol written before 882 code access

Start: 2026-11-02T07:14:48.441538Z. Deadline: 2026-11-02T10:44:48.441538Z.
All elapsed UTC is charged as awake on this never-sleeping Mac. One author,
separate implementations; no blind authorship claim. At most two numerical
workers total, numerical libraries one thread each. All writes are task-local,
except the requested pending handoff. Historical dependencies are read-only.

## Prose rebuild fixed before source comparison

Read before this protocol: owner task, AGENTS.md (owner gate/authorization and
input/artifact rules), notes/ALPHABET_GUARD_DOORS_20261102.md,
results/naming_window_20261102/THEORY.md, and the explicitly allowed
results/k0_redteam_dose_20261102/observer881.py. No 882 implementation or saved
key has yet been opened. The directory listing and tracked filename inventory
revealed names only. Read times and subsequent exact-path accesses are logged.

English parent alphabet is space plus A–Z; fold J→I, Q→K, X→S, Z→S,
retaining the ordered surviving symbols (A23 including space). Finnish parent
alphabet is space plus A–Z, Å, Ä, Ö; fold B→P, C→K, F→V, Q→K, W→V,
X→S, Z→S, Å→O, retaining surviving order (A22 including space).
Construct each SB3L/FSL parent first, then apply this one fixed language fold,
then encrypt. Never select a fold per packet or refilter the folded source.

There are 83 sites and faces. D maps sites to faces, ordered bank R has A
distinct sites, S and U[a] are pull permutations. Every body resets D and both
histories. At clock t, naming shift is the sum of a+1 over the three most
recent earlier plaintext letters (missing slots contribute zero), modulo A.
Read D[R[(a+shift) mod A]]. After emission apply D'[p]=D[V[p]], where V=S
until d earlier letters exist and V=U[a[t-d]] thereafter; d=0 uses current a.
G03 means d=0,w=3; G33 means d=3,w=3. No absolute-time naming.

W legality: S[R] and every U[a][R] are disjoint from R. Thus no guard is
needed and no adjacent double is possible. K legality: U[a][R] omits R[a],
with the historical frame rule and live virtual guard as in 879/882 Part A.
The guard redirects a read that would emit the previous face to the declared
spare site, without changing the action tape. Active guard and selected redirect
are counted separately. Prose does not specify the spare-site convention,
full K frame rule, action support or key serialization. Those details will be
resolved explicitly after freezing this protocol and the prose codec, and any
discrepancy will be logged before stage 2; they are not inferred from outcomes.

Frozen ALPHA cyclic bank gap law: A22 has n2=1,n3=6,n5=3,n4=12;
A23 has n2=2,n3=5,n5=0,n4=16. Each sums to 83, with uniform shuffle of
the multiset and uniform phase. Mode 0; K0P eight-swap action proposal and
support. No support/bank search. AW uses W legality; AK the same bank law and
fold but K legality and live guard. REF uses natural W A27/A30 at G33.
Both use the existing F1 (+1) framing, FIFO3/source construction and core-8
prior. AK has the same 10.32 grid bits as AW; action rejection price is
sum over letters log2(proposed/accepted), against the K0 action proposal.
Estimate with 128 accepted actions per letter, separately from main outcomes.

## Stages and fixed tests

1. Prose rebuild ≤60min: protocol and encoder first, then inspect 882 source
and saved data. Match ciphertext bytes on 128 saved keys per selected AW cell
and fold on 128 saved parent draws. Explain every difference before stage 2.
2. Controls ≤20min: separately written decoder; 128 full-size keys/cell/route,
round trips and zero doubles. All faults traverse the actual source/key/codec/
observer/validator/final-label path: post-encryption fold, packet-chosen fold,
short bank circumference, W checked using K legality, counted-unapplied guard,
text-reading sampler, missing grid price, capped closure, JOINT51 missing S2,
one-sample shared REF, NOT_BUILT treated as zero. Saved count fixtures exercise
every label branch. Value-changing fixes require fresh draws.
3. Pilot ≤15min: 128/cell/text, balanced EN/FI, books rotated as 759;
REF, AW03, AW33, AK03, AK33. Report all requested card statistics, gap bins,
guard rates and prices. Measure whole-rule power with language-stratified
resampling of complete paired rows and independent own-null rows; ≥.80 for
each remaining live label, else increase n within budget or mark UNPOWERED.
Pilot negatives cannot halt an independently still-live main.
4. Main ≤40min, all mains <45min together: fresh seeds, 1024/cell/text,
paired parent draws including REF; 512 own 759-channel nulls/non-REF cell/text.
No pilot pooling. Missing construction is NOT_BUILT, never zero.
5. Spectrum ≤15min: report only, no score or label. Report each packet's
gap9≥18, gap8≤11, gap12≤7, JOINT51∧gap9≥18; all 11 Pearson terms
(Eye−cell mean)^2/cell mean. Place a packet against a disjoint held-out half
of its cell, treating both as sampled (two-sample scaling, never a known mean).
Read 882 saved grid rows only for largest in-box exact-kernel gap9 mean by A.
6. Recount 16 balanced packets/cell and every fresh CMm5/JOINT51 corner,
with separately written previous-occurrence detector/recount; rebuild verdicts
once from saved rows. Check staged artifact budget, commit/push own files.

Observer definitions are observer881, read-only. JOINT51 = LATE5 and gap2 in
[2,8], gap3 in [3,15], gap4 in [18,34]. Box is those three gap ranges.
LATE5 first failure: S2<45, S2>95, bin0>6, bin1<8, bin2>24,
bin3<28, bin4>24 (else PASS). Raw bins cover post-divergence lags
1–4,5–8,9–16,17–32,33–64. CMm5 retains all published card clauses.
ESCAPE on either text requires JOINT51≥.02, ≥4×sampled REF, greater than
REF and own null at one-sided two-sample Fisher p<.002, and
LATE5 share≥half REF. AW against 882 is two-sided Fisher for LATE5/JOINT51.

First-match Part A: FAILED_CONTROL; INCOMPLETE; REBUILD_DIFFERS if a byte
defect changes 882 ESCAPE_A or no AW escapes; REBUILD_AGREES if an AW
escapes and its JOINT51 agrees (two-sided p>.002) with the same 882 cell on
both texts; REBUILD_MIXED otherwise.
First-match Part B: FAILED_CONTROL; INCOMPLETE; UNPOWERED; NOT_BUILT if
no AK builds; K_ENTERS if AK escapes at total≤43 bits; W_ONLY if none
escapes, an AW does, and each AK JOINT51 is below half the best AW on the
same text with two-sample p<.002 on both texts; K_MIXED otherwise.
For W_ONLY, "below half ... at p<.002" means the observed share is below half
and the ordinary one-sided Fisher comparison to the sampled AW group has
p<.002, as in the owner's two-sample rule. It is not a confidence bound proving
a population risk ratio below .5. This resolves the initial draft's unnecessary
proposal of a different half-boundary test, before pilot or main draws.

## Scope and disclosures

Synthetic only. Eye values only from committed comparator receipts used by
876/879/882; no raw Eye read/hash or fit. No recovery or gate claim. No
private fixture, historical answers, game/saves/login, contact, external post,
other-process intervention, global install, power/system settings or event logs.
No reads of 884/885, and no shared ledger/map/AGENTS edits.

Post hoc: box, 2% floor, 43-bit limit and both doors were written with Eye
exposed; bank law selected on box; K cells and spectrum added after 882.
Texts retain Eye-derived sites. K_ENTERS would mean the letter-dependent
family has this short-range pattern at its own legality price, not Eye origin.
Removing a letter removes 30.11 nominal action bits; none is recovered, and
there is no evidence the eyes used either reduced alphabet.

Post-source resolution, before stage 2: the source serialization is EN
`ABCDEFGHIJKLMNOPQRSTUVWXYZ ` and FI `ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ `.
The initial space-first prose convention was an implementation assumption,
not an 882 defect; the rebuild now uses the published source order. Saved
comparison passed 128 keys per cell/text (768 packets including REF), and
128 parent draws/text (256 packets), with balanced languages. Spare is the
first nonbank site. K's frozen bank also satisfies S[R] disjoint R. The
eight-swap support has the first14 canonical regionF sites and first13
regionN sites; cross probability .015673386. Each frame draw randomly fills
regionF to41 sites. Action RNG is the declared mulberry32 proposal. Uniform
deck naming is ancillary because every measured event is relabeling invariant.
The fresh natural-bank constructor samples the uniform independent A-subset
of the labeled 83-cycle, with uniform cyclic starting name, matching REF.
881's cycle helper has an eight-body restriction; an all-nine implementation
replaces only that helper. A nine-body control must distinguish the two.
