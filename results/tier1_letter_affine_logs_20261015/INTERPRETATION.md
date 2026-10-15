Status: completed Tier1 NOTHING for paired cribs/readable text.56 single systems
remain underidentified, with unproved injective completion. October15,2026.

The [model/preflight](../../notes/LETTER_AFFINE_LOG_PREFLIGHT_20261015.md) assigns
each plaintext letter independent affine action a*x+b modulo83, with nonzero
a/b and distinct b across a fixed small inventory. D0=x+rho; compose actions
on the right and read0. c0 metadata, c1 text,15 header events carry, common
actions/reset/rho across allnine. No consecutive-cut assumption remains.
Gaps give exact log-linear constraints over F2/F41. Free action entries remain
free; only universal conditional plaintext is emitted. Numeric affine decks,
the312 guessed openings and this framing remain substantive assumptions.

One actual batch completed at09:24:19UTC in1.688s; no cap or unvisited row.
The312 single sources have40 unsupported rows. Of272 distinct supported
systems (779 inventory rows),206 are inconsistent,10 force b collisions and
56 are underidentified. Shared-member equality was checked552 times overall,
without counting duplicate equations as added rank or independent evidence.

| Pair outcome | Source pairs |
| --- | ---: |
| Unsupported inventory intersection | 5,840 |
| Reuses a contradictory single | 17,712 |
| Contradictory plaintext/ciphertext common-reset prefix lengths | 781 |
| New joint linear inconsistency | 2 |
| Surviving joint system | 0 |

All24,335 pairs were visited.18,495 supported source pairs represent40,795
eligible inventory-pair rows. The two new joint systems are SPC073+SPC056
and SPC148+SPC014. These results close those crib/model/frame combinations;
they do not exclude the cipher for other plaintext or arbitrary initial books.

All56 surviving singles were propagated through allnine messages, stopping
at the first unforced position (504 attempts). Source/shared-prefix text was
masked. The13 nonempty conditional strings contain13 characters total, four
unique strings: K,N,S,T. Root read allfour and all origins. No readable text.
12 ordinary prefix re-encryptions, where the involved actions/rho were fixed,
cover37 imposed characters and zero uncribbed text; none reaches the body.
No complete message/body or full-inventory key recovery, free action fill,
nonlinear injective-completion search or independent full-key existence claim.

Four public full-rank constructed cribs (55/61/63/69 characters) recover all
actions/rho and decode their tails. Together522 implementation assertions cover
literal deck versus scalar composition, both CRT fields, rank deficiencies,
forced collisions, unused characters and forced-stop behavior. Their known
texts exceed actual24/20 openings; they earn no blind recovery-gate credit.
The stopped inverse-frontier fitter was not used or reopened. Tier1 has no
statistical p-value, frozen packet, independent reviewer or new map entry.

Root verified all24,647 saved trial rows,504 output rows and9 manifest hashes
without rerunning the scientific batch. The separate READING_RESULT interprets
the raw RESULT's NEEDS_READING status, which remains unchanged.

Reproduce with Python3.12 standard library from repository root:

```
python scripts/tier1_letter_affine_logs.py controls
python scripts/tier1_letter_affine_logs.py actual --out results/tier1_letter_affine_logs_20261015/generated/reproduction
```

INPUTS.json pins six exact files. MANIFEST.json pins executed source, compact
outputs and ignored generated TRIALS/OUTPUTS/SYSTEMS streams/source snapshot.
Use a fresh output path. gzip timestamps may vary; JSONL is deterministic when
the cap is not reached. Particular solutions in SYSTEMS describe affine spaces,
not arbitrarily filled action keys; nullspaces are retained alongside them.
