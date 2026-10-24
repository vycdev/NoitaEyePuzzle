# Parameter-free magician procedures, October 24, 2026

**No readable Finnish or English appeared, and no complete message decoded.** The screen executed **14,097,382 distinct configurations** and **126,876,438 message trials**. **7,432,054 configurations** satisfy both exact structural predicates. The longest compatible plaintext prefix is **15 letters**; it is a partial diagnostic, not recovered plaintext. There were **zero ambiguity caps**, zero all-nine decoders and zero unknown-key fits. The original-key gate is unchanged.

The owner/orchestrator authorized this Tier 1 run at **14:35:55 UTC**, with hard deadline **17:35:55 UTC**. The actual batch started 2026-10-24T14:56:55.696052+00:00 and completed 2026-10-24T15:14:45.995907+00:00. The finite task finished before the cap; three hours of elapsed computation are not claimed. One worker used the initially clean main checkout at a4463ac28dc92d5f3de045b0f26190867591a749. No delegation or concurrent implementation worktree was needed. [Scope](../results/magician_procedures_20261024/SCOPE.json), [protocol](../results/magician_procedures_20261024/PROTOCOL.json), [summary](../results/magician_procedures_20261024/SUMMARY.json), [independent verification](../results/magician_procedures_20261024/VERIFICATION.json).

## Overlap and exact skips

The requested prior reports, October 10–17 deck notes, research map and idea ledger were checked before the screen. [Exact dispositions](../results/magician_procedures_20261024/OVERLAP.json) and [baseline hashes](../results/magician_procedures_20261024/BASELINE.json) preserve the audit.

| Earlier procedure | Disposition here |
| --- | --- |
| Cyclic GAK | The old dictionary contains literal S. Its numeric-mix card book is exactly identity because ord(S) mod 83 is zero. Skip ascending/read-top/after/marker-cut with positive dense steps, once for each alphabet: **two exact configurations**. |
| Pure faro powers, held-tail faros and class faros | Earlier Purho/card-trick/dictionary procedures read a letter-dependent position, swap a held card, use a keyword schedule or use Mnemonica. This screen uses one fixed read slot and literal unkeyed decks. Those old menus and stopped solvers are not rerun. |
| Prefix flips and rotations | Existing crib trials, keyword books, pull-three and ASCII-minus-32 constraints retain their original scopes. They are related families, not a universal negative for the fixed numeric maps and frames below. |
| Monge | The prior community note reports an investigation without a complete reproducible cipher rule/result. Both directions are explicitly declared here. |
| Milk / Klondike | These are name aliases; execute one milk procedure, not two independently counted shuffles. |
| Down-under, under-down, spelling and dealt packets | No exact completed fixed-read/numeric-letter tuple was identified in the checked scopes. Collection and letter-name conventions are declared below. |

This is a bounded overlap audit, not a universal claim of novelty or an exhaustive census of every historical source. The two exact cyclic skips were identified before Eye access.

## Exact finite menu

Plaintext is exactly A through Z followed by SPACE, or A through Z followed by Å, Ä, Ö, SPACE. Text is uppercase NFC. There is no punctuation extension, character repair, inferred key, fitted label book or hidden cut table. All cards are distinct numeric labels 0 through 82. The only actual input is the already exposed data/derived/messages.json, SHA-256 b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08. All nine messages and structural facts were historically exposed; there is no blind or held-out claim.

There are **70 recipe declarations**, **25 numeric/name maps for the English alphabet and 20 for the Finnish alphabet**, **18 literal decks**, **83 fixed read slots**, two read timings and two marker frames. This gives **18,824,400 nominal declarations**. Exact alphabet/action-bank comparison merges these to **2,359 banks** and **14,097,384 configurations** before the two historical skips. The **4,727,016 within-menu aliases** are skipped rather than rerun. Complete alias and per-letter bank tables stay ignored and hashed.

| Move | Exact operation on a top-to-bottom list |
| --- | --- |
| Cut left/right by k | Move the first k cards intact to bottom, or the last k intact to top. Reduce k modulo 83. |
| Reverse top k | Reverse exactly the first k cards, without selecting or removing an output card. Zero is identity. |
| Deal k to bottom | Deal the first k cards one by one onto one pile, then put that reversed pile below the remaining deck. |
| Faro in42/out42 | Split into top 42 and bottom 41. Alternate starting from bottom/top respectively, then append the unpaired final top card. In42 is the H used in the preceding cut-conjugate work. |
| Faro in41/out41 | Split into top 41 and bottom 42. Alternate starting from bottom/top respectively, then append the unpaired final bottom card. These are explicit odd-size sensitivities. |
| Over / under Monge | Take the first card into an empty hand; put successive cards alternately above and below it, starting second-card-above for over and second-card-below for under. |
| Milk, also Klondike | Remove top and bottom together, top card preceding bottom card in each pair; put each new pair above the earlier pile. Place the final singleton on top. |
| Down-under | Repeatedly deal the top card, then move the next remaining top card underneath; include the final singleton. Collect either as the physical stack (reverse chronological) or in chronological order. |
| Under-down | Repeatedly move top to bottom, then deal top; include the final singleton. Use the same two explicit collection conventions. |
| Spelling deal | Move one top card to bottom for each character of the declared letter name. This equals a cut by that name’s length and uses the name-length maps. |

