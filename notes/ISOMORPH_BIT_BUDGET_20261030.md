# Isomorph bit budget — step362, lane3

**THEORY_MISMATCH; mandatory Stage1 stop. No readable text appeared or was sought.**
The two independent counters agree on all **8 exact count comparisons**, over
the complete **1,843,200-key N5/A2/m1 space** for each reader. The requested
non-isomorph null control contradicts the definition of consistency: breaking
an asserted observed isomorph leaves zero consistent keys and therefore
infinite reduction, rather than a smaller reduction. An additional theory
audit found an incorrect LF4 coordinate-gauge statement in my frozen design.
Both issues are preserved; there was no repair/restart or N83 experiment.

Start **2026-10-29T23:18:29Z**; Stage1 research stop
**2026-10-29T23:25:15.547568Z**, **406.548 charged awake seconds**.
The task-date filename is October30; the actual UTC start is October29.
The owner-described never-sleeping Mac permits conservative UTC elapsed,
cross-checked with an anchored monotonic clock. Each reached computational
stage has a before/after checkpoint in [CLOCK](../results/isomorph_bit_budget_20261030/CLOCK.jsonl).
Closeout, audit and Git delivery remain inside the same12,600-second cap.

The [scope](../results/isomorph_bit_budget_20261030/SCOPE.json),
[pre-enumeration protocol](../results/isomorph_bit_budget_20261030/PROTOCOL.json),
[design](../results/isomorph_bit_budget_20261030/DESIGN.md) and
[seal](../results/isomorph_bit_budget_20261030/PRE_ENUMERATION_SEAL.json)
precede enumeration. Only the first N5 cell was reached. **The requested
200-case N5–N8/A2–A4/m1–m3 grid is incomplete**, not a passed gate. All later
stages are prohibited by the owner's instruction: “Any mismatch → stop with
THEORY_MISMATCH, the receipt and a traced cause.” This is the precise rule
blocking continuation, not missing implementation, data, or a timeout.

The exact count distinguishes three sets. C0 contains keys that physically
decode every named ciphertext symbol. CE further requires the decoded
plaintext to be equal in each specified passage. CEI additionally requires
the observed ciphertext arrows to form the stated fixed relabelling. The
observed arrow/kernel test depends only on c: when it passes CEI=CE; when it
fails CEI is empty. Thus observing an isomorph supplies no additional key
bits after the entire ciphertext is already given. Assuming equal underlying
plaintext can supply information and is a separate conditioning event.

For offsets i,j and length L, CE imposes the L literal decoded equalities;
CEI checks equality-kernel equivalence at every pair of passage positions,
or the specified sigma arrows. The general finite sum in DESIGN eliminates
card labelling exactly: for mechanics theta excluding D, identity-deck
encryption z, and r named faces in c,

`|CE(c)| = (N-r)! sum_theta sum_p [passage_equalities(p)] [Q(z_theta(p))=Q(c)]`.

Q is the full within/cross-body equality kernel. Overlaps and shared prefixes
are jointly constrained, rather than charged independent bits. The formula
works for both physical readers and preserves LF4's previous-face state and
temporary guard. No settling guarantee is assumed. It is a finite exact
formula, not a scalable estimator.

The toy key support has arbitrary initial card labels, ordered injective
readers, a single-cycle S with R disjoint S(R), and distinct exact-m action
permutations. Every action obeys the universal direct-reader no-double law.
LF4 uses the same physical keys with its three-input Latin reader and the
temporary previous-face swap undone before the persistent update. This is
step344's uniform toy cell, not a claim about all historical two-class
samplers. No transposition-recipe multiplicity is counted as a distinct key.

The closed key-count formula gives
`5! × (5)_2 × 12 × 8^2 = 1,843,200` keys, or20.813781191 bits.
The oracle explicitly visits every legal mechanics tuple and every initial
deck. It inverse-decodes by scattering card positions. The independent
prediction branches forward over unknown inputs and a partial initial-label
injection, adding factorial deck completions at leaves. Neither counter uses
planted plaintext. The fixtures have two8-character bodies and a five-character
passage at offsets2,2, with unequal prefixes.

