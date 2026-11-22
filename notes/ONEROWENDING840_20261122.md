# ONEROWENDING840 · November 22, 2026 · Step 1638

**Readable English practice text appeared at 840 supplied letters.** Stock
C1 selected a one-row repair at 1,024 of 1,027 letters, up from the
abstaining seed's 1,008. An independent replay matched all nine
ciphertexts. The seed and repair used legal keys, and both the planted
text and repair re-encrypted exactly, certifying the three remaining
differences in body 7. C1 selected the sixth-ranked text by its R2
consensus rule. [English seal](../results/onerowending840_1638_20261122/SEAL_en_plant.json)
· [Pilot grades](../results/onerowending840_1638_20261122/PILOT.json)

| Packet | Keys tested | Legal keys | Distinct readings | Awake seconds | Worker CPU seconds | Decision |
|---|---:|---:|---:|---:|---:|---|
| English plant | 5,979,772 | 462,258 | 29,204 | 295.859 | 290.875 | R2, 1,024/1,027 |
| English matched shuffle | 5,979,772 | 51,584 | 39,620 | 300.125 | 294.921 | Capped |
| Finnish plant | 5,979,772 | 1,462,504 | 124,768 | 300.158 | 295.675 | Capped |
| Finnish matched shuffle | 5,979,772 | 6,141 | 4,458 | 54.063 | 52.456 | Completed silent |

The table measures launch through reaping. Capped workers published no
read under the inclusive 300-second rule. All four key sweeps completed.
The English control entered per-text replay and ranking in 4.375
worker awake seconds, and the Finnish plant entered in 11.720 seconds.
Replaying and scoring the larger pools consumed their remaining time.
Both seeds independently replayed at 1,008 of 1,027 and both singleton
C1 decisions abstained. The pilot finished with one qualifying plant out
of two and one completed silent shuffle out of two. [Coverage and timing](../results/onerowending840_1638_20261122/TIMING.json)
· [Closeout checks](../results/onerowending840_1638_20261122/CLOSEOUT.json)

| Tracked setting | Supplied letters | Seed provenance | Frozen budget | Plants and matched controls |
|---|---:|---|---|---|
| 29 cards, W4, floor readers | 840 | Fresh opened English and Finnish texts with one altered row each | 300 s inclusive per packet | 1/2 qualified, 1/2 completed silent, 2 caps |
| 29 cards, W4, floor readers | 840 | Archived step 1628 FI1 certificate | Planned 300 s inclusive per packet | 0 plant and 0 control attempts, pilot trigger unmet |

## Exact search

The frame uses 29 cards, width at most four, 27 fixed floor readers and
840 supplied letters. The body cuts are 80, 83, 96, 83, 111, 101, 97, 97
and 92. For each plant, the lowest hidden four-gram mean identifies the
weak body, with ties going to the lower body index. The other eight
bodies must clear their stock language guard and their complete seed
readings stay fixed for both the plant and its matched control.

The search tries the seed and each one-row replacement. The 221,474
legal rows comprise the identity, 406 transpositions, 7,308
three-cycles and 213,759 size-four permutations, including both
four-cycles and pairs of swaps. Each packet has 5,979,772 possible keys
with the reset and readers fixed. Up to the first application of the
varied row, a fixed-body path is identical under every replacement.
The search reuses that prefix and rejects a key only if a required
letter disagrees or a glyph has no reader. The entire weak suffix is
free. Complete readings are deduplicated before the stock C1 top-20
decision. The 300-second cap includes replay, scoring and publication.
A cap abstains even if the key sweep is complete, because omitted
scores can affect C1. [Protocol](../results/onerowending840_1638_20261122/PLAN.md)

The independent literal oracle matched the complete key and text sets
on 27 small cases with 11,479 candidate comparisons and 452 legal
witnesses. One target reading had a single repair, which was a
four-cycle. A second case had 89 legal keys all yielding the seed text.
A legal change to an otherwise preserved body was rejected only when
its full-text requirement was present. The archived 899-letter Finnish
positive reproduced stock C1's R2 decision, all 1,027 letters and all
nine ciphertexts using the pinned prefix key. [Toy checks](../results/onerowending840_1638_20261122/TOYS.json)
· [899 replay](../results/onerowending840_1638_20261122/POSITIVE_899.json)

## Pilot construction

The checker drew one fresh opened source and key per language. Each
source uses nine normalized excerpts from disjoint book bands. The
marker occurs once in each planted text, at letter 97 of body 7 in
English and body 8 in Finnish. Changing its row first changes the
reading at letter 99 and produces 19 errors in that suffix in each
language. The 840 known letters and the other eight bodies still
replay. Restoring that exercised row reaches the planted text. The
pilot is deliberately constructed to have a reachable repair.

The control shuffles only the target suffix, with the same glyph
multiset, known crop, eight other ciphertexts, starting key and
preserved readings. The English shuffle changes 21 of 21 glyph
positions, and the Finnish shuffle changes 19 of 22. Shuffle construction
uses glyph and repeat checks. The worker received the masked packet,
starting key and fixed text requirements. The checker graded the plants
after all four decisions had been sealed. [Input commitments](../results/onerowending840_1638_20261122/PILOT_INPUTS.json)

## Scope

The first filename inventory traversed `results/` beyond the named
paths. It read filenames only. Subsequent archived packet reads
followed exact pins and used the lane 1 files read-only. The 1609
packet, both gp1581 packets and the step 1635 materials stayed closed.
This is opened synthetic practice, with zero owner-gate credit and no
Eye input. The sealed frontier is 899 supplied letters.

## Archived FI1 trigger

The English shuffle hit the 300-second budget during per-text replay
and scoring, after 5,979,772 of 5,979,772 keys had been tested. It had
39,620 distinct legal readings when ranking began. The stopping rule
withheld selection and the control is unresolved.
The pilot therefore could not meet the requirement for two completed
silent controls. [English control seal](../results/onerowending840_1638_20261122/SEAL_en_control.json)

The archived FI1 840 packet and its proposed new control were unrun.
The tracked seed is the step 1628 prefix key and sole retained legal
ending, authenticated against the step 1631 replay metadata. Step 1628
spent 437.026 of a 900-second prefix budget and 90.252 against a
90-second ending budget. Its seed independently replayed all nine
messages at 1,007 of 1,027, with 20 equivalent differences in body 8.
Stock C1 abstained on that seed, whose pooled four-gram score was
−2.948 and whose weakest body scored −7.159. The gate stop yields no
new statement about FI1's one-row neighbourhood. [Step 1628 seed](../results/prefix840long_1628_20261122/SEAL_FI1.json)
· [Step 1631 replay](../results/robustending840_1631_20261122/ARCHIVE_840_SEAL.json)

## Timing and retention

The awake clock started at 2026-11-22 22:11:21 UTC. Research closed
after 1,415.807 awake seconds. The four sequential search workers
used 933.927 CPU seconds and were reaped. At least 126.65 GiB were
free at each worker launch. Cleanup removed 66,853,266 bytes of
owned ignored inputs, answers, output streams, logs and the compiled
helper. The local work directory retains its ignore marker. Compact
receipts, source code and regeneration instructions are committed.
[Stage checkpoints](../results/onerowending840_1638_20261122/STAGES.json)
· [Retention](../results/onerowending840_1638_20261122/RETENTION.json)
· [Reproduction](../results/onerowending840_1638_20261122/REPRODUCE.md)

NEXT: Validate cached replay and scoring for the eight fixed bodies on a fresh matched 840-letter pilot under the same cap.
