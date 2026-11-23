# Supplied moved sites on width-five practice puzzles

Step 1653 tests the three opened 29-card practice puzzles that reached 900 seconds in both full-text solvers. The floor readers and all 1,027 source characters are supplied across nine independently reset bodies. The solver must find the reset card names and the legal letter moves. The exact moved-site sets come from the original practice keys, so this is an oracle diagnostic with zero tracked-number or recovery-gate credit. [Full-text baseline](FULLWIDTHFIVE_20261122.md) · [Core-guided baseline](WIDTHESCALATE29_20261123.md) · [Width-four precursor](KEYPART33_20261122.md)

The controller rebuilt all six worker packets from the pinned step 1635 files and matched every hash in the step 1641 input receipts. It verified the three planted keys with an independent physical replay before dispatch. The search uses stock width five and seed 1409. The worker receives the complete source and ciphertext and one separate clue file. The controller ranks letter IDs by descending count in the supplied text and breaks ties by ascending ID. EN0 and EN1 use each other as wrong-support donors. FI1 uses FI0 so each donor uses the same source alphabet as its recipient. [Input and settings receipt](../results/supportladder5_1653_20261123/INPUTS.json) · [Reproduction](../results/supportladder5_1653_20261123/REPRODUCE.md)

## Exactness and pilot

The common advance moves the original card at site `(j + 1) mod 29` into site `j` before the letter move. For a supplied support, each site outside the set keeps the card from that advance. Each site inside the set must take a card from another site in the set. The stock one-to-one row constraint still chooses the displacement order. In the fallback arm, the endpoint pairs also specify those origins. This is implemented by intersecting the stock row domains with the clue and using the remaining stock formula and search unchanged. [Worker](../scripts/sl1653_worker.py)

Literal physical enumeration checked 39,720 candidate keys on five tiny puzzles. The five baseline projections and all 124 filtered projections matched exactly across true and wrong clues, including ordered endpoints. Every true clue kept the planted key. Thirty of 31 wrong-support projections were empty. The other matched a nonempty set of legal alternative keys. The largest unconstrained projection had 67 legal keys. [Parity receipt](../results/supportladder5_1653_20261123/STAGE1.json)

The EN0 pilot solved in **43.508 measured-awake seconds** with all 27 moved-site sets supplied. The candidate independently encrypted and decrypted all nine bodies with all 1,027 characters correct. The ordered-endpoint fallback stayed closed. [Pilot receipt](../results/supportladder5_1653_20261123/STAGE2.json)

## Support ladder

| Practice root | 13 supplied sets | 6 supplied sets | 3 supplied sets | Smallest tested k that solved | Top three letter IDs |
| --- | ---: | ---: | ---: | ---: | --- |
| EN0 | 39.257 s | 39.138 s | 57.966 s | 3 | 26, 4, 19 |
| EN1 | 36.456 s | 36.726 s | 44.663 s | 3 | 26, 4, 19 |
| FI1 | 40.450 s | 38.643 s | 46.642 s | 3 | 26, 0, 19 |

Every one of the nine ladder runs recovered a legal key and replayed all nine bodies. Readable English and Finnish practice text was reproduced using the supplied characters. The ladder establishes that three supports suffice on these practice roots within 450 seconds each. It leaves the one- and two-support rungs unmeasured. [Ladder receipts](../results/supportladder5_1653_20261123/STAGE3.json)

| Practice root | Matched shuffle with true supports, 450 s cap | Plant with supports from another key, 120 s cap |
| --- | --- | --- |
| EN0 | Ruled out in 23.761 s | EN1 donor ruled out in 22.655 s |
| EN1 | Ruled out in 24.612 s | EN0 donor ruled out in 22.586 s |
| FI1 | Ruled out in 24.118 s | FI0 donor ruled out in 3.137 s |

Each wrong-support control changed all three supplied sets. Every control completed with a proof of incompatibility for its supplied source and supports. No control produced readable text or reached its time cap. [Control receipts](../results/supportladder5_1653_20261123/STAGE3.json)

## Support space and follow-up

A permutation can move zero, two, three, four or five sites under this law. The corresponding legal set counts before reading either input are 1, 406, 3,654, 23,751 and 118,755 per letter. This gives **146,567** legal sets per letter and **3,148,535,510,466,263** triples on every root. Every counted set has at least one allowable displacement order. Giving the planted sizes alone reduces the product as shown below. [Unrestricted counts](../results/supportladder5_1653_20261123/STAGE4.json)

| Practice root | Counts if the three planted sizes are supplied | Product at those sizes | Counts after stock opening-domain checks | Product of the opening-domain counts |
| --- | --- | ---: | --- | ---: |
| EN0 | 118,755 × 118,755 × 118,755 | 1,674,772,079,218,875 | 139,021 × 22,687 × 23,065 | 72,746,304,833,755 |
| EN1 | 118,755 × 118,755 × 118,755 | 1,674,772,079,218,875 | 139,021 × 23,596 × 23,772 | 77,980,230,974,352 |
| FI1 | 118,755 × 23,751 × 23,751 | 66,990,883,168,755 | 142,520 × 144,627 × 23,596 | 486,366,415,983,840 |

The opening-domain counts check exact row matchings using the text and ciphertext. They allow every legal support size and use no planted size or site information. Fourteen tiny row checks matched literal permutation enumeration. The products bound how many support triples can survive those separate row checks. Compatibility across all bodies can reduce this further. The unsubmitted proposal limits an English pilot to 512 groups of support assignments and 7,164 seconds including formula preparation and shuffles. This step ran no split searches. [Local counts](../results/supportladder5_1653_20261123/LOCAL_SPACE.json) · [Proposal](../results/supportladder5_1653_20261123/SUPPORT_SPLIT_PROPOSAL.md)

| Date UTC | Step | Deck and move width | Known letters and supplied sets | Roots read | Inclusive awake budget | Credit |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-23 | 1653 | 29 cards, width five, floor readers | 1,027/1,027 plus k* = 3 support sets per root | 3/3 | 450 s per plant arm and matched shuffle, 120 s per wrong-support control | Oracle diagnostic only |

[Diagnostic row](../results/supportladder5_1653_20261123/TRACKED_ROW.json)

## Timing and retention

The run started at 01:24:00 UTC with about 127 GiB free. The ladder and controls finished at 01:36:48 UTC. Seventeen serial children were reaped after 548.869 measured-awake seconds and 532.823 CPU seconds. The local support counts used a further 5.027 CPU seconds. Peak worker memory was 1.985 GiB, and free disk stayed above 126 GiB at launch. All inputs were synthetic practice packets. [Start](../results/supportladder5_1653_20261123/START.json) · [Closeout](../results/supportladder5_1653_20261123/CLOSEOUT.json)

Cleanup removed 29,175 bytes of temporary outputs and logs. No task scratch reached 1 GiB. Kept 361,558 ignored bytes under `generated/supportladder1653/` for certificate replay and support checks. The prior `generated/fullwidthfive1641/` and `generated/wf1635/` directories stay in place for baseline replay and exact reconstruction. [Retention manifest](../results/supportladder5_1653_20261123/RETENTION.json)

NEXT: Test the proposed three-letter support split on EN0 and EN1 with the true supports withheld.
