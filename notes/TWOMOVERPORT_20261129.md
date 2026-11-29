# Second-mover reader portfolio · Step 2077

**Readable text appeared on two-mover practice sheets.** Opened development 1/8 exact. Fresh single-mover checks 0/2. Archived single-mover checks 2/2. Fresh pilot 1/8 exact and 3/8 equivalent-grade. P21 stayed closed and no gate sheets or controls were drawn.

The two archived readers rebuilt to their recorded hashes. The rebuilt reader reproduced all 1,027 characters and nine bodies from FI2-2 using the archived selected key. Timed searches gave FI2-2 812/1,027 in 240.169 CPU s, FI2-2 812/1,027 in 322.152 CPU s, EN2-1 no complete key in 882.000 CPU s. The known-key check re-encrypted 18 bodies on 2 new sheets. [Rebuild](../results/twomoverport_2077_20261129/ARCHIVE_REBUILD.json) · [Intake](../results/twomoverport_2077_20261129/STAGE0.json)

The opening screen kept 64 possible extra-mover sites, enough for 7/8 archived sites. Search split time by cell coverage and prefix contradictions. A bounded six-branch search kept edits that still matched the same prefix. The reader tried both space assignments on each complete pair and checked the legal widths and all nine bodies before naming letters. The archived six-card space candidate replayed after swapping its roles. [Design](../results/twomoverport_2077_20261129/DESIGN.json)

The best partial pair missed the true extra site on 7/8 opened sheets and 5/8 fresh pilot sheets. The final witnesses chose the wrong extra letter on 0/1 and 0/3, and the wrong space role on 0/1 and 0/3. [Development](../results/twomoverport_2077_20261129/STAGE1.json) · [Archived single-mover checks](../results/twomoverport_2077_20261129/STAGE1_COMPAT.json) · [Pilot](../results/twomoverport_2077_20261129/STAGE2.json) · [P21](../results/twomoverport_2077_20261129/P21.json)

One fresh single-mover control reached full coverage with rows of widths 16 and 2, then failed the two-mover size check. After sealing, dropping the two-card row and supplying the planted names reproduced all 1,027 characters. [Control diagnosis](../results/twomoverport_2077_20261129/STAGE1_CONTROL_DIAGNOSIS.json)

### Opened step 2073 development sheets

| Sheet | Extra-site rank | Best / true-pair coverage | Correct characters or break | CPU s |
| --- | ---: | --- | --- | ---: |
| EN1-1 | 60 | 717 / 619 | Wrong extra site at cap | 462.0 |
| EN1-2 | 64 | 764 / 630 | Wrong extra site at cap | 462.0 |
| EN2-1 | 38 | 898 / 636 | Wrong extra site at cap | 462.0 |
| EN2-2 | 79 | 717 / 610 | Wrong extra site at cap | 462.0 |
| FI1-1 | 64 | 687 / 637 | Wrong extra site at cap | 462.0 |
| FI1-2 | 4 | 705 / 611 | Wrong extra site at cap | 462.0 |
| FI2-1 | 3 | 721 / 673 | Wrong extra site at cap | 462.0 |
| FI2-2 | 5 | 1027 / 1027 | 1,027 / 1,027 | 194.7 |

### Fresh pilot

| Sheet | Extra-site rank | Best / true-pair coverage | Correct characters or break | CPU s |
| --- | ---: | --- | --- | ---: |
| EN1-1 | 10 | 765 / 635 | Wrong extra site at cap | 882.0 |
| EN1-2 | 63 | 651 / 636 | Wrong extra site at cap | 882.0 |
| EN2-1 | 1 | 692 / 621 | Wrong extra site at cap | 882.0 |
| EN2-2 | 4 | 826 / 673 | Wrong extra site at cap | 882.0 |
| FI1-1 | 47 | 1027 / 1027 | 1,026 / 1,027 · certified equivalent | 168.1 |
| FI1-2 | 8 | 1027 / 1027 | 1,025 / 1,027 · certified equivalent | 223.0 |
| FI2-1 | 18 | 1027 / 1027 | 1,027 / 1,027 | 226.8 |
| FI2-2 | 61 | 774 / 697 | Wrong extra site at cap | 882.0 |

The true pair stayed in the portfolio on 8/8 fresh sheets. Both near-exact reads matched the planted reader-site sequence at all 1,027 cells. Their differences arose in naming letters, and both keys replayed all nine bodies. [Equivalence check](../results/twomoverport_2077_20261129/PILOT_EQUIVALENCE.json)

1 pilot read required the reverse assignment to pass the size limits. [Pilot](../results/twomoverport_2077_20261129/STAGE2.json)

Measured search CPU was 1,444.321 seconds for archive replay, 4,393.864 for development and its controls, 5,028.002 for the fresh pilot and 0.000 for P21. The archived pilot baseline was 2/8 exact at 900 CPU seconds per sheet. [Tracked row](../results/twomoverport_2077_20261129/TRACKED_ROW.json)

The clock started at 2026-11-29T09:15:07+00:00 with a 3.5-hour awake limit. Initial filename discovery listed tracked receipts beyond the named inputs. The content reads used synthetic inputs and shared research records. The original puzzle glyphs stayed closed. The retained builds and sealed packets allow replay. [Retention](../results/twomoverport_2077_20261129/RETAINED.json) · [Reproduction](../results/twomoverport_2077_20261129/REPRODUCE.md)

NEXT: Supply both mover sites on fresh two-mover practice sheets and test whether the reader can recover the hidden rows at zero known letters.
