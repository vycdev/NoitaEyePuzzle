# Two-mover crib baseline diagnosis

**Readable text appeared on synthetic sheets. The 1,200-second budget was already too short for most of these one-mover twins.** Twins 1/6, size supplied 2/6, rerun 0/6 opened and 0/2 fresh.

| Sheet | Extra firings in opening | Space / extra size | One-mover twin | Size supplied | Baseline rerun |
| --- | ---: | ---: | --- | --- | --- |
| EN1 | 5 | 11 / 5 | cap · 1,198.7 | cap · 598.2 | cap · 2,398.9 |
| FI1 | 10 | 10 / 4 | 1,027/1,027 · 780.6 | 1,027/1,027 · 157.8 | cap · 2,398.6 |
| EN2 | 5 | 14 / 6 | cap · 1,198.4 | cap · 311.1 | cap · 1,098.1 |
| FI2 | 5 | 12 / 7 | cap · 1,198.9 | cap · 245.8 | cap · 2,398.8 |
| EN3 | 10 | 15 / 12 | cap · 1,198.1 | cap · 598.8 | clock stop · 2,322.1 |
| FI3 | 4 | 8 / 7 | cap · 1,198.7 | 1,027/1,027 · 499.8 | clock stop · 1,021.6 |
| Fresh-EN | 1 | 14 / 7 | — | — | cap · 2,398.8 |
| Fresh-FI | 3 | 8 / 12 | — | — | cap · 2,398.9 |

Times are process CPU seconds. Firings count distinct cells in the shared opening tree. A read requires at least 1,007 named cells and legal re-encryption of all nine synthetic bodies.

The twins kept the same text, deck, space move and reader sites. 0 were dropped for adjacent repeats. The frozen size portfolio used 6,773.59 CPU seconds with a 1,200-second ceiling per twin. The supplied-size ladder used 2,411.51 CPU seconds at 600 per sheet. The twins reached the full ciphertext in 5 of 135 size calls, with the correct size reached on 3 sheets. The ladder reached it in 4 of 53 continuation arms. Full-horizon search used 603.9 ladder CPU seconds. The historical baseline reached the full horizon in 29 of 69 arms and read 0/6. [Diagnostic protocol](../results/twomoverdiag_2111_20261130/PREREG.json) · [Per-size and per-call profile](../results/twomoverdiag_2111_20261130/STAGE1_PROFILE.json)

Interpretation used branch **b**. The original reader was rerun byte-for-byte at the one-mover reference budget. Stage 0 matched both build pins, agreed with 12 toy oracles and verified a new nine-body known key with zero doubles.

Eight full-budget calls need 160 minutes on two fully occupied workers. The rerun used the remaining four-hour window and put the two fresh sheets first.

The rerun used 16,435.67 CPU seconds with a 2,400-second ceiling per sheet. It recovered 0 sheets character-for-character. The 12 archived and four new toy cases agreed with brute force and the audit kept all six planted branches. 2 calls stopped on the clock and 0 were unlaunched. [Rerun and cost curves](../results/twomoverdiag_2111_20261130/STAGE2_PROFILE.json) · [Planted-branch audit](../results/twomoverdiag_2111_20261130/PLANTED_AUDIT.json)

The frozen schedule makes one pass through the possible mover labels. It left time unused on EN2 at 1,098.1 CPU seconds after earlier labels had capped.

The fresh English sheet used Project Gutenberg book 16091. [Book catalog](https://www.gutenberg.org/ebooks/16091)
The fresh Finnish sheet used Project Gutenberg book 74574. [Book catalog](https://www.gutenberg.org/ebooks/74574)

Both fresh sheets exhausted their runs without a read, so the required fresh read was missed. The crib-only practice run stayed closed. The two-mover crib line rests.

The awake clock started at 2026-11-30T03:05:14+00:00. The first ladder launch failed before search because the observer replaced the argument list held by the frozen reader. The retry used the corrected launch and debited the failed launch plus two interrupted twin slices. A missing import also stopped the first rerun build before any oracle or solver call. The corrected build used the original clock. The twin reader used the 2097 grader's crib-anchored naming, and the two-mover reader used its frozen language table. All work was synthetic.

The initial catalog-ID lookup matched tracked provenance manifests across result directories. The follow-up checked the named source records.

Kept 1.66 MiB of frozen build, sheets and any verified witnesses. Removed 6.57 MiB of duplicate builds, raw search records and temporary files. [Retention](../results/twomoverdiag_2111_20261130/RETAINED.json) · [Ledger fold](../results/twomoverdiag_2111_20261130/LEDGER_FOLD.json)

NEXT: Measure which reset cards and space-move wires the 30-cell openings determine on the one-mover twins.
