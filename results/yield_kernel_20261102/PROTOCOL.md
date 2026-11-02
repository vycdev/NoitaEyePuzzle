# Step895 protocol, frozen before numerical comparisons

1. Build the six committed machines listed in KERNEL.md, check 16 balanced
   full packets per machine by separate decoder, and estimate the frozen probes.
   Save rows under generated/ and seal KERNELS.json before book generation.
2. Compare required-machine pooled probes with 885 REAL at n>=200 per old
   cell using a two-sided pooled two-proportion z test; report all p<=.01
   cells and whether >=90% have p>.01. This is a substantive transfer check;
   disagreement with an old conditional table is not itself an implementation
   fault. The old table is never used to choose or tune probes.
   Alter naming window3 to4 and to0, and count forward depth. A fault must move
   depth4 by >5 Wilson95 half-widths or be rejected by the final provenance/
   independent-backward-depth grader. Four end-to-end fault packets (lag+1,
   cross-packet body ties, capped depth3, measured-ciphertext forecast input)
   must each reach FAILED_CONTROL. Persisting wrong controls stop with that
   label. Build bugs before comparison are logged and replaced with fresh seeds,
   at most two repair rounds, then BUILD_BLOCKED.
3. Pilot REAL, T1, T7: 128 fresh packets each on I_ARC; forecast with I_ARC,
   K_N1 and K0P kernels, sealed before any corresponding encryption. The
   right kernel must pass all three and each wrong kernel fail at least two
   using the stage4 criterion. Otherwise final UNPOWERED and stop stages4–5.
   No new pilot plan, seed search, relaxed cutoff or tuned kernel is allowed.
4. If powered, test all six machines on REAL, SUM_F, BIN_F, RUN_F, PAIR_F,
   four selected885 TA laws, T1, T7 and AS_C1_W16_q5 (878 selected C1 law):
   512 per cell, 1024 for required machines' REAL/T1/T7. Seal every text-only
   forecast before its encryption. Pass = |median S2 - forecast median|<=8
   AND measured LATE5 count in Binomial(n, mean forecast rate) central99%.
   Independent Bernoulli convolution across slots/bins is the declared891
   approximation; packet dependence is not assumed proven.
5. For machines with >=75% cells and all three anchors passing, invert the
   binomial convolutions for smallest deep counts reaching card-bin medians.
   Mix shallow0–3/deep4–5+ by the frozen probe denominators, not held-out yields;
   print 80% output bands, inverse-budget bands and REAL/T1/T7 depth bands.
   Machine-free means inverse-budget80% bands overlap in every bin. REACHES
   means minimum budget lies in REAL80% in all bins; NEEDS_MORE means outside
   in >=2 bins or forecast S2<45 at REAL's budget; otherwise MIXED (unforced).
   No requirement is certified for an unvalidated machine. If no main is
   authorized, requirements and machine-free status are NOT_EVALUATED.

Forecasts take only depth-count arrays, alphabet, frozen kernel hash and packet
source hash. They contain per-bin means/medians, S2 median, LATE5 probability,
and CMm5 tie-clause probabilities. CMm5 additionally needs the isomorph graph,
closures, noncommutation and triangles, which Y(bin,depth) does not identify.
Those graph-clause forecasts are explicitly NOT_IDENTIFIABLE, not set to zero
or inferred from measured packets; observed CMm5 is report-only. This logical
limitation does not alter the requested S2/LATE5 transfer criterion.

Labels: controls/build/power have precedence. Then required-machine held-out
fractions: both >=.75 and all anchors pass => KERNEL_TRANSFERS; either required
machine qualifies or pooled fraction>=.50 => KERNEL_PARTIAL; otherwise
KERNEL_TEXT_DEPENDENT. No weight, recovery-gate, exclusion or cipher SIGNAL.
Sixteen balanced packets per executed main/pilot cell are independently counted;
one entire machine kernel is rebuilt from saved rows by a separate implementation.
Same author, shared framing/serialization, independent counter logic disclosed.

Clock checked and checkpointed before/after every stage. Reserve 30 minutes for
recount, ledger, map tests, artifact budget, commit/rebase/push. Missing public
native code is compiled locally; saved text plans may be read from lane2 only.
Exact command: OPENBLAS_NUM_THREADS=1 python -B results/yield_kernel_20261102/study895.py
