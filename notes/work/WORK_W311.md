# W311 — Frozen eye run for W295 (Codex worker, GPT-6.2 Sol, 2026-12-04T22:19:19Z–2026-12-04T22:28:56Z UTC)

## Result

The single frozen W295 Eye run completed all 13,448 key/palette cells with zero legal candidates and no plaintext offer.
Both transcriptions agreed on all nine bodies, including the external 66 and all 14 later 66s used as arithmetic ranks.
W2 and W3 share four arithmetic ranks, then differ by 46 modulo 83. Neither palette can produce that difference from equal plaintext histories.
This closes the frozen framing and palettes for W295. The purpose of glyph 66 and the Eye cipher remain unknown.

## Test as fixed before running

Protocol fixed at 2026-12-04T22:20:49Z, before opening the two Eye transcriptions or running a test. W295 passed the owner gate with 4/4 exact synthetic recoveries and 0/12 readable matched nulls. W292 completed the earlier W273 Eye run with an arithmetic 66 at raw index 1. Its zero histories forced plaintext rank 66, outside both palettes. W004 had already verified the canonical chart and used an external 66 with a different clock. The targeted ledger and map check also found the October 11 mixed plaintext/ciphertext affine crib test. W311 is the single authorized actual-input run of W295's external-indicator two-plaintext-tap protocol. No earlier application of these exact settings was found. [Queue](IDEA_QUEUE.md#w311--frozen-eye-run-for-w295) · [W295](WORK_W295.md) · [W292](WORK_W292.md) · [W004](WORK_W004.md) · [Ideas ledger](../IDEAS.md) · [Research map](../../data/research-map.json)

- Check the W295 freeze against its recorded SHA-256 and verify every declared file size and digest, including both checked-in Kalevala editions and the original code. Check the actual constants and import origins. Use W295's frozen training routine on runes I–XVI to rebuild the serialized EN and FI trigram counts and confirm their digest before loading either Eye file. Cross-check normalization and counts with the separate line-based W295 parser and an indexed recount. Use the original absent cutoffs for both nominations.
- Reconstruct the complete streams independently from the digit triples in `data/derived/trigrams.csv` and from the physical eye rows in `data/derived/messages.json`, with reverse reconstruction of the physical rows as a cross-check. Build the sorted canonical chart from each route. In E1,W1,E2,W2,E3,W3,E4,W4,E5 order drop raw index 0 only, keep raw index 1 as the external 66 at canonical index 0 and keep every later 66 in the arithmetic stream. Check the fixed canonical and arithmetic lengths, repeat-free canonical bodies, and agreement on every rank and raw frame. Validate the packet before launch.
- Pass one opaque ticket, rebuilt counts and frozen cutoffs to the unchanged `solve_packets` in `scripts/work/W295/decode_gate.py` exactly once. Seal its input and attempt before the call and its output before review. With fresh histories of two zeros per body, the unchanged decoder inverts \(c_t=p_t+a p_{t-1}+b p_{t-2}\pmod{83}\) starting at raw index 2. One pair with both taps in 1–82 covers all nine bodies. Each nomination has 6,724 pairs, so the complete menu is 13,448 cells. EN permits 0–25 and 29. FI permits 0–29. Keep all 1,000 score terms, the frozen ordering and tie rule, and the 120 CPU-second cap.
- For a complete result, use W295's independent inverse-polynomial audit of the full census, score and selector and verify any legal forward witness with its `emit`. Forward-replay any offer by directly adding each plaintext cell's three contributions, attaching the fixed indicator, restoring the raw frame, and comparing all physical rows and digits with the independent input. Read the selected packet in full. Readability requires sustained coherent English or Finnish in two complete bodies and a coherent full sentence or multi-clause continuation in a third. Readability with exact replay is SIGNAL. A complete independently verified empty census or an unreadable offer with successful audit is NOTHING in the frozen scope. A cap, incomplete result or audit disagreement leaves the relevant conclusion UNKNOWN. The W295 randomized histogram, Euler-24 and Euler-48+12 controls are the matched nulls for this frozen run. There is no statistical threshold for an exact finite palette contradiction.

### Follow-up A — Validate the physical indicator handoff on matched controls

