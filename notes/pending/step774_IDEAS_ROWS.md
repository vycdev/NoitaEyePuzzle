# Step774 Tier1 handoff — lane2

An independent decoder reproduced all fourteen old sampler tests and confirmed that the old eleven-symbol puzzles often emitted only five symbols. On fresh four-letter packets the sampler found compatible decodings in 8 of eight closed cases, all differing from the planted texts, while Kissat and the sampler found 0 and 0 in eight open cases; no readable text appeared and no Eye input was used.

|ID|Hypothesis / expected observation|Test|Result|Numbers / receipts|
|---|---|---|---|---|
|774-T1|Closed-bank toys can conceal a solver-specific wall; fair open packets may differ.|Fresh8/cell N11/A4,A3 OPEN/CLOSED;240CPU s Kissat and independent sampler.|UNCLEAR; OPEN_WALL; TOY_WALL; weight0.|CNF_ADMITS8/8; decoder256/256; K0 core swaps8; results/fair_packet_redteam_20261031/FINAL_LABEL.json; notes/FAIR_PACKET_REDTEAM_20261031.md|
|774-T2|First-binding sampler counts understate class ambiguity.|10000 abstract keys/packet;64 bounded all-binding enumerations each.|DESCRIPTIVE; shape-pooled labels {'CLOSED': 'FEW_CLOSED', 'OPEN': 'FEW_OPEN'}.|Median unique classes: CLOSED_A4=85.5, CLOSED_A3=1, both OPEN cells=0; CLOSED_A4 all-binding occurrences1484 versus16 first-binding positives. results/fair_packet_redteam_20261031/CENSUS_SUMMARY.json; no owner-gate credit.|
