# W240 — Qualify a bank of shared-opening cribs for affine insertion (Codex worker, GPT-6.2 Sol, 2026-12-04 03:50:13–04:20:02 UTC)

## Result

The frozen 32-member bank qualified on synthetic Kalevala packets. The planted opener was the sole legal member in 24/24 packets, and 23/24 passed the unanimous continuation rule with no wrong predictions.
The result depended on the rival bank. Closest-natural-rival banks produced three false singletons in each language, and two of the six impostors still had exact extensions through all eight withheld cells.
A Finnish two-branch replacement fit two schedules even though both isolated replacements failed the entire menu. It still fit through cell 40.
The finite crib-selection prerequisite passed for the original bank design. Applicability to the Eye Messages remains unknown, and the owner recovery gate was outside this test.

## Test as fixed before running

Fixed at 2026-12-04 03:52:07 UTC, before source draws, controls, or menu scans.

W122 qualified exact shared-deck propagation with supplied cribs, showed that independently reset decks can survive when one common deck fails, and found close natural wrong tails in an exhaustive library from the same edition. Entry 67 in IDEAS was an earlier projection preflight with supplied affine actions. W240 tests a distinct decision: whether a matched bank with close, source-disjoint alternatives identifies the whole opening and forecasts fresh cells. W122 and the I2242-8 check are the relevant antecedents. Inputs are the two local Kalevala editions named by W122 and the exact W122 model and replay scripts. Use no Eye input.

- Use twelve seeds 240010–240021 for EN27 and twelve 240030–240041 for FI30. All draws use separate Python random streams keyed by W240, seed and role. Apply W122's normalization and longest available two-, one- or zero-character source context. Parse 50 rune headings in each edition and sample verse within each rune, with probability per eligible offset uniform across the assigned half. Exclude headings, English titles and epilogue, and Gutenberg matter. Preserve the W122 shared-reset nine-body tree, W122 full lengths, the 83-card rank and insertion convention, and its entire span-filtered affine schedule menu, modulo physical reversal. The code-space letter includes a normalized space. Keep the first source draw with bank-construction support, within 128 attempts. Eligibility depends only on source and tree, with no cipher-result or range conditioning. Choose the shuffled deck and the uniformly sampled schedule via independent streams.
- Draw all planted tree segments from runes XXVI–L. For each of the six terminal branches with private cells in the opening, find the first actual word start after its unshared fork character and before the 24th-cell boundary. Preserve the branch through the space before this start. Use W122's natural-library rule to find distinct, wrong same-length replacement tails from runes I–XXV at the longest available context, constrained to source word starts. Choose one eligible terminal branch uniformly from those with at least 15 distinct alternatives at this first word start. Use 15 distinct uniform alternatives without replacement from that branch. Keep the other eight openings. Draw 16 distinct full rival trees, restricted to the same early half, using the W122 context and branching rule stopped at cell 24; reject source duplicates in at most 512 draws. Keep one true opener, the 15 local replacements and the 16 complete rival trees in a shuffled 32-entry bank. Remove only truth to make the matched 31-entry bank. Keep the membership labels in the evaluator file.
- Give both banks identical synthetic ciphertext openings through cell 24. A candidate is legal if some schedule induces a bijection of original slots and glyphs on the supplied cells. For the independent-reset ablation hold the schedule common but allow a different initial slot-to-glyph bijection for each panel. Use a single exhaustive pass for both banks because removing truth has no effect on a rival's consistency. Check all surviving schedules with physical partial-deck replay. A second exhaustive equality-pattern computation checks survivor membership. Seal both full training menus before reading ciphertext for cells 25–32. Use W122's joint all-different forcing for shared resets and its one-panel version for independent decks. Record a letter only when every opening and schedule in the frozen training bank certifies that letter. A stalled or continuation-inconsistent schedule provides blanks at uncertified cells; an inconsistent schedule provides blanks for all its cells. The primary aggregate never removes such schedules or chooses a bank member using withheld ciphertext. Predict in both truth-present and truth-removed banks before opening evaluator answers.
- Run 24 fresh five-card, three-reader, three-panel controls with seeds 240800–240823. Compare bank-by-schedule membership against complete enumeration of all 120 initial decks, with independent panel-wise enumeration for the ablation. Replay every forced token on every compatible complete deck that can extend the specified withheld ciphertext; a continuation rejection must have no extension. Include synthetic truth, a one-cell private edit and two complete alternate trees in each toy bank.
- Cap the main work at 60 CPU seconds per paired packet across generation, filtering both bank arms and the ablation, verification, forecasting and scoring. Capped packets count as missed selection and forecast criteria and remain UNKNOWN for legal-menu conclusions. A cap cannot establish a qualification. Per language require at least 9/12 sole-true training banks, at most 1/12 truth-removed training banks with a sole impostor, and at least 8/12 truth-present packets with at least eight correct unanimous letters in total across at least three panels and zero forecast errors. Count full eight-cell panel predictions separately. The independent-deck results and the forecasts in truth-removed banks are controls. This is a crib-selection prerequisite, with no owner recovery-gate credit.

