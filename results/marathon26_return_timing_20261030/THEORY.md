# Fixed-action hazard theory, step437

Let D map sites to labels, U_a=S T_a, and r_a be the fixed reader.
An emission is D(r_a), followed by D <- D U_a. On a shared suffix,
E= sigma D implies E U_a= sigma D U_a. Thus sigma=E D^-1 stays fixed,
while P=D^-1 E is updated to U_a^-1 P U_a; its cycle type is fixed.
An equal-token return at a tick occurs exactly when r_a is fixed by P,
equivalently when the emitted label lies in Fix(sigma). Its probability
depends on the distribution of P relative to the read bank and current token,
not merely on the number of fixed points or the conjugacy class.

For a stationary iid letter distribution p(a), let the killed transition
kernel K retain only branches whose current outputs differ. With initial
postfork distribution v and k=1-K1, first-return hazard is
h(l)=v K^(l-1) k / (v K^(l-1)1). The fork-conditioned initial law is generally
not stationary or quasi-stationary. A time-homogeneous killed chain can
have rising, falling or oscillating hazards. The exact finite counterexamples
in THEORY.json refute the proposed non-increasing theorem at N7, N8 and N9,
A3, with stationary iid inputs, legal no-double fixed actions, no merger,
and covariance checked on every branch of all3^8 shared words. Any fixed
action can be written S T_a for an arbitrary fixed S by T_a=S^-1 U_a.
Thus no added queue, clock or nonstationarity is logically necessary.

A precise restricted theorem does hold: if the killed chain starts in a
quasi-stationary law vK=lambda v, then h(l)=1-lambda for every observable l.
Proof: substitute v K^(l-1)=lambda^(l-1)v into the displayed ratio.
Mixtures of geometric survival laws have non-increasing hazards: posterior
weight shifts toward smaller hazards; h(l+1)-h(l)=-Var_l(p)/(1-E_l p).
Neither property follows from stationary letter actions alone.

The smallest useful structural change relative to isotropically averaged
priors is geometric: localize the fixed-point agreement region relative
to a nonuniform read bank, and let the common action transport that region.
Moving the region changes when reader origins enter it while its size fixes
an amplitude parameter. This is an intended timing lever, not a theorem of
independent full-source E8/S2 effects. Fixed right actions preserve the198
label-equivariance criterion exactly and cannot merge unequal decks (271).
Under different future tokens P need not be conjugated by one common U;
source-equality and changing-token effects must be measured separately.
Spatial translation can be a gauge if the read bank is translated too;
our proposed offset translates only action geometry with the reader held fixed.

No positive empirical floor bound follows from covariance. Triangle maps
compose consistently only on the actual shared overlap, and distinct support
may remain inadequate as in380. Main-run floors remain empirical outcomes.
