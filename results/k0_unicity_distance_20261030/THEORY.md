# Step 388: deterministic decoding and exact support

Let `D` map sites to distinct card faces and let `R_a` be the read site for
input letter `a`. An encryption step emits before applying `D <- D U_a`.

For K0, the necessary and sufficient condition for local unique decoding on
all reachable states is that `a -> D(R_a)` is injective there. Since `D` is a
permutation, this is exactly injectivity of the reader sites. The pinned key
support has ordered distinct readers. Its universal no-double condition is
`U_a(R_b) != R_a` for every `a,b`; hence the emitted face is absent from the
next read bank. The K0 guard is inactive. Given a ciphertext face, find its
unique reader or reject, apply that letter's update, and continue. This
proves at most one plaintext per fixed key, with no search over plaintexts.

LF4 retains the previous three input letters and uses
`h(a) = (sum(history)-a) mod A`. This is a bijection. Before reading, it
temporarily swaps the previous face out of the reader bank with the first
nonreader, if necessary. This gives one common guarded permutation deck `E`,
independent of the candidate current letter. The possible emissions are
`E(R_h(a))`, again an injection. Undo the temporary swap before applying
the persistent `U_a` update. The selected letter updates history uniquely.
The previous face and histories coincide on equal reset prefixes, so this
argument also applies at a shared-prefix fork. It assumes a spare site,
`N>A`, as in the requested cells.

The exact general condition is injectivity of the actual letter-to-emission
map at every reachable decoder state. Distinct readers suffice here because
the guard is common and `h` is bijective; that conclusion cannot be imported
into a reader with a letter-dependent guard or nonbijective `h`. For example,
two equal reader sites already make two different first letters emit the
same face at reset.

## Fork arity is preserved

Identical reset prefixes give identical complete states. At the next input,
distinct letters emit distinct faces for either pinned reader. Therefore the
plaintext and ciphertext longest-common-prefix trees have exactly the same
forks and arities. The published tree has three-child forks at offsets
5, 20 and 24, requiring at least three input letters. Eight assignments of
two letters to three children yield zero pairwise-distinct assignments.
Proportionally rescaling offsets does not create a third input letter.
Contracting coincident fork levels cannot reduce the required maximum arity.
Removing a child or staggering a simultaneous fork changes the tree.

Thus the mandatory A2 framed planted fixture does not exist. Its exact
support on ciphertext packets with this retained tree is zero, despite a
nonempty no-double ciphertext denominator for N5/N6/N7. This is a failed
experimental-domain control, not a mismatch between the two implemented
deciders. The task's all-controls Stage1 gate cannot pass as specified.

## N5 positive key support and physical coordinate gauge

In N5 every even permutation has transposition distance at most four; repeated
swaps pad it to exactly four or eight. The pinned two-reservoir shuffle has
positive support on every permutation. Consequently a pair of complete
actions is legal precisely when both satisfy the universal no-double law
and have the same parity. This is support, not the nonuniform recipe prior.

With two fixed readers, each action has `3*4! = 72` legal permutations,
36 of each parity. There are `2*36^2 = 2,592` action pairs. Initial decks and
ordered readers give `5!*(5)_2*2592 = 6,220,800` complete-action physical
parameter tuples. Simultaneous site-coordinate conjugation has free orbit
size `5!`, giving 51,840 coordinate representatives. We normalize `D=id` and
retain **all** ordered reader pairs. A permutation of named output faces
changes an encryption map; it is not this coordinate gauge.

If the factorization `U_a=S T_a` is retained as a nominal key, each legal
action pair has exactly 60 possible common shuffles `S` of the right parity.
There are then 373,248,000 legal factorized physical parameter tuples.
Neither that multiplicity nor repeated transposition recipes create new
encryption maps. The nominal numbers are:

| Counted objects | Count | Bits |
|---|---:|---:|
| Legal factorized physical tuples `(D,R,S,T0,T1)` | 373,248,000 | 28.475559 |
| Complete-action physical tuples `(D,R,U0,U1)` | 6,220,800 | 22.568669 |
| Complete-action coordinate representatives | 51,840 | 15.661778 |
| Distinct named encryption maps, `K_eff` | 51,600 | 15.655083 |

The final count is an exact input-labelled partition refinement of the
51,840-state transducer, stable after five iterations. It distinguishes
encryption maps on all finite words, and hence on the test lengths. The
additional 240 representatives differ only in behavior invisible to every
input word. The 22,440 *ciphertext future-language* classes used below are
a different quotient and are not `K_eff`.

## Exact union-of-keys support automaton

At any step normalize physical sites by the current deck. A state consists
of the current reader faces `r` and conjugated action permutations `u`.
On input `a` it emits `r_a` and moves to
`r'_b = u_a(r_b)`, `u'_b = u_a u_b u_a^-1`.
Because readers are distinct, it is also a partial deterministic automaton
on ciphertext symbols: emit face `c` only if `c=r_a` for some unique `a`.
All 51,840 states are possible reset keys. Taking their union is an NFA with
every state initial and accepting. Each accepted ciphertext has a single
fixed initial key witness; merging identical future states does not allow
key changes midstream.

First minimize the per-state future ciphertext languages by partition
refinement, yielding 22,440 classes. Then determinize sets of these classes.
Exact simultaneous face-permutation canonicalization merges equivalent
candidate subsets. Every original symbol transition remains in the count,
including its multiplicity when several symbols lead to one canonical set.
Integer dynamic programming therefore counts named ciphertext words exactly.
The denominator is `5*4^(L-1)` for `L>0`. No Monte Carlo estimates, hashes as
equality surrogates, asymptotic counting approximations or language priors
enter the curve. C++ integer counts use 128 bits; all reached L<=24 counts
fit. The last reached layer has 1,193,249 accumulated canonical subsets.

The independent forward oracle instead enumerates all 2,592 fixed-reader
action pairs and binary words through length 12, scatters card positions,
and records restricted-growth equality kernels. It independently generates
every no-double target kernel, checks it against the inverse decider, and
weights an r-class kernel by `(5)_r` to recover named counts. This is 234,046
word-by-word kernel comparisons and 21,228,480 forward scatter ticks.
All length<=10 kernels are positive, agreeing word by word with 379.

The additional corruption audit replays the original 64 length-32 plants
and all 2,048 single-face mutations. It tries original fixed keys using
physical card locations, never conjugating the actions. It independently
agrees with every support verdict, including the 92 mutations still having
a legal free fit. Its 184,545,056 physical character checks are validation
of the same original controls, not fresh research after the framing stop.
