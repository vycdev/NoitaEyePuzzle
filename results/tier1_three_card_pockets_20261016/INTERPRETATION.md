#71 three-card pockets: no source fit under literal books

Status: completed Tier1 NOTHING in the exact finite source/key menu,
October16,2026. No SIGNAL or general fourcycle/deck exclusion.

Plaintext index p chooses nonhead slots j,k,l with offsets3p+v,3p+v+1,3p+v+2
mod82 (add1). Emit D[j],rotate held head through those three slots:
(new0,newj,newk,newl)=(oldj,oldk,oldl,old0). No post-shuffle/clock. The inverse
finds the observed card at j>0, derives p=55*(j-1-v) mod82, rejects p>=N,
and applies the same update. One literal numeric book, no initial rotation;
first known source symbol derives complete v. Common reset/c0metadata/
c1text/header15carry. Four fixed small alphabets, exact words and24 unchanged
tablet first98 source guesses are in the [preflight](../../notes/THREE_CARD_POCKET_PREFLIGHT_20261016.md).

This is an experimental fourcycle action bank, not an attributed developer
cipher. Holding emitted cards gives no adjacent repeats; identical positional
actions have conditional label isomorphs. It does not automatically explain
all observed isomorphs, flatness or mod101. Reachability is1+min(3N,82), so
EN27 cannot reach all83 text labels from one common reset. For ABA, middle
selector p and following selector q must satisfy q-p=28 mod82. ABAB is
impossible for current N<=34. The previously known five ABA windows do not
overlap adjacently, so that fact does not reject the larger inventories.

Four public controls, seeds71300..71303, pass80,824 independent tuple/three-swap
state events,336 novel tail characters,236 ABA equations and12 first-symbol
v derivations. Random fixtures reach82/83/83/83 labels exactly, with no
adjacent doubles or ABAB. These are given-key implementation controls,
not blind/fitted-key recovery. The separate checker also verifies every
initial read slot1..82, including wrap cases, without new actual keys.

| Actual accounting | Count |
| --- | --- |
| Nominal8-word x24-source x4-inventory combinations |768 |
| EN27 combinations precluded by reachability |192 |
| Actual FI30/EN31/FI34 source checks |576 |
| Distinct complete (book,v,alphabet) keys |144 |
| Source predictions failing atc2 |576 |
| Full98 source fits/continuation arrays |0/0 |
| Diagnostic strings/characters |16/34 |

All144 keys are alphabet-invalid no later thanc4. All16 valid prefixes were
displayed/read, longest3, none substantive. First source characters were
imposed in key derivation; none is uncribbed body evidence. No other message
trajectory or ordinary full-message plaintext reencryption ran. The independent
physical-scatter checker reproduces144 prefixes/576 conflict rows and228
valid preceding events. KEY_PAIRS retains each literal word/inventory row;
TRIALS lists sources and KEY_DIAGNOSTICS every deduplicated complete key.

These results exclude the stated literal books, source guesses, alphabets,
offset rule and frame only. Arbitrary initial decks remain outside71's scope.
72 treats that different unknown through an exact coordinate gauge and
source/token compatibility, not another word/rotation/width/frame menu.

## Reproduction

Python3.12 standard library; regenerate54's MODELS.json using its MANIFEST
if needed. Source pack and canonical payload are SHA256-pinned.

```powershell
python scripts/tier1_three_card_pockets.py prepare
python scripts/tier1_three_card_pockets.py actual
python scripts/check_three_card_pocket_receipts.py
```

For a fresh reproduction after the operational deadline, import the unchanged
driver, set OUT to a NEW workspace generated/reproduction directory and
DEADLINE to a future timezone-aware UTC limit, then prepare()/actual() only
after PASS. Checker reproduction uses original __file__ and only its OUT
assignment pointed at the new directory. Preserve all model/source/seed rules;
receipts are write-once. MANIFEST pins source/snapshot/checker and compact
outputs/ignored empty continuation bulk. No fitted solver or external posting.
