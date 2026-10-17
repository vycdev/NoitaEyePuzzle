# Track B selection and public preflight - October 17, 2026

Status: Tier 1 public implementation only; no fresh gate and no Eye input.
The affine campaign ended with 0/4 timeout recoveries, leaving its requested
decision unresolved. Track B does not settle that question. This bounded
prefix preflight starts at 10:44 UTC; stop it by 11:44 UTC, or at the overall
October 19 08:53:13 UTC deadline if earlier. No unbounded solver tuning.

At 10:49 UTC, all 36 selected small-packet feasibility verdicts matched their
exhaustive initial-deck oracles, and 136 literal given-key events passed.
The single public 83-card/27-action benchmark started at 10:50 UTC. It has
850-second check and 900-second wall limits, zero fresh-gate credit, and no
actual input. The imported helper source was integrated byte-for-byte, and
its temporary worktree file was removed without changing affine artifacts.

## Ranked candidates

All three use one arbitrary common 83-card initial deck plus one scalar rank
per plaintext action (27 for English A-Z and SPACE, or 30 for Finnish A-Z,
U+00C5/U+00C4/U+00D6 and SPACE). Their physical letter names are not supplied
by ciphertext-only recovery. Distinct ranks give a one-symbol decoder under
a known deck. Equal rank aliases are represented as fewer action classes.

| Rank | Fixed action rule | Unknown parameters and reason |
| --- | --- | --- |
| 1, selected | Reverse positions 0..j inclusive, then emit the new top. | One initial permutation plus K ranks; simplest update. Tests the previously untested joint free-deck/free-bank scope. |
| 2, deferred | Rotate the 82-card tail by a letter-specific offset, swap top two, emit the new top. | Same count; fixed swap makes the full actions generally noncommuting. Cyclic selectors alone do not make this a cyclic group. Old cut/hold scopes must be checked before selection. |
| 3, deferred | Reverse positions 1..h, then swap top two and emit the new top. | Same count; extra hold mechanics without an established recovery advantage. |

For K distinct nonzero ranks, the named-key count is 83! times P(82,K).
Anonymous action naming removes K! equivalent names: 83! times C(82,K).
The initial permutation alone is about 414 bits. No affine scaling or rotation
gauge preserves these fixed physical prefix positions automatically. This is
lower action count than affine's two scalars per letter, still a large search.

## Exact overlap and model

Checked notes/IDEAS.md and data/research-map.json before implementation.
Relevant map node: `prefix-actions`, still open. Earlier
[screen 32](ARBITRARY_REVERSAL_PREFLIGHT_20261015.md) has arbitrary initial
cards but fixes j=(letter_index+v) mod83. [Screen 26](PREFIX_REVERSAL_SMALL_PLAN_20261015.md)
also fixes an ordered initial book. [Screen 37](LORE_BOOK_ARBITRARY_REVERSAL_PREFLIGHT_20261015.md)
allows arbitrary cuts but only 1,176 literal books. None fits both the full
initial permutation and arbitrary action bank from ciphertext alone. Their
negatives do not transfer. No lore key, source phrase or old fitter is reused.
Read-only selection helper: novel_deck_action_selection; no implementation,
actual input or experiment was delegated to that helper.

Selected broad encoding permits ranks 0..82 and at most K used ranks, including
a possible zero rank at the first event. A later zero rank repeats the previous
output, so nonrepeating input rules out its later use automatically. Positive
keys use distinct nonzero ranks and include 82, necessary to access all cards.
Other ranks are sampled without replacement, with no resampling of failures.
The nonzero subfamily guarantees no adjacent repeats. Every fixed-rank action
is a permutation; the ordinary full-deck isomorphism property applies to
identical action passages under differently labelled states, without inferring
human plaintext from a shared ciphertext opening.

Framing: c0 external metadata, c1 first action, 15 header positions ordinary
actions, common reset before each message, forward reading, apply then read.
No actual data is released in this preflight. Synthetic packets can use smaller
deck sizes to exhaust the entire initial-deck oracle, not just sampled keys.

The worker tracks each card's position: p becomes j-p if p<=j, otherwise p.
The observed card's old position uniquely forces j. Identical observed prefixes
therefore share state in this particular model; no generic GAK inference is
borrowed. A Boolean rank palette has at most K entries. Literal partial-deck
replay checks every SAT candidate. Unseen cards/actions stay unidentified.
SAT support is not uniqueness, exact recovery, human letters or readable text.

## Ownership, inputs and next gate

Root alone owns main scripts/prefix_deck_csp.py, eventual
scripts/prefix_deck_public.py, this note, the ledger, and
results/prefix_track_b_20261017/. calibration_builder temporarily owns only
prefix_public_development.py in the existing affine worktree. That public
driver is integrated explicitly; old affine worker/data files stay untouched.
The helper may read only AGENTS, IDEAS and this new worker source; it may not
read old packets, outputs, generated folders, raw data, answers or the fixture.

Public inputs are newly constructed explicit packets; Z3 is the already pinned
5.3.1.0 dependency from the affine preflight (no download). Small exhaustive
deck oracles, zero-rank/repeated-output controls, common-reset contradictions
and literal replay come first. Then at most one public full-size recovery
benchmark (850-second check, 900-second wall cap) assesses practical readiness.
All keys in these public checks are known, earning zero fresh/blind gate credit.
Generated packets/truth/output stay ignored; compact pins and commands remain.

Before any Eye run: a separate committed source/settings/framing/constructor/
split/budget freeze, four fresh hidden complete-key recoveries with at least
three exact passes and withheld-transition predictions, one review, and matched
nulls as requested. Private answers must stay outside a sparse solver checkout.
No actual input path, source text, lore menu or language model is released now.
No private fixture, run_all, recursive protected search, Steam or external post.