## What was run

The primary run used the installed Python 3.9.6 and Apple Clang. Build the
two-route census and run the stages from the repository root.
The only text sources were the local Project Gutenberg 5186 English and
7000 Finnish Kalevala editions.
[English edition](../../data/reference_texts/kalevala_english_pg5186.txt),
[Finnish edition](../../data/reference_texts/kalevala_finnish_pg7000.txt)

```sh
mkdir -p generated/work_W240/tmp results/work/W240
printf '*\n' > generated/work_W240/.gitignore
TMPDIR="$PWD/generated/work_W240/tmp" cc -O3 -std=c99 -Wall -Wextra -Werror -shared -fPIC scripts/work/W240/menu.c -o generated/work_W240/menu.so
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/work/W240/study.py run
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/work/W240/stress.py library
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/work/W240/stress.py reset
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/work/W240/exact.py
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/work/W240/closest.py
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/work/W240/two_branches.py
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/work/W240/horizons.py
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/work/W240/compensated.py
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/work/W240/veto.py
```

Run in fresh output directories for regeneration. The drivers use exclusive
file creation. Packet CPU clocks, seeds, file sizes and SHA-256 pins are in
the compact JSON receipts. The generated inputs, seals and complete decks
stay under `generated/work_W240/`. Training used only the bank and the
first 24 ciphertext cells per panel. The separate prediction stage opened
ciphertext cells 25–32. It sealed forecasts for all leave-one-out banks
before the evaluator identified the omitted true index. The evaluator
replayed each of the 24 complete planted decks and its mirror and scored
the selected synthetic fragments cell by cell. Each packet started from a
fresh uniformly shuffled deck. Its source draw was accepted independently
of ciphertext range or forecast.

The primary run used 187.137 measured CPU seconds across its 24 packets
(6.486–9.255 each) and another 1.438 for the tiny oracle. The full tests
used one heavy child per controller and no more than two such children at
once. See each subsection for follow-up scope and caps.

The closeout audit verified all nine protocol pins and the 24 primary
packet seal chains. A separate word-start enumeration checked all 660
selected natural tails and the distance cutoff in the 22 completed
fresh paired packets. The capped packets contributed their existing
training receipts only. All 11 compact receipts passed the repository
artifact checker using a temporary index.

### Follow-up 1 — Exhaust the first-word-boundary libraries

Fixed at 2026-12-04 04:00:03 UTC. Reuse the 24 packets retrospectively. For every terminal branch with a first word boundary inside the disclosure, exhaust the distinct early-half alternatives at the frozen context width. Check whole-tree legal membership after omitting the edited panel, then extend through its stub and every tail. Compare the W122 verified trie frontier and a second exhaustive scan of the reduced menu, and verify any accepted whole opener by literal replay. Reconstruct the primary source segments independently from their recorded rune-relative coordinates. A packet with any accepted wrong tail has a constructive local ambiguity in this larger library. Count multiplicity, edit distances and the exact conditional chance that the original uniform draw of 15 contains a survivor, averaged over its eligible branches with its 16 complete rivals fixed. This is a finite sensitivity calculation on the existing packets. Use at most 15 CPU seconds per packet within the original cumulative 60-second limit.

