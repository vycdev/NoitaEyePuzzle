# Unknown-text fixed-insertion rank support: design and recovery gate

## Scope

This is a content-independent analysis of the fixed-depth insertion model and
the affine repeated-output ranks in `fixed_insertion_design_v1`'s theorem. It
uses no Eye sequence, source text, or source book. Positions are zero-based;
there are 83 labels and 82 nonpivot side bits. A fixed alphabet is represented
only by an unknown injective map into at most `m` ranks. No language model or
text likelihood is part of the proposed gate.

## What rank-support minimization says

For a chosen fixed side vector `L` (with `sum(L)=k`), compute the theorem's
integer rank at each repeat event. Let `E` include both (a) repeated
nonpivot-label outputs, covered by the affine theorem, and (b) repeated pivot
outputs, each of which has rank `k`. Define

```text
Q(L) = {rank_L(e) : e in E}
q*   = min_{L in {0,1}^82} |Q(L)|, subject to sum(L)=k.
```

If depth/reset are not known, minimize over all `k` as well. This is an exact,
finite, content-independent statistic. A candidate with `q*>m` excludes the
model with an alphabet of at most `m` ranks, provided the event stream and
reset segmentation are correct. The converse does not recover plaintext or
prove the model: any selected rank can be named by an arbitrary symbol at each
event, and an unused alphabet symbol places no constraint on the stream.

In particular, minimizing support is weaker than fitting a fixed
plaintext-to-rank map. It forgets which events are the same plaintext symbol.
It also forgets first occurrences, whose rank depends on initial within-side
order. Repeated cipher label does not imply repeated plaintext symbol: its
current position can change. Therefore neither grouping by cipher label nor
the support objective may silently impose that equality.

## Exact algebraic formulation and bounds

For each repeated nonpivot event `e`, write its integer affine rank as
`a_e + b_e·L`; include `k=ΣL` for pivot repeats. A proposed palette `T` is
feasible precisely when every event rank belongs to `T`, all ranks are in
`[0,82]`, and the bits are binary. Thus the question `q* <= m` is the finite
constraint problem

```text
choose L_s ∈ {0,1}; k = Σ_s L_s (or fixed k);
choose T ⊆ {0,…,82}, |T| ≤ m;
for each e: a_e + b_e·L ∈ T (pivot event: ΣL ∈ T).
```

This gives an exact SAT/SMT/CP-SAT or branch-and-bound encoding, with
indicator variables selecting one rank in `T` per event. It is not an
unbounded stochastic objective. A rigorous negative result needs an
exhaustive proof/certificate for all `L,T`; a timeout, node cap, or heuristic
minimum is `UNKNOWN`, never exclusion. A positive support witness proves only
that the repeat ranks fit a palette, not a fixed plaintext decoder.

Useful cheap necessary bounds before exact solving:

* Every pivot repeat contributes `k`, so the palette contains `k` whenever
  there is at least one pivot repeat.
* For a candidate depth, each event's coefficient interval gives a safe rank
  interval; discard rank/palette choices outside `[0,82]` immediately.
* If any two affine event expressions are forced unequal under the fixed
  cardinality `ΣL=k`, their ranks require distinct palette members. A sound
  lower bound can be obtained from a clique in the graph whose edges are
  event-pairs proven unequal by exact 0/1 optimization. A heuristic sampled
  inequality is not a proof.
* Apply the affine equalities from known plaintext only when plaintext is
  actually supplied. They produce the homogeneous `D x=0` gate described in
  the theorem; they are unavailable in this unknown-text problem.

The support problem is combinatorial because each event's membership in an
unknown palette is disjunctive. The affine theorem still helps: it provides
exact linear integer expressions for each rank and allows modular/equality
propagation. It does not make the minimum palette objective a linear solve.

### Exact pairwise inequality graph

In centered coordinates each repeat rank is `41 + (b_e·x)/2`, with
`x_s∈{−1,+1}`. Two events can ever share a rank only if
`(b_i−b_j)·x=0` for some sign vector. For integer vector `d=b_i−b_j`, this is
exactly a signed partition of its absolute coefficients. It is feasible iff
`sum(abs(d))` is even and a subset of `abs(d)` sums to half that total. This
subset-sum test is exact; if it fails, add edge `(i,j)` to a graph of
necessarily distinct ranks. Every clique of size `h` proves alphabet support
at least `h` for every side assignment. A maximum clique is a lower bound;
graph coloring is only an upper bound on this graph relaxation. Neither
recovers side bits or a key. This bound is content-free and does not require
uniqueness of the minimizing side assignment.

