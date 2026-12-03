# W065 — Try the Three-Eye names in a shared-partner deck (Codex worker, GPT-6.2 Sol, 2026-12-03T09:46:52Z–2026-12-03T10:08:45Z UTC)

## Result

None of the four Three-Eye settings produced a coherent English or Finnish body. Independent replay reproduced all nine panels under each setting.
The literal menu is closed. Permuting or rephasing the same partner slots cannot give ordinary prose under either supplied reset, even with glyph 66 treated as metadata.
Every body forces at least 19 exceptions to the generous 53-character prose set. The longest possible uninterrupted span allowed by the capacity check is 30 cells.
These bounds concern the read-then-swap rule and the stated site and alphabet assumptions. The Eye cipher and the role of glyph 66 remain unknown.

## Test as fixed before running

Recorded 2026-12-03T09:49:26Z. The supplied-key test uses [F2143-15 and I2143-2](../gather/GATHER_2143.md), [F2253-19](../gather/GATHER_2253.md), [W004](WORK_W004.md) and the [W065 queue row](IDEA_QUEUE.md#-w065--try-the-three-eye-names-in-a-shared-partner-deck). Ritter's single-table example supplies the read-then-swap order. The three game display-name components supply the literal stream by adaptation. I2143-2 in [the ideas ledger](../IDEAS.md) proposes the next-reader union test with source supplied. Targeted ledger and [research-map](../../data/research-map.json) queries for that idea, Ritter, shared partners and the component-name concatenations found no prior execution of this combination. W004 applies KOLMISILMÄ through modular subtraction and an interrupted digit clock. Earlier KOLMISILMÄ deck screens in the ledger use different moves, including equal-width overhand packets and a splay tree.

Use [trigrams.csv](../../data/derived/trigrams.csv) in canonical E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Drop CSV index 0 only, as specified by the queue default. Encrypt or decrypt every remaining cell, starting with glyph 66 at clock 0. Preserve the raw index-0 glyph as framing metadata for full-panel replay. Use the ascending chart of all 83 distinct body trigram values and W004's alphabet A–Z, Å, Ä, Ö, space and unused printable ASCII in code-point order through 83 entries. Keep spaces, punctuation and all filler characters verbatim. Replay against the physical triangles rebuilt from the stored rows of [messages.json](../../data/derived/messages.json) and compare the complete raw panels and body streams. Read the derived data only. The corpus normalizer writes derived files and is outside this item's write scope.

Try exactly four settings. At every body start, reset to ascending chart ranks or stably move the distinct character ranks of KOLMISILMÄ to the front in first-occurrence order K,O,L,M,I,S,Ä. Use the cyclic partner stream KOIPISILMÄSYDÄN or its reversed-word decoy SYDÄNSILMÄKOIPI, both starting at the first character. Clock t reads the card in plaintext slot p, then swaps p with the fixed slot given by the W004 rank of the stream character at t mod 15. The partner index names a slot, regardless of which card currently occupies it. Allow identity swaps. Decrypt by looking up the observed card's current slot and applying that same move. No per-body parameter selection.

Before accessing Eye values, run one complete supplied-key nine-body plant for each setting. Use the W004 83-character alphabet, an ascending nonconsecutive synthetic glyph chart, eight authored upper-case English or Finnish bodies longer than two schedule cycles, and a ninth that traverses all 83 slots in both orders. Recover every character, verify the independent encoder against the forward encoder, and require every wrong setting to change at least one body per plant. Check inverse updates, self-swaps, the first schedule wrap and reset boundaries. The separate replay keeps a card-to-site map and implements the partner sequence and deck ordering independently from the decode path. Cross-check the no-double identity at every adjacent position in both plants and target streams. After a read, its output card is in the partner slot, so the next glyph equals it if and only if the next plaintext rank is that slot.

Use 99 bodywise shuffle packets, generated using the existing constrained shuffle with successive 64-bit draws from master seed 20261203065 and a cap of 10,000 attempts per body. Shuffle all body positions, including cell 0. Preserve per-body length, full glyph histogram and no adjacent repeats. The per-panel raw frame is metadata, and the shuffle may change opening equality and first glyph. Apply all four settings and both forward replays to every null. Record the seeds and checks. Use no p-value for this literal trial. For comparing outputs, count characters outside letters of either case in the W004 alphabet plus space and ordinary punctuation (. , ! ? ' " : -). Use this descriptive count to order the null examples for inspection, examining the closest two bodies under each setting and any null setting with two zero-count bodies. The count is separate from prose judgment, which uses complete verbatim output.

Read all 36 Eye bodies. Require two complete coherent English or Finnish bodies under one setting, a coherent continuation of at least one intelligible sentence or multi-clause passage in a third, and independent exact replay of all nine panels. Read every candidate claimed readable. Isolated fragments receive no credit. Halt widening on a credible readable lead and verify it independently. With completed controls and zero verified readings, report NOTHING for these four settings. A failed implementation control blocks interpretation. The four settings are supplied, with no fitted Eye key and no recovery-gate experiment.

## What was run

Run with Python 3.9.6 from the repository root. The following commands run sequentially in one process each. The fourth command reads the second and third receipts.

```sh
python3 -B scripts/work/W065/screen.py
python3 -B scripts/work/W065/support.py
python3 -B scripts/work/W065/windows.py
python3 -B scripts/work/W065/partner_capacity.py
```

The first launches took about 7.0, 1.5, 3.2 and 5.7 seconds, respectively. Their UTC starts from `date -u` were 09:50:55Z, 09:56:45Z, 10:00:20Z and 10:05:02Z. The independent physical route rebuilt the trigrams from the stored orientation rows and agreed with every CSV value. Canonical body lengths were 98, 102, 117, 101, 136, 123, 118, 119 and 113. The chart was exactly 0–82. A full rerun reproduced all four receipts apart from timings and the relocation of the bulk file into the ignored directory. The compact receipts total 290,071 bytes. The bulk outputs are in the Git-ignored `generated/work_W065/scratch/` path with a byte count and SHA-256 in the base receipt. [Base receipt](../../results/work/W065/base_receipt.json) · [Support receipt](../../results/work/W065/support_receipt.json) · [Window receipt](../../results/work/W065/window_receipt.json) · [Partner-capacity receipt](../../results/work/W065/partner_capacity_receipt.json)

## Results

### The four literal settings

The 36 supplied-key plant bodies recovered all 3,604 characters. The other three settings changed every body of every plant. The plants exercised 32–35 identity swaps and 33–34 adjacent doubles per setting. The next-reader identity held in the plants, Eyes and all shuffles.

Independent exact replay passed for 36 Eye bodies and 3,564 shuffle bodies, covering 410,800 body glyphs and their 3,600 separately retained frame glyphs. All 99 shuffles preserved all nine body histograms and had zero adjacent doubles. They changed 997–1,016 body cells per packet and used at most 30 attempts for any body. The receipt records the seeds and attempts.

I read all 36 Eye outputs verbatim and found no coherent body or sustained passage. For example, E1 begins `_F3[Nh Y@-cKP#Fn3` under the ascending/forward setting and `_M3[Qh Z@-ch-#Bn` under the keyword/reverse setting. All four settings emit `_` at clock zero in all nine bodies because both resets place card 66 at site 66. The eight closest null bodies under the descriptive count also had no coherent passage. No null output had zero outside-set characters under the diagnostic, so no additional read was triggered by that rule.

| Reset and partner stream | Coherent Eye bodies | Eye characters outside the prose diagnostic, per body | Shuffle characters outside it, per body |
| --- | ---: | ---: | ---: |
| Ascending, forward words | 0/9 | 34–50 | 26–56 |
| Ascending, reversed words | 0/9 | 31–52 | 25–58 |
| KOLMISILMÄ, forward words | 0/9 | 30–51 | 24–60 |
| KOLMISILMÄ, reversed words | 0/9 | 31–50 | 25–57 |

The counts describe the outputs. The verdict uses manual reading and exact replay.

### Partner order and ordinary-prose support

The 53-character test found 19–24 forced first appearances per body. Optional interval congestion increased these lower bounds in some bodies and brought the aggregate from 195 to 206–211 across the nine bodies. In the 38-character test, the bounds were 29–46 per body. Dropping leading 66 changed none of the first-appearance counts because glyph 66 also occurs later in each body.

| Framing | Ascending reset, 38 / 53 slots | Keyword reset, 38 / 53 slots |
| --- | ---: | ---: |
| Canonical body | 332 / 210 | 334 / 211 |
| Reset after glyph 66 | 326 / 207 | 328 / 206 |

Each pair of full bodies requires 70–82 shared reachable glyphs in either framing. Even with an arbitrary common reset and 11 partner slots outside the 53 prose slots, zero of 36 pairs meets the 64-card limit, including when up to two exceptional reads per body are allowed. With 61 prose slots and 11 possibly additional partner slots, 2/36 pairs meet the zero-exception capacity condition. With 67 plus 11, 27/36 do. All 36 pairs fail at either of those prose widths when the partner slots are within the prose slots.

Bounds matched the true minimum on all 2,048 four-card ciphertexts in the declared finite check. The interval cuts strengthened the first-appearance count in 320 cases. The pair formula passed all 6,144 tiny inventory-mask cases, and 16 known-key English and Finnish bodies with noncyclic partners yielded zero forced exceptions. The independent whole-body sweep reproduced all 2,048 tiny and all 72 Eye bound counts.

### Contiguous prose and narrower partner capacity

Both framings and both resets gave the same longest-window upper bounds. The table covers 473,508 nonempty window checks across the settings. The 53-character scope admitted 20-cell spans in just two bodies, E3 and E4. No scope retained a span of 40 or 60 cells. The window implementations agreed on every start. All 15,360 four-card window checks and 32 authored prose-span checks passed.

| Prose slots | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 38 | 10 | 10 | 18 | 7 | 15 | 8 | 19 | 11 | 10 |
| 53 | 14 | 10 | 18 | 18 | 30 | 18 | 21 | 12 | 18 |

The partner-site constraint raised four whole-body lower bounds and removed four clean windows across the 3,125 five-card ciphertexts. In the fixed example `2,3,4,2,3`, the broader capacity condition permits reads 3–4 as a clean zero-based interval including both endpoints. The partner-site cut at clock 3 forbids it and raises the minimum from two to three exceptions, matching the exact enumeration. Across 100,000 source–schedule pairs, 46,875 window checks and 32 authored-span checks, the strengthened tests made no false exclusions. The extra constraint raised zero Eye lower bounds and removed zero Eye windows in the 72 cases, so the largest Eye change was zero.

## Follow-up — Bound ordinary prose without choosing the partner clock

Recorded 2026-12-03T09:55:00Z, after reading the four-setting outputs and before computing the following bounds. This asks whether phase, word order, an arbitrary stream over the same partner sites, or the W004 indicator framing could rescue ordinary prose. It uses no key selection, no plaintext fitting and no extra decode menu. The ledger's step 1574 uses first emissions as guesses for a different practice deck. Here we use a forced first-read identity and prove an order-sensitive bound without guesses. [Ideas ledger](../IDEAS.md)

Keep the W004 alphabet and the two reset decks. Permit every update to use any site in the 11 distinct ranks of KOIPISILMÄSYDÄN, even a different partner stream in each body. Evaluate both the queue body and a sensitivity view that treats the initial 66 as metadata and resets immediately after it. Use two fixed prose character sets: the first 30 W004 ranks plus . , ! ? ' " : -, and that set with W004's lowercase letters added. They have 38 and 53 slots, respectively, and include all 11 partner sites. Other characters are allowed as exceptions when calculating the lower bound. If a body has even one forced exception it can't consist entirely of the named character set. Report counts for every body and scope, and how much the order-sensitive bound adds to first occurrences alone.

A card starting outside the partner sites stays in its original slot until it is emitted, because the other endpoint of each swap is the slot being read. Every first appearance of a card initially outside the prose slots therefore forces a read outside those slots. Track the first appearance coordinates directly. For a stronger count, consider the capacity of the prose slots just before an emission. Unseen cards initially in prose slots outside the partner set are pinned there. The card emitted one step ago also occupies a prose slot. For a glyph to be read from a prose slot at its subsequent appearance, it must stay in the prose slots between appearances, as reentry requires a read. Its optional residence interval starts two clocks after its last emission and ends at the repeat, both inclusive. A possible first prose read of a card initially in a partner site has an optional interval from clock zero to its first read. Immediately consecutive repeats are guaranteed prose reads and need no optional interval. At any selected clock cut, the optional intervals of genuine prose reads fit in the prose capacity after subtracting the pinned cards and the prior emission. For any cut set the count of distinct optional intervals it intersects minus the sum of discretionary capacities lower-bounds additional exceptions. Maximize this bound by a dynamic program over increasing cuts. Retain the cuts and replay the counting certificate by walking the physical glyphs and constructing the intervals independently. A certificate describes only counts and clock positions.

For a separate support bound allow an arbitrary common 83-card reset, arbitrary reader naming and at most 11 fixed possible partner sites. If the read sites lie in a fixed alphabet of width w with no exceptions then all emitted cards start inside the union of reader and partner sites. This union has size at most w if the partners belong to the prose sites, or w+11 with unknown overlap. Under the common reset this is one inventory for both complete bodies. More generally, if either body may use up to e exceptional reads, each occurrence of a distinct glyph initially outside the union in a body requires a first exceptional read in that body. For two observed glyph sets of sizes n1 and n2 and overlap i, the inventory would have to cover at least r1=max(0,n1-e) and r2=max(0,n2-e). The required inventory size is at least max(r1,r2,r1+r2-i). Use all 36 pairs under both framings, widths 38/53 (W004), 61 (mixed-case A–Z with space and eight marks) and 67 (same plus both cases of Å, Ä and Ö), with e=0,1,2,4,8 and both overlap scopes. A width fails at a given e exactly when all 36 pairs exceed its capacity bound. Any remaining pair meets just the tested necessary condition.

Validate before computing Eye certificates. Exhaust all length-five ciphertexts on four cards, two reset orders and all length-five schedules over two partner sites, with three prose sites. For every ciphertext, require the lower bounds to be at most the true minimum number of exceptions and require agreement with exhaustive enumeration of clock-cut sets. Audit the two-set inventory formula with exhaustive masks on a five-card universe. Run known-key prose bodies under seeded noncyclic partner schedules and require zero forced exceptions. Include a four-card witness in which the interval bound exceeds the first-appearance count and verify its actual optimum by exhaustive enumeration. For full data, independently replay every cut claim and pair count from physical glyphs. This is an exact necessary-condition test with exhaustive and supplied-key controls. It makes no statistical claim about the Eyes versus nulls.

## Follow-up — Bound a clean passage between arbitrary prefix and suffix material

Recorded 2026-12-03T09:59:05Z, after the whole-body support test and before the window test. The previous bound forces exceptions somewhere in every body. Test whether those exceptions could all be outside a long contiguous stretch. Keep the two W004 reset decks, two framings and two prose character sets from the previous follow-up. Use all nine bodies and every nonempty contiguous window. Outside each window, readers may use all 83 ranks and any partner in the same 11-site support. Inside the window, all readers must use the selected prose set.

At every clock retain the same minimum mandatory occupancy from the preceding proof. For a test window, include every possible-first or repeat optional interval whose emission falls inside the window, even if the required residence starts before it. Rule out the window if it contains a forced first exception or if those intervals would exceed the available capacity at any clock. Report the longest window meeting both conditions for every body and scope, and how many bodies retain a window of 20, 40 and 60 cells. These lengths describe the certificate's resolution. The literal prose verdict above remains the same. A window that passes the capacity test remains a possible span under this relaxation.

Independently replay the result bottom-up by extending every start until a forced miss or first capacity violation, using prior occurrences and pinned origins rebuilt from the stored physical rows. Check every possible window for all 1,024 five-clock ciphertexts on four cards against the true longest clean span obtained by enumerating every source and every partner schedule. Also plant each of the eight authored prose bodies between two fixed out-of-prose strings under seeded arbitrary partner streams, and verify that the whole known clean run remains admitted for both decks and both prose sets. As a second check on the earlier whole-body bound, find the minimum interval deletions needed to fit the same capacities by a sweep that discards the latest-ending interval whenever a cut is too full. Independently compare this count to the earlier cut certificate on all 2,048 tiny cases and all 72 full scope–body cells. Report any difference as slack in the cut bound. There is no plaintext recovery or statistical comparison.

## Follow-up — Test the partner sites' own residency constraint

Recorded 2026-12-03T10:03:23Z, after the first window check and before computing this narrower constraint. The prose-capacity relaxation sometimes admits a window that no sequence of partners can realize. Predeclare a synthetic check with five cards, ordinary sites 0,1,2, partner sites 0,1, increasing reset, and ciphertext 2,3,4,2,3. Sites 3 and 4 are forced at their first use. Both 2 and 3 cannot remain ordinary at the last two reads because they would have to remain among the two partner sites while 4 also enters those sites. The whole-body minimum in this example is three exceptions, compared with two from the prose-capacity bound.

Immediately after any emission the card just emitted resides in a partner site. It can leave the partner sites for another ordinary slot only at a swap whose read site is ordinary and outside the partner set. A first forced outside read or an adjacent double cannot perform that transfer. For every optional residence interval, truncate its end at the first opportunity for such a transfer after the previous emission, including that clock's pre-read cut. For a first read of a card starting at a partner site, count opportunities from clock zero. At each cut, at most 11 such extra intervals can coexist in the partner sites, minus the previous output's mandatory presence when the cut is after clock zero. Count this as a second independent necessary condition for a whole body and in every window. Retain the greater whole-body lower bound between the two separate cut calculations. A clean window must pass both occupancy tests.

Require the synthetic witness to rule out the last two reads as a clean window, and independently enumerate all five-cell plaintexts and partner sequences on the same five-card deck. Check every bound against the true minimum number of exceptions and every admitted-window upper bound against exact feasible stops. Include the 32 authored-span checks from the preceding follow-up. For the Eyes, use exactly the preceding 72 scope–body cells. Cross-check with a separate occupancy sweep through the physical glyph rows. Report the number of strengthened whole-body bounds and windows removed, including zero, with the largest change. No further decoded settings or keys are inferred.

## Limits

The direct decryption result covers the four complete literal settings. The support results assume a common reset where stated, one read and one swap per glyph, and the specified restriction on which sites may be used for prose and partners. The local bounds allow arbitrary prefix and suffix material under the same mechanism. An admitted window has met necessary occupancy conditions only. Different alphabet representations, partner supports, deck updates and cipher families remain open. No key was fitted to Eye data and no recovery gate was run.

## Next

No further W065 run. The arbitrary-order checks already cover every phase and permutation of the Three-Eye stream on its 11 sites, and the separate framing check covers skipping glyph 66. Further trials that might evade the obstruction require a different source representation or update law. This is why the item closes before the hour.

WORK_SUMMARY id=W065 verdict=NOTHING readable=no gate=none eye_data=yes minutes=22
