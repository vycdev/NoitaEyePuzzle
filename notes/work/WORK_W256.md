# W256 — Put the affine opening bank through a prose-source challenge (Codex worker, GPT-6.2 Sol, 2026-12-04T05:27:51Z–2026-12-04T06:14:00Z UTC)

## Result

The Finnish prose bank qualified on all 16 primary plants, with the correct opener selected alone every time.
It predicted 402 withheld characters without error and every truth-removed primary bank was empty.
Fresh banks with two short late-branch replacements produced two false singletons. Exact continuation checks after eight extra glyphs removed those two, while other late variants still fit.
A two-slot change to one supplied planted deck produced a full synthetic equivalent text differing in 16 of 1,027 characters.
The qualification covers the planted affine model and the stated bank. Applicability to the Eye Messages and full unknown-text recovery remain untested.

## Test as fixed before running

Fixed at 2026-12-04T05:28:55Z before normalization, sampling, key generation or menu scans. W122 tested supplied affine openings, and W240 qualified a verse bank with single-branch rivals. Its close rivals yielded false singletons, and one pair of jointly changed tails fit when neither isolated change fit. W205's intended disjoint-verse qualification was blocked by overlapping earlier occurrence coverage. The IDEAS ledger's entry 67 and the research map's Gutenberg 45046 source experiments use different priors or mechanisms. The new comparison combines later Finnish Grimm prose plants, earlier prose distractors, separate verse distractors and simultaneous edits on two branches. No Eye inputs enter any stage.

- Read exactly local PG45046 and PG7000. From Grimm take the 50 numbered story bodies, removing the Gutenberg wrapper, title matter, contents, standalone story headings and Roman-numeral subheadings, and the final pre-footer Gutenberg credit. Keep complete nonempty story paragraphs, including dialogue and quoted verse within the stories. Apply the W122 FI30 ordering, NFC uppercase and collapsed spaces. Choose the inter-paragraph split closest to half the cumulative normalized character mass, excluding inter-paragraph separators, breaking a tie toward the earlier boundary. Draw within paragraphs, using the W240 source routine's uniform eligible offsets and longest available two-, one- or zero-character suffix, with word starts for roots. Use W240's heading-filtered, normalized 50 Kalevala runes as a separate verse rival pool, with rune boundaries intact.
- Use seeds 256010–256025, distinct `W256:<seed>:<role>` Python Random streams, and first bank-supported W122 full-length, nine-panel tree from later Grimm within 128 pre-cipher attempts. For each attempt, inspect private terminal branches in recursive W122 tree traversal order. Use the first two with a nonempty wrong-tail library at their first word start after the fork inside the 24-cell prefix. At each branch use distinct wrong, equal-length tails from earlier Grimm at the longest supported context, preserving the stub and fork. Sample 15 distinct pairs uniformly without replacement from the Cartesian product of the two sorted libraries, with each pair changing both branches. A product below 15 is unsupported. Draw eight distinct complete 24-cell earlier Grimm trees and eight distinct complete PG7000 trees, excluding duplicates against the entire bank, within 64 draws per pool per source attempt. Shuffle the resulting 32 entries. Only source support determines acceptance. Mark exhausted tickets unavailable and retain the denominator of 16.
- Encode under W122's FI30 affine read `(a*p+b) mod 83`, emit and remove, then insert at fixed zero-based depth outside the full palette. Use a uniformly drawn schedule from the full span-filtered physical-reversal representative menu and a fresh uniformly shuffled 83-card deck reset per panel, with no frame action. Keep W122's lengths (98, 102, 117, 101, 136, 123, 118, 119, 113). Generate the independent-deck control by independently permuting glyph identities in each panel, fixing glyphs through its first private cell as in W240. This keeps tree and per-panel equality structure. Independently replay the corresponding nine physical decks for the full control. On both wires also measure the W240 separate-deck ablation with one common schedule. Its exact training menus must agree across the matched wires.
- Fit only cells 1–24 with the W240 exhaustive two-way binding and separately traced equality-pattern census, comparing every legal and rejected membership in both deck modes. Physically replay every surviving membership and the complete plant key, including its mirror. Seal training decisions before opening ciphertext cells 25–32. Use W240's W122 joint forcing and unanimity across all surviving settings, with blanks carried by inconsistent/stalled settings as prescribed. Use the same rule for all leave-one-out banks to seal truth removal without disclosing the answer index. Reproduce forcing with its independent literal implementation. Score only after all available forecasts are sealed. Separate deck mode means all panel constraints must fit independently under the same affine schedule. Training-only gate decisions never use withheld glyphs.
- First check 24 exhaustive fresh five-card, three-reader, three-panel cases (256800–256823), using a four-member bank with truth, one joint two-panel edit, and two full rival trees, and independently anchored relabelings. Enumerate all 120 initial decks per member and schedule, for both reset modes, and replay certified continuation cells across all compatible complete keys. Each primary ticket gets 90 aggregate CPU seconds across its stages. Cap or unavailability leaves an incomplete ticket UNKNOWN and prevents qualification. Require at least 12/16 sole true training results in the common-deck truth-present arm, at most 1/16 false sole in the truth-removed arm, and at least 11/16 truth-present packets with eight or more correct supported forecasts across three or more panels and no errors. Require zero truth-present forecast errors overall. Independently verify all qualification evidence. This qualifies only the bank prerequisite and grants no owner recovery-gate credit.

