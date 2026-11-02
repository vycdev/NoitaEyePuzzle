# Step905: text-free reader key filter (derivation before plants)

Scope: committed I_ARC = codec878.make_key / encode(False), and K_N1 / W_N1
= laws879.tape(F=1,K/W), configure(delay=3,window=3,form=0), as bound by
runtime895. N=83, A=27 or30. S(p)=p+1 mod N; each body resets the same
deck, empty history and three empty delayed actions. The bank is a cyclically
ordered independent A-subset of C_N, with A choices of naming origin. Labels
are an arbitrary bijection of N faces to initial physical sites. Counts are
nominal legal parameter counts, not entropy estimates for a finite PRNG.

## Exact consequences and the counted relaxation

Let L(c) be face c's initial physical site, R the unordered bank, and U_a the
gather permutation for letter a. At emission t the physical reader names are
R[(a_t + sum_{j=1..3,t>=j}(a_(t-j)+1)) mod A]. Naming is a bijection for every
history. The gather state is D_(t+1)(p)=D_t(U_due(p)), using S while t<3,
then U_(a_(t-3)). These equations characterize every emission but their later
composition needs unknown action rows and unknown letters. They are not
constraints solely on (L,R,origin) unless these latent quantities are projected
out. This study does not pretend to count that much harder full projection.

For t=0,1,2,3, D_t(p)=D_0(p+t), so necessarily L(c_(b,t))-t is in R.
No text or language is needed. K_N1 and W_N1 have a guard: a would-be repeated
face is redirected to the first nonbank site. During these four emissions the
previous face moves from R to R-1, disjoint from R because the bank is
independent; the guard is therefore inactive. This membership constraint is
sound for both guarded machines. It is not valid to apply it unchanged later.

I_ARC's row swaps are wholly within R and its complement before S. Thus
U_a(R)=S(R) for every a, and D_4(R)=D_0(R+4): membership also holds at t=4.
The analogous claim fails for K_N1/W_N1 because their eight-transposition
supports and cross-region swaps do not universally preserve R. This extra
I_ARC emission is included in the counter. No new frame/delay menu is selected.

All machines emit no adjacent doubles. I_ARC follows from independent R and
U_a(R)=S(R); W_N1 follows from U_a(R) disjoint from R; K_N1 uses its guard
when required. These are ciphertext-only consistency checks, with zero key
bits on the matched no-double null. Invalid faces or body lengths also reject.

Shared plaintext openings imply equal ciphertext through each opening: same
reset/history and same current letter give the same read. The first differing
letter at the fork gives different ciphertext because the effective read map,
including the guard redirection, is injective. We check all supplied opening
equalities and the fork inequalities. The common state premises need the
supplied opening framing, not any guessed letter. Repeated inputs after an
unshared history do not imply equal outputs. The complete REAL plan's extra
latent text equalities do not imply output equalities at unequal states and
are not silently used as ciphertext equations.

The counted filter is exactly these body/range/no-double/opening checks and
early membership constraints (five emissions I_ARC, four K_N1/W_N1), plus the
label bijection and independent-bank rule. Every full legal machine key passes
it. A survivor is a prefix-filter key tuple, not a full-key witness for the
remaining ciphertext. This is an upper relaxation of full cipher consistency;
a zero safely excludes the stated machine, while a positive does not prove
the existence of a complete action schedule. No later-action, plaintext or
language search is performed, including on the eyes.

Shared openings reduce independent face constraints sharply: repeated copies
of an early emission count once, not once per body. For a face c, retain the
bit mask T(c) of early times at which it occurs. Its domain is the intersection
of R+t over t in T(c). An adjacent pair in T(c) makes the domain empty. Equal
faces at distance two, three or four constrain bank gaps; unequal faces must
have different initial sites. Later occurrences add no constraint in this
relaxation. This is an explicit limit, not a vacuity proof for either family.

Origin is never tested by membership. Rotating the bank's naming origin
changes the unnamed early letters but none of the supplied equality premises;
all A origins survive for every admitted (R,L). Its removed bits are exactly 0.

## Counting and certified bounds

For k=4 or5, classify sites s by the k-bit word M(s) whose bit t is
1 iff s-t is in R. For each face require T(c) subset M(s). For each bank,
count injective assignments of the observed m faces, then multiply by (N-m)!
for all unused labels and A for origin. Banks are counted uniformly, not
weighted by how many ordered gap descriptions they have.

