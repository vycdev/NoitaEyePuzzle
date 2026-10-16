#72 pocket bank: all initial decks fail these24 source guesses

Status: completed Tier1 exact compatibility negative, October16,2026.
No SIGNAL, plaintext or key recovery. Other source guesses remain open.

Keep71's fixed small-alphabet fourcycle bank. At index p and offset v, read
j=1+(3p+v mod82), with k/l its nexttwo cyclic nonhead slots. Emit D[j],
(new0,newj,newk,newl)=(oldj,oldk,oldl,old0). Now the common initial83-card
order is entirely arbitrary. v ranges0..81. c0metadata/c1text/header15carry,
same reset/action bank. Only the unchanged24 L/S tablet first98 source
guesses are tested. This is not arbitrary plaintext or an arbitrary action bank.

## Eliminate the offset exactly

Define phi_v(0)=0, phi_v(i)=1+((i-1+v) mod82) otherwise. It maps every canonical
v0 action to v's action. Given arbitrary original deck D, E[i]=D[phi_v(i)]
emits the same cards under v0 as D does under v; after every event the states
retain the same relation. Therefore one canonical v0 source trace covers
EVERY initial deck and ALL82 offsets. No guessed scalar or rank optimization.

Trace original-slot IDs instead of card labels under those known source
actions. A legal initial permutation can replace slot IDs by card labels,
but must preserve their equality pattern in both directions. A consistent
partial bijection extends to a complete initial permutation for the crib
alone; it does not supply unseen slot assignments or a full decoder.

All36 physical source/action traces have different initial-slot tokens at
events c1 andc12. The actual E1 has c1=c12=66. These two facts contradict
injective card assignment, regardless of initial order. For exampleP001
would put label66 at initial slots58 AND43. SYSTEMS retains the analogous
two-event certificate for every trace; no completed deck is fabricated.

## Controls, aliases and exact scope

Four public controls, seeds72300..72303, compare everyv0..81 with the canonical
deck:328 cases/32,144 state events. Known98 sources bind exactly51/50/47/43
true initial cards. Partial reading produces correct novel prefixes5/42/5/42;
unmapped cards stop before update. No free slots filled or later state resumed
after ambiguity. Slot-two-cards and card-two-slots negative toys pass. These
are given-key compatibility controls, not a blind/full recovery benchmark.

| Accounting | Count |
| --- | --- |
| Fixed source guesses |24 |
| Supported FI30/EN31/FI34 source rows |72 |
| Distinct physical token traces |36 |
| CARD_TWO_SLOTS conflicts atc12 |36 physical/72 logical |
| EN27 source rows precluded by82-label reachability |24 |
| Compatible sources / continuation arrays / text strings |0 /0 /0 |

Letter-only source traces alias across the three supported inventories;
SPACE sources alias FI30/FI34, with separate EN31 traces because SPACE is26
instead of29. These are trace aliases, not full-decoder equivalences for
unused letters/punctuation. The independent checker recomputes all36 traces
with three pair swaps (3528 events), every logical alias and each two-index
contradiction. No other-message state trajectory/crib expansion/fitted solver
or ordinary full-key plaintext reencryption runs. Allnine inputs were already
exposed; no holdout claim.

This closes the24 source/model/frame combinations for every initial deck/all
offsets, not the pocket bank under any possible English/Finnish plaintext.
71's earlier literal-book results remain historical; no keyword/rotation/width/
framing sweep follows. Known-plaintext token equality can precede initial-book
guessing when selecting a different fully specified positional action bank.

## Reproduction

Python3.12 standard library.71's pure slots/encrypt definitions and54's source
pack are SHA256-pinned; no prior experiment/recovery modes are imported.
Regenerate MODELS.json using54's MANIFEST if absent.

```powershell
python scripts/tier1_arbitrary_pocket_deck.py prepare
python scripts/tier1_arbitrary_pocket_deck.py actual
python scripts/check_arbitrary_pocket_receipts.py
```

Receipts are write-once. For a fresh reproduction after the operational
deadline, import the unchanged driver, set OUT to a NEW workspace generated/
reproduction directory and DEADLINE to a future timezone-aware UTC limit;
prepare(), then actual() only on PASS. Run checker source with original
__file__ and only its OUT assignment pointed at matching fresh receipts.
Preserve seeds/actions/alphabets/source pins and stopping rules. MANIFEST pins
executed snapshot/checker/inputs/compact outputs and ignored empty prefix bulk.
