# W679 — Use the identical openings after different first symbols to pin the cipher (Claude Opus agent, claude-opus-5-5, 07:01–07:27 UTC)

## Result
- **The nine bodies almost certainly start from one common state, with the dealt card outside it.** The shared openings contain 109 independent equalities. If each message entered its body in its own independently keyed state (re-seeded from the message index or the dealt card, the generator continued across messages, the deck reshuffled, rotated by the index or cut to the dealt card), each equality would hold by chance about 1 time in 83. All 109 together would hold with chance about 83^-109 (10^-209), whatever the plaintexts are. On the eyes, all 708 such settings fail, most at the very first body symbol. Planted texts encrypted this way keep at most 0.3% of their shared openings, against 100% for a common start.
- **One loophole stays open and cannot be closed from the openings.** Under the card-emission convention of the repository's ring and near-class models (the cipher outputs the card at the plaintext's position), the deck may differ between messages only in where the dealt cards sit. A simple invariant then makes the difference invisible until a dealt card is emitted, and no group's shared run contains its own dealt cards. Under the position-emission convention, most such rules fail, because the shared runs read slots 75, 78 and 81.
- **No readable text.** 481 of 2,388 settings pass the opening test. All 468 that decode every body re-encrypt exactly, but no body is text. Every decoded body uses at least 49 distinct symbols (text needs 37 or fewer), and the highest index of coincidence is 0.017 against 0.06-0.075 for text. All 2,592 planted bodies passed the same screen.
- **What it does not show:** which cipher or key the bodies use. The common-start class includes every unknown per-letter-action model; homophonic readings were not tested. A post-hoc pattern (dealt cards at the two long split points) is weak; see Results.

## Test as fixed before running
Written at about 07:08 UTC, before any decoder ran on the eye data. Inputs: `data/derived/messages.json` (origin/main),
natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, positions numbered from 0, c0 = the dealt first card. Already measured (only
the published shared prefixes, no decoding): pairwise common prefixes of c1.. are 2 for all cross pairs, 24 inside
E1/W1/E2, 5 inside {W2,E3,W3,E4,W4,E5}, 9 inside {E3,E4,W4,E5}, 20 inside E4/W4/E5. All 83 values occur in the bodies.

