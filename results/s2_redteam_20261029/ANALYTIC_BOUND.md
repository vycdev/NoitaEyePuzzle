# A chance benchmark and bounds that allow dependence

The analytic stage took less than one second, below its 30-minute limit. These calculations support the frozen empirical rule; they do not replace it. Exact numbers are in `ANALYTIC_NUMBERS.json`.

For **independent** return indicators with probability 1/83, the requested benchmark is

    P(Binomial(1152, 1/83) >= 66) = 1.6394142006850464e-24.

This tiny number is not a calibrated Eye p value. The 36 pairs reuse messages, reset states and letter actions; their returns are dependent.

Let I_u be the return indicator at opportunity u, with M=1152 opportunities. If every marginal satisfies E[I_u] <= 1/83, linearity and Markov's inequality give

    E[S2] = sum E[I_u] <= M/83 = 13.879518072289157,
    P(S2 >= 66) <= E[S2]/66 <= 1152/(83*66)
                   = 0.21029572836801752.

This proof needs **no independence within a packet**, including between pairs sharing a message. It is conservative enough to allow arbitrary dependence, but too weak to establish a five-percent rejection. The marginal premise is an assumption about chance returns, not a theorem proved here for reused, constrained full-XGAK actions. A uniform initial label permutation does not prove it: a bijection preserves equality of the underlying sites. Without a model-specific marginal/expectation theorem, the unconditional analytic ceiling proved for full-XGAK itself is only **1**. Neither the independent binomial tail nor the conditional Markov calculation establishes a universal family exclusion.

The V1 references have means 14.1075 in B and 13.8675 in E, and 0/400 scores at least 66 in each arm. Their observed tail rates, zero, are within the conditional Markov ceiling. B's finite-sample mean is slightly above 1152/83; these observations are not a proof or a refutation of the exact marginal premise.

A separate finite-sample bound applies directly to the independent **whole packets**, without that premise. Let p_k be the tail probability for the source-book/language schedule of draw k. With independent keys/windows, probability of zero tail hits is

    product_k (1-p_k) <= (1 - mean_k p_k)^400.

The inequality is the arithmetic-geometric mean inequality. It remains valid for the deterministic balanced book schedule: identical packet distributions are unnecessary. Observing zero hits gives the one-sided 95% upper confidence limit

    mean tail probability <= 1 - .05^(1/400)
                          = 0.007461355528799602

in each arm separately. This is the zero-hit Clopper-Pearson expression, justified here for the schedule-average probability even when the individual probabilities differ. It is a confidence statement from the same 400 references, not an additional independent test or a simultaneous two-arm 95% statement. Packet independence is the Monte Carlo sampling assumption; within-packet dependence is unrestricted. All these bounds concern the frozen random-key/source priors, never every legal key or source.