| Reader, N5/A2/m1 only | C0 plant | CE=CEI plant | Total B, exact bits | Added equality bits | Raw residual D, exact bits |
|---|---:|---:|---:|---:|---:|
| TC1 |480|480|11.906890596|0|8.906890596|
| LF4 |160|120|13.906890596|0.415037499|6.906890596|

These are exact toy counts, with no Monte Carlo intervals. The larger total B
includes full ciphertext decodability; it is not an isomorph-only information
estimate. The8 matching comparisons are C0/CE for each of two plants and two
nulls. Both planted wrong full relabellings give CEI=0. Both block nulls are
valid physical ciphertexts of the same lengths under the planted keys:
their C0 counts are480 (TC) and120 (LF4), but **CE=CEI=0**. Their total B is
therefore infinite. Even omitting the observed-isomorph test does not give
the requested ordering in these witnesses. Exact keys, anonymous texts,
maps and ciphertexts are in [STAGE1](../results/isomorph_bit_budget_20261030/STAGE1.json).

The preserved design's arbitrary-site coordinate-gauge argument is valid for
TC's universally inactive guard but incorrect for LF4: “first nonreader”
distinguishes a site. In particular LF4 C0=160 is not divisible by5!=120.
The [erratum](../results/isomorph_bit_budget_20261030/ERRATUM.md) withdraws
the unqualified LF4 bound in the saved receipt and gives the corrected
frame-preserving class size N!/(N-A), which is40 here. The initial code,
design and protocol remain byte-identical to their seal. The
[saved-output audit](../results/isomorph_bit_budget_20261030/AUDIT.json)
independently checks physical fixture replay, key legality, null kernels,
wrong maps, all saved count fields and the corrected divisibility.

At N83 the coordinate freedom alone gives analytic raw-key residual lower
bounds of413.899301 bits for TC and408.091946/408.171380 for LF4 A27/A30
under this conjugacy-closed support. These are **not B or D estimates from
the Eye layout**. Language cannot eliminate coordinate-equivalent keys that
decode identically. Thus raw residual key bits cannot automatically be
converted into required plaintext information. A quotient and a specified
source prior are needed for that inference.

**N83 pilot separation, N83 B/D and intervals, shared-opening/A–E/other-passage
splits, bits per isomorph character, and language bits per1,027/867 characters
are all NOT MEASURED.** No Eye geometry extraction, TC8/LF4 full-size plants,
EN/FI sources, block-null pilot, estimator, or main draw occurred. The
362100000+ main namespace is unused. Neither BUDGET_SUFFICIENT, BUDGET_SHORT
nor FAMILY_SPLIT is supported by this stopped experiment.

The earlier [step197](FULL_PARTITION_SCALING_20261029.md) N7/468-character
result bounds full-partition plaintext information at362.735–384.129 bits
under its reduced anonymous source. [Step270](CIPHERTEXT_ONLY_RUNG_N7_20261029.md)
reaches98% on4/4 fresh N7 plants and accepts0/4 matched nulls using that
nonuniform source/key prior. Those results concern posterior plaintext
information and accuracy, not a uniform physical-key support deficit. They
do not supply a transferable EN/FI language-bits requirement at N83.

All work used one serial computational worker and numerical pools1, with no
subagents or persistent helper. Historical definitions and note headlines
were exposed; no blindness is claimed. No Eye ciphertext symbols or their
hashes, private fixture, historical answer packet, excluded running-step
paths, other clone, game/save/login, external contact/research post, download,
installation, unrelated process, system/power setting or event log was used.
All writes, compiler temporary files, cache and bulk are task-local.
Shared ledgers/maps/README/AGENTS are unchanged; the98%-plus-equivalence owner
gate is unchanged and receives zero credit. Tier1 rows are in
[the lane handoff](pending/step362_IDEAS_ROWS.md).

Reproduce the same stopped experiment with the command in
[REPRODUCE](../results/isomorph_bit_budget_20261030/REPRODUCE.md).
The generated binary/raw receipt are ignored and pinned in
[the manifest](../results/isomorph_bit_budget_20261030/GENERATED_MANIFEST.json).

NEXT: Define a coordinate-quotiented C0-to-CE information count and an isomorph-preserving null, then rerun the full exact toy gate.
