#73 retained letter-CRC XGAK banks, arbitrary initial deck

Status: completed Tier1 compatibility negative, October16,2026. No SIGNAL.

These are the eight already recorded literal banks, with original NFC UTF8
case preserved: lumikki, Kolmisilmä, Noita, Sampo, Kalevala, Väinämöinen,
Ilmarinen and Louhi. The letter inventory is SPACE,A..Z,ÅÄÖ; each literal's
stable-unique keyword prefix fixes its rank order. The exact literals/order/
row digests are in PUBLIC_LITERAL_KEYS.json. This is a guessed key recipe,
not a claim about the game's generator or developer choice. mvelzel's public
lumikki CRC finding motivates that literal; it does not establish these banks.

For each letter ch at rank r=1..30, reset Park-Miller to
1+CRC32/BZIP2(literal_UTF8+NUL+ch_UTF8) mod2147483646. Removal-sample the82
positions other than r using the retained game-style sampler, set Q_r[0]=r,
emit pre-event D[r], then gather D_new[i]=D[Q_r[i]]. No extra swap/postshuffle.
Every bank has a full83-position action orbit; this establishes reachability,
not approximately flat output, mod101 closure or the observed isomorphs.

Preserve the old c0 rule: swap the observed c0 into head0 before c1, decode
header c1..15, carry state into body c16 onward. Free the ENTIRE original
initial deck. Its effective E1 state ranges over exactly all permutations E
with E[0]=c0: choose original deck E itself for any desired effective state.
Thus a contradiction in this relaxed effective-state test also rejects any
common original deck for allnine. A compatible E1 state would not by itself
establish a common base across different nonces.

Under a known opening, positional actions transport original-slot tokens.
Assigning card labels to those tokens must give a partial bijection, including
slot0<->c0. No permutation can repair either two different cards in one slot
or one card in two different slots. Unknown entries remain UNKNOWN.

| Accounting | Count |
| --- | --- |
| Retained banks / unchanged tablet first98 guesses |8 /24 |
| Bank/source pairs, each covering EVERY initial deck |192 |
| Card-two-slots / slot-two-cards conflicts |87 /105 |
| Latest first contradiction |c16 |
| Conflicts involving earlier c0/head binding |25 |
| Compatible E1 maps / other-message trajectories |0 /0 |
| Reading arrays / full keys / substantive plaintext |0 /0 /0 |

This closes only those24 current-English-tablet L/S opening guesses under
these eight banks and the exact nonce/frame. Other plaintexts, action banks,
keys and frames remain open. No optimizer, fitted-key recovery, full plaintext
re-encryption or message9 holdout credit is claimed.

## Controls and correction

Four public known-key controls use seeds73300..73303, the firstfour banks/
sources, arbitrary initial decks and c0=0/82/17/66. They bind59/58/57/60 true
effective slots and read exactly the available novel prefixes0/1/3/3, stopping
at unknown cards. All560 state/token events, four head constraints and two
bijection-negative toys pass. These are correctness controls, not a full-key
recovery/usefulness benchmark. All8 retained tuple digests/240 rows reproduce.

The frozen driver's scatter_encode function still uses gather semantics;
CONTROL.json's scatter_gather_token_events name therefore overstates its
independence. This was caught before Eye access. The separately written
checker constructs inverse Q and scatters each old card to its destination.
Its560-event control passed at12:55:36UTC before actual input at12:55:55UTC.
The unchanged checker then verified all192 certificates/18,816 token events.
Original source/receipt bytes are preserved; this clarification changes no
result or method menu. No extra reviewer or Tier2 promotion was needed.

## Reproduction

Python3.12 standard library. Pinned pure CRC/draw/removal helpers and54's
MODELS.json are the only preparation dependencies; regenerate that source
pack using its MANIFEST if absent. The compact literal receipt can replace
the old large key-table cache:

```powershell
python scripts/tier1_arbitrary_letter_bank.py prepare --literal-receipt results/tier1_arbitrary_letter_bank_20261016/PUBLIC_LITERAL_KEYS.json --literal-sha <SHA256 from MANIFEST>
python scripts/check_letter_bank_receipts.py controls
python scripts/tier1_arbitrary_letter_bank.py actual
python scripts/check_letter_bank_receipts.py actual
```

Receipts are write-once. For fresh reproduction, import unchanged driver,
set OUT to a NEW workspace generated/reproduction directory and DEADLINE to
a future operational UTC limit, then call prepare(receipt_path, receipt_sha)
and actual() only after controls PASS. Execute unchanged checker with original
__file__ and only OUT pointed at matching fresh receipts. Preserve all source
pins, seeds, ranks, framing and stopping rules. MANIFEST records the original
commands, executed snapshots, compact outputs and ignored regenerated banks.
