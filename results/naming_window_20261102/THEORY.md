# General codec and legality

There are83 sites and faces. Each key has initial deck D (site→face), ordered bank R of A sites, frame pull permutation S, and a pull permutation U_a for each letter a. Every message resets D and its histories. Emit D[R[(a+f(history)) mod A]], then update D'[p]=D[V[p]]. V is S while the d-place action queue is unset, U_(a at t-d) thereafter, and U_a immediately when d=0. The naming history is independent of that action queue.

SUM uses the most recent w earlier letters, each contributing a+1. Unset history slots contribute0. WSUM uses most recent weights1,3,9; OLD uses only t-3. TABLE is a lazy table indexed by the ordered most-recent triple, using base A+1 digits missing=0, letter=a+1, and a per-key seeded splitmix64 lookup reduced modulo A. Every law is a deterministic function of plaintext letters, never absolute time. All permit sequential inverse decoding: the decoder knows earlier decoded letters before decoding the next face.

The separate decoder tracks each face's current site. It undoes the virtual guard (if active), inverts the naming shift to obtain a, inverts the selected pull permutation, and updates face locations. It never calls the encoder or its naming function. The TABLE lookup arithmetic shares the declared law, implemented separately in Python and C++.

## Whole-bank legality

W imposes S[R] disjoint R and U_a[R] disjoint R for every a. Suppose the previous emitted face is D[r] with r in R and the next updated deck is D'=D∘V. Every next nominal read is D'[r']=D[V[r']] for r' in R. As V[R] lies outside R and D is bijective, this cannot equal D[r]. The statement is independent of which letter chose V and of the next naming shift. Therefore arbitrary nonnegative action delays and arbitrary naming windows preserve no adjacent doubles under W. It also explains why the W guard never activates. All law keys explicitly check the permutation/bank conditions and physical round trips; none is labeled zero after a failed construction.

K only requires U_a[R] to omit the fixed site R[a]. With FIFO3 the applied action can belong to a different earlier letter, so fixed-name K cells can legitimately activate the historical virtual guard. K-N1 retains K-N0's exact tapes and uses that same guard extended to rotating naming (route G). Unexpected fixed-name guard activity is a control fault in W-N0, where the stronger property forbids it.

## Proposal prior price

At each fixed frame/bank law draw, the core-8 sampler proposes eight swaps using870's K0P support and cross-region probability. For each letter, accepted/proposed estimates its acceptance probability under that sampler. The reported aggregate estimate is sum_a log2(P_a/N_a), with N_a=128 accepted actions per letter, per alphabet/frame/route. The per-key sum log2(attempts_a) is also retained as a diagnostic but is not substituted for the aggregate proposal ratio. These quantities are prior prices conditional on the chosen B1/frame law, not recovered key bits or an exact entropy statement for finite PRNG seeds. The common bank/frame prices from877 are not charged again to the naming contrast.

## Statistical scope

Part A's required whole-rule power is .64 for W_NEEDED and1.00 for K_SUFFICES under the fixed measured-donor alternatives. The .80 rule therefore stops its main and assigns UNPOWERED. The128-per-cell pilot is still reported, with its actual smaller null cohort; it is not promoted to a1024-per-cell study. Part B independently passes power and reachability. Selection uses only the512-draw grid; all label tests for PartB use fresh confirmation and their own759-channel nulls. Report-only I_ARC tapes never enter the label.

Thresholds and menus were designed with877 and Eye targets exposed. Texts carry Eye-derived sites. Nothing here identifies the Eye mechanism or plaintext, and no recovery gate is invoked.
