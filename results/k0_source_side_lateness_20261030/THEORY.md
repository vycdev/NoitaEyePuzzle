# Source onset and read-path agreement

Let the first unequal input be at d. K0 emits D_t[r_a] and then applies its fixed
keyed pull permutation U_a. The factory guarantees U_a(R) excludes r_a, so its
previous-face guard is inactive for every source. All resets are identical.

For a common run starting at s=d+L0, define F_s={p:D_i,s[p]=D_j,s[p]}.
For a specified common word w, write V_h=U_w0 composed with ... composed with
U_w(h-1). The exact return identity is

`1{C_i,s+h = C_j,s+h} = 1{V_h(r_wh) is in F_s}`.

The common right transport preserves one full face relabelling between the
decks. It does not make that relabelling the identity, and a literal return is
only an observation of a fixed face. No encryption output is needed to compute
this identity, but supplied plaintext/key states contain the answer; it is not
an independent source-only forecast.

For an iid common continuation with probabilities rho_a, put
M[x,p]=sum_a rho_a 1{U_a(p)=x}, f_s[p]=1{p in F_s}, and
rho_R[p]=sum_a rho_a 1{r_a=p}. Then

`R(L | s,F_s,key) = f_s^T M^(L-L0) rho_R`, for L>=L0.

For a final-run onset law Q(s), average this expression over the boundary
agreement vectors conditional on s, and add the pre-run contribution B(L).
The predicted *pooled* E8 is sum_{L=1..8}R(L)/sum_{L=1..32}R(L).
This is a ratio of expectations, not an expectation or median of packet ratios.
Multiple finite common runs require a partition by the current run and a new
boundary state at every intervening difference; Q3, the rate of starts of runs
of at least three common symbols, alone is insufficient. Short common runs and
unequal-input coincidences are retained in B, not silently discarded.

The same-Q finite witness in TOY has one perpetual common run starting at lag1
in both sources. Its legal N5/A2 K0 key is unchanged. Constant and alternating
common words have E8 1/3 and 1/6. Thus no predictor depending only on Q can have
absolute error <=.05 on both. This refutes the unrestricted Q-only premise.

There is no algebraic support penalty from delaying a common run: on a shared
run the partial map is the restriction of a full permutation, and its support
is simply the number of distinct emitted labels. The finite observation window
gets shorter when the run starts later. Our toys measure that finite-length
effect separately from support on a full64-symbol common run. Neither the toy
law nor its Monte Carlo check transfers a numerical bound to production TC8
keys or natural, frequency-conditioned sources.
