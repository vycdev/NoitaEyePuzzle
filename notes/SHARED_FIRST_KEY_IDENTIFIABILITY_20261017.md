# Original reset-key ambiguity - October 17, 2026

Status: calibration-methodology correction checked by one independent reviewer;
six public counterexamples passed, not fresh recovery credit.
The frozen affine protocol and its four UNKNOWN timeout receipts are unchanged.
No actual Eye input or private planted answer is used in this correction.
Subsequent correction: the post-first replacement below is withdrawn, because
four further public controls show that target can also be ambiguous.
The [current exhaustive-key-set proposal](EXHAUSTIVE_KEY_SET_GATE_PROPOSAL_20261017.md)
was subsequently declined by the user: the original-key gate stays. Neither
replacement is in force.

## Exact ambiguity

Let T_j be the full physical deck permutation for plaintext action j. The
encoder starts each message from the same arbitrary unknown deck D0, applies
an action, and reads position zero. All messages begin with the same unknown
action a. Write D1 = T_a(D0). For any bank action b, set

    D0_b = inverse(T_b)(D1).

Replace only the first plaintext action of every message by b. Its first
state is still D1, so its first output and every later state/output are
identical. This is exact for every suffix, not a numerical collision or an
assumption that equal ciphertext always implies equal plaintext.

The construction applies to the frozen affine model over both fields and to
the selected prefix reversals. For the 101-position model, inverse(T_b)(D1)
still has 83 occupied slots, and the first output is occupied because D1's
top is occupied. All later admissibility checks are unchanged. The original
deck is completely free, so none of these alternatives violates its scope.

Different first actions need not give different decks in every conceivable
bank. Nor must every alternative escape a declared key equivalence. Those
claims require checking. The public affine construction uses distinct
multipliers a_j=j+2 and selectors r_j=j+1, with b_j=-a_j*r_j, for K=27/30.
For j other than zero, inverse(T_j) composed with T_0 has a nonzero translation:
b_j=b_0 would require a_j(a_j-1)=2, whose only field roots are 2 and -1;
the latter is outside this bank. Hence these reset decks cannot be related
by the frozen coordinate scaling that fixes read position zero. Distinct
multipliers also prevent an action renaming from hiding a scaling collision.
The prefix example uses ranks 1..K-1 and 82. The corresponding reset-deck
map sends position zero to rank-1, which is nonzero for every alternative.

In all public examples every bank action appears in a later suffix. Replacing
the first action therefore changes its equality pattern with later text;
global renaming of anonymous plaintext classes cannot undo that difference.
This is a reset/first-symbol ambiguity, not ordinary all-word equivalence of
the original encoders. A three-card illustration is included in the receipt.

## Consequence for the frozen gate

The frozen gate asks for one original initial deck, original action bank and
exact anonymous plaintext, modulo scaling and action renaming only. Its
synthetic first action is unknown. Even an ideal feasible-key finder has no
general way to select the planted original from indistinguishable alternatives.
This flaw was identified after all four outputs had been sealed and graded;
none of the original failures is retrospectively called a pass.

For the 83-position constructor, the initial deck and uniformly chosen first
action are independent. Even if an oracle supplied the post-first deck and
the entire named action bank, the original first action remains uniform on
K choices. The single-original-key success bound is at most 1/K before
equivalences; the public examples verify K inequivalent alternatives. This
does not claim a universal 1/K bound after every possible equivalence collision.

For 101 positions, the constructor samples uniformly among admissible actions,
so a universal uniform posterior would be incorrect. Given D1, alternative b
has probability proportional to 1/L(inverse(T_b)(D1)), where L is the number
of admissible first actions. Distinct nonzero selectors give K-18 <= L <= K.
The largest posterior weight is therefore at most

    K / (K + (K-1)*(K-18)) = 3/29 for K=27, or 5/63 for K=30,

conditional on a named bank and post-first deck and the same unchanged
suffix-generation law. These bounds concern the original first action;
quotient collisions still need checking before turning them into an exact
normalized-key probability. No claim about a particular hidden case is made.

The four frozen planted-key solver outcomes remain timeouts. This correction supplies
neither a fast solver, a passed gate, a cipher exclusion nor readable text.

## Historical first proposal - withdrawn

A future gate could ask for the exact common post-first deck and action bank,
under a predeclared coordinate/action-name equivalence, with withheld-action
predictions. From that recovered pair, enumerate every b and its complete
initial deck inverse(T_b)(D1), retaining the ambiguous first symbol explicitly.
This recovers the entire reset branch set for that bank/post-first state.
It does not prove there are no other compatible banks or post-first states.
This target describes the plants' common-first-action ambiguity. It must not
be silently imposed on the broad actual encoder constraints. Distinct selectors
make a shared first output select the same action; the plants have this property.
The broad encoder also permits colliding selectors, where equal first outputs
may come from different actions and different post-first decks. Merely extending
every common-post-first fit backward proves sufficiency, not equivalence with
that whole broad family. A grading-only correction can leave the original broad
feasibility constraints untouched. A new common-post-first solver restriction
would instead require an explicit narrower framing/scope declaration.

That was a changed recovery target, not successful recovery of the one original
key. It must not replace the requested gate silently or trigger a rerun of the
failed suite. Alternatively, retain the original requirement and obtain enough
independent information to anchor the initial action/state; one human letter
name alone may not identify its action in an anonymous bank. Neither target
has been authorized as a replacement. The post-first proposal is now withdrawn;
moving the target a fixed step later is not a general identifiability guarantee.
The separate exhaustive-set proposal retains every compatible full key and
requires unanimous predictions instead. No further fitted run depends on it.

## Reproduction and ownership

Root owns this note, scripts/shared_first_key_identifiability.py, its compact
result directory and ledger integration. The reviewer owns no files and may
read only this note, that script/result, the frozen Track A note and its public
constructor source. The script imports no project workflow or input data.
It constructs public known-key examples from declared seeds, materializes
every permutation, and checks every alternative against every full stream.

    python scripts/shared_first_key_identifiability.py --output results/shared_first_key_identifiability_20261017/RESULT.json

Source is committed before execution; the result pins its exact source hash.
It refuses to overwrite a result. Public checks earn zero fresh-gate credit.
The first execution used source commit e357b72 and completed at 11:24 UTC.
All six cases passed: affine fields 83/101 with 27/30 actions, and 83-card
prefix reversal with 27/30 actions. Across the cases, 171 distinct reset keys
(including six originals) reproduce each case's nine complete messages,
totaling 1,027 events.
The 165 non-original alternatives also change plaintext equality patterns and
escape the checked read-position gauge. These are constructed mathematical
examples, not recovered hidden keys. The result pins its exact source hash.

Reviewer affine_model_identifiability checked the proof, constructor law,
source and compact result, without running a solver or opening private/actual
inputs. The review added an explicit suffix-support assertion before execution
and required the common-first-action scope qualification above. Its final
receipt is retained alongside the result. No historical result was revised.