### Follow-up 2 — Preserve the tree while separating decks

Fixed at 2026-12-04 04:00:03 UTC. For each primary ciphertext packet independently permute each panel's glyph labels with the W240 `tree-anchored-reset-null` stream, fixing every glyph occurring through its deepest shared prefix and first private cell. The full opening tree, no-doubles and every panel's equality pattern must survive. The complete independent training menu must agree exactly with the corresponding plant menu, and the per-panel permuted planted decks must literally reproduce all 32 cells. Reuse the identical 32/31 banks and forecast rule. Count any shared-deck legal bank member, and any shared-deck sole candidate, as a false selection signal on this concrete matched control. Compare the paired outcomes with the unmodified packets. Use at most 15 CPU seconds per packet within the original cumulative limit.

### Follow-up 3 — Test complete continuation feasibility

Fixed at 2026-12-04 04:00:03 UTC. Starting from the frozen training menus, ask whether each shared-deck setting can spell any legal continuation through cell 32. For the primary bank, probe every position with a different-letter query against the first feasible witness, recording a letter only when all feasible settings agree and every contrary query is exactly exhausted. Also test existence through 32 for every distinct wrong member from Follow-up 1. Replay each accepted deck and continuation with physical remove and insert. Check exact failures and forced letters with a second branch order and physical-deck search; a capped exact or replay query stays UNKNOWN. Use 25,000 states per search query and 25 CPU seconds per packet within the cumulative 60-second limit. Compare exact forecast coverage with the original forcing result and show jointly viable impostors even when their forecasts differ from truth. Follow-up gains do not change the frozen primary qualification. Check both exact algorithms against complete five-card enumeration on 32 fresh toy packets, including one edited training candidate per packet.

## Results

### Primary qualification

The English and Finnish menus have 21,168 and 24,645 physical-reversal
representatives, respectively. All 17,592,192 bank-member/schedule
comparisons agreed between the two-direction binding census and the
independently traced equality-pattern census, for both reset models.
Every surviving training schedule had physical partial-deck replay.
The tiny oracle checked 138,240 whole-deck settings and 414,720
independent panel/deck settings. Its 245 viable key continuations
replayed 776 forced tokens. The full planted packets emitted 50–83
distinct labels. [Primary receipt](../../results/work/W240/primary.json)

| Inventory and reset model | Sole true /12 | Sole impostor /12 | Forecast pass /12 | Correct /864 | Wrong | Complete eight-cell panels |
|---|---:|---:|---:|---:|---:|---:|
| EN27 shared | 12 | 0 | 11 | 342 | 0 | 17 |
| FI30 shared | 12 | 0 | 12 | 311 | 0 | 11 |
| EN27 separate | 9 | 1 | 3 | 63 | 0 | 0 |
| FI30 separate | 10 | 1 | 1 | 36 | 0 | 0 |

The shared trials left 13 English and 19 Finnish schedule memberships,
all on the planted openers. Removing truth left zero legal members in
each of the 24 banks. Separate resets let 14 English and nine Finnish
local replacements through. No complete source rival survived either
reset model. The primary English miss, 240020, predicted six correct
characters over four panels.

I inspected the emitted synthetic fragments. For example, packet 240038
predicted all eight cells on E1, W1, E3, and W3. Those outputs were
`PELOHON `, `UOLEN SU`, `Ä SAUKKO`, and ` HUOLI H`. The receipt
preserves the other panels' abstentions and the exact positions of spaces.
These are eight-cell synthetic forecasts.

### Results of Follow-ups 1–3