## What was run

Python 3.9.6 on PATH and the system C compiler ran from the repository root. The two books were the only text inputs. W122 supplied the alphabet, geometry, schedules and independent literal replay. W240 supplied the source matcher, two-mode census, forcing and bounded exact continuation queries. The task used the first 16 source-supported plants without resampling on the label range, fit or forecast.

In a checkout with empty W256 output directories, create `generated/work_W256/tmp` and `results/work/W256`, and ignore everything under `generated/work_W256/`. Then run these commands. The drivers use exclusive output creation.

```sh
export TMPDIR="$PWD/generated/work_W256/tmp"
cc -O3 -std=c99 -Wall -Wextra -Werror -fPIC -shared scripts/work/W240/menu.c -o generated/work_W256/menu.so
cc -O3 -std=c99 -Wall -Wextra -Werror -fPIC -shared scripts/work/W256/profiles.c -o generated/work_W256/profiles.so
python3 -B scripts/work/W256/study_prose.py run
python3 -B scripts/work/W256/library_pairs.py
python3 -B scripts/work/W256/closest_pairs.py
python3 -B scripts/work/W256/late_banks.py run
python3 -B scripts/work/W256/key_sweep.py
python3 -B scripts/work/W256/continuations.py run
python3 -B scripts/work/W256/source_overlap.py
python3 -B scripts/work/W256/late_library.py
python3 -B scripts/work/W256/distance_ties.py
python3 -B scripts/work/W256/continuations.py run --compensated
python3 -B scripts/work/W256/veto_all.py
python3 -B scripts/work/W256/longer_horizons.py run
python3 -B scripts/work/W256/hard_reset.py
python3 -B scripts/work/W256/witness.py build
python3 -B scripts/work/W256/witness.py verify
python3 -B scripts/work/W256/nearby_keys.py
```

On the primary run, each solver stage had separate input and output files. All 16 training results were sealed before the forecast stage opened cells 25–32. All forecasts, including each possible one-member deletion, were sealed before scoring. The stages withheld answers procedurally in the shared workspace. The receipts record seed ranges, source and code pins, CPU budgets and hashes along the seal chain. No Eye input entered any stage.

Two implementation errors interrupted optional follow-ups. A cache assignment typo stopped the first planting-schedule sweep before its first full-size receipt. The corrected sweep repeated the tiny oracle and restarted that packet under the same test. A missing audit import interrupted scoring after all longer-horizon cipher-only queries had sealed. Scoring resumed from the existing seals. [W122 predecessor](WORK_W122.md) [W240 predecessor](WORK_W240.md) [W205 source-overlap closeout](WORK_W205.md)


### Follow-up 1 — Count every paired natural replacement

Fixed at 2026-12-04T05:32:56Z while the primary source draws were running, before seeing primary fit or forecast results. On the existing 16 prose plants, hold the seven unaltered panels and the two selected branch stubs fixed. Test the entire source-supported Cartesian product at the primary first word boundaries, also adding the isolated single-branch edits and the unedited truth as comparisons. Use the complete affine menu. Factor the census into a schedule frontier and a join of new partial slot-to-glyph bindings from the two branches. Check the frontier independently with literal tracing. Enumerate all branch tails again by literal physical tracing and check every ordered pair of locally admissible tails by direct map compatibility. Replay each accepted pair physically. Check the factorization against explicit five-card deck enumeration on 24 fresh small cases (256850–256873), checking compensation and rejections in either map direction. Store exact union counts, distances, schedule multiplicities, and whether both single-branch versions fail across the complete menu. Count a compensated pair only when both isolated edits fail. For each packet compute the exact probability of a false singleton in a uniform bank of 15 drawn pairs conditional on its full rivals; distinguish variation across these finite libraries from population uncertainty. Allow 150 CPU seconds per packet. An incomplete census leaves the corresponding probability and absence of a witness UNKNOWN.