Before any Eye access, use W295's plant and matched null generators for one English and one Finnish training-source packet at keys (1,82) and (82,1), respectively. Use deterministic W295 RNG namespaces `("W311-wrapper", language, "plant")` and `("W311-wrapper", language, null_kind)`. Keep the same lengths, source proposal bounds, protected regions and distance requirements. Convert each packet into a synthetic CSV and physical JSON pair, using up to eight successive triangles per row pair and one final partial pair when necessary. Use distinct raw frame glyphs 82 through 74. Exercise both transcriptions, the exact chart as fixed by W295 for these synthetic packets, the inner frozen ticket function, W295's independent census and any selected physical replay. Require exact recovery of each planted known text, all six complete null censuses empty, and exact independent structure checks. Generation or control failure is recorded and investigated before launch. Require at least one internal 66 to survive intact. Reject a CSV digit/value disagreement, a single changed JSON orientation, an altered external indicator and an indicator-boundary double. The tests exercise the handoff and earn no new gate credit.

### Follow-up B — Verify where any palette obstruction first occurs

After a complete result, independently certify the first 24 arithmetic positions of each body by finite forward extension. For every frozen key and palette, a predecessor state admits at most one next plaintext glyph because the coefficient of the current glyph is one. Test whether any permitted next rank produces the observed ciphertext rank, starting immediately after the retained indicator with both histories zero. Record the surviving key mask at every prefix length per body and after intersecting all nine bodies. For an empty intersection, report the shortest common prefix length and all smallest body subsets sufficient at that length. Also report each body's earliest empty prefix when it occurs by length 24. A nonempty prefix mask only passes the necessary prefix test. A matching full certificate remains required for any full-packet conclusion. Verify the prefix calculation on the synthetic full witnesses and on exhaustive two-body short tapes over F3 and F5 using literal forward enumeration, including tapes whose separate body masks are nonempty but incompatible. This diagnostic audits the same menu without another frozen solver invocation, any key proposal, or a new Eye test.

## What was run

Run from the repository root with Python 3.9.6. For the first three commands below, set `TMPDIR="$PWD/generated/work_W311/scratch"` and prefix the command with `python3 -B scripts/work/W311/`.

| Command | Scope and runtime |
|---|---|
| `one_shot.py controls` | Matched physical fixture controls, independent model recount and full census audits. Successful run 6.031 wall seconds, with 4.242 CPU seconds in the controls. |
| `one_shot.py run` | Exactly one W295 `solve_packets` invocation on one opaque ticket, at 2026-12-04T22:26:20Z. Complete in 0.023481 selector CPU seconds, under 120, and 0.141680 selector wall seconds. Full runner including validation and independent audits took 2.894 wall seconds. |
| `one_shot.py audit` | Read-only reconstruction and verification of the sealed packet, output, census and prefix certificate. The selector was never invoked by this command. |
| `opening_proof.py` | Run with `python3 -B scripts/work/W311/opening_proof.py`. Used only the sealed compact receipt and frozen palettes to check the fifth-rank contradiction. |

The original freeze SHA-256 `e01ccde503ddced85ee93c8ac566f8ad25c2c4691c96457f675db6bbd9575324` matched the W295 commitment and all 31 declared files matched their size and digest pins. The rebuilt training tables had 3,457 EN types from 228,050 trigrams and 3,064 FI types from 153,452 trigrams. Both normalization routes and the independent tally agreed exactly. Serialized counts matched `8a77957268b67fb85cc1bfd22bc379b4490bc08be04f493a8cdb718279cfc574` before input assembly. The frozen cutoffs were absent. [W295 freeze](../../results/work/W295/freeze.json) · [Attempt](../../results/work/W311/attempt.json) · [Runner](../../scripts/work/W311/one_shot.py)

The first synthetic preflight stopped when the wrapper applied the complete observed chart requirement to a malformed synthetic fixture. The second stopped at an overly strict validation assertion requiring an incompatible short-tape pair in both tiny fields. The wrapper was corrected to use W295's fixed chart on synthetic fixtures, and the tiny check required an incompatible pair across the declared two-field suite. F3 supplies eight such pairs. The recorded test and frozen W295 settings stayed fixed. Both stops occurred before Eye access.

The serialized input and output are write-once files in ignored `generated/work_W311/scratch/`. The attempt and result hold their SHA-256 digests, and the read-only audit rebuilt the input byte for byte and verified the stored output. The four compact receipts total 12,415 bytes. [Controls](../../results/work/W311/controls.json) · [Run receipt](../../results/work/W311/receipt.json) · [Algebraic receipt](../../results/work/W311/opening_proof.json)

## Results