Enumerate cyclic bank gaps g>=2, sum g=N. For k=4, type multiplicities depend
on x=#gaps2 and y=#gaps3. For k=5 add z=#gaps4 and w=#adjacent cyclic gap2
pairs. The implementation enumerates these statistics by exact multinomial,
weak-composition and cyclic binary-run counts. For x>0, B=A-x>0, and
k_runs=x-w, the number of indexed gap2/non2 strings is
A/k_runs*C(x-1,k_runs-1)*C(B-1,k_runs-1). Fill the non2 slots with y gaps3,
z gaps4 and r gaps>=5 in B!/(y!z!r!) ways, then distribute the remaining
sum by C(excess+r-1,r-1). Multiply indexed gap counts by N/A to count banks.
x=0 uses the ordinary indexed multinomial. Zero r needs zero excess.

The five-bit nonzero type counts are n21=w, n5=n20=x-w, n10=x,
n9=n18=y, n17=z, n1=n16=A-x-y-z, n2=n8=A-x-y,
n4=A-2x+w; n0=N-5A+3x+2y+z. Four-bit types are the exact marginal.
Enumerated bank totals must equal N/(N-A)*C(N-A,A).

For m<=10, exact injective counts use partition-lattice inclusion/exclusion:
each block B has weight (-1)^(|B|-1)(|B|-1)! times the number of sites
whose word contains union_(c in B)T(c). A pivot-subset recurrence sums every
partition once. Signed 128-bit intermediate capacity is proved by the bound
Bell(10)*9!*83^10 < 2^127. Python integers aggregate banks and completions.
This covers all Eye-framed cases without enumerating label permutations.

For larger free-framing packets, exact matching/flow establishes which bank
types have any assignment. A certified upper assignment count multiplies
falling(domain_size(T), number_of_faces_with_T) over face types, ignoring only
cross-type collisions. A certified lower count reserves sites of exact type T
for those faces, multiplying falling(n_T, number_with_T). If this is zero but
matching exists, at least product_T(number_with_T!) assignments exist by
permuting same-type faces in any one matching. Bounds are aggregated as exact
integers; no Monte Carlo model count, floating threshold or heuristic zero.
Free-framing bit results are intervals and not described as exact estimates.

We split removed bits by chain rule: bank bits=log2(B_all/B_nonempty), origin
bits=0, and label bits=total removed minus bank bits. Label bits are therefore
conditional on the surviving-bank projection, not an independent marginal
label information estimate. The full baseline is N!*B_all*A.

## Frozen rules and inputs

Stages0-4 are synthetic only. Framing excludes c0, resets before c1, and uses
the named order east1,west1,east2,west2,east3,west3,east4,west4,east5, with
the frozen nine lengths. This is the committed881 common-reset body framing,
confirmed from historical loader code without reading its actual input.
Stage5 may read only committed data/derived/messages.json once,
run each (machine,A) count once, save numeric
counts, and never emit a mapping, text, score, rank or language-model result.
Power: at least 5% of the 64 matched Eye-framed pilot nulls must have zero
survivors for exclusion to be reachable. Otherwise stage5 is report-only.
Main:256 plants per machine/alphabet,256 Eye-framed nulls shared across
machines/alphabets. Grade Eye-framed median >=20 BITS_REMOVED, (0,20)
FILTER_WEAK, exactly0 FILTER_VACUOUS; every required soundness cell is64/64.
W_N1 is cheap and report-only. Capped computation is never a zero.

Read allowlist: this task's files; AGENTS.md; notes/IDEAS.md and exact pending
handoffs; named 884/888/890/895/898 context files; committed codec878.py,
laws879.py,native879.cpp,decoder879.py; public generated/books.json under
eye_map_source_20261030; REAL_i.json plans and source_native878.cpp/sb878.py
from the explicitly named881/878 source paths, with lane2 read-only fallback;
map/build/check scripts; and stage5's sole actual input above. No scratch,
private fixture, historical Eye answer, game/save/login, contact/post,
system/power/event logs, unrelated processes or other-clone writes.

Operational repairs before data: the shell has no `python` alias, so use
/Users/vycdev/eyeloop/venv/bin/python. Boost headers are absent; the exact
small-framing inner counter uses bounded signed128 integers, not an install.
Initial filename-only `rg --files results` discovery exceeded the exact-path
rule; no private/historical-answer content was opened or hashed. All later
discovery is exact-directory/path allowlisted. No scientific result predates
this derivation or follows from that filename discovery.
