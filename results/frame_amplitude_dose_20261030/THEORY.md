# Frame dose laws, proofs and predictions (step741)

All choices are post hoc. The saved739 anatomy and published targets were exposed before this freeze; fresh outcomes have not been drawn. Composition PQ means P after Q. N=83, R=0..A-1, K=S(R) x S(R-complement). D is a position-to-face deck, initially uniform S83. Names f are an independent uniform bijection from canonical EN27/FI30 to R. Each arm is c=32, C(x)=x+32 mod83. All source bodies reset to D0,Q=I,h=0. P0=I and P1..P(A-1) independent uniform K. Tables/names/deck are paired across doses; keyed residue/chart streams are separate. The seeded sampler is a reproducible finite-word approximation, not a source of the displayed full mechanical entropy.

## Delimiter axis

For m in1,2,3,5,8,12,A, D_m={0,..,m-1}. Emit D[a] for a=f(x). For a outside D_m set Q=Q P_a and V=I. For a inside D_m set V=Q P_a and Q=I. Then D=D C V. P0=I makes m1 exactly739 FRAME_PRODUCT; mA is immediate action DC P_a after every letter. Delimiter membership is selected by uniform key naming, never fixed to space. Increasing m changes no table count and adds zero mechanical key choices. It reduces open-window duration, so its count effect may move the lag distribution earlier.

## Debt chart axis

For k in2,4,8 and m1, independently sample residues rho_a uniformly in Z/k for a!=0 with rho0=0, and k independent uniform permutations B_h of R. Before emission read D[B_h[a]] instead of D[a]. After a nonzero letter set h=h+rho_a mod k, alongside Q=Q P_a; after zero perform the original Q close and reset h=0. Charts only permute R. This adds k log2(A!) + (A-1)log2(k) raw mechanical bits (KEY_SIZE), before any equivalence quotient.

Between closes, identical appended letters preserve the hash difference. This does NOT prove universal1/k thinning. For two frame words with count difference vector Delta, hash equality probability is gcd(k,Delta_1,..,Delta_(A-1))/k, including1 for anagrams and count signatures divisible by k. Even when hashes differ, two independent charts agree on a given reader with probability1/A. For equal letters and equal decks, a uniform hash difference gives expected return factor1/k+(1-1/k)/A, not exactly1/k. Multiple differing letters, repeated residue use and source mixtures induce dependence. The frozen saved-event predictions use the explicitly simpler1/k heuristic and are predictions, not theoretical guarantees.

## Universal legality and physical decoder

For both axes the instantaneous reader set is R, regardless of chart/hash. Every V preserves R. Consecutive read sites lie in R then C V(R)=C(R), disjoint from R because A<=32<=83-A. Thus no adjacent output equality is possible for any input or legal key. Charts/names are bijective, so the decoder finds the emitted face's unique site in D(R), applies B_h inverse and f inverse, and executes the same update. Induction proves physical decoding and exact re-encryption. second741 implements the inverse update by physical position scattering independently of the producer.

## Covariance and settling

Once context agrees, any two decks D,E obeying E=sigma D retain E'=sigma D' under a common right update, hence their outputs have one fixed relabeling sigma. Delimiter arms synchronize Q after the first common delimiter update; outputs from the next character onward have that fixed relabeling. No uniform bounded wait exists when m<A: an arbitrarily long non-delimiter continuation can keep distinct debt; a later delimiter may apply different right actions. mA has context already equal at every boundary.

Debt charts also synchronize Q and h after the first common zero. Before this close, even a constant nonzero hash difference need not give one fixed face relabeling as D changes and B_h varies. Therefore the proposed amplitude lever can lower returns without a lag clock but can lose the pre-close isomorph map. After closing, covariance holds from the next character, with no uniform waiting bound. A common close synchronizes context, not physical decks; it does not erase distinct deck states. No extra lever is introduced.

## Fixed predictions

PREDICTIONS.json records every arm's predicted median S2/E8 before fresh keys/blocks. Each saved739 return is classified using the complete pre-emission state and updates since fork. For m>1 retain only saved pre-close hits with no new delimiter on either path and retain post-close hits; removed hits contribute1/83. For debt charts retain1/k of pre-close hits plus the same accidental replacement and retain post-close hits. Take each predicted block's S2 and E8, then ordinary medians. This exposed, misspecified thinning approximation can be falsified by the screen; no prediction is subsequently repaired. All10 arms are legal and BUILT; none is NOT_BUILT.
