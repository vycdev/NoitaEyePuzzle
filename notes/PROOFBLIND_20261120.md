# PROOFBLIND · Step 1507 · November 20, 2026

**Readable synthetic text returned in two archive views, with all 1,027 letters correct in each.** Requiring a distance proof let both blind rules match the supplied-language rule, with zero wrong picks across 63 full views, 63 truth-removed views and seven shuffles. All three retained zero of the 13 previously correct picks at 7/16 known. The frozen continuation rule closed the German and Swedish panel before generation. [Archive grades](../results/proofblind_1507_20261120/STAGE1.json) · [Panel disposition](../results/proofblind_1507_20261120/STAGE2.json)

## Archive results

| Rule | Proved | Wrong | Abstained | Full-view timeouts | 7/16 retained | 2/5 retained | 3/8 retained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P-C1 · supplied-language order | 2 | 0 | 61 | 1 | 0/13 | 2/10 | 0/5 |
| P-A · alternate English and Finnish ranks | 2 | 0 | 61 | 1 | 0/13 | 2/10 | 0/5 |
| P-D · smallest total pool distance | 2 | 0 | 61 | 1 | 0/13 | 2/10 | 0/5 |

The 63 views covered 23 original plants. Each rule abstained on all 63 truth-removed views and all seven shuffles. Eight actual SAT calls took 1,575.0 awake seconds and returned two proofs, four far witnesses and two timeouts. The rules shared the two timeouts, one on a full view and one on its truth-removed counterpart. Both proved texts had 410 known letters on 29 cards, and each key exactly re-encrypted all nine messages. [Per-view results](../results/proofblind_1507_20261120/STAGE1.json)

Every previously correct 7/16 nominee had a verified legal alternative 31–113 letters away. At least five views contained two legal texts more than 40 letters apart, so no single text can lie within 20 of both. The 7/16 archive views used 30 or 31 cards. The four fresh 29-card grades and the shuffle are all unrun, so German and Swedish recovery at 7/16 remains unmeasured. [Distances and resources](../results/proofblind_1507_20261120/RESOURCES.json) · [Panel disposition](../results/proofblind_1507_20261120/STAGE2.json)

## What the proof certifies

A legal candidate is accepted only if the pinned query proves that no legal key gives a text at least 21 hidden letters away. Any legal planted text must then agree in at least 1,007 of 1,027 positions. The acceptance test needs no language. Rankings still decide which candidates get tried within the budget. The legal planted text refuted the old 1,006-letter nominee at distance 21 in the opened control. A second verified text at distance 33 refuted the same nominee inside the truth-removed replay. [Frozen rules](../results/proofblind_1507_20261120/FREEZE.json) · [Controls](../results/proofblind_1507_20261120/STAGE0.json)

All 24 finite toys and 129 distance verdicts matched brute force. Planted key units satisfied both 29-card base formulas, and alternatives at distances 67 and 72 satisfied the distance formulas. The 30-card false-nominee query and 31-card membership check built with the pinned code. German and Swedish folding and a nine-message round trip passed. Frozen E+P made 154,132 SAT decisions with both language files absent before its engineering time cap. The native root exporters read placeholder tables and reproduced all 9,280 tested masks with zero-filled tables. [Stage 0](../results/proofblind_1507_20261120/STAGE0.json) · [Toy replay](../results/proofblind_1507_20261120/TOYS.json)

The run began at 08:37:08 UTC with 32 GiB available. The archive took 30.8 awake minutes, and all 26 children were reaped. An initial filename-only listing of results exceeded the discovery rule. Archive content reads used named graded synthetic inputs. Reproduce with `~/eyeloop/venv/bin/python -B scripts/pb1507_run.py` and the actions `toys`, `stage0`, `freeze` and `archive` in order, using the pinned lane inputs and a fresh clock anchor. [Start](../results/proofblind_1507_20261120/START.json) · [Bulk hashes](../results/proofblind_1507_20261120/BULK_MANIFEST.json)

NEXT: Measure how often fresh 29-card, 7/16-known plants admit legal plaintexts more than 40 letters apart.
