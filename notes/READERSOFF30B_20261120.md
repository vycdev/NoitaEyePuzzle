# READERSOFF30B · November 20, 2026

**The reader-withheld solver returned readable synthetic text on two of four development plants.** It needed three to advance, so the sealed fresh gate stayed closed. Only three legal layouts exist at 30 cards in family F. The seeded panel used all three and repeated `floor-03-rev`. [Freeze](../results/readersoff30b_1496_20261120/FREEZE.json) · [Development grades](../results/readersoff30b_1496_20261120/STAGE1.json) · [Gate checkpoint](../results/readersoff30b_1496_20261120/STAGE2.json)

| Law | Readers | Cards | Known | Engine | Result | Budget |
|---|---|---:|---|---|---|---|
| L1249 | Withheld from family F | 30 | 7/16 (449/1,027) | 1492 refuter plus E+P, C1 → C2 → U | Development 2/4 at 98% for C1, C2 and the chain. Silent shuffle. Fresh gate unopened. | 1,200 awake seconds and 400 texts per survivor |

## Development panel

The refuter ruled out 25 of the 26 distinct layouts on each case. It cut 23 by the structural identity rule and two by prefix propagation. It kept the true layout on all four plants. All 914 candidate texts had legal keys that reproduced all nine messages. [Refuter](../results/readersoff30b_1496_20261120/DEV_REFUTER.json) · [Output seal](../results/readersoff30b_1496_20261120/DEV_OUTPUT_SEAL.json)

| Case | True layout | Sole survivor | Refuter s | Search state and s | Texts | Best / 1,027 | C1 | C2 | Chain | Peak GiB |
|---|---|---|---:|---|---:|---:|---:|---:|---|---:|
| en0 | floor-03-rev | floor-03-rev | 32.12 | Text limit, 324.69 | 400 | 1,027 | 1,022 | 1,026 | C1, 1,022 | 1.94 |
| en1 | floor-00 | floor-00 | 34.28 | Time cap, 1,199.62 | 105 | 999 | Abstain | Abstain | Abstain | 1.98 |
| fi0 | floor-03-rev | floor-03-rev | 30.22 | Time cap, 1,199.99 | 9 | 937 | Abstain | Abstain | Abstain | 2.02 |
| fi1 | stride-01 | stride-01 | 30.46 | Text limit, 672.21 | 400 | 1,027 | 1,027 | 1,027 | C1, 1,027 | 1.94 |
| Shuffle | — | floor-03-rev | 30.78 | UNSAT, 79.99 | 0 | — | Abstain | Abstain | Abstain | 1.96 |

Both misses capped below the 1,007-character threshold, leaving neither language selector an eligible text. U also abstained, as neither space was exhausted. The five differences in the selected English text were certified by exactly re-encrypting all nine messages. The Finnish return was exact. The supplied-layout comparison reused the same searches because the refuter had retained only the true layout. Its four grades matched. The comparison checked packet identity using canonical JSON to account for tuple and list representations. [Supplied layouts](../results/readersoff30b_1496_20261120/SUPPLIED.json) · [Comparison patch](../results/readersoff30b_1496_20261120/SUPPLIED_JSON.patch)

## Qualification and resources

The six small puzzle tests matched brute force over 1,730 legal layout-key pairs. The regenerated 1492 pilot key was SAT, and prefix propagation proved both wrong legal layouts UNSAT on that plant. U returned all 1,027 correct characters from 1492's exhausted Finnish singleton and abstained on the English pool capped at 28 texts. The 1492 solver and refuter files passed the byte-for-byte pin check. [Stage 0](../results/readersoff30b_1496_20261120/STAGE0_CHECKS.json)

Eight distinct works were reserved before the freeze against the published source metadata. The Finnish editions are from 1887 to 1921, a modern-orthography choice. The source audit expanded the parent and component title checks after a provisional volume matched earlier work. The start was 03:21:04 UTC with 40.82 GiB free. Development took 43 minutes 9 seconds. All 42 solver children were reaped, and peak child memory was 2.02 GiB. The entire run used synthetic inputs. [Source audit](../results/readersoff30b_1496_20261120/SOURCES.json) · [Resources](../results/readersoff30b_1496_20261120/RESOURCES.json)

NEXT: Trace where E+P loses the planted hidden-text path on the two capped development cases with the true layouts supplied.