### Follow-up 2 — Stress the closest joint rivals

Fixed at 2026-12-04T05:32:56Z before selecting any follow-up banks. On each primary plant choose the 15 joint replacements with minimum total Hamming distance to truth, breaking ties lexicographically on the ordered tail pair. Keep the same eight earlier-prose and eight verse rivals. Independently audit the ranking cutoff against the complete distance histogram. Process shared-deck training and all truth-removal forecasts with the same cells 1–24/25–32 split and W240 unanimity. Seal the entire close-bank fit before reading its held-out ciphertext and its forecasts before scoring. Compare paired outcomes against the primary banks. The original qualification stays fixed. Treat any additional false singleton or erroneous prediction with truth absent as a witnessed sensitivity to closest rivals. Allow 45 CPU seconds per packet including both fit replays, with no transfer claim from this retrospective comparison.


### Follow-up 3 — Put the shortest private tails into fresh banks

Fixed at 2026-12-04T05:36:51Z. The primary tickets all edited W2/E3, even though W240's compensated pair edited late branches. Use fresh seeds 256100–256195 and independent `W256:<seed>:late-<role>` streams. Keep the primary books, paragraph/rune boundaries, full-length tree, cipher law and 24+8 disclosure. Accept the first of at most 128 pre-key draws with both the original first-two supported libraries and a distinct supported pair among E4/W4/E5. In this late trio use the pair with the fewest combined remaining cells, breaking ties in W122 tree order. Require at least 15 distinct pair alternatives in both libraries and eight full rivals from each earlier prose and verse under the primary support limit. This deliberately conditions on late word boundaries. Record source attempts.

Compare three 32-member banks on every accepted wire, preserving truth and the same 16 complete rivals. The first gets 15 uniform pairs from the first two eligible branches. The second gets 15 uniform pairs from the selected late branches. The third gets the 15 closest pairs from the same late branches by Follow-up 2's lexicographic distance rule. Shuffle the shared union and seal group membership and fits before the next glyphs. Use the same common-deck two-route exhaustive training, both physical key replays, exact source checks for every selected tail, and unanimous W240 forecasts in each bank and all leave-one-out alternatives. Score only after all available packets are sealed. Separate resets already have a matched control in the primary test. This contrast tests the false-singleton rate conditional on late support. Its four one-sided exact paired tests compare first-two uniform to late uniform and late uniform to late closest, each for false singletons and any wrong surviving member. Use whole-menu Holm .05 over those four tests, with disagreement direction fixed to worsening. Report raw counts and correct/wrong forecast cells in all arms. The historical qualification is unchanged. Allow 75 CPU seconds per packet across all stages. Preserve missing contributions as UNKNOWN and state the actual matched denominator.


### Follow-up 4 — Census every legal planting schedule on fixed banks

Fixed at 2026-12-04T05:39:33Z before any fresh bank results. Use the supported fresh tickets 256100–256115 as a fixed subcohort. Leave their three banks and plaintexts fixed. Enumerate all 24,645 legal planting schedules against all 24,645 candidate schedules for training cells 1–24 via exact ciphertext equality patterns under identity decks. A pair of patterns is equal exactly when a partial bijection exists and can be completed to a legal shuffled deck. Compute full first-occurrence profiles and independently compute full previous-occurrence profiles with separate card-movement implementations. Compare exact alias membership lists; there is no probabilistic hash decision. Compare all candidate memberships at the actually drawn schedule to the sealed training sets and replay every wrong positive using a completed physical deck. For each admitted joint rival replay its two isolated edits through the same all-schedule key census. Call a wrong joint pair compensated at a planting schedule only when both isolated edits have no legal candidate schedule. Report exact finite-menu sole-true, false-singleton and any-wrong frequencies per fixed bank, and count compensations with complete examples. This measures key dependence holding the banks fixed. Check 16 exhaustive five-card fixtures, seeds 256900–256915, under complete candidate-deck enumeration. Use a 180 CPU second cap per packet. Any censored frequency stays UNKNOWN.


### Follow-up 5 — Ask whether fresh false singletons extend

