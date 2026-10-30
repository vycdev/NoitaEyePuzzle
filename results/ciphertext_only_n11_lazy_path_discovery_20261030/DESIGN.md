# Step517: lazy inverse-card paths, synthetic inputs only

## Owned paths and input allowlist

Writes are confined to this result directory and its ignored generated subtree,
the requested note, lane1 IDEAS/README/research-map outputs, and incoming pending
handoffs. Historical476/463/425/349 modules, pins, tiny outputs and named reference
files are read-only. The only other-clone read is the exact archived349 binary
named in476's SOURCE_MANIFEST. Step507's independent catalogue directory is not
read, written, searched or awaited. No Eye, private fixture or historical Eye
answer is an input. Eight exposed development inputs are regenerated; evaluator
answers stay in a separate generated/evaluator directory and are not imported by
the solver. This is an exposed synthetic study, not a claim of technical blinding.
One computational worker, OR-Tools num_search_workers=1 and numerical threads1.
The sandbox denies os.nice(5); ENVIRONMENT.json records this restriction.

## Exact physical equations without a deck tableau

Use exactly476's unknown permutation S, distinct readers R, finite legal
m-transposition permutations T_j and effective actions U_j[x]=S[T_j[x]].
The full condition U_j[R_k] != R_j holds for EVERY j,k, including letters
unused by the candidate and the last unobserved update. Region F and recipes
are existentially eliminated only during discovery, exactly as in476; all
admitted regions and recipes have positive prior. witness() restores a legal
region and recipe; exact masses integrate all such choices, not that witness.

Let D_t be the physical card-at-site permutation after t updates since a body
reset. D_0[x]=x and D_(t+1)[x]=D_t[U_(p_t)[x]]. For a card c, define its position
X_(c,0)=c and X_(c,t+1)=U_(p_t)^(-1)[X_(c,t)]. A read at time t is precisely
X_(ct_t,t)=R[p_t]. Thus this path is the preimage of the card under the composed
pull actions, equivalently the inverse-card position under the composed deck.
The code enforces each edge by

    idx = n*p_t + X_(c,t+1)
    Uflat[idx] = X_(c,t)

using one index variable, one position variable, a linear equality and Element.
U is a permutation, so these equations determine a unique position; they need
no inverse-action table and no per-step deck or selected-transition array.
Paths for the same (body, card) reuse all prefix edges. No paths are allocated
for cards never emitted, or after that card's latest constrained read.

## Lazy refinement and completeness

Initially constrain all reads in columns0..6 (or the entire shorter body).
The remaining reads are omitted, forming a relaxation. A satisfying candidate
has legal S,R,T, a canonical source-supported plaintext and partial card paths.
Replay its entire plaintext using independent scatter physics. If any body
fails, add a path and endpoint constraint for its earliest failing read (one
per failing body). A previously enforced read cannot fail; assert this. Each
such addition strictly grows the finite set of enforced emission positions,
and removes the current invalid candidate without removing ANY valid physical
witness. Do not block invalid plaintexts: another key could witness that class.

Accept ONLY after all nine bodies physically replay to exactly the ciphertext,
and the frozen encode/decode implementation and unchanged Fraction source
function agree. Then block the full restricted-growth canonical plaintext
using476's unchanged block_class(), excluding all key/source factorizations of
precisely that class. No raw key or approximate trajectory is blocked.

Soundness follows directly from independent complete physical replay, legal
key checks and positive unchanged Fraction likelihood for every accepted class.
For completeness, any positive-source physical class has476's legal canonical
key/source representative. Its uniquely determined card positions satisfy every
path that can ever be added. Thus no refinement removes that representative,
and no class block removes a distinct class. INFEASIBLE for the current
relaxation after accepted-class blocks proves no unreported legal class exists.
There are finitely many reads and canonical texts; with unbounded search the
algorithm eventually either refines, accepts a new class or proves completion.
Timed UNKNOWN is never a completeness claim. CP-SAT INFEASIBLE is the completion
standard inherited from476, not an independently checked UNSAT certificate.

## Unchanged source support, gauge and probability

The source() method, restricted-growth inequalities, witness() and class blocker
are the actual read-only476 implementations (the growth inequalities are copied
identically). The original source-support proof in476/DESIGN.md therefore
applies: minimum-length motif witnesses describe exactly the union of positive
full-mixture support; the probability itself still sums ALL original motif
lengths and geometries using the unchanged Fraction function. Alphabet orbits
have one restricted-growth plaintext. No new site or reader ordering is imposed
in discovery. The factorized key prior and source prior are unchanged.

Exact class-fibre integration uses476's read-only mass476.fibre with only its
Encoding binding replaced by FibreEncoding. This eagerly adds every observed
card path, without a deck tableau. At fixed text and key all path variables,
indices, growth maxima, T-to-U variables and legality lookups are deterministic.
Source auxiliaries are absent. Therefore all-solutions enumeration has exactly
the same effective-key multiplicity as476; unused reader ordering is unchanged.
Its analytic Fraction sum over every F and recipe with the complete no-double
normalizers is unchanged. Tiny tests independently reconstruct all key masses
and source-weighted posteriors from the frozen v4 full-base enumerator.
A full posterior requires BOTH complete discovery and complete fibre sums;
otherwise a completed-fibre discovered-subset posterior is labeled as such.
No approximate fibre mass substitutes for incomplete integration.

## Design choice and budgets

Use one arm: inverse-card CEGAR. Action-first enumeration is not added: each
U-class choice still has unknown readers and source, while separate complete
action enumeration can recreate the same large key-space bottleneck. This
argument chooses an implementation, not a hardness result.
Initial and final unexpanded variables, constraint kinds, refined reads, native
conflicts/branches/propagations and all solver calls are recorded. Compare to476's
13,684 variables,14,896 constraints and13,026 Element constraints per N11 packet.
The 60s pilot native budget is the SUM of solver wall times across refinement
and class-block restarts, including presolve. Its whole pipeline is capped at76s,
exactly476's fixed cap. Development uses four60s seeds, a shared60s exact-fibre
allocation and the fixed376s whole cap. Construction, export, refinement,
replay, Fraction scoring and process startup count against whole-pipeline caps.
Any cap is unfinished, never proof of an empty posterior. Frozen protocol rules
select development/rung release. One optional300s probe is descriptive post-seal
and cannot change the binding verdict or release further stages.
