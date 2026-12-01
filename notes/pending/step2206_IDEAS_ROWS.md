# Step 2206 · pending IDEAS rows (lane 2, gathering only)

Lane 2 does not edit `notes/IDEAS.md`; lane 1 folds these in. All four rows are **gathering-only**:
nothing was run on the eyes, no model was fitted, and every entry below is a deferred proposal with a
source. Report: `notes/gather/GATHER_2206.md`.

**Two-sentence summary.** I read the computational-mechanics, spectral-HMM and order-selection
literature on inferring a small hidden machine from a symbol string, and the recurring finding is that
the authors' own finite-data caveats are stronger than their theorems: the causal-state construction
assumes exact probabilities for blocks of every length, a merging reconstruction defaults to the most
complicated model the available histories allow, and a Bayesian search over short strings leaves
thousands of topologies viable while the correct one is only the most probable. No readable Eye text
appeared and nothing was tested on the eyes; the four rows below are proposals only, and the one I would
run first is the plant-only identifiability check that asks whether 1,027 symbols over 83 labels can
distinguish a memoryless, a two-state and an order-2 Markov source at all.

| Date / tier / ID | Hypothesis | Expected observation and test | Result | Notes |
| --- | --- | --- | --- | --- |
| 2026-12-01 / Tier1 / gather2206-A | With 83 observed labels and 1,027 symbols, only the L=1 (83 cells) and L=2 (6,889 cells) block entropies are estimable, so the entropy-convergence curve cannot place the source in the IID, order-R or hidden-Markov class. | On 32 fresh plants per class with the no-double filter, record which convergence classes are admissible from L≤2 counts under a frozen estimator and a matched null; expect near-chance class recovery at this length. | NOT RUN (gathering) — deferred; prediction recorded, no Eye statistic. | Source: Crutchfield & Feldman 2003 (convergence classes, exact at L=R for order-R); CSSR §4 (L(N) ≤ log N/(h+ε)); CSSR §3 cost O(k^{2Lmax+1}). Cost ~2 h. Nearest ledger: the lag-4 and spectral-shape tests. |
| 2026-12-01 / Tier1 / gather2206-B | A no-adjacent-equal support violates the strict positivity condition in the spectral HMM guarantees, so any spectral attempt on these glyphs must use multi-symbol observation tables or drop the guarantee; unifilar Bayesian structural inference handles the structural zeros exactly. | Plant 83-symbol no-double sources; compare a 2-symbol-table spectral estimator against BSI at the same lengths, scoring topology recovery not likelihood. | NOT RUN (gathering) — deferred. | Source: Hsu, Kakade & Zhang Condition 3; Strelioff & Crutchfield on structural zeros and unifilar topologies. Cost ~3 h (needs a small uHMM enumerator). |
| 2026-12-01 / Tier1 / gather2206-C | Any claimed hidden-state structure needs a null that preserves both the no-double support and the shared opening tree; a permutation null breaks both, and with 19–39 surrogates a 95% test cannot support a non-rejection. | Build the support- and opening-preserving null generator with its own correctness controls, then one frozen-direction run with α=.05. | NOT RUN (gathering) — deferred. | Source: Schreiber & Schmitz (M = 1/α − 1; typical-realisations bias; AAFT flatness bias). Cost ~1 h, mostly generator controls. |
| 2026-12-01 / Tier1 / gather2206-D | If the shared opening branch is a synchronisation prefix, opening positions should be less informative about later symbols than interior positions, and the initial state should be unidentified from the opening alone. | On 16 planted bodies with a common reset and a transient state, compare held-out predictive information of opening versus interior positions. | NOT RUN (gathering) — deferred. | Source: Shalizi & Crutchfield on transient causal states; Crutchfield & Feldman Table II synchronisation counts; Strelioff & Crutchfield start-state posterior 0.3328. Cost ~1 h. Nearest ledger: the 109-opening-equality source contract (different question). |
