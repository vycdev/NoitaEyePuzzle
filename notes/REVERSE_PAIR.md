# Reverse visible-pair feedback reductions

The surviving message-specific reverse pair-table model does not presently
produce a decoder. These probes replace nine arbitrary tables with one shared
table and constrained message keys. They give exact capacity bounds for two
specified forms, without treating matching ciphertext motifs as equal plaintext.

## Data and model

Input is `data/derived/messages.json`, all nine messages. The stored corpus
SHA-256 is recorded in `results/reverse_pair_probe.json`. This work uses the
visible numeric ranks directly; it does not reinterpret the orientation digits
or select a new transcription.

The marker at original position zero is separate. In reverse body traversal,
the last two visible body values are boundary-history seeds. For each original
position `i = 1..len(message)-3`, the feedback context is exactly
`q_i=(c_(i+1), c_(i+2))`. There are 1009 constrained outputs, 842 observed
contexts, and 739 contexts occurring in only one message with one output value.
This leaves eighteen boundary seeds and nine markers outside the plaintext
constraints.

For prime modulus `M` in `{83,101}`, the scalar-key form is

`p_i = s*c_i - b_m - F(q_i) (mod M)`,

where `s` is shared and nonzero, each message has one shift `b_m`, and `F` is
shared. Plaintext ranks must be in the contiguous interval `0..K-1`. This permits
an unknown affine placement of a contiguous plaintext alphabet; it does not
test an arbitrary set of K numeric codes with gaps.

The normalized affine-key form instead permits independent nonzero `s_m`:

`p_i = s_m*c_i - b_m - F(q_i) (mod M)`.

Equivalently, `c_i = a_m*(p_i+b_m+F(q_i))`, with `a_m=s_m^-1`. The same message
scale multiplies plaintext and shared feedback. This is a specified reduction
of the feedback tables, not every possible affine relationship between them.
For example, `c_i=a*p_i+alpha_m*F(q_i)+beta_m`, with feedback scale independent
of plaintext scale, remains untested. No fitted key below is attributed to the
developer or to a header.

## Exact finite results

| Shared F, message-key form | Modulus | Exact minimum K | Last excluded K | First witness |
|---|---:|---:|---:|---|
| Shared inverse scale, message shifts | 83 | 32 | 31 | `s=6`, 1009 outputs |
| Message inverse scales and shifts | 83 | 28 | 27 | 1009 outputs |
| Shared inverse scale, message shifts | 101 | 40 | 39 | `s=28`, 1009 outputs |
| Message inverse scales and shifts | 101 | 32 | 31 | 1009 outputs |

Every smaller K is excluded by monotonicity. The probe checks each K from 27
through the first witness; the K27 exclusions imply all narrower intervals are
excluded. For common inverse scales it checks every nonzero value, with no
sampling. No finite search reached its 100000-node cap. The affine UNSAT node
counts are 749 for mod83/K27, and 41,57,241,2591,10491 for mod101/K27..31.

The saved witnesses contain all 842 observed feedback entries, message keys,
and complete rank streams for the 1009 constrained outputs. They independently
re-encrypt all 4036 outputs across the four witnesses. They are capacity
witnesses, not proposed plaintext. In particular, after the message keys are
fixed, each of 739 singleton contexts can realize *any* rank in `0..K-1` by
choosing its own feedback entry. That is a major remaining degree of freedom.

At the mod83/K28 affine threshold, the fitted `(s_m,b_m)` values are:

| Message | s_m | b_m |
|---|---:|---:|
| east1 | 30 | 36 |
| west1 | 30 | 27 |
| east2 | 30 | 27 |
| west2 | 53 | 31 |
| east3 | 32 | 0 |
| west3 | 6 | 27 |
| east4 | 6 | 27 |
| west4 | 76 | 63 |
| east5 | 6 | 27 |

These are the first deterministic feasible assignment, with one shift fixed
by additive gauge. They have no independent source selection. Their existence
does not identify a cipher operation or meaningful text.

## Finite method and controls

For a fixed inverse scale, each observed `(message,context)` supplies an exact
set of allowed centers:

