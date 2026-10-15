# Arbitrary initial book, letter-controlled prefix reversal

Status: completed NOTHING for paired cribs/uncribbed text at10:43:06UTC.
One1.609s actual run, no cap.36 single partial maps of the supplied10-character
G20 title KIRJOKARVA remain UNCLEAR, with74 cards unbound and0 uncribbed letters.
Every paired opportunity has a prior single obstruction. Original preflight:
Tier1 implementation starts10:38UTC; about-hour budget ends11:38UTC.
Actual enumeration has a300-second cap, not renewed after an outcome.
October15,2026. Candidate next Tier1 screen32 after31, within the renewed window
ending October17 05:46:59UTC. Start an about-hour budget only when implemented.
Root owns the prospective script/results; the helper is read-only, owns nothing.

Hypothesis: one arbitrary common83-label initial book B, with a small ordered
alphabet EN27/FI30/EN31/FI34, selects j=(letter_index+v) mod83, emits D[j], then
reverses D[0:j+1]. One shared v/book across messages. c0 metadata/c1 text,
header15 carry, common reset. Exactly declare memberships/case rules; no P83
catalog or invented letter order. The offset is the only enumerated rank-key
parameter; initial book entries are derived only where cribs force them.

Coverage check:26 used this reversal with B[i]=i+rho, leaving arbitrary books
open.20 allowed arbitrary B but used inverse-J. The older prefix-action map
children add a right rotation; older pure-prefix literal tests used complete
P82/P83 books. Neither is this arbitrary-book direct-propagation model. The
hidden-coordinate cyclic rotation proposal was rejected as a duplicate of13.
No general reversal-model impossibility was found or claimed.

Safe prechecks: reversal never accesses a card beyond its largest selected
rank. Since all83 labels are observed, rank82 must be available and actually
used somewhere. For a sizeN consecutive small alphabet, only the N offsets
v=83-N..82 make82 available. This does not force its letter into the short crib.
Rank0 emits the previous output after the first event and then does nothing;
reject its actual later use, not an unused zero-cut letter. Reversal is an
involution: a run AAA must give ABA; literal position compilation also checks
longer cancellation identities without extra assumptions.

Implementation preflight correction before actual input use: mere availability
of rank82 is insufficient. Compute the orbit of initial position0 under every
available prefix reversal j: i maps to j-i if i<=j, otherwise i is fixed. Every
emitted initial slot lies in that orbit since j=T_j(0). An orbit smaller than83
cannot emit all83 labels for any initial book. With these four dense orders,
the surviving offsets are83-N..81; v82 has only2*(N-1) reachable slots. Keep the
full332 offset/orbit table. An unused zero-cut letter remains allowed.

The first public fixture wrongly expected v82 random text to identify all cards;
it failed before actual mode. v81 has a full orbit but2,000 random symbols still
left some cards unvisited. The final public controls use an explicit known
82/81-reversal coverage word, then random text/tail. This validates propagation,
not unknown-key recovery or actual short-crib identifiability. No actual run,
Eye fit or source-dependent setting change preceded these preparation repairs.

Compile a permutation of initial slots S, initially identity. Each supplied
letter fixes j, binds B[S[j]] to its observed ciphertext card, checks the reverse
binding for injectivity, then reverses S[0:j+1]. Apply every member of the24/20
shared-opening groups without counting duplicated prefixes as new evidence.
Merge group maps only under the same inventory/v, retaining both-direction
consistency. Do not assign free B slots or branch over them. Deterministically
read a message only while the current observed card has a bound initial slot;
locate it in S, identify its rank/letter and update. Stop at the first unresolved
card, preserving the unread tail. No gap joining or unknown-key optimizer.

At most44 initial slots can be bound by24/20 supplied characters, so at least39
remain unidentified. A compatible partial book is not a recovered key. Any
uncribbed output needs literal replay with those bindings and genuine reading;
no arbitrary filling or complete-decoder credit. Substantive reproducible text
would be a lead, followed by the retained Tier2 rules. No output is predicted
merely because the model has enough freedom.

Prospective exact computational allowlist:
- data/derived/messages.json (existing pinned public canonical input).
- results/grimm_small_cribs_20261012/COMPACT_PREFIXES.json and ALPHABETS.json
  (312 existing source hypotheses; four small memberships, no raw book scan).
- scripts/tier1_insertion_crib_projection.py (existing pins/geometry helpers only,
  if needed; no actual run or old solver).
- notes/IDEAS.md, data/research-map.json, notes/PREFIX_REVERSAL_SMALL_PLAN_20261015.md,
  notes/ARBITRARY_INVERSE_DECK_PLAN_20261015.md and
  notes/SMALL_DECK_PHASE_SUMMARY.md (coverage metadata).

Public literal controls must test slot-map binding, inverse consistency, merges,
involution/zero cut, endpoint capacity, exact tail reading and the first unknown
stop. These are propagation controls, not fresh fitted-key gate credit. No
freeze/reviewer/map node for Tier1; no web/download/private fixture/external post.
