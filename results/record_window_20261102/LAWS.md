# Record-window laws, declared before census

Frozen 2026-11-02, step894. No encryption or census number has been inspected in this step. Only shared-record placement changes from891. Inputs: public books, lengths, opening tree, frontier groups [(0,1,2),(4,6,7,8)], C1_2_5_0 grammar, law and seed. The trailing phrase appendix (random1..7 end margin and0..3 gaps), private status markers, absolute column grid and original objects remain891's. No Eye positions are inputs.

RW_HEADER: parameters width W in{9,12}, header length H in{24,32,40}; six settings. The existing common template is used only at positions OPEN[body]+1 through OPEN[body]+H inclusive; all later free positions use the independent public-book filler already drawn by891. A boundary can truncate the last record. This models a shared form header followed by a private continuation.

RW_DRIFT: parameters width W in{9,12}, retention q in{0.70,0.85,0.95}; six settings. A single retention decision per frontier group and absolute grid record uses probability q^k, k=max(0, floor((record_start-min(OPEN[group])-1)/W)). Shared common characters use that decision in every body; failed records use its own independent public-book filler. Private status characters remain private. This models progressive revision; it is a stochastic bound, not a hard cutoff.

Spare RW_OFFSET: parameters width W in{9,12}, skip S in{4,8,12}, fixed H=24; six settings. A shared header starts S characters after each body's opening and ends S+24 characters after it. It uses exactly the same template, status marks, filler and appendix. This spare is censused only if either primary law has no forecast-passing setting. It is never substituted post-encryption.

The total declared menu is18 settings, payment log2(18)=4.169925001442312 bits, including the conditional spare. Primary menu alone is12 (3.584962500721156 bits). No extra grid is added. All window parameters, widths, frontier groups, openings, budget targets, card clauses and choice of these laws are Eye-exposed; this is conditional source-law calibration, not a fresh Eye test.

Outside a hard bound, a source provenance mask must certify use of the private draw. Accidental literal coincidences with a template are allowed and are not classified as sharing. The null conditions on the complete maximal shifted literal windows and their borders, openings, appendix and body lengths, and redraws unprotected common fields independently from the same book. Geometry-forced sharing remains explicitly conditioned upon; the null must actually change common free characters.