Fixed at 2026-12-04T05:42:18Z during fresh source preparation. On every completed Follow-up 3 packet, take each distinct wrong member that is the sole survivor after truth removal in any of the three banks. Include every training-legal schedule of those targets. Compare exact ciphertext-only feasibility through cells 32, 40, 64 and full lengths with W240's separate positional and physical search routes. Allow 5,000 states per algorithm per query, reuse a completed physical witness only by replay and inherit exact shorter contradictions at longer horizons. Seal all query verdicts and witnesses before opening later plaintext. A false singleton is refuted at a horizon only if all its schedules are proven impossible. It remains viable if any witness works, or UNKNOWN otherwise. Independently test whether a wrong opening can keep the entire unchanged planted suffix and still reproduce every glyph with a completed legal key, even if the bounded unknown-continuation search caps. Include a physical positive through full length for every targeted packet, and independently compare rejected and accepted fixed-suffix keys by two equality routes. A witness is limited to the exact synthetic law and the supplied candidate.

Allow 70 CPU seconds per packet. If no fresh false singletons occur, use the fixed plant-schedule sweep in Follow-up 4 for the lowest-index witnessed false singleton of each affected source packet, if any, with the original plant re-encrypted at the new schedule and identity deck. Report the resulting holdout inference as conditional on a constructed schedule.


### Follow-up 6 — Check literal source overlap at the tree level

Fixed at 2026-12-04T05:43:59Z during the fresh training scans. On all completed primary and fresh late tickets, examine the planted 24-cell openings as possible complete draws from earlier Grimm and from PG7000 under the clipped W240 rival generator. Reconstruct the tree edge by edge and, with the original longest-context and forbidden-fork rules, count all eligible offsets and the subset emitting the exact planted edge. Compute the probability of reproducing the entire nine-panel opening tree by multiplying the conditional edge probabilities. Check every nonzero edge support and every exclusion with independently indexed plain-string offsets. Report how many trees either rival book can reproduce, along with distinct edge support and which opportunities remain shared. This does not change bank membership or thresholds. Allow 240 aggregate CPU seconds, with unfinished cases UNKNOWN.


### Follow-up 7 — Exhaust the fresh late-pair libraries

Fixed at 2026-12-04T05:45:43Z before fresh scoring. For all completed fresh packets, exhaust the context-matched Cartesian product for the already selected E4/W4/E5 branch pair, under the observed planting schedule, with the entire candidate schedule menu. Use the same independent frontier census, trie and physical local scans, two-way pair meets, and complete deck replay as Follow-up 1. Include both isolated edits and the unedited truth to detect compensation. Match the exhaustive sets to the frozen outcomes for sampled uniform and closest late banks. Verify whether any full prose or verse rival belongs to the late Cartesian product, exclude such duplicates from hypothetical redraws, and report the exact finite redraw probabilities with the 16 complete rivals fixed. This is a retrospective census of how much risk the 15-pair sample can see. Report every compensated witness, and prove absence only on completed packets. Allow 45 CPU seconds per packet.


### Follow-up 8 — Price ties among the closest late pairs

Fixed at 2026-12-04T05:49:59Z after the fresh bank comparison and before reviewing the completed late libraries. On each completed Follow-up 7 packet, rank the same eligible two-branch pairs by total differing cells. In a hypothetical bank of 15, retain all pairs strictly closer than the cutoff and choose the remaining entries uniformly among the tied pairs. Use the exact legal alternatives and the 16 fixed full rivals from Follow-up 7. Recompute the complete distance distribution by convolving independently reconstructed branch histograms, then cross-check with a direct walk over the finite pair menu. Calculate the exact false-singleton and any-wrong probabilities, treating complete rivals and legal pairs below cutoff as fixed. For eligible wrong entries compute their lexical ranks at the tied cutoff and reconcile the originally selected lexicographic bank with the sealed memberships. This tests whether the observed zero false singletons for closest banks survives a different tie policy. Allow 240 aggregate CPU seconds, with unfinished cases UNKNOWN.


### Follow-up 9 — Follow compensated pairs past training

Fixed at 2026-12-04T05:50:56Z after the late-library scan began finding compensated pairs, before any of their held-out queries. In each completed late-library packet with a compensated pair choose the one with least total differing cells, breaking ties lexicographically on the ordered tail pair and keeping all legal training schedules. Carry out the same exact continuation search, unchanged-suffix test, physical replay and 70 CPU second packet cap as Follow-up 5. The pair is an experimentally certified alternative at 24 only if both isolated edits have been independently rejected across the full training menu. A positive farther out certifies feasibility of the pair at that horizon. It does not imply a forecast or that its isolated edits were reconsidered after training. Record capped or query-limited horizons explicitly.


### Follow-up 10 — Test the eight-cell veto on every witnessed late alternative