Key material (all regenerated here; check D[74:] = 50 80 36 76 63 34 27 77 33 and state 278659395 after 82 draws):
D (posted rounding shuffle, array position -> card), P = D^-1 used as a deck, the identity deck I, N = the next full
shuffle of the identity with the same loop continuing from state 278659395, N^-1, and T (the same seed under the
brief's first truncation rule j = floor((i+1)s/p)). The stream J = round(82 s / p) after 278659395 drives one update.

Machine (deterministic deck cipher, the read/update conventions of the repository's GAK/XGAK/ring models):
- Read Rpos: ciphertext = position of the plaintext card (decrypt x = S[c], read position r = c).
- Read Rcard: ciphertext = card at the plaintext position (decrypt token = position of card c, r = that position);
  this is the near-class/ring convention, plaintext tokens are positions with unknown letter names.
- Update after each symbol, with r the read position: U0 none; U1 swap 0,r (primitive GAK); U2 card at r to front;
  U3 card at r to back; U4 cut so card at r is on top (relative/difference cipher); U5 cut so it is at the bottom;
  U6 swap r,r+1; U7 swap r,82; U8 advance the ring by one (ring model, no site swap); U9 gather by D every step;
  U10 swap 0,r then gather by D; U11 swap 0,r then gather by N; U12 swap r with the next stream draw; U13 gather by N.
- Entry rules for the dealt first card c0 (deck reset per message unless stated): E0 c0 ignored, common deck; E1 c0
  processed as an ordinary ciphertext symbol by the same machine; E2 card c0 swapped to position 0; E3 card c0 moved to
  the front; E4 to the back; E5 deck cut to put c0 on top; E6 card c0 swapped to position 82; E7 card c0 removed
  (82-card deck); E8 deck rotated by the message index; E9 per-message fresh shuffle from seed S+m, S+c0, S xor c0,
  S-c0, S advanced m+1 steps (and their inverses as decks); E10 the deck as it stood when that message's card was dealt
  inside the original shuffle, stream continuing from that moment; E11 stream continuing across messages in natural
  order (stream-driven update only).

Necessary condition (the opening test): decode every message from its own entry state. A setting passes only if, for
every pair of messages, the decoded tokens are identical over their whole shared ciphertext run (2, 5, 9, 20 or 24
symbols). Argument: with an injective read, identical ciphertext from identical states needs identical plaintext; if
the states differ, identical ciphertext from identical plaintext needs the difference never to be read, and identical
ciphertext from different plaintext is a coincidence of about 1/83 per position for each pair. A failing setting is
therefore ruled out as the natural encoder (it would need the author to pick different plaintexts that happen to
encrypt identically over 2-24 symbols). E0 passes by construction; it is included only for the decoding stage.

Decoding stage (survivors only): decode c1..end of all nine bodies. Screen, fixed now: per body, distinct tokens and the
index of coincidence (natural EN/FI text with space: about 0.06-0.075; uniform over 83: about 0.012). A body is flagged
if it uses at most 37 distinct tokens or its IoC is at least 0.045. Every flagged body is rendered with fixed English and
Finnish frequency-rank naming (rank order from the repository Kalevala texts, no fitting) and read by me; all survivor
outputs are written to a text file. Exact re-encryption of every survivor decode by an independent forward encoder
(lookup by card instead of by position) must reproduce all nine messages including c0. Success: sustained English or
Finnish under one fixed setting. Failure: no flagged body or no readable flagged body. A negative closes only this menu.

Added at about 07:11 UTC (the draft first said 07:27, a clock slip), after the opening test and before any body decoding:
- Post hoc, from looking at the split symbols: at the two long splits the first differing symbols are 80/29/69 (c25 of
  E1/W1/E2) and 77/60/33 (c21 of E4/W4/E5); 80, 77 and 33 are dealt cards of the same group. This is reported only as a
  post-hoc count with the honest all-splits menu (five split events, 13 symbols), no SIGNAL claim.
- Extension test (motivated by that look, rule fixed now): for every opening survivor, continue decoding each within-group
  pair past its ciphertext split and count how many consecutive positions the decoded tokens stay identical (identical
  plaintext with different ciphertext is what a hidden dealt-card difference predicts). Null: the same settings with 100
  random decks that keep the nine dealt cards in slots 74..82 (the rest uniformly shuffled, fixed seed 679); a survivor
  counts as a lead only if its largest extension exceeds the 99th percentile of the null's largest extension per setting.
- Distinct decoded body streams are deduplicated before the readability screen; aliases are counted.

Menu extension at 07:18 UTC (after the first full pass, same rules and thresholds, all stages rerun from scratch):
U14 position XGAK, gather by row r (row r = the r-th further shuffle of the identity continuing after N); U15 swap 0,r
then gather by row r; U16 swap r with D[r]; U17 ring advance then swap r with D[r] (ring model with D-defined site swaps).
The first pass (14 updates, 1,868 settings, 393 survivors) gave the same conclusions; the numbers below are the rerun.

## What was run
Python 3 standard library only, no downloads or installs. Scripts are in `scripts/work/W679/`; run them from a folder
holding `messages.json` (= `git show origin/main:data/derived/messages.json`) and the two Kalevala texts from
`data/reference_texts/`:

```
python -I w679.py messages.json out        # key material, menu, opening test (2,388 settings)
python -I stage2.py messages.json out      # decode survivors, screen, re-encryption, extension test + null
python -I controls.py kal_en.txt kal_fi.txt out   # planted prefix-tree texts, round trips, invariance check
python -I render.py out && python -I summarize.py
```

Compact results are in `results/work/W679/`: `summary.json`, `opening_test.json` (every setting with its first
disagreement), `controls.json` and `top_rendered.txt`. The 1.3 MB file of all survivor decodes was left out; the
commands above rebuild it.

Overlap: W672 already decoded the E0 reading under D and P (its static P[c]/D[c] panels) and GAK/XGAK with
stream-made tails. W676 used a common reset per message. These E0 settings are aliases here and get no new coverage;
what is new is the classification of entry rules by the openings. W678 (lookup chains) and W673 (other columns) were
read before writing up and do not overlap.

## Results

### 1. The general argument
Write each message's encryption as a deterministic machine. Before body symbol t it is in state S_t; plaintext x_t
gives c_t = f(S_t, x_t) with f(S, ·) injective; then the state moves on. Nothing below depends on what the state is.

1. **Common start (survives; the only class that always reproduces the openings).** If all nine messages are in the
   same state before c1, identical ciphertext prefixes are exactly identical plaintext prefixes. The dealt card is then
   a label outside the body state. It may be ignored or consumed without changing the state, or the state, including
   any generator, may be reset to the same point for every message. A developer script that re-seeds 234899046 for
   each message, shuffles, prints deck[74 + message index] and then encrypts the body is of this kind.
2. **Independently keyed starts (ruled out, for any plaintexts).** The openings hold 109 independent equalities: 8 at
   each of c1-c2, 7 at c3-c5, 5 at c6-c9, 4 at c10-c20 and 2 at c21-c24. If the nine states before c1 are effectively
   independent, each equality holds with chance about 1/83 whatever the plaintexts are. All 109 together hold with chance
   about 83^-109 = 10^-209. Such keys come from re-seeding by index or dealt card, continuing the generator across
   messages, reshuffling, rotating by the index or cutting to the dealt card. Only an author who chose the plaintexts
   after seeing the keys, to force the collisions, escapes this.
3. **Small differences: depends on the emission convention.**
   - *Card emission* means the ciphertext is the card at the plaintext's position (the repository's ring and near-class
     convention). Assume every update rearranges positions according to the read position or the letter; GAK, XGAK,
     ring and near-class actions all qualify. Let phi = S'·S^-1 map each card in one message's deck to the card at the
     same position in the other's. Applying the same position permutation A to both decks leaves phi unchanged:
     (S'A)(SA)^-1 = S'S^-1. So while the plaintexts agree, the two messages emit identical cards except when one of the
     few cards moved by phi comes up, and then the other message emits phi of it. 30,000 random steps confirmed this.
     Under D, slots 74-82 hold exactly the nine dealt cards. Rules that move only the dealt card within that tail (to the
     front or back, removed, swapped to slot 82) therefore change only dealt cards. No group's shared run contains any of
     its own dealt cards, so these rules pass for every update of this kind. The openings can neither exclude nor
     support them.
     Rules that displace another card fail when that card is read. For example, swapping the dealt card with slot 0
     displaces D[0] = 70, which E1/W1/E2 read at c11.
   - *Position emission* means the ciphertext is the position of the plaintext card. The differing positions move with
     the updates. Under D they start among slots 74-82, and both long shared runs read slot 75 (E1/W1/E2 also read 78
     and 81). So these rules usually fail early.
4. **"First symbol as an unused label" in the strict sense is refuted.** If the dealt cards were a label set outside
   the body alphabet, they could not occur in the bodies. Instead they occur 84 times (2-15 each), and slots 74-82 are
   read 103 times. A weaker version (dealt cards rarer in the bodies) has a one-sided P = 0.020 against random 9-card
   sets with the real symbol counts (200,000 draws). Card 27 (E4) occurs only twice, the joint minimum. Both the
   statistic and its direction were chosen after seeing the 84, so this is no evidence.

### 2. The opening test on the declared menu (2,388 settings)
| Entry rule for the dealt card | Card emission: pass / settings | Position emission: pass / settings | Typical first failure |
|---|---:|---:|---|
| E0 ignored (common deck) | 108 / 108 | 108 / 108 | none, by construction |
| E1 processed as an ordinary first symbol | 45 / 108 | 24 / 108 | c1 (card), c6 (position) |
| E2 swapped to slot 0 | 36 / 108 | 8 / 108 | c13 / c6 |
| E3 moved to front | 18 / 108 (all D) | 1 / 108 | c1 |
| E4 moved to back | 18 / 108 (all D) | 0 / 108 | c1 |
| E5 deck cut to the dealt card | 0 / 108 | 0 / 108 | c1 |
| E6 swapped to slot 82 | 90 / 108 | 12 / 108 | c2 / c6 |
| E7 removed (82-card deck) | 12 / 72 (none decodes every body) | 1 / 72 (does not decode every body) | c1 |
| E8 deck rotated by message index | 0 / 108 | 0 / 108 | c1 |
| E9 fresh shuffle per message (6 seed rules × deck/inverse) | 0 / 216 | 0 / 216 | c1 |
| E10 deck at the moment that message's card was dealt | 0 / 36 | 0 / 36 | c6 |
| E11 generator continuing across messages | 0 / 6 | 0 / 6 | c6 / c2 |

Every rule that rekeys a message broadly fails, and with it the generator continued across messages (E5, E8, E9 and
E11: 708 settings, 0 pass). E10 fails too: its decks differ in only a few slots, but the shared runs read them. The
survivors are E0 and small dealt-card moves, mostly under card emission, as the argument predicts. Many E1 survivors
are aliases of E0, because their update does not depend on the read (ring advance or a fixed gather). Planted
prefix-tree texts (four English and four Finnish draws from the Kalevala texts, with the eyes' exact 2/5/9/20/24 tree)
were encrypted forward under every setting:

| Entry rule | Planted shared cells reproduced (mean) | Settings reproducing all |
|---|---:|---:|
| E0 | 100% | 1,152 / 1,152 |
| E2, E3, E4, E6, E7 (small moves) | 37-75% | 3-14% |
| E10 deal-time decks | 77% | 139 / 576 |
| E5 cut, E8 rotation | 0% | 0 |
| E9 re-seeds (S+m, S+c0, S xor c0, S stepped) | 0.2-0.3% | 0 |

D itself is not favoured: 29.0% of its D and D^-1 settings (E0-E8) pass, against 33.2% for 100 random decks that deal
the same nine cards (20,722 of 62,400).

### 3. Decoding the survivors
- **Re-encryption:** 481 survivors; 468 decode every body. All 468 re-encrypt all nine messages exactly, c0 included,
  using a forward encoder that looks up by card. They give 445 distinct decoded stream sets after removing aliases.
- **Screen:** across all 4,212 decoded bodies the fewest distinct tokens is 49 and the highest index of coincidence
  is 0.0169. Nothing was flagged, so no name table is needed: a body with 49 or more distinct symbols cannot be text in
  a 37-letter alphabet, one symbol per letter, under any naming.
- **Reading:** I read the twelve highest-coincidence stream sets rendered with English and Finnish frequency-rank
  naming (`top_rendered.txt`). They are noise apart from the shared openings, which are identical by construction.
- **Controls:** all 2,592 planted bodies decoded exactly and were flagged by the screen.

### 4. Extension test and the post-hoc split pattern
- **Extension test:** if two messages kept the same plaintext past a ciphertext split under some survivor, their decoded
  tokens would stay equal there. No survivor gives even one equal token after any split (maximum 0). The random-deck
  null gave 1 setting with one token out of 20,722 opening survivors (99th percentile 0).
- **Split symbols:** across all five split events, 3 of the 13 first-differing symbols are dealt cards of the splitting
  group: 80 at E1 c25, 77 at E4 c21 and 33 at E5 c21. About 0.76 are expected; the chance of 3 or more is 0.035. Taking
  only the two long splits gives 0.0009, but that subset was chosen after looking. No natural rule explains it: for E4
  and E5 to share a plaintext at c21, a fixed pairing would have to send 77 to 33, and none of the declared moves does.

## Limits
- Tier 1, on previously exposed data; no fitted key, no planted recovery gate, no SIGNAL.
- The 10^-209 bound assumes that per-message keys are independent of the plaintext choices and spread each output
  roughly evenly. A designed ciphertext, where the author chose the plaintexts to force the collisions, is outside it.
- The card-emission invariant needs both messages to apply the same position rearrangement at every step. Per-message
  generator cursors break it; those rules are E10 and E11, and both fail.
- The finite menu covers six key-material decks, two emission conventions, 18 updates and 12 entry rules. Unknown
  per-letter actions (near-class sites and swaps), other alphabets and homophonic readings stay open. The
  distinct-symbol screen does not cover homophones.
- Counts include aliases; for example E1 with a read-independent update equals E0 with a rotated deck.

## Next
1. **Drop the excluded body rules (cost: none).** Body decoders should use one common start state per message, with
   the dealt card outside it (deck[74 + message index] from a per-message re-seed). Any rule that continues the
   generator across messages, re-seeds by message or rotates or cuts the deck by the dealt card can be dropped without
   running.
2. **Test the post-hoc split pattern on fresh ground (about 45 minutes).** Under card emission, enumerate every
   placement of the nine dealt cards among slots 0 and 74-82, about 10^3 fixed rules. For each, ask whether one fixed
   pairing explains the split symbols 80 at c25 and 77/33 at c21 while the shared runs stay clean. Do it only with a
   pre-declared null; a 0.035 pattern does not justify more.

WORK_SUMMARY id=W679 verdict=NOTHING readable=no gate=none eye_data=yes minutes=26