`A_(m,q) = intersection_(observed c) {s*c-p mod M: p in 0..K-1}`.

The scalar-key solver eliminates `F(q)` and retains the allowed difference
`b_n-b_m` for every pair of messages sharing a context. Intersecting these
differences across contexts yields exact binary constraints. Bitmask
propagation and exhaustive finite search find message shifts; at each complete
assignment the solver explicitly intersects the centers across *all* messages
in each context. This final check handles three-or-more-message constraints
that pairwise consistency alone would miss. One shift per connected component
is fixed to zero solely to remove additive gauge.

The affine solver precomputes the same difference constraints for every pair
of allowed inverse scales. It exhaustively searches the finite `(s_m,b_m)`
domains, with early pruning by these exact binary constraints and the same
complete common-center check. It does not ask an SMT timeout to stand in for
exhaustion.

Controls include nonlinear shared-pair planted positives for *all nine*
messages at both moduli, with 630 constrained outputs each. Both finite solvers
accept them. Forty-eight smaller random instances at moduli 5 and 7 are checked
against an independent explicit enumeration of inverse scales, message shifts,
and each possible `F(q)`. Scalar and affine outcomes agree in every case. A
two-context contradictory-key example produces the exact disjoint key
difference certificate `{1}` versus `{2}` at both real moduli.

## Conditional header actions

The header permutations recorded in `results/headers.json` can define six
ordinary group actions on the visible ranks' lexicographic S6 permutations:
left multiplication, right multiplication, or conjugation, using the header
or its inverse. The probe applies each selected action only to the two visible
feedback-input labels and fits one shared F, with a shared inverse scale and
no message shifts. It exhausts inverse scales and computes the exact minimum
interval covering the outputs for every resulting context.

| Input-label action | Minimum K mod83 | Minimum K mod101 |
|---|---:|---:|
| Left | 40 | 49 |
| Left, inverse header | 37 | 46 |
| Right | 39 | 47 |
| Right, inverse header | 39 | 46 |
| Conjugation | 38 | 47 |
| Conjugation, inverse header | 39 | 47 |

These context maps are injective within each message, but map the83 visible
labels into a subset of the 120 S5 ranks. Thus the state domain grows; they are
not 83-label alphabet permutations. Ciphertext output labels remain unchanged.
The six operations are conditional mathematical choices, not independently
documented developer instructions. The header reconstruction itself has the
previously recorded retrospective-selection limitation. These results exclude
small contiguous alphabets for this particular use of the headers; they do not
exclude every possible header-controlled table, output relabeling, or game
mechanism.

## Narrower F and remaining limits

Shared separable `F(u,v)=U(u)+V(v)` and bilinear
`F(u,v)=k0+k1*u+k2*v+k3*u*v` are subsets of the arbitrary shared pair model.
Consequently, with the normalized affine message keys, their K<=27 mod83 and
K<=31 mod101 cases are excluded by the finite results without any SMT
assumption. Their feasibility at larger K is unresolved here.

An optional isolated Z3 5.1.0 run tried the pair, separable, and bilinear models,
with common or message-specific inverse scales, at K27,29,32,42 and both
moduli with 5000 ms solver timeouts. All 48 real-data trials returned UNKNOWN
by timeout. They are retained
in `results/reverse_pair_solver.json`, apart from the deterministic finite results, and give
no additional negative conclusions. Known-key planted positives did pass the
SMT model/replay check. No dependency is needed for the finite probe.

Reproduce deterministic finite work with:

```text
python scripts/reverse_pair_probe.py
```

The deterministic finite output does not depend on earlier result files or
optional solver observations. Passing an isolated Z3 directory with `--deps`
also runs the optional trials and saves their telemetry separately, with a
machine-read solver version on new runs. The archived original trial objects
omitted the version; their separate record labels5.1.0 as the operator-reported
version. No game process, GUI, Git mutation, external posting, source
manifest modification, or shared test runner modification is used.

The exact reductions close small-alphabet versions of specific reverse pair
forms. The surviving forms still require a source-selected feedback rule and a
rank-to-character mapping before they could be decoders of the Eye Messages.
