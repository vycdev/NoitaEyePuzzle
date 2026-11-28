# Do learned rules recover the Separator16 space move?

**All six learned searches capped without a key at K24.** Both decks passed
the short-rule pilot with median rules of two cards in English and one in
Finnish. [Search receipt](../results/corelearn_1985_20261128/STAGE2.json)

## Intake and core pilot

Both native builds matched their archived binary hashes. Three K24 reads
recovered 1,027/1,027 characters and replayed all nine messages each. The
support-only ceiling took 0.060 CPU seconds on EN1 and 0.042 on FI1. The
earlier Finnish 12-card read took 1.965 CPU seconds. Both wrong supports
exhausted at the root in 0.018 CPU seconds each. All five witness-stream
hashes matched. [Intake](../results/corelearn_1985_20261128/STAGE0.json)

| K24 deck | Verified rules | Literals median / max | Shrink CPU s median / max | Excluded supports median / max |
| --- | ---: | ---: | ---: | ---: |
| EN1 | 20/20 | 2 / 15 | 4.81 / 6.71 | 37.54% / 65.03% |
| FI1 | 20/20 | 1 / 10 | 2.73 / 6.43 | 80.77% / 80.98% |
| EN1 W4 | 20/20 | 0 / 0 | 0.067 / 0.070 | 100% / 100% |
| EN1 glyph shuffle | 20/20 | 2.5 / 15 | 4.73 / 6.63 | 51.99% / 65.13% |

Each panel used five one-card replacements, five two-card replacements and
ten uniform full supports. The controls used the English plant's support as
the reference. Each rule's excluded fraction used 65,536 uniform 16-card
draws. Adjacent-equality counts, shared prefixes and the K24 crib were
preserved in the glyph shuffle. The W4 empty rule proved impossibility
with all membership bits free. Every practice-deck rule kept its planted
support. The twelve six-card oracles checked 200 full supports and 183
refutations against all 35 legal keys in the space-zero coordinates.
[Core sizes, timing and exclusion counts](../results/corelearn_1985_20261128/STAGE1.json) ·
[Small-deck checks](../results/corelearn_1985_20261128/TOYS.json)

The native engine first rejects a complete support. Three group-deletion
sweeps then start with just in-cards, just out-cards, or both. The exact
support size makes both single-sign starts equivalent to the original
proposal. An unfinished deletion leaves the corresponding cards in the
rule. A fresh native check verifies the selected core within a 3 CPU-second
cap with every other card free. The per-test cap is 0.045 CPU seconds.
A rule rejects every 16-card support that matches its signed literals.
[Freeze](../results/corelearn_1985_20261128/PILOT_FREEZE.json)

## Learned search

| In-cards | Deck | Result | CPU s | Proposals | Rules | Mean literals | Allowed / 65,536 |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 8 | EN1 | Capped | 600.00 | 113 | 112 | 11.54 | 5 |
| 8 | FI1 | Capped | 600.00 | 120 | 119 | 7.52 | 0 |
| 4 | EN1 | Capped | 600.00 | 118 | 117 | 10.60 | 0 |
| 4 | FI1 | Capped | 600.00 | 125 | 124 | 7.04 | 0 |
| 0 | EN1 | Capped | 1,200.01 | 223 | 222 | 12.11 | 1 |
| 0 | FI1 | Capped | 1,200.00 | 240 | 239 | 7.17 | 0 |

The withheld-support controls, K18 and fresh plants stayed behind the zero-card read gate.

The disclosures used the exact step 1982 subsets rotated to the space
reader. Each rung started fresh. Crib scores and rule frequencies ordered
the cards. The samples were uniform among 16-card supports that included
the disclosed cards. A zero sample count can still leave surviving
supports. The audit rebuilt 933 verification packets and confirmed that
every rule preserved the planted support. [Frozen search](../results/corelearn_1985_20261128/SEARCH_FREEZE_R2.json) ·
[Audit](../results/corelearn_1985_20261128/AUDIT.json)

The first search launch stopped at rule serialization because an import
was missing. A six-card smoke test confirmed the fix before the full
ladder restarted with the same settings. The initial file listing
covered filenames across `results/` more broadly than the repository
allows. Subsequent inputs were accessed by specific path. The search
used synthetic practice data only. UTC start was 04:02:56 on November 28.
The learned search ended after 3,770.278 measured awake seconds.
[Restart](../results/corelearn_1985_20261128/SEARCH_RESTART.json) · [Retained replay files](../results/corelearn_1985_20261128/RETAINED.json)

The ledger includes the folded step 1984 rows. Step 1980 had no pending
file on origin at closeout.

NEXT: Trace which signed card memberships the native check uses in a root contradiction and test whether those explanations cut shrink time on fresh Separator16 practice decks.
