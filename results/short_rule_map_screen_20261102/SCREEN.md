# Frozen synthetic screen — step932

Written after stage0 replay and MAP_THEORY.md, before fresh simulation.
One serial numerical worker; summed wall duration of serial numerical commands
is charged conservatively, compilation and recount included. Hard numerical cap
2700seconds, awake cap12600seconds from2026-11-02T19:24:18Z. No Eye input loader.

## Inputs and key sampling

Public Gutenberg35 (The Time Machine, English, A27) and11940 (Seitsemän
veljestä, Finnish, A30) are disjoint from918,923 and926 gate/pilot books.
Download public raw texts only into owned generated/books; strip Gutenberg
headers and normalize to the given alphabet plus single spaces. Pin raw and
normalized bytes and title. No private or reserved readability fixture is used.

For each of six rules and each A, pilot4 keys with seeds932100000+100000*rule
index+1000*A+i, i=0..3. Main32 independent keys use932200000 with the same
formula, i=0..31. Full six-symbol keyword, multiplier1..82, offset0..82 all
uniform and independent via Python Random. Nominal key domain is unchanged.
Source seed is key seed+5000000. Pilot is excluded from main tallies.

Each key uses one word-boundary public-book window per source-tree segment,
the committed shared-opening lengths, and exact first-fork inequalities. Four
arms use the same key and base text:

1. FRESH: source-tree prose, no imposed late copies. This is the matched control.
2. JOINT_RAW: union-find imposes all18 recorded equal-plaintext passage pairs.
3. JOINT_PAD: the same graph extended three letters left; all18 exact equality
   partitions must hold before richness/literal/discovery filters. This arm
   addresses the missing preceding-context failure in earlier framing work.
4. SINGLE30: twenty separate packets, each with one30-character natural prose
   copy at one of the18 map offsets or either of the two implied same-body
   offsets. No preceding context is copied. Each must have an isomorph tail
   of27 characters. A corresponding FRESH packet supplies the matched pair.

Joint graph projection copies source values from the first representative of
each positional class. It is mechanically edited book-window prose, not an
assertion that every assembled full document is naturally readable. SINGLE30
copies an intact book passage; no language score is used for classification.

## Counter, primary rates, controls and power

Copy core751's discover function unchanged into task-owned code. Save every raw
hit and report the length>=25, d!=0 subset, distributions of length/richness and
the six MAPW clauses on the original >=24 set. Same-body counting uses the same
filters/maximality with positive offsets. All fixed-chart claims additionally
check the full two-way mapping directly. Report aligned local-core success and
actual discovered containment separately; never call a local core a maximal hit.

Primary opportunity rate q is the fraction of the18 JOINT_PAD target relations
covered for>=25 aligned characters by a discovered qualifying cross-body hit at
the same pair/offset. The FRESH control rate uses the same target intervals.
SINGLE30 reports the probability of discovering>=25 characters within/covering
the repeated30-letter block, separately for cross-body and same-body placements.
Key-level rates and ranges expose clustering; binomial passage intervals are
descriptive only. Zero-count95% upper bounds use independent key packets when
making a population claim, and report 1-0.05^(1/n).

Pilot positive control: duplicate an identical complete state and30-letter
continuation, then apply an arbitrary full output-face permutation to one
starting deck. Its equality partition must be isomorphic100% of the time.
Also test literal duplicate reset states (partition passes, intentionally fails
the detector's literal filter). Verify every guaranteed JOINT_PAD relation and
SINGLE30 tail. Check native/reference/independent physical encoders on each
rule/A. Any disagreement is FAILED_CONTROL for that rule and stops its stages.

Power alternative fixed in advance: pilot passes if the positive controls and
guaranteed partitions all pass and imposed repeats show a paired increase over
FRESH, with at least one discovered repeat per rule/A. Otherwise label the
screen insufficiently powered and do not reinterpret a zero as incompatibility.
Target pilot cost<300seconds. Main32 keys/A yield a zero-key95% upper bound
8.94%; pooled64 gives4.57%. These bounds cannot establish literal impossibility.

## Labels and follow-on

MAP_COMPATIBLE if both alphabets have q>=276/867 and FRESH target rate<=1%,
the pilot passes, and arbitrary-state transport controls pass. Report the number
of keys giving each relation/full18 and the exact MAPW pass rate separately.
This label concerns affordable repeat transport, not the exact eighteen maximal
endpoints or a universal family conclusion. MAP_RARE if possible but q misses
capacity or relies on a minority of keys; report that fraction. MAP_INCOMPATIBLE
only if a rule-specific obstruction and powered zero simulation agree; cap or
control failure is never that label. FAILED_CONTROL overrides scientific labels.

Stage3 is limited to the first two MAP_COMPATIBLE rules, B2 then H3. Freeze EQ.md
before its fresh plants/nulls; all-six-symbol search forecasts use16 deterministic
timed shards per alphabet. No actual-input fitting, gate generation or request.
A separately written equality-partition counter must reproduce every Stage2 hit,
target rate, control and map summary and every Stage3 emitted survivor.