For each of the eleven shuffle conventions, test one fixed shuffle, k repetitions, left cut k then shuffle, shuffle then left cut k, and both conjugate orders: right cut k/shuffle/left cut k, or left cut k/shuffle/right cut k. The four elementary cut/reversal/deal recipes plus these 66 shuffle recipes give 70. k repetitions means complete repeated collecting permutations, never discarded cards. This finite set does not enumerate every imaginable card-magic convention.

Numeric maps use the English index with A=0 or A=1 and SPACE=0/27; the Finnish index and the two altar orders with A=0 or A=1 and SPACE=0/27/30; and codepoint mod 83. English-index maps do not silently acquire Finnish letters. For Finnish altar maps, append ÅÄÖ after the 26-letter order. The exact speculative altar orders are ABDMGICRTKEFHJLNOPQSUVWXYZ and ABDMGICKTSEFHJLNOPQRUVWXYZ; neither is authenticated typography. The Finnish codepoint map is explicitly a Latin-1/Unicode extension, not a claim that ASCII contains ÅÄÖ. All numeric vectors are in the protocol.

English letter names are the declared AY/BEE/.../ZED spellings; Finnish names are AA/BEE/.../TSETA with RUOTSALAINENOO, ÄÄ, ÖÖ. SPACE is SPACE or VÄLILYÖNTI. Variants of letter names were not optimized on outputs. The final Finnish SPACE count is ten.

Initial decks are ascending, descending, and one through four repetitions of each of the four declared odd-faro conventions, all applied to ascending order: eighteen distinct decks. Read any single fixed slot 0..82 before or after the move; top and bottom are slots 0 and 82. Reset the same literal base deck for every message. Either discard exactly c0 as metadata, or use its observed numeric value as one initial left cut. Then decode c1 forward, retaining the fifteen header events and carrying state through the body. No second body reset is used.