Fixed at 2026-12-04T05:53:23Z. The two observed false singletons were impossible through 32, while some selected compensations still fit at that horizon. Test all 162 wrong joint openings from the completed late libraries and all of their training-legal schedules through cell 32. Reuse matching sealed queries from Follow-ups 5 and 9. On new settings first apply both W122 forcing implementations to certify an immediate contradiction where possible. For the remainder use W240's exact continuation with 5,000 states per algorithm, re-encrypting each witness independently and preserving UNKNOWN for exhausted budgets. Cap the added work at 90 CPU seconds per packet. Count a wrong opening as refuted only when every schedule is proven impossible. Recalculate the finite false-singleton probability range for uniform draws of 15 after vetting, treating every unresolved candidate as potentially compatible. This is a new post-training diagnostic, leaving the original qualifications intact.


### Follow-up 11 — Check the remaining legal alternatives at longer horizons

Fixed at 2026-12-04T05:55:37Z, after the complete eight-cell veto. Carry forward every late joint opening with a viable or UNKNOWN result at cell 32. For each of its schedules not proved impossible at 32, test cells 40, 64 and full lengths with the same dual W240 algorithm and 5,000-state query budgets. Replay each earlier witness first, then use both W122 forcing routes for contradictions before exact branching. Seal before opening planted later plaintext. Separately test the full unchanged suffix for every late alias, with equality and physical replay as in Follow-up 5. For each unresolved full setting also complete its training bindings toward the independently supplied planted deck, retaining every possible original slot/glyph assignment. If it has a sealed 32-cell witness, do the same with that witness's known 32-cell text. Test these concrete decks on the full wire, and certify any successful differing text by exact physical re-encryption. The supplied-deck diagnostic cannot settle the rest of the unknown-key search. Use at most 90 added CPU seconds per packet. Record exact contradictions, checked witnesses and unresolved cases separately.


### Follow-up 12 — Repeat the matched deck control on the hard banks

Fixed at 2026-12-04T05:57:46Z. Apply the primary anchored independent-reset control to all 96 fresh packets and their three matched banks, adding the full verified late-pair library alternatives to the screened union. Apply independent glyph-name permutations on each panel outside the deepest shared prefix and first private emission, retaining the opening tree and each panel's equality structure. Independently re-encrypt all full anchored-control panels. Compare the full common and separate reset menus on both the original and anchored wires, replay all survivors, and require exactly equal separate-reset menu memberships. Check the original common-reset submenus against the frozen screens. Count any common-reset bank member on an anchored wire as a model-mismatch false choice opportunity, and test its next-eight projections if there is one. On the original wires measure how many nontruth rivals require common-reset evidence to reject. This compares reset discrimination on the late variants, which the primary independent-deck test never used. Allow 60 CPU seconds per packet.


### Follow-up 13 — Preserve and independently check the full synthetic witness

Fixed at 2026-12-04T06:00:02Z after the supplied-deck diagnostic found a full witness. Keep packet 256145, its observed planting schedule, and the reported two-slot swap. Make a standalone certificate with both synthetic texts, both physical decks, the full wire and every changed character. Replay both directions and their physical mirrors using an independent rank-position decoder and the original physical encryptor. Recheck both isolated opening edits over the entire 24,645-schedule menu by two independent prefix routes. On this fixed planted deck and schedule enumerate all 3,403 single transpositions, verify every rejection independently and re-encrypt every complete alternative. This establishes the exact one-swap neighborhood of the witnessed supplied key. It is an equivalence check on one known synthetic packet, with no owner recovery-gate credit. Allow 360 CPU seconds.


### Follow-up 14 — Exhaust nearby full keys for the unresolved late aliases

Fixed at 2026-12-04T06:01:50Z after finding the supplied-deck witness. Take every late alias still UNKNOWN at full length under its actual planted schedule. Supply that packet's planted deck and all training bindings. Enumerate every complete deck differing in at most five initial slots and satisfying those bindings. The moved set must contain both endpoints of every forced nonidentity binding and omit any forced identity. Independently count the legal completions at each distance by inclusion-exclusion over fixed points, and check the generator against all complete decks on 24 fresh small cases (256950–256973). Decode and re-encrypt all full alternatives with independent physical paths, and reproduce each illegal rank rejection independently. Count complete ciphertext-equivalent alternate texts and compare their differences, including the observed two-slot witness. This is a bounded supplied-key neighborhood, separate from the unknown-key continuation test. Allow 120 CPU seconds per packet. Record exhausted distances, exact unseen-key bounds and partial positive witnesses. A cap cannot exclude the unexplored neighbors.

## Results

### Primary bank and controls