| Inventory | Branch libraries | Distinct wrong tails | Tail/schedule trials on checked frontiers | Viable wrong openings | Packets with a viable wrong opening |
|---|---:|---:|---:|---:|---:|
| EN27 | 50 | 215,743 | 251,367 | 15 | 3/12 |
| FI30 | 41 | 220,992 | 369,064 | 3 | 1/12 |

Seventeen of the 18 legal wrong openings changed one character. The
remaining one changed two. All four ambiguous branches start their
replacement at cell 23 or 24, in one-based coordinates. The conditional
mean chance that a fresh uniform draw under the primary bank rule would
include a legal wrong tail was 3.65% per English packet and 0.56% per
Finnish packet, averaging the exact library probabilities across these
particular plants. The library used 97.137 CPU seconds. The source audit
reconstructed all 768 bank entries. The Finnish normalization matched W122
exactly. In English, W122's normalization includes a 62,468-character
non-verse prefix from the front matter. W240 anchored the parser at the
actual first verse heading and excluded that prefix as declared.
[Library receipt](../../results/work/W240/library.json)

The anchored reset null changed 2,485 of 6,912 glyph cells and preserved
the full tree. All 24 shared-deck menus were empty, while every independent
menu exactly matched its paired plant's menu. The permuted planted decks
replayed all 6,912 cells physically. The null used 47.117 CPU seconds.
[Reset receipt](../../results/work/W240/reset.json)

The full extension search verified 423 English and 331 Finnish forecast
cells without errors. On the same 23 completed packets, frozen W122 forcing
had certified 342 and 294. The exact search had a gain on 16 packets,
including 240020, which rose from six to 55. Query caps left seven original
schedule memberships and 199 per-setting cell certificates UNKNOWN, and
packet 240034 reached its 25-second CPU ceiling. The completed packets used
213.671 CPU seconds. Of the 18 library impostors, eight had legal
extensions to cell 32, seven were proved impossible and three were
UNKNOWN. The 32 fresh tiny packets agreed on 1,369 dual queries over
92,160 complete-key training trials. [Exact continuation](../../results/work/W240/exact.json),
[tiny oracle](../../results/work/W240/exact_toy.json)

### Follow-up 4 — Put the closest natural rivals in fresh banks

Fixed at 2026-12-04 04:05:11 UTC. The exhaustive libraries found wrong legal cribs in four primary packets. On fresh seeds EN27 240110–240121 and FI30 240130–240141, keep the same source halves, generator, schedule menu and nine-body opening geometry. Form two matched 32-member banks per packet. One uses the original uniform draw of 15 tails from a single eligible branch. The other takes the 15 distinct natural replacements with the fewest differing cells across all branches with a first word boundary inside the disclosure. Each replacement still changes just one terminal branch. Break cutoff ties uniformly with the independent `closest-ties` stream. Keep truth and the same 16 complete rival trees in both banks. Select without looking at glyphs or fit outcomes. Seal both bank menus and all leave-one-out forecasts before grading. Use exact prefix fits, W122 forcing, identical truth-removed controls and the independent-reset ablation. Apply the original qualification thresholds independently to each fresh arm, with a combined cap of 60 CPU seconds per paired packet. Report a loss of robustness if the fresh uniform arm qualifies but the closest arm misses any threshold. This comparison directly tests how much the result depends on the bank's distance from truth.

<!-- End of Follow-up 4 protocol. -->

| Inventory and bank | Sole true at training /12 | Sole impostor at training /12 | Forecast pass /12 | Correct forecast cells | Complete panels |
|---|---:|---:|---:|---:|---:|
| EN27 uniform | 12 | 0 | 12 | 306 | 10 |
| EN27 closest | 8 | 3 | 12 | 303 | 10 |
| FI30 uniform | 11 | 0 | 10 | 225 | 12 |
| FI30 closest | 9 | 3 | 9 | 191 | 9 |

These are shared-reset results. Both closest arms missed the false
singleton limit even with every training menu finished, and English
also missed the sole-true threshold. All six false singletons were
one-character alternatives. The English truth-removed closest banks
produced three wrong forecast cells, spread across two impostors. The
22 completed truth-present comparisons produced no wrong forecast cells.

