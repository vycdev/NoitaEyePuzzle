# Direct CNF equivalence

The post hoc Stage 2 candidate replaces `CpModel` with an owned finite-relation
builder and emits one-hot CNF directly from its Python records. It reuses the
hash-pinned 517/476 model-building operations and 555 CNF relation expansion;
there is no OR-Tools model, protobuf serialization or CP solver in this path.
Each integer variable has exactly one literal for each member of its closed
integer domain. A singleton is the true literal. A linear record moves the
expression offset to its integer domain. Equality, inequality, strict and weak
bounds are exact integer comparisons. Maximum records enforce their full finite
truth table. Elements condition equality of their selected entry and target on
the index literal. All-different forbids equal values pairwise. A positive table
has one selector per allowed row plus value support; a negative table forbids
exactly its listed tuples. A constraint guard prepends the negated enforcement
literals. Thus every record has precisely the same finite satisfying assignments
as its corresponding OR-Tools constraint, with auxiliaries existentially hidden.

The same ordered variable and record creation, variable domains, allowed recipes,
source support, restricted-growth first-appearance naming, R0 pin and ordering of
the unused reader suffix are retained. The read horizon is the unchanged
min(2N+1, body length). A physical failure adds the same earliest violated read
per body and never excludes a legal key. A block forbids precisely one entire
canonical plaintext. Every accepted witness is unnormalized bijectively and
physically re-encrypted. Therefore legal keys and canonical positive-source
classes coincide; exhaustion is the same incremental UNSAT claim, conditional
on the SAT solver, not an independently verified UNSAT proof certificate.

The implementation check compares initial finite-relation records on all12
tiny packets with the pinned model. Refinements reuse the same pinned path
operations; complete N9 catalogue identity is checked when runs finish. Catalogue
identity includes canonical texts, exact Fraction likelihoods, and completion. Different arbitrary witness
choices and timing metadata do not change catalogue identity. A missing legal
class is an immediate FAILED_CONTROL, with no performance credit.