I checked the exact pair test by enumerating all 16 side-bit vectors on two
generated `N=5` ciphertext controls. For `[0,1,0,2,0,1,0]`, the affine event
set had four events, the forced-inequality graph had one edge, and its clique
lower bound 2 equaled the exhaustive minimum palette size 2. For
`[0,2,1,0,2,0,1,2,0]`, six events gave three forced edges, clique lower bound
2, and exhaustive minimum palette size 2. These checks establish agreement
with exhaustive sign enumeration, not useful strength at `N=83` or cipher
recovery. At full size, publish each edge's coefficient vector and
subset-sum impossibility, plus the clique vertex list, for independent audit.

## Identifiability and mirror

The output rank support alone identifies side bits only if exhaustive
optimization has a unique minimizing side vector, modulo the unavoidable
global mirror, and if the minimum is stable under every allowed reset
segmentation. Even that recovers an unlabeled rank palette, not character
identities or first-occurrence ordering. A decoder additionally needs a
plaintext-to-rank witness and initial-deck witness followed by literal replay.

The theorem's symmetry is exact: `x=2L−1` maps to `−x`, `k` maps to `82−k`,
and every rank `r` maps to `82−r`. Therefore ciphertext-only methods based on
these rank equations cannot choose an orientation. An asymmetric external
anchor is needed to choose between a deck and its reversal. For a center depth
`k=41`, the depth is unchanged but ranks still complement, so the ambiguity
does not disappear.

## Reset, first-occurrence, and unknown-alphabet pitfalls

The theorem assumes one persistent side assignment within a fixed insertion
process. A reset starts a new evolving permutation and must also reset the
last-output chronology and owner routing; concatenating reset segments as one
history fabricates affine coefficients. If reset locations are unknown, they
are additional discrete hypotheses and must be enumerated or represented in
the exact model. A different reset policy can change the optimum.

First occurrences have no theorem rank because the relative order of
never-emitted labels is initial-state information. Do not put those events in
`Q(L)`. Conversely, do not claim the repeat rank palette is a complete
alphabet bound on all plaintext unless first-occurrence ranks have also been
constrained by a concrete initial deck/key witness.

Unknown `k` is not a free independent variable: it is the Hamming weight of
the 82 side bits. Enumerating `k` separately while allowing arbitrary weight
creates invalid controls. The permitted alphabet size must be an upper bound
`m`, not an assumption that the observed repeat support equals `m`; a message
may fail to use some symbols, and its repeat events may use only a subset.

## Finite synthetic control menu (specification)

Controls are generated from the mechanism alone with a seeded PRNG, a shuffled
83-label initial deck, a sparse injective rank key, and an ordinary generated
symbol stream. The plaintext generator is intentionally non-linguistic. The
runner should save the seed, `k`, initial deck, key ranks, symbol stream,
ciphertext, reset markers, event count, and repeat-rank support. It must first
verify literal encryption and the affine ranks against the literal evolving
permutation. The three full-size positive cases are:

| case | N | alphabet support | depth | purpose |
|---|---:|---:|---|---|
| sparse_26 | 83 | 26 ranks | seeded interior | stated-size sparse alphabet |
| sparse_20 | 83 | 20 ranks | seeded interior | tighter support bound |
| sparse_30 | 83 | 30 ranks | seeded interior | looser support bound |

Each case should include two independent bodies under a declared common-reset
or continuous-state policy, with enough generated events to exercise many
returns. These cases demonstrate construction and oracle agreement only; they
do not promise recovery. Add small exhaustive controls for `N=5,7` where every
side vector and palette is enumerable, including: (i) a stream where the true
side vector is the unique minimum modulo mirror, and (ii) a counterexample
where a false side vector has equal or smaller support. This distinction is
required before any full-size optimizer is proposed. A separate control with
two reset segments verifies that concatenated chronology is rejected.

## Full-size recovery gate before any Eye use

1. Freeze the event extraction, reset policy, and integer affine forms. Check
   them against literal full-deck ranks on generated controls.
2. Run an exact solver over all side bits and palette membership, for every
   allowed `k` and reset hypothesis. Return `UNKNOWN` on any incomplete branch.
3. Establish the optimum and enumerate every minimizing side vector. Require
   exactly one mirror pair; otherwise report non-identifiable.
4. To claim a cipher recovery, produce an injective fixed key, initial deck,
   and complete rank assignment, then re-encrypt every event literally.
   Report the mirror pair unless an independent orientation anchor selects
   one.
5. Keep all source text, menus, exclusive-started markers, and real Eye data
   outside this design/control stage. Synthetic controls cannot establish
   provenance or validate source-candidate language.

Until stages 1–4 have executable, finite completion semantics and a synthetic
false-minimum distinction, rank-support minimization is a necessary-bound
research direction, not a recovery result.