The shuffle names follow [primary implementation documentation](https://resources.wolframcloud.com/FunctionRepository/resources/Shuffle/) and the [Diaconis–Graham–Kantor paper](https://darkwing.uoregon.edu/~kantor/PAPERS/PerfectShuffles.pdf); the exact odd-size and collection conventions above are local declarations. [Source access receipt](../results/magician_procedures_20261024/SOURCES.json) separates available text from two failed full-text opens. No intended Eye algorithm or developer authorship is inferred from those sources.

## Structural checks and decoding

Write each action as a gather permutation P, so the updated deck satisfies newD[j] = oldD[P[j]]. The complete range from fixed slot r is exactly its orbit under all letter actions. Finite permutations make the generated monoid a group, so joining j with every P[j] computes that orbit exactly. All 83 outputs are reachable precisely when this orbit has size 83.

For a before-move read, adjacent outputs agree exactly when the current action fixes r. For an after-move read, cancel the previous bijection: adjacent outputs agree exactly when the next action fixes r. Thus a universal no-double guarantee is equivalent to **no allowed letter action fixing r**, independently of deck relabeling, marker cut or read timing. This is a guarantee claim; failure does not exclude a particular text avoiding repeats by chance.

Every bank also encrypts 512 fixed-seed synthetic actions while observing all 83 slots. Exact orbit/fixed-site predicates, not a lucky random sample, certify reachability and the guarantee for each configuration. **1,784 banks have at least one passing slot**, giving **103,223 bank/slot pairs**, or 7,432,054 actually tested configurations after the two historical skips. A separate diagnostic finds **50,075 bank/slot pairs** that also have distinct emission sites for every letter. Before-move decoding still has a one-observation delay.

Cuts, dealt packets, cut/shuffle composites and some Monge powers/conjugates satisfy both predicates. Pure top-k reversal cannot reach all 83 labels under these maps. Fixed-slot powers of the four declared faros cannot leave the read slot’s single-shuffle orbit. Under-Monge alone has an 83-cycle and passes both predicates, but all letters select the same move, so it carries no letter information. Structural passes are necessary properties, not decryption evidence.

At each observation the decoder retains every fitting letter and distinct resulting deck state. It merges identical states with exact plaintext-path counts, the common forced prefix and a lexicographic witness. It never guesses a missing action, skips a symbol, repairs an invalid position or resets to resume. If the entire next frontier is empty, decoding halts. For before-move reads, the first symbol checks only the initial deck, each later symbol constrains the preceding letter, and the final letter is unobserved. Lengths below count inferred letters, not that free final letter. Every trial records all nine halt lengths and exact path counts in the ignored compressed scalar table. Uniqueness concerns that compatible prefix; empty prefixes also have one empty path and do not represent recovered text.

Per computation limits are 300 seconds for preparation, 2,700 for the actual batch, 60 per bank and 0.25 per message, with 10,000 states/100,000 expanded nodes. No actual decode or bank reached a cap. UTC and local guards preserve the absolute deadline. **No capped result is treated as zero survivors.**

## Results and reading

| Canonical recipe | Configurations tested | Both predicates | Longest inferred prefix |
| --- | ---: | ---: | ---: |
| cut_left | 245,014 | 89,638 | 5 |
| cut_right | 245,016 | 89,640 | 3 |
| reverse_top | 245,016 | 0 | 5 |
| deal_bottom | 245,016 | 89,640 | 10 |
| fixed:in42 | 11,952 | 0 | 2 |
| power:in42 | 245,016 | 0 | 2 |
| cut_then:in42 | 245,016 | 168,984 | 8 |
| then_cut:in42 | 245,016 | 168,984 | 11 |
| conjugate:in42 | 245,016 | 245,016 | 10 |
| opposite_conjugate:in42 | 245,016 | 245,016 | 9 |
| fixed:out42 | 11,952 | 0 | 2 |
| power:out42 | 245,016 | 0 | 6 |
| cut_then:out42 | 245,016 | 166,968 | 9 |
| then_cut:out42 | 245,016 | 166,968 | 10 |
| conjugate:out42 | 245,016 | 166,968 | 10 |
| fixed:in41 | 11,952 | 0 | 2 |
| power:in41 | 245,016 | 0 | 6 |
| cut_then:in41 | 245,016 | 166,968 | 9 |
| then_cut:in41 | 245,016 | 166,968 | 10 |
| conjugate:in41 | 245,016 | 166,968 | 8 |
| fixed:out41 | 11,952 | 0 | 2 |
| power:out41 | 245,016 | 0 | 5 |
| cut_then:out41 | 245,016 | 163,224 | 9 |
| then_cut:out41 | 245,016 | 163,224 | 9 |
| conjugate:out41 | 245,016 | 158,544 | 13 |
| opposite_conjugate:out41 | 245,016 | 158,544 | 14 |
| fixed:monge_over | 11,952 | 0 | 1 |
| power:monge_over | 245,016 | 0 | 3 |
| cut_then:monge_over | 245,016 | 118,656 | 11 |
| then_cut:monge_over | 245,016 | 118,656 | 10 |
| conjugate:monge_over | 245,016 | 91,656 | 10 |
| opposite_conjugate:monge_over | 245,016 | 91,656 | 12 |
| fixed:monge_under | 11,952 | 11,952 | 2 |
| power:monge_under | 245,016 | 89,640 | 7 |
| cut_then:monge_under | 245,016 | 121,104 | 10 |
| then_cut:monge_under | 245,016 | 121,104 | 11 |
| conjugate:monge_under | 245,016 | 245,016 | 11 |
| opposite_conjugate:monge_under | 245,016 | 245,016 | 9 |
| fixed:milk | 11,952 | 0 | 2 |
| power:milk | 245,016 | 0 | 3 |
| cut_then:milk | 245,016 | 212,832 | 14 |
| then_cut:milk | 245,016 | 212,832 | 11 |
| conjugate:milk | 245,016 | 91,656 | 13 |
| opposite_conjugate:milk | 245,016 | 91,656 | 15 |
| fixed:down_under_stack | 11,952 | 0 | 2 |
| power:down_under_stack | 245,016 | 0 | 3 |
| cut_then:down_under_stack | 245,016 | 177,048 | 9 |
| then_cut:down_under_stack | 245,016 | 177,048 | 11 |
| conjugate:down_under_stack | 245,016 | 245,016 | 12 |
| opposite_conjugate:down_under_stack | 245,016 | 245,016 | 13 |
| fixed:down_under_queue | 11,952 | 0 | 3 |
| power:down_under_queue | 245,016 | 0 | 3 |
| cut_then:down_under_queue | 245,016 | 193,320 | 11 |
| then_cut:down_under_queue | 245,016 | 193,320 | 10 |
| conjugate:down_under_queue | 245,016 | 88,200 | 12 |
| opposite_conjugate:down_under_queue | 245,016 | 88,272 | 11 |
| fixed:under_down_stack | 11,952 | 0 | 1 |
| power:under_down_stack | 245,016 | 0 | 3 |
| cut_then:under_down_stack | 245,016 | 177,480 | 14 |
| then_cut:under_down_stack | 245,016 | 177,480 | 10 |
| conjugate:under_down_stack | 245,016 | 89,568 | 12 |
| opposite_conjugate:under_down_stack | 245,016 | 89,568 | 9 |
| fixed:under_down_queue | 11,952 | 0 | 1 |
| power:under_down_queue | 245,016 | 0 | 7 |
| cut_then:under_down_queue | 245,016 | 197,496 | 11 |
| then_cut:under_down_queue | 245,016 | 197,496 | 13 |
| conjugate:under_down_queue | 245,016 | 245,016 | 11 |
| opposite_conjugate:under_down_queue | 245,016 | 245,016 | 11 |

Rows assign exact aliases to their first declared bank/recipe; they are not independent key counts. The opposite-conjugate out42 and in41 recipe names add no distinct bank, so the canonical table has 68 rows for 70 declared recipe names. [Per-bank counters](../results/magician_procedures_20261024/BANK_RESULTS.csv), [structural counts](../results/magician_procedures_20261024/STRUCTURAL.csv) and the ignored bank/alias tables retain the finer scope. Every complete message count is zero.

Final configurations are ranked by total inferred letters over all nine messages, then the frozen English/Finnish gram score of the canonical witnesses, then ID. The language score only orders displays; it is not a likelihood or optimization over ambiguous plaintext paths. The original runner inserted longest individual prefix before language as an extra tie-break. Its diagnostic selection is preserved; [the final reading protocol](../results/magician_procedures_20261024/READING_PROTOCOL.json) reconstructs the exact owner-requested ordering from all scalar rows at or above the top-fifty length boundary. No action, map, model, message or scorer was changed.

All nine prefix displays for the final fifty configurations and the top fifty individual outputs were read: **500 displayed items**, deduplicated by exact text for inspection. The longest prefixes, uniqueness and text assessment are pinned in [the inspection receipt](../results/magician_procedures_20261024/INSPECTION.json). The longest two distinct selected strings, both from west2 and both uniquely determined, are ÖBBQEIIZIWGCSMD and ÖBBOGTTZTWCDQHM. Both use left cut k/milk/right cut k, the out41 initial deck after one shuffle, fixed slot 66, after-move emission and c0 metadata, with different literal Finnish/altar number maps. They halt at the next observation. There is no sustained Finnish or English, no complete valid message and no all-nine decoder. Isolated familiar fragments among these short prefixes are not a signal.

## Controls, preservation and reproduction

Before the sole actual batch, **3,888 exhaustive three-card decoder cases**, **4,718 known-procedure synthetic round trips**, **67,146 full-card scatter comparisons**, four eight-card shuffle vectors and three odd-83 formula vectors passed. Exhaustive tiny permutation states independently verify the orbit and double criterion. These controls supply zero original-key recovery-gate credit.

After enumeration, a separate pure-action preflight adds [11,620 independent physical action comparisons](../results/magician_procedures_20261024/INDEPENDENT_ACTIONS.json), covering all seventy recipes, every k=0..82 and two decks without reading Eye input. The independent verifier checks every compressed scalar row, bank coverage, totals and final length threshold. A separate physical-deck implementation checks **500 selected outputs**, including exact ambiguity counts, longest-prefix halt, canonical witness and re-encryption. It does not reuse the primary card-position translation method. 15 preserved prior note/source hashes also pass.

The ordinary process helper failed before launching any work; Node’s child-process fallback was used. One one-second control launcher timeout and the pre-target Finnish SPACE-name count defect are preserved, with all intermediate sources and receipts. Subsequent pure inverse/score caching and exact-history skips were checked before Eye access. [Implementation history](../results/magician_procedures_20261024/IMPLEMENTATION_ATTEMPTS.json). The summary’s exact-alias field includes the two historical skips; VERIFICATION separates 4,727,016 within-menu aliases from those two skips. No historical result is regraded.

Reproduce with Python 3.12 standard library in a fresh owned output directory using the committed [runner](../scripts/magician_procedures_20261024.py) and [verifier](../scripts/verify_magician_procedures_20261024.py). Receipts use exclusive creation. A new authorized reproduction must declare its own dates/caps rather than bypass the retained expired deadline. [Generated size/hash manifest](../results/magician_procedures_20261024/MANIFEST.json) and [exact commands](../results/magician_procedures_20261024/REPRODUCTION.json) cover ignored trials, bank tables, logs, displays and source attempts.

This closes the declared literal menu only. No private fixture, historical answer, game process, Steam login, login-dependent download, contact or external post occurred. No unknown original key was fitted or recovered; the original-key gate is unchanged. The next single proposed agent-only task is **Elmsley binary in/out-faro letter actions**, with an explicit odd-83 convention and synthetic preflight. It is a different composition rule from the tested powers/cuts and requires the next orchestrated direction; it is not started here. Finish map/documentation checks, artifact budget, commit and push, then stop this run.