Finnish 240137 and 240139 capped in the paired forecast stage, with
53,808 and 62,245 independent-reset schedule memberships in their union
banks. Both had sealed training menus. Each of those menus selected the
true bank member alone in both shared arms. These two training results
appear in the table, and their forecast cells are UNKNOWN. The uniform
arm reproduced the English pass and the completed Finnish counts met
the numerical cutoffs. The frozen cap rule blocks a fresh two-language
qualification. The 22 fully completed packets used 183.440 CPU seconds,
in addition to the two 60-second paired caps. The separate-reset ablation
found sole true members in only one completed closest-bank packet per
language. [Fresh paired banks](../../results/work/W240/closest.json),
[sealed training summaries for capped packets](../../results/work/W240/veto.json)

### Follow-up 5 — Try two private branch replacements together

Fixed at 2026-12-04 04:07:36 UTC. On the primary packets, take up to eight minimum-distance natural tails per eligible branch at its same first word boundary, ordering equal distances lexicographically. Exhaust every cross-product on two distinct branches, holding the other seven openings exact. A compensated pair is a whole legal opener for which both one-branch versions fail across the entire affine menu. Compare omitted-two-panel frontiers under the native equality census and the W122 literal route. Replay every viable pair and check each corresponding single edit against Follow-up 1's exhaustive results. No alternate branch or prefix length may be selected using ciphertext. Before the full-size scan, run 64 fresh five-card controls with all last-letter edits on two distinct panels and compare every shared membership with all 120 possible keys. At most 15 CPU seconds per packet under the cumulative 60-second limit. Any compensated pair proves a failure mode that testing each branch alone cannot detect.

<!-- End of Follow-up 5 protocol. -->

The 24 packets supplied 140 pairs of branches and 8,960 paired wrong
openers. The exact omitted-panel screens checked 3,144,324 full-frontier
settings. They left 13,184 reduced-menu settings to replay. One Finnish
opener survived, under two schedules, even though both isolated changes
failed across the full menu. The 64 tiny controls contained nine
compensated pairs and agreed on 1,751,040 complete deck trials. The
full packet screens used 56.370 CPU seconds and the tiny controls used
8.775. [Pair census](../../results/work/W240/two_branches.json),
[tiny pair oracle](../../results/work/W240/two_branches_toy.json)

### Follow-up 6 — Extend feasible wrong openers using ciphertext alone

Fixed at 2026-12-04 04:09:59 UTC. On the four primary packets with any exhaustive-library survivor at cell 24, take all 18 wrong openers and every training-legal schedule for those openers. Include the planted opener and schedule as a positive control on each packet. Prepare a solver file with only the candidate cribs, training settings and ciphertext. Test complete continuation feasibility at 40, 64 and full nine-body lengths; inherit the recorded cell-32 result. Try any earlier witness key by physical replay first, then search from the original training bindings with the two exact algorithms. Use up to 5,000 states per algorithm per query, at most 12 CPU seconds per packet, and the original cumulative 60-second limit. A longer witness proves feasibility of all shorter tested horizons, and a checked contradiction rules out longer horizons for that same setting. Unfinished cases remain UNKNOWN. Any full positive must replay every panel exactly under a complete legal deck. No revealed continuation letters enter these queries.

<!-- End of Follow-up 6 protocol. -->

Across the 18 isolated wrong openers, 10 were certified impossible at
cell 40. The other eight stayed UNKNOWN, including through the full
nine-body lengths. No isolated wrong opener was certified feasible past
cell 32. The bounded search certified only one of four planted controls
through full length, so the 10 contradictions apply to their individual
settings and the eight unfinished cases leave a substantial gap. This
phase used 24.445 CPU seconds. [Horizon receipt](../../results/work/W240/horizons.json)

### Follow-up 7 — Explain and forecast the compensated pair

