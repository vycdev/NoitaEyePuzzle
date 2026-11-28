# Eye schedule price · Step 2027

**CLOSED for guessed schedules under the tested prior and 48-hour budget.** The Eye layout leaves **483 raw bits, 384 after shared openings, and 315 after the repaired window ties**. Excluding adjacent spaces and letter runs longer than 20 leaves **218.90 bits** of legal assignments in the stretch. The full true schedule exceeded 17 rank bits on all eight practice sheets. The English and Finnish medians missed by **170.56** and **136.49** bits. No Eye text was recovered. [Counts](../results/schedprice_2027_20261128/STAGE1.json) · [Ranks](../results/schedprice_2027_20261128/STAGE3.json)

## What the Eye ties buy

Each body contributes cells strictly before its **latest** detected window start. A body without a hit contributes zero. The nine ends are 52, 61, 71, 0, 62, 0, 81, 84 and 72 in engine order. Of the 246 repaired pairs, **131** touch the cut and **69** have both endpoints inside. Equality chains can pass through outside cells. Exact forest and adjacency counts plus bounds on crossing long-word clauses put the legal count at **218.90044–218.90209 log₂**. Word rules apply inside the counted prefixes. [Historical cut](../scripts/wb2008_model.py#L66) · [Shared-node order](../scripts/ds2017_schedules.py#L9) · [Step 2021 wrapper](../scripts/bt2021_inputs.py#L88) · [Pairs](../results/schedprice_2027_20261128/TIES.json)

| Practice sheet | Raw bits | Openings tied | Windows tied | Legal bits |
| --- | ---: | ---: | ---: | ---: |
| Archived English 11 / 2 | 421 / 548 | 346 / 444 | 282 / 381 | 195.87 / 264.63 |
| Archived Finnish 1 / 2 | 472 / 407 | 373 / 332 | 308 / 287 | 214.04 / 199.30 |
| Fresh English 1 / 2 | 492 / 275 | 393 / 226 | 319 / 189 | 221.38 / 131.27 |
| Fresh Finnish 1 / 2 | 486 / 474 | 387 / 375 | 318 / 307 | 220.98 / 213.35 |

All eight truths satisfy all 240 opening equalities and 246 repaired copy equalities. Two archived truths fall outside the word constraints. Raw detector hits determine cutoffs and include false copies on practice sheets. The rank estimator passed 90 checks on 30 enumerated toys, with maximum error **0.010 bits** and all bands covering the truth. [Intake](../results/schedprice_2027_20261128/STAGE0.json) · [Toy oracle](../results/schedprice_2027_20261128/TOYS.json)

## Forks and held-out price

The 200-group positive control yielded **100%** near a word start versus **55.6%** after shuffling line roles at matched depths. Natural groups gave **81.5% vs 68.0%** in English (48 groups) and **66.7% vs 57.1%** in Finnish (10 groups). Groups started at sentences, paragraphs, printed lines or words, with the Eye branching pattern and depths within two cells. If a fork cell is a space, its following letter is tested. Finnish missed the frozen 20-group minimum, so the price prior uses word-length bigrams alone with the hard ties. [Boundary pilot](../results/schedprice_2027_20261128/STAGE2.json) · [Frozen prior](../results/schedprice_2027_20261128/FREEZE.json)

| Distinct shared-prefix spaces | English median rank bits | Finnish median rank bits |
| ---: | ---: | ---: |
| 8 | 23.02 | 23.31 |
| 16 | 48.17 | 53.02 |
| 24 | 73.83 | 79.82 |
| 32 | 96.30 | 101.75 |
| 46 | 128.57 | 143.37 |
| Full | 187.56 | 153.49 |

Each finite rung fixes the clock/body extent of the true cut. Rank is one plus the number of strictly better assignments. Full median 95% simultaneous bands are **187.53–187.59** and **153.45–153.52**. Five spaces fit on **4/4** per language, and six fit on **1/4 English and 2/4 Finnish**. Earlier deck recovery got zero exact decks with up to eight supplied spaces. The held-out groups retain their original openings. Planting the copies and enforcing the word rules changed **18–31** pre-window space flags per sheet. Two Finnish sheets required a fresh key draw to expose at least 46 events under the detector. [Rank receipts](../results/schedprice_2027_20261128/STAGE3.json) · [Smaller cuts](../results/schedprice_2027_20261128/SHORT.json) · [Earlier deck ladder](DECKSEED_20261128.md)

The run began at 18:14:43 UTC and finished within the three-hour cap. It retained the frozen prior, tie rules, group offsets and 12 synthetic packets for replay. The first filename discovery traversed result paths. Experiment reads used named files. The Eye access was confined to one layout count. [Retention](../results/schedprice_2027_20261128/RETAINED.json) · [Closeout](../results/schedprice_2027_20261128/CLOSEOUT.json)

NEXT: On fresh practice sheets, test a move-supplied deck solver that propagates the repaired window equalities with only the first five space nodes supplied.