The independent Grimm parses agreed on 514 story paragraphs. The split lies between paragraphs 6 and 7 of story 23, with 223 early paragraphs and 291 later paragraphs containing 232,150 and 230,227 normalized characters respectively. All 16 first draws supported the bank. The 50 verse runes supplied the eight full verse rivals per packet, and the truth came entirely from the later prose partition. W2 and E3 were the first two eligible private branches on every primary plant. The plants used 55–83 glyphs over their full lengths.

The tiny oracle checked 2,304 entry/schedule decisions on 48 wires, comprising the 24 plants and their anchored controls. It checked 276,480 shared initial decks and 829,440 separate panel/deck settings. Its 408 viable continuations replayed 2,294 certified cells. The primary run checked 25,236,480 full-size bank/schedule decisions in both modes and reproduced each with the separate equality-pattern census. All completed physical witnesses and mirrors replayed 32,864 planted and anchored-control glyphs. The anchored substitutions changed 10,811 glyphs across the full nine-panel wires. The primary tickets used 157.68 CPU seconds, plus 2.77 for the exhaustive tiny controls. [Primary receipt](../../results/work/W256/primary.json)

| Wires and fit | Sole true /16 | False sole after deletion /16 | Forecast pass /16 | Correct cells /1,152 | Wrong cells | Full eight-cell panels |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shared-deck plant, common reset | 16 | 0 | 16 | 402 | 0 | 14 |
| Shared-deck plant, separate resets | 16 | 0 | 1 | 55 | 0 | 0 |
| Anchored separate-deck control, common reset | 0 | 0 | 0 | 0 | 0 | 0 |
| Anchored separate-deck control, separate resets | 16 | 0 | 1 | 55 | 0 | 0 |

All truth-removed banks were empty under both fit modes on both wires. The anchored control also had zero common-reset members with truth included. The separate-reset menus exactly matched their paired plant menus and left the same 24 schedule memberships. The common reset therefore supplied most of the prediction coverage even though separate resets selected the right opener in these banks.

The predicted fragments were inspected as short synthetic forecasts. For example, 256015 recovered all eight cells on W2 (` SEKÄ IT`) and W3 (` MINÄ TU`). The 16 primary banks passed the frozen bank prerequisites.

### First-pair library and closest first-pair rivals

The first-pair census covered 576,652,158 distinct joint alternatives across the 16 plants, with 4,080,888–72,772,336 per packet. The 24 tiny factorization cases agreed with 1,052,640 complete toy-key trials. On the full-size plants, 24 schedules survived the fixed panels and both stubs. The two local routes agreed on 288,619 tail checks, and all 24 full witnesses used the original pair. No exact single-branch or joint replacement survived on any packet. All 16 conditional redraw probabilities of a false singleton in those first-pair libraries were zero. The closest 15 pairs also left 16 sole true openers and reproduced all 402 predictions. The exact library and closest-bank passes used 34.42 and 41.24 CPU seconds respectively. [Entire first-pair libraries](../../results/work/W256/library.json) [Closest banks](../../results/work/W256/closest.json)

### Fresh short-tail bank comparison

All 96 fresh tickets completed. They needed 221 pre-cipher tree draws, with 1–8 attempts per ticket. The three banks shared a 59–62 member union per packet and used 146,440,590 exhaustive union-member/schedule comparisons, each checked two ways. The matched study used 989.43 CPU seconds. [Fresh paired banks](../../results/work/W256/late_banks.json)

| Candidate bank | Sole true /96 | False sole after deletion /96 | Forecast pass /96 | Correct cells /6,912 | Wrong cells | Correct after deletion |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First two branches, uniform pairs | 96 | 0 | 92 | 2,523 | 0 | 0 |
| Late branches, uniform pairs | 94 | 2 | 91 | 2,503 | 0 | 27 |
| Late branches, closest pairs with lexical ties | 96 | 0 | 92 | 2,523 | 0 | 0 |

All four paired tests had Holm-adjusted p = 1. The two late-uniform false singletons are individual examples of unsafe absent-source selection. Packet 256122 altered E4 `MI` to `HI` at cells 23–24 and E5 `J` to `Y` at cell 24. Packet 256153 changed E4 `Ö` to `Ä` and W4 `S` to `Ö` at cell 24. Both incorrect tree entries fit the planted schedule. The first impostor emitted 27 correct held-out cells and the other abstained throughout. Neither produced a forecast error. The primary first-two result concerns its narrower fixed bank.

### Full late libraries and the closest-pair tie rule

