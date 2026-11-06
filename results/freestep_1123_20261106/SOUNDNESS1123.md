# Symbolic census soundness (before controls)

The framed puzzle has n=83 sites, A=27 distinct nonzero steps, a common reset q,
and one full glyph bijection. Source clocks advance by D[a] before emission.
The inherited public body charts begin at clock49. No passage equations enter.

CP-SAT assigns inverse glyph coordinates X, q, and all ordered D entries jointly.
Each unique directed edge uses its actual source and target chart contexts.
Its modular coordinate difference must equal one D entry. Reset edges use q.
AllDifferent(X) enforces the naming bijection; AllDifferent(D) makes every edge
symbol unique. Thus any solution decodes uniquely and reencryption is exact.
Conversely every legal key satisfies these equations. Repeated identical edges
can be deduplicated because their equations are identical. Auxiliary element
indices are functionally determined by distinct D, but enumeration explicitly
blocks (X,q,D), so auxiliary variables cannot inflate counts. Only final UNSAT
with every preceding key blocked completes a census. A cap is always UNKNOWN.
No language score constrains this key set.

R0 is the1117ordered codebook. R1 is the full1121ADD list (56 entries). R2 is
all4592AFFINE entries. The literal1121BANK list contains65536ordered codebooks
but is not a superset of R2. To meet the requested nesting, R3 is its union
with R2 (70127 entries at full size), disclosed before controls and pilots.
R4 permits every ordered distinct nonzero codebook, quotienting exactly the
free action of source-symbol permutations by sorting D. Every orbit has A!
elements. q and naming are never quotiented, nor are coordinate transformations:
public nonlinear charts generally break those symmetries. Reduced exhaustive
checks compare full key/text sets, with R4 independently lifted by all A!
source relabellings. No claim of named-text recovery follows from a quotient.
R4 substitution selection remains a separate finite-budget recovery stage.

The1081two-position certificate concerns a *specified parent plaintext*: the
same directed glyph edge in the same chart contexts must name the same source
symbol. Different prescribed ranks at those positions refute that parent for
all memoryless injective codebooks. Ciphertext alone prescribes no ranks, so
this is not a universal empty-ciphertext certificate and is not used as one.

Every UNSAT later used for a verdict requires independent Z3 confirmation.
That encoding uses forward chart implications and an OR of modular step
equalities, rather than CP inverse Element constraints. Core certificates also
need a legal literal witness after each single-fact deletion. If either solver
caps, no certified exclusion or core is claimed. Independent exhaustive reduced
enumeration and literal full-key walks are required controls. FAILED_CONTROL
stops scientific stages; implementation repairs must be recorded.

## Post-stop implementation audit

The pre-control text above describes the intended explicit key-nogood census.
The implementation was changed during development to a CP-SAT all-solution
callback with key deduplication. That is exact finite enumeration when the
solver exhausts, but differs from the task's requested explicit key-nogood
implementation. The original soundness paragraph was not updated before the
controls. This is another unmet requirement; no pilot/Eye verdict relies on it.
A future continuation must implement explicit key-nogood exhaustion and update
the prospective soundness document before fresh controls.