The complete inverse-polynomial replay agreed with the frozen empty census in both nominations. There was no selected packet. Zero Eye bodies were read as plaintext or re-encrypted. The independent physical audit matched all 1,036 raw triangles and 3,108 eye orientations, and rebuilt the physical rows from the CSV triangles. Canonical ranks were exactly 0–82. After dropping raw index 0 from each panel, the 1,027 canonical cells contained nine literal indicators and 1,018 arithmetic ranks. The first arithmetic rank was 5 in every body and passed both palettes at zero reset. All 14 later occurrences of 66 stayed in the arithmetic stream. [Physical audit](../../scripts/work/W311/physical_audit.py) · [Run receipt](../../results/work/W311/receipt.json)

| Body | Removed raw frame | Canonical length | Arithmetic length | Later 66s | First empty prefix EN / FI |
|---|---:|---:|---:|---:|---:|
| E1 | 50 | 98 | 97 | 1 | 9 / 11 |
| W1 | 80 | 102 | 101 | 1 | 9 / 11 |
| E2 | 36 | 117 | 116 | 3 | 9 / 11 |
| W2 | 76 | 101 | 100 | 1 | 11 / 11 |
| E3 | 63 | 136 | 135 | 1 | 9 / 9 |
| W3 | 34 | 123 | 122 | 1 | 10 / 11 |
| E4 | 27 | 118 | 117 | 1 | 9 / 13 |
| W4 | 77 | 119 | 118 | 4 | 9 / 13 |
| E5 | 33 | 113 | 112 | 1 | 9 / 13 |

Using a common key across all nine bodies, the surviving EN counts at arithmetic prefix lengths 0–5 were 6,724, 6,724, 2,050, 215, 24 and 0. The FI counts were 6,724, 6,724, 2,378, 315, 43 and 0. Thirteen two-body subsets suffice at depth five for EN. W2 and W3 are the only pair that suffices at depth five for FI. Even with separately tested keys, every body exhausts each nomination by its 13th arithmetic rank. [Prefix counts and subsets](../../results/work/W311/receipt.json)

Both synthetic plants recovered all 1,018 arithmetic ranks. The physical replay covered all 18 planted bodies and 6,216 eye orientations. All six matched controls completed with empty legal censuses. Histogram moved 781–790 cells, Euler-24 moved 741–747 and Euler-48+12 moved 420–432. The independent audit checked every protected range, the 25% distance floors and the relevant histogram or directed-edge constraints. All four corruptions were rejected. The forward-prefix checks matched literal forward enumeration on 3,368 tiny two-body tapes and all 13,472 joint prefix comparisons. Neither the fixture controls nor the arithmetic proof requires a new synthetic gate. [Control receipt](../../results/work/W311/controls.json)

### Follow-up C — Algebraic replay of the first shared-key contradiction

Rule recorded at 2026-12-04T22:27:02Z after the sealed census and before the additional check. Take the smallest body pair reported by the Finnish prefix certificate at its earliest joint contradiction. Verify from the sealed receipt that the pair has identical earlier arithmetic ranks and differs at the certified cell. With the common key and zero histories, induction on the recurrence gives identical earlier plaintext histories. At the differing cell the history terms cancel, so the ciphertext difference must occur among the differences of two allowed plaintext ranks. Check that necessary condition by direct modular differences over each frozen palette, and independently by the width of the containing rank interval. Agreement gives a certificate for this pair independent of tap enumeration or any suffix. Preserve the completed solver result and run no further Eye key search.

W2 and W3 have the common arithmetic prefix `5 49 75 54`, followed by `69` and `23`, respectively. Their fifth plaintext ranks would have to differ by 46 modulo 83. The smallest absolute integer representative of that difference is 37, while both palettes lie in 0–29. Direct enumeration found 59 distinct difference residues in each palette, with 46 absent in both. The contradiction follows from the shared history before the fifth cell and holds for every tap pair independently of the language scorer. [Independent proof](../../scripts/work/W311/opening_proof.py) · [Proof receipt](../../results/work/W311/opening_proof.json)

## Limits

The negative applies to the fixed canonical chart, marker at raw index 1, arithmetic start at raw index 2, common pair of taps, zero histories and the two frozen plaintext palettes. Other charts, plaintext alphabets, state resets and cipher laws are outside the test. The W295 planted gate remains a success on its own synthetic inputs. This item used its single actual-input authorization and ran no new gate.

I closed before the nominal hour once the complete census, independent replay, synthetic controls and algebraic contradiction were verified. The five-rank proof settles every setting in the frozen menu irrespective of the rest of the packet.

## Next

For a separately motivated fixed chart or reset rule, test whether it escapes the W2/W3 shared-prefix difference condition before developing a synthetic gate. Estimated cost 20 minutes for one declared rule.

WORK_SUMMARY id=W311 verdict=NOTHING readable=no gate=none eye_data=yes minutes=10
