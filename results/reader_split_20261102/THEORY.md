# Bank and frame reference prices

N=83, A=27 or30, and R is an A-subset. Under uniform S in S_N, forbidding all directed edges R→R has probability

```
((N-A)!)² / (N! (N-2A)!).
```

This counts the injective images of R in its complement, times arbitrary completion. A uniform permutation is a single N-cycle with probability (N-1)!/N!=1/N.

Conditional on a single cycle, the probability a uniform A-subset has no adjacent cycle vertices is

```
[N/(N-A)] * choose(N-A,A) / choose(N,A).
```

The cyclic independent-set count follows from choosing A cyclic gaps of at least2, distributing N-2A surplus, and dividing the rooted count by A. Multiplying this probability by1/N gives the joint cycle-plus-bank event under uniform S with an independent uniform bank. Bank/frame events are dependent; their unconditioned bit prices must not simply be added.

For each *fixed* historical K0 S, the B1F0 sampler counts independent subsets exactly using integer DP over its canonical disjoint cycles, excludes one-cycles, and samples by exact completion counts. It never redraws S. The conditional bank price is log2(choose(83,A)/count_S(A)); the full law-key census retains every price. Tiny exhaustive permutations validate the count and legal draws.

Historical F0 is actual TC109 (two-class shuffles plus sparse cross swaps), as required for the870 anchor. Its distribution is not uniform on83!, despite the task's informal "uniform-shuffle" description. Uniform83! prices above are explicitly reference-prior prices, not a claim about TC109, finite PRNG seed images, or recovered bits.

Every83-cycle is conjugate to +1. Once site labels are unknown, writing +1 chooses coordinates and adds no additional event price. Requiring a single cycle rather than allowing arbitrary cycle decomposition remains a6.375039-bit event under uniform83!. Rooted supports and ordered rotating banks still need their stated conventions; this equivalence does not make all reader laws identical.

At delay0,740's pending queue remains empty forever. Its shift, sum(a+1 over pending nonnegative letters), is identically0. Thus requesting rotating names at delay0 cannot test naming. DELAY0.json checks the actual870 key and740 codec against fixed names and a separate inverse decoder on1027 positions per alphabet.
