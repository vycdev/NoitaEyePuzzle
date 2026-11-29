# Reading 30-cell openings with the move size withheld

**The portfolio recovered three of four synthetic sheets exactly with
move sizes 8–16 withheld.** The 30-second wrong-size screen missed its
price target. The longer portfolio started with all nine sizes, as
specified. [Portfolio](../results/sizefreecrib_2097_20261129/STAGE2.json)

## Correctness and supplied-size baselines

The frozen launcher, guard, and SAT extension matched step 2093's pins.
EN1's unchanged size-16 packet again proved keyless, in 395.40 CPU seconds
versus 425.35 originally. The reader already accepts an exact size in
its packet. The range formula changes the support bound and retains the
reader's other constraints. Across 12 toys, 34 fixed-size comparisons
matched brute force and the range formula matched the union of 1,417
legal keys in the declared symmetry convention. A fresh size-11 known key
replayed all nine bodies with zero adjacent repeats.
[Replay](../results/sizefreecrib_2097_20261129/STAGE0_REPLAY.json) · [Oracle](../results/sizefreecrib_2097_20261129/ORACLE.json)

| Archived sheet | Supplied size | Correct characters | Re-encrypted bodies | CPU seconds |
| --- | ---: | ---: | ---: | ---: |
| EN1 | 15 | 1,027/1,027 | 9/9 | 299.48 |
| EN2 | 10 | 1,027/1,027 | 9/9 | 111.14 |

EN1's completed witness survived a grading error caused by missing
empty edit metadata. Its recovered receipt uses the worker CPU at first
key. EN2 uses the reaped process total. Both calls had a 1,800 CPU-second
ceiling. [Baseline](../results/sizefreecrib_2097_20261129/BASELINE.json)

## Short screen and the full portfolio

The 54 exact-size calls ruled out 13 of 48 wrong sizes and capped in
the other 41 calls, including all six true sizes. All 13 proofs were for
sizes below the plant. The median was **7 survivors of 9**, above the
limit of 4. The range formula ruled out **40/40 recorded wrong openings**
on EN1 and EN2 in 2.31–2.40 CPU seconds each. The profile used 1,547.19
CPU seconds. Step 2010 covered a related 36-cell reader over sizes 2–35
with a 20-second cap. [Profile](../results/sizefreecrib_2097_20261129/STAGE1.json) · [Step 2010](SIZEREFUTE_20261128.md)

Each portfolio charged its original 30-second screen against 2,400 CPU
seconds. It visited sizes in ascending order, dropped arms after they
proved keyless in the portfolio, and restarted capped arms at increasing
ceilings. Exact reads use one shared crib-anchored letter assignment and
legal re-encryption of all nine bodies. [Frozen schedule](../results/sizefreecrib_2097_20261129/PORTFOLIO_PLAN.json)

| Practice sheet | Planted move | 30-second survivors | Read at size | Correct characters | Wrong-size CPU seconds | Total CPU seconds |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| D1 English | 10 | 9–16 | 10 | 1,027/1,027 | 1,370.33 | 1,704.45 |
| D2 Finnish | 10 | 10–16 | 10 | 1,027/1,027 | 226.43 | 313.59 |
| D3 English | 9 | 8–16 | — | Capped | 1,947.01 | 2,398.41 |
| D4 Finnish | 16 | 11–16 | 16 | 1,027/1,027 | 658.81 | 1,109.41 |

The four books were held out from the archived readers. The Finnish
source draws needed lexical retries before any solver trial. Both original
books and all four size draws were retained. [Draw plan](../results/sizefreecrib_2097_20261129/PROFILE_PLAN.json) · [White Lily](https://www.gutenberg.org/ebooks/79804) · [Jerusalemin suutari](https://www.gutenberg.org/ebooks/79524) · [Wolves of the sea](https://www.gutenberg.org/ebooks/79855) · [Korpi ja puutarha](https://www.gutenberg.org/ebooks/79287)

The full shuffle proved keyless in 38.46 CPU seconds. The tree-preserving
shuffle and one-edit opening capped at 2,399.02 and 2,398.80 CPU seconds
without a key. The pilot met its three-read and control rules. An
independent replay checked all five exact reads and regenerated all
three control packets. [Audit](../results/sizefreecrib_2097_20261129/PHYSICAL_AUDIT.json)

The run started at 17:02:54 UTC. One worker used 11,718.99 accounted CPU
seconds, counting the reused screens once. The toy oracle added 25.86.
P31 stayed clock-gated before protocol freeze or plant sealing. The
clock showed 21 minutes 41 seconds left against a minimum of 75 minutes.
All inputs were synthetic. The retained 5.90 MB cover builds, books, practice sheets,
witnesses, and logs for replay.
[P31](../results/sizefreecrib_2097_20261129/P31.json) · [Retained files](../results/sizefreecrib_2097_20261129/RETAINED.json)

NEXT: Freeze and seal P31 with the successful practice portfolio and its matched controls.