The 96 late libraries contained 2,165,074 distinct pairs in total. The exact census found 162 legal wrong pairs on 11 plants, plus 187 isolated alternatives on 44 plants. Forty joint alternatives on six plants survived even though both isolated versions failed, including 27 on packet 256145. The complete rivals were disjoint from the paired library. The mean false-singleton probability for a uniform redraw of 15 late pairs across these fixed packets was 0.439%. The maximum per-packet probability was 23.433% on 256153. The library census used 180.74 CPU seconds. [Complete late libraries](../../results/work/W256/late_library.json)

The lexical cutoff hid viable wrong pairs tied with the accepted closest pairs. Keeping all closer pairs and choosing uniformly at the tied cutoff gave a mean exact false-singleton probability of 2.83% across these fixed packets, versus 0.439% for uniform redraws without the distance filter. Ten of 96 packets could yield a wrong closest member under some tie choice. Packet 256153 had 13 legal wrong pairs tied at the two-cell cutoff and a 39.06% false-singleton probability under uniform ties. The distance walk and the convolved branch histograms agreed. This phase used 21.44 CPU seconds. [Tie-policy receipt](../../results/work/W256/distance_ties.json)

### Source overlap and held-out continuation

Earlier Grimm had exact support for 556 of 1,232 planted tree edges, and Kalevala had support for 479. Neither could produce any of the 112 complete planted openings under the fixed clipped generator. The independent index and W240's search agreed on all counts. Exact shared snippets therefore occur despite disjoint whole-tree support in this sample. The check used 34.59 CPU seconds. [Source support](../../results/work/W256/source_overlap.json)

Both observed late-uniform false singletons were proved impossible after revealing glyphs 25–32. This included 256122, whose partial forecast had 27 correct cells. The exact verdict used the full extension constraints and left no legal schedule for either false opener. Their planted suffixes also failed the independent whole-ciphertext re-encryption check. [False-singleton continuations](../../results/work/W256/continuations.json)

On the six chosen compensated pairs, three had physically replayed witnesses through cell 32, one was proved impossible and two stayed UNKNOWN for that horizon. At cells 40 and 64 and through full length, three were proved impossible and three stayed UNKNOWN. Every fixed unchanged-suffix test failed. The two continuation passes used 19.98 CPU seconds. [Compensated continuations](../../results/work/W256/compensated_continuations.json)

The full eight-cell veto checked 222 settings for all 162 wrong joint openings. It eliminated 102 openings, certified 39 as fully extendable to cell 32 and left 21 UNKNOWN. Among the 40 compensated alternatives, 18 were certified feasible, 20 were refuted and two stayed UNKNOWN. Across the 96 fixed packets the expected false-singleton rate for a uniform 15-pair redraw after the veto lies between 0.073% and 0.185%, accounting for unresolved membership without assuming monotonicity of the exactly-one probability. The extra checks used 18.75 CPU seconds. [Complete eight-cell veto](../../results/work/W256/veto_all.json)

### Longer ciphertext and the full supplied-deck witness

Of the 60 candidates still viable or UNKNOWN at cell 32, the longer ciphertext-only checks certified 10 through cell 40 and six through cell 64. At full length, 23 were proved impossible and 37 remained UNKNOWN. Across all 222 training-legal settings the full unchanged planted suffix was impossible for every wrong opener.

One of 113 supplied-deck completions produced a legal full alternative on synthetic packet 256145, under the planted schedule (31, 74, 46). The two-slot change reproduced all nine wires exactly and changed 16 of 1,027 decoded characters, including the two opening edits. The alternate text agrees with 98.44% of the planted text. The ciphertext-only run left this setting UNKNOWN. The supplied deck and opening evidence were used explicitly to construct the witness. These longer-horizon checks used 98.08 CPU seconds. [Longer horizon receipt](../../results/work/W256/longer_horizons.json)

### Complete planting-schedule sweep

The 16 fixed fresh sources and their banks each ran across all 24,645 planting schedules. The two exact profile routes agreed on 24,447,840 union-member candidate profiles and 8,551,815 isolated-edit profiles. They independently replayed 54,265 legal wrong schedule pairs. There were 25,724 same-schedule pairs and 28,541 cross-schedule pairs. Seven source packets had compensated pairs at some planting schedule, giving 456 candidate/plant memberships where both isolated edits failed. The 16 tiny sweep cases used 2,488,320 complete deck trials and 13.68 CPU seconds. The full completed sweeps used 1,077.51 CPU seconds. [Complete schedule population](../../results/work/W256/sweep.json)

| Fixed bank policy | Planting schedules with any wrong member /394,320 | Planting schedules with a false sole /394,320 |
| --- | ---: | ---: |
| First two branches, uniform pairs | 0 | 0 |
| Late branches, uniform pairs | 3,188 (0.808%) | 2,356 (0.597%) |
| Late branches, closest pairs with lexical ties | 7,970 (2.021%) | 2,546 (0.646%) |