Fixed at 2026-12-04 04:12:49 UTC. The two-branch screen found one legal paired replacement, in FI30 packet 240033. For each of its two training-legal schedules, independently certify the earliest conflict of each isolated edit and identify the original slots and glyphs involved. Run the exact ciphertext-only continuation query on the paired replacement at 32, 40, 64 and full lengths, with the same witness replay, nested implications and 5,000-state query budgets as Follow-up 6. Include the packet's planted opener and schedule as a positive. Use at most 12 CPU seconds within the packet's cumulative 60-second limit. A complete joint witness only certifies the alternate opening with a legal extension. A cap cannot resolve it.

<!-- End of Follow-up 7 protocol. -->

Finnish 240033 admits the paired change W4 `TU` → `NU` and E5
`VÄ` → `PÄ` at cells 23–24. At cell 23 both panels show glyph 53.
At schedule (41, 2, 13), the unchanged first letters read original slot
17 on both panels, and each replacement reads slot 20. The isolated edit
therefore asks one glyph to name both slots. Doing both edits together
restores the equality. The second schedule (41, 3, 14) has the same
conflict at slots 18 and 21. The paired replacement has physical
witnesses through cell 40 under both schedules. Cell 64 and full length
are UNKNOWN. The phase used 6.608 CPU seconds.
[Matched conflict and replay](../../results/work/W240/compensated.json)

### Follow-up 8 — Veto fresh bank members with the next eight glyphs

Fixed at 2026-12-04 04:14:12 UTC. Reuse the fresh uniform and closest training menus. For every shared-deck setting, use the same dual complete-extension query and 5,000-state query budgets through cell 32. Seal the verdicts before scoring either bank. Remove a member only if all its scheduled continuations are certified impossible. A member can count as a sole verified choice only if it has an actual witness and all rivals are certified absent. Record any remaining sole impostor with the truth removed, and how many of the six verified training false singletons turn into proven empty banks, still have a witness, or remain UNKNOWN. Use at most 10 CPU seconds per packet within its cumulative 60-second limit. For the two already capped fresh packets, summarize their sealed training results without rerunning the continuation. This retrospective veto cannot qualify the original training-only procedure.

<!-- End of Follow-up 8 protocol. -->

Of the six training false singletons, the holdout proved one Finnish
impostor impossible. Two English impostors still had exact continuations,
and one English and two Finnish impostors stayed UNKNOWN. A fresh
English bank with multiple wrong entries also retained multiple exact
extensions, giving five certified wrong openers overall on the 22
evaluated closest banks. The veto used 26.573 CPU seconds and inherited
the two paired caps without a continuation retry on either packet.
[Holdout veto receipt](../../results/work/W240/veto.json)

## Limits

The primary qualification is conditional on a true 24-character opening in
the bank, the W122 shared reset and affine insertion menu, and the stated
source generator. Candidate source segments are normalized verse stitched
at the prescribed forks. Different halves of the same book can share
formulaic expressions. The alternative pool depends on the first boundary,
single-branch editing rule and context criterion. The reset null using
anchored relabeling addresses these paired synthetic controls. Live
cipher framing, source plausibility on the Eye Messages and general
unknown-plaintext recovery remain open.

Zero forecast errors on truth-present packets applies only to certified
cells and is compatible with a wrong opening also producing correct short
fragments. Partial bijections leave unseen cards free. The false-singleton
rate is conditional on the declared synthetic bank design, and the
closest arm shows that omitting truth can still manufacture confident
shortlist errors. Node and CPU caps in the exact or paired runs leave
the affected feasibility and forecast questions UNKNOWN. The follow-ups
exhausted the defined local source library and tested the principal
bank-design and continuation failure modes. More samples of the same
menus would leave the missing independent crib source unresolved. The
remaining capped continuations would require a new search budget or
method and cannot rescue the closest banks' training-only failure.

## Next

If a justified independent crib source becomes available, freeze its
real candidate bank and measure false singletons on matched absent-source
controls before relying on any unique member. Estimated cost 45–60 minutes.

WORK_SUMMARY id=W240 verdict=TOOL readable=no gate=none eye_data=no minutes=30
