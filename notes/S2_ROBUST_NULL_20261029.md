# Source-robust S2 null test — October 29, 2026

**The binding adversarial-source gate fails for T_v2: its arm-E upper95 is
59, above the limit of 40. Full mixing passes its pilot component with 20,
and m16 beats that threshold in 32/32 packets. The requested rule therefore
stops this run before references and before any Eye access. Neither full
mixing nor T_v2 is rejected by an Eye comparison. No readable Eye text appeared.**

Owner/orchestrator Tier 1, step 88/lane 1. Conservative UTC start
**2026-10-29T10:12:28Z**, three-hour measured awake cap including delivery.
The never-sleeping Mac charges the greater of UTC elapsed and venv-Python
monotonic elapsed plus setup. [CLOCK.jsonl](../results/s2_robust_null_20261029/CLOCK.jsonl)
records each stage boundary. Research, independent validation and pilot byte
replay finished at 10:18:04 UTC, after 336.497 charged seconds; documentation,
map checks and Git delivery remain charged to the same cap.

## Freeze, reuse and analytical scope

[PROTOCOL.json](../results/s2_robust_null_20261029/PROTOCOL.json) was sealed
before new plants, SHA-256
**`fe5f07b0f67370e041948ec03d4763901c2df4662be4f185757253d84dc16e45`**.
The immutable [step86](POST_DIVERGENCE_RETURNS_20261029.md) protocol is
`de76d5806f1126df91f00bb9f890e71b784a4bd03237771b7387a4e79269feaa`.
Its source arms A–D, exact S2 definition, key factories and independent physical
codecs are imported unchanged. No generated step86 file is written. Step83's
[map-continuity result](MAP_CONTINUITY_20261029.md) and the
[October23 section 3](DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md#3-post-divergence-coincidence-and-lag-four)
are historical context, not new held-out discoveries.

S2 pools equal ciphertext outputs in the 32 positions strictly after the first
mismatch of every pair with a nonempty exact prefix, truncating at the shorter
body. The first mismatch does not count. These nine-body plants have 36 eligible
pairs and 1,152 opportunities, giving 1,152/83≈13.88 under uniform chance.
Missing stays missing, with conservative upper-tail handling frozen before
generation. The25-position historical reconciliation is a different count:
all 36 pairs in[d,d+25), with 56/900 already published. This run did not recompute
that Eye value.

The pre-pilot [derivation](../results/s2_robust_null_20261029/BOUND.md) separates
an exact conditional expectation identity from a mixing assumption. For each
opportunityu, let r_u be the probability that the two effective states have
resynchronized, q_u their equality probability when synchronized, and p_u their
equality probability otherwise. Then

    E[S2 | plaintext pattern] = Σ [r_u q_u + (1-r_u) p_u].

Identical-state injective banks make q_u equal to the plaintext-agreement
indicator. If off-sync relations are approximately exchangeable, p_u≈1/83.
More explicitly, assuming p_u≤1/83+epsilon_u gives the upper bound
M/83+(82/83)Σr_u+Σepsilon_u. This is not a universal theorem for reused,
constrained actions or arbitrary legal keys; random initial label names alone
do not make equality probabilities uniform.

Unequal full-XGAK decks cannot merge under an identical suffix because every
common update is invertible. Different later letters can in principle cancel
their permutation discrepancy. T_v2 has a more direct synchronization route:
distinct fork letters can have equal random phase increments, probability 1/82
at an isolated fork. A common suffix then keeps their phase difference zero;
overwriting discrepant voices and erasing previous-output differences can
resynchronize the effective state. Releases can delay that process, and later
forks can cancel phase differences. Consequently T_v2 does not have a justified
chance-only bound. The isolated-fork bound in BOUND.md is conditional and is
not applied to the multi-fork opening tree.

## Oracles and the maximum-agreement source

All [oracles](../results/s2_robust_null_20261029/ORACLES.json) pass: 32 identical
suffix returns; 1,599/131,072 random-relation returns versus 1,579.18 expected;
the hand-derived legal m8 one-substitution control returns 30/32; 16 exact 12%
source replays; and 192 unchanged step83 PilotA S2 replays. Additionally 16
step86 PilotB cases, the first m8/m16/full/m32 packet in each arm A–D, are
regenerated from their exact original seeds. Every ciphertext, source hash,
key hash and S2 value matches. No old plant is counted as a fresh gate case.

ArmE imports `substitutionSource(trial,0)`: the same contiguous natural-text
base and exact opening tree, with only required distinct fork letters changed.
There are no extra substitutions, fresh branch texts or inserted motif copies.
All positions outside mandatory forks agree across bodies; the generator audits
this for every completed packet. ArmE maximizes shared continuation under this
specified construction. It is not proven to maximize the tail over every
possible source law.

Fresh trial namespace88,000,000 is disjoint from the earlier tasks; each law
has 16 English and 16 Finnish cases using all nine pinned books. The same 32
sources are paired across full, T_v2 and m16, with unchanged shared reset keys
within packets. Each cell has 32 distinct keys. There is no reseeding,
replacement, filtering or Eye-based tuning.

## Binding arm-E pilot

Quantiles below are inverse empirical CDF order statistics, with upper95 at
rank 31 of 32; central95 uses ranks 1 and 32.

| Law | n | Median S2 | Upper95 | Central95 | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| full_xgak | 32 | 11 | **20** | 3–22 | 22 |
| T_v2 | 32 | 4 | **59** | 0–62 | 62 |
| m16 | 32 | 258 | 296 | 182–313 | 313 |

The required full ≤ 40 component passes. The T_v2 ≤ 40 component fails.
The planted effect is detected: **32/32 m16 packets, 100%, strictly exceed
full's upper95 of 20**, passing the required 80%. Overall gate: **FAIL**.
See [PILOT_E.json](../results/s2_robust_null_20261029/PILOT_E.json) and the
compact [all-case values](../results/s2_robust_null_20261029/PILOT_VALUES.tsv).

The two largest saved T_v2 counts are 62 and 59. Their per-pair returns include
19 and 23 within a 32-position pair window. These already sealed synthetic
rows are retained in [SAVED_TAIL_AUDIT.json](../results/s2_robust_null_20261029/SAVED_TAIL_AUDIT.json).
They are consistent with the synchronization concern identified before the
pilot, but equal output alone is not a proof that internal states synchronized.
The tail, rather than the low median, invalidates the requested chance-like
tracker null. All source audits pass; there is no detected arm-E construction
failure.

## Unreached stages and conclusions

The owner explicitly requires stopping the entire campaign if any pilot
component fails. Thus the following are **not run**, not zero or nonsignificant:

| Planned item | Recorded status |
| --- | --- |
| 400 full references in each ofA–E | NOT_RUN |
| 400 T_v2 references in A,E | NOT_RUN |
| 128 each m8/m16/m32 in A,D,E | NOT_RUN |
| Eye S2,25-window and per-pair rows | NOT_RUN; zero Eye input reads |
| Full intersection-union p values in A–E | Unavailable; no ranks exist |
| T_v2 intersection-union verdict | Unavailable; no Eye comparison |
| Drop-E1/W1 verdict stability | Unavailable |
| Source-conditional m/arm containment cells | Unavailable; no m bracket |
| Independent Eye recomputation; two reference-file replays | Unreachable after stop |

Compact status receipts are [REFERENCES](../results/s2_robust_null_20261029/REFERENCES.json),
[EYE_S2](../results/s2_robust_null_20261029/EYE_S2.json),
[RANKS](../results/s2_robust_null_20261029/RANKS.json) and
[ROBUSTNESS](../results/s2_robust_null_20261029/ROBUSTNESS.json).
The previously published56/900 remains historical and unverified in this run.
There is no definition-audit discrepancy because that stage was never reached.

This is an informative source-robustness failure for the proposed T_v2 null.
Full mixing passes the adversarial pilot, but the binding combined gate prevents
its reference and Eye test too. **Full mixing is not rejected here.** T_v2 is
also not rejected; its high arm-E tail prevents treating it as a chance-return
null under every tested source. Neither result proves readability or identifies
a cipher or a mixing parameter. No statistical lead is promoted to cipher
SIGNAL or Tier2, and no owner recovery-gate credit is claimed.

## Validation, preservation and delivery

All **96 fresh packets / 98,592 characters** supplied-key roundtrip and have
zero adjacent doubles. Exact lengths, all 36 opening relationships and arm-E
nonfork agreement pass. The independent Python expression recomputes S2,
the25-window and drop-pair components, all per-pair rows, distances and
opportunity counts on 16 seeded random packets with zero differences. Source
pairing, equal language counts, all-nine-book coverage and key uniqueness pass.
See [VALIDATION.json](../results/s2_robust_null_20261029/VALIDATION.json).

The entire 96-packet pilot is regenerated from the same jobs **byte-for-byte**:
813,646 bytes, SHA-256
`efe8df9e1bb85a846d5854e7fc18a3e86d1919360dffcd42b718f7231dd90b0d`.
[SEED_REPLAY.json](../results/s2_robust_null_20261029/SEED_REPLAY.json)
distinguishes this completed pilot replay from the unreachable two-reference
replay. Replays are validation, not additional fresh cases.

Bulk arrays and task caches stay ignored, with exact size/SHA commitments in
[GENERATED_MANIFEST.json](../results/s2_robust_null_20261029/GENERATED_MANIFEST.json).
[REPRODUCE.md](../results/s2_robust_null_20261029/REPRODUCE.md) gives the launch
and standalone seed-replay commands. At most one Python controller and one
single-thread Node worker ran, with numerical/UV/V8 pools limited to 1 and
every child awaited. No helper is left running. All task/temp/cache writes
are repository-local; no other clone was written or needed.

Historical sources, receipts, code and AGENTS.md are unchanged. No Eye
read/hash/fit, scratch/private fixture, historical plaintext answer, game/save
data, login, installation, download, contact, external research post, other
process intervention, system/power setting or power/event log was accessed.
The 98%-plus-proven-equivalence recovery gate is unchanged. Lane 1 checks origin
for pending ledger fragments, folds any that exist, updates the five-sentence
plain-English summary and existing mixing-strength map node, rebuilds/tests
the map, checks the staged artifact budget, commits and pushes. Lane 3 commit `844a28f8` arrived during closeout; its step 87 pending rows
were folded into IDEAS.md with their report link adjusted, and the fragment
was deleted. No step 84 fragment was present. The final delivery receipt
records closeout checks and the last charged checkpoint.

NEXT: Derive T_v2's phase-collision and effective-state resynchronization probability on the fixed opening tree using synthetic sources only.