The identity-deck sweep covers every shuffled initial deck for these fixed banks because a physical deck bijection leaves equality between original-slot emissions invariant. The lexical closest banks therefore have counterexamples elsewhere in the schedule menu despite their zero false singletons on the 96 actually drawn keys.

### Standalone proof of the complete synthetic alternative

On packet 256145 the key swap exchanges zero-based slots 21 and 34, holding glyphs 28 and 11. The two opening edits are W4 cell 24 and E5 cell 23, both `R` to `U`. The two independent training scans rejected each isolated edit under all 24,645 candidate schedules. The paired opening and both full synthetic plaintexts independently re-encrypt to the same 1,027 glyphs, including verified physical mirrors. The standalone receipt contains the two texts, two complete keys, common wire and exact difference positions. [Full synthetic witness](../../results/work/W256/full_witness.json)

Of the 3,403 single transpositions of this known deck, 85 gave a complete legal decode. Six preserved the planted text, and 79 changed it. Seventy-four changed-text keys kept at least 98% of characters correct. Both decoders agreed on all 3,318 first illegal-rank rejections. Every complete output was re-encrypted. The certificate build used 10.96 CPU seconds and the standalone verification passed.

### Matched independent decks on the short-tail challenge

The anchored control had zero common-reset members on the 92 completed fresh packets, including the full late-witness subsets. The 60-second caps left packets 256159, 256162, 256165, 256195 UNKNOWN. The two exact modes checked 288,346,500 union-member/schedule settings on the completed plant and anchored wires. The independent physical controls changed 63,079 glyphs and kept their paired separate-reset menus exactly. Across the completed original wires, common-reset evidence ruled out seven first-pair rivals, 270 uniform late rivals and 407 closest late rivals that separately reset panels could accept. The completed checks used 415.58 CPU seconds plus four capped tickets. [Hard-bank independent resets](../../results/work/W256/hard_reset.json)

### Five-slot supplied-key neighborhood

The five-slot census covered 37 unresolved aliases at their planted schedules on five packets. The cardinality formula and generator agreed in 17,280 complete-key comparisons on 24 small cases. Four full-size packet neighborhoods exhausted all declared distances. Across the completed distances and checkpointed partial distances, 156,343 full keys were independently checked. The 120-second cap on packet 256145 left at most 67,669 declared keys untested.

All 23 legal full keys were found on that capped packet, in the checked portion. They produced 19 distinct alternative texts with 16–34 character differences, and 10 of the keys retained at least 98% of the characters. The physically certified hits include the two-slot witness. The other four packets used 131.59 CPU seconds combined and yielded zero complete alternatives within this neighborhood. This supplied-key result does not resolve the remaining ciphertext-only queries. [Nearby full keys](../../results/work/W256/nearby_keys.json)

All 112 primary and fresh bank seal chains were independently rescored. The checkout's artifact budget and whitespace checks passed in a disposable index.

## Limits

The synthetic trees splice local paragraphs with the prescribed fork lengths. The primary bank deliberately includes the true opener. Its source draws and full rivals use disjoint paragraph and rune regions, and the later-branch stress study conditions on source support for two short edits. The observed false-singleton rates depend on the exact bank selection and tie policy.

The independent-deck comparator fixes anchor glyphs, preserving the opening geometry and per-panel equality profile. Separate-reset fits still share one affine schedule. All exact negative findings are limited to the specified FI30, 83-card, fixed-depth insertion law, bank and disclosure. Probability ranges for partially unresolved holdouts describe these finite libraries. UNKNOWN horizons and any capped key neighborhoods leave the corresponding alternatives open.

Full-ciphertext equivalence was certified with supplied planted-deck information on synthetic inputs. An independently sourced Eye opening bank and fitted full unknown-text recovery remain untested. The owner's Eye gate has no result from W256.

The item exhausted the specified source menus, stress-tested boundary placement and tie policies, and checked constructive aliases through the full ciphertext under bounded budgets. Further generalization needs an independently motivated opening bank or a solver that resolves the remaining full-extension queries.

## Next

- Build a source bank whose entries are fixed independently of the planted opener, then repeat the absent-source and late-boundary tests. Estimate 60–80 minutes.
- Test a longer-horizon solver on the unresolved affine aliases, with the full supplied-key witness as a positive control. Estimate 60–90 minutes.

WORK_SUMMARY id=W256 verdict=TOOL readable=no gate=none eye_data=no minutes=46
