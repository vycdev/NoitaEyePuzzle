# W572 — Challenge anonymous move selections with nearby rivals (Codex worker, GPT-6, 2026-12-12 21:41:46–23:12:55 UTC)

## Result
All 12 fresh synthetic pairs selected the generating move, including one second choice. None of the 99 frozen control trials survived.
All 33,984 legal-width one-swap rivals failed. Two unrestricted searches agreed that each original 36-clock opening permits exactly one move.
The list alone can still give a wrong singleton on a different legal continuation. A wider token-swap control also found three exceptions.
This validates a synthetic move filter with exact anonymous openings. It supplies no Eye reading, named recovery or gate credit.

## Test as fixed before running

2026-12-12T21:42:38Z (restored below)

Synthetic only. IDEAS 2130 / 1 and research-map movepropose-2130 describe shared move proposals. W555 D got 11/12 on reused plants and E produced three false singletons. C challenged supplied moves at 30. Here freeze D prospectively, challenge **selected** moves at 36 before reveal.

- W537 corrected P draw, W555 three cycles of four English PG5186 K strata (XXVI–XXXII, XXXIII–XXXVIII, XXXIX–XLIV, XLV–L), t-root, namespace W572/20261212/all-v1. Read only geometry.frame from forkdrift3 STAGE0. Exclude all 826 reservations inherited by W555 plus its 168 and earlier fresh draws, 14 distinct nonoverlapping 136-cell windows per draw. Keep 16 blocks of 16,384 attempts, 128 key attempts, uniform width 8–16, unit advance then space move, 83 cards, separated 27 readers, nine resets, W537 frame checks and Euler twins equal through 30. No replacements.
- W431/W412 shared/fixed proposal, 420 conflicts, 178 CPU seconds launch/180 strict per pair. Anonymous first-occurrence tokens with space 26 rebuilt per horizon. Seal all [0,30) lists of up to eight distinct moves before releasing [30,36). Controller holds keys in memory, separate solver processes, procedural separation only.
- W555 D both W537 graph and backward SAT, five CPU seconds each per move per packet, free deck and sites. Test every offer on original, Euler, forced panel 1 clock 1 contradiction (zero-based W555 decoy) and first lexicographic panel and two held positions swapping distinct nonspace tokens known through 30, wire unchanged. After seal also check every generator on all arms. Replay all positives backwards, verify proposal order, sampler, frame, Euler edge counts, gauge and W555 tiny exhaustions unchanged.
- Before revealing, for every unambiguous original list singleton enumerate all 3,403 output transpositions, retain widths 8–16 and refit at 36 with W555 C linear-inverse graph, check negatives independently by forced contradiction or SAT, check positives by SAT. Seal decisions and challenges before reveal. Both methods must agree, caps UNKNOWN and cannot certify a win. TOOL requires ≥9/12 uniquely correct in space-zero gauge with no feasible one-swap neighbor on those wins, zero wrong list singletons, zero control survivors and completed checks. Report omissions, ties and unresolved checks separately. A clean neighborhood leaves remote ambiguity open. No Eye data, naming, gate credit or population inference.

### Restored original protocol after interruptions
2026-12-12T22:50:39Z

The original protocol was written at 21:42:38 UTC, before draws. A later reset replaced the note and removed the compact directory and original scripts. A temporary draft at 22:34:10 UTC implied SAT on all negatives. The text above restores the original rule. The original rule for neighboring moves was graph on every legal width, independent forced-position contradiction or SAT on negatives, SAT on all survivors. Original generated manifests and outputs survive. Verify and reconstruct from these without repeating proposal or revealing a new cohort.

- Follow-up A (21:45:28 UTC), all original 36 openings. Enumerate moves by two unrestricted solvers, 150 CPU seconds each or 64 moves. Require complete matching sets for uniqueness. Check on physical tiny cases.
- Follow-up B (22:00:42 UTC), all legal one-swap neighbors of every offer plus the offers at 30. Enumerate all visible reader maps and new 36-token site choices, quotient unused glyphs by first appearance. Count singleton offers sharing a continuation with an omitted generator, verify by both solvers and try full admission. 600 CPU seconds per case, 1,200 total, 100,000 incidences. Interrupted case 9 UNKNOWN. Retain the eight surviving packets and resume 10–12. Repeat 9 separately as diagnostic with a 400 CPU second cap.
- Follow-up C (22:03:34 UTC), all held pairs of distinct known nonspace tokens within and across panels, same wire, graph plus forced contradiction or SAT, 600 CPU seconds. Repeat to recover lost hit receipts.
- Follow-up D (22:09:01 UTC), unrestricted transport at 30, 180 CPU seconds or 512 moves each. Refit rivals through 36, verify the last survival and first rejection by both solvers. Extend B to additional moves under the same caps. Preserve the two completed prefix results and resume remaining inputs. Capped cases provide bounds only.
- Follow-ups E and F (22:10:08 and 22:10:19 UTC). Reconstruct adverse B/D witnesses with full framing, original components and refitted readers, both replay directions, test listed rival through 60. For surviving C swaps test deck-only changes and free refit through first rejection or full length. 300 CPU seconds each. No primary rescoring.

## What was run

[Reproduction code](../../scripts/work/W572/) and [compact receipts](../../results/work/W572/). Use the existing eyeloop Python environment with PySAT. From clean W572 output directories use the commands below in order. Never regenerate over the original tapes. Host CPU timing can change a partial proposal list, and the recount assertions check this run's outcomes.

```sh
source scripts/work/W572/env.sh
mkdir -p "$G/tmp" "$R"
printf '*\n' > "$G/.gitignore"
python -u "$S/trial.py"
python -c "import trial,runpy; runpy.run_module('tiny',run_name='__main__')"
python "$S/project.py" tiny
python "$S/project.py" remote
python "$S/recount.py"
python "$S/rivals.py"
python "$S/checks.py"
python "$S/project.py" prefix
python "$S/verify_more.py" D
python "$S/verify_more.py" E
python "$S/verify_more.py" F
python "$S/receipt.py"
```

The original W555-derived controller admitted all pairs at 21:43:02 UTC. All tapes sealed before held release in the same second at 21:57:14. Decisions and challenges sealed at 21:58:54. The controller regenerated the answers for evaluation at 21:59:26. The proposal workers saw one anonymous 270-cell packet per pair. Filtering used 324 cells per arm. The solver could change the reset deck and reader bank. It never received names. Separation was procedural, without a separate filesystem security boundary.

Two interrupted sessions affected follow-ups after the primary score. A workspace reset removed the original uncommitted code, protocol snapshot and compact receipts. The code here reconstructs those operations and uses serial checks in place of some two-worker launches. The generated inputs, proposal events, both sets of opening witnesses, rejection records, manifests and reveal survived. The [recount](../../scripts/work/W572/recount.py) verified every file against the surviving tapes, filter and remote manifests, checked the recorded seal order, reproduced all source draws, keys and twins, and recomputed every neighbor contradiction. It used the regenerated input commitments for comparison with the surviving packets. Those later commitments cannot independently date the original freeze. No new proposal or replacement cohort entered the score.

## Results

### Frozen screen

[Case records and move lists](../../results/work/W572/scores.json). Width counts nonidentity entries in the permutation after translating the space reader to site zero. Rank is one-based. Every row ended with that rank alone surviving. Zero missing generators, wrong selections, ties, empty lists or feasibility caps.

| Pair | Width | Proposal stop | Offers | Rank | Legal neighbors rejected |
|---:|---:|---|---:|---:|---:|
|1|15|Exhausted|1|1|1,125|
|2|11|Eight|8|1|3,403|
|3|8|CPU|1|1|3,395|
|4|15|Exhausted|1|1|1,125|
|5|12|Exhausted|5|1|3,403|
|6|8|CPU|1|1|3,395|
|7|11|CPU|2|1|3,403|
|8|9|CPU|2|1|3,401|
|9|13|Eight|8|2|3,403|
|10|10|Exhausted|2|1|3,403|
|11|10|Exhausted|1|1|3,403|
|12|15|Exhausted|1|1|1,125|

The sampler used 168 new source windows. Independent per-rune replay agreed. All 12 keys passed on their first attempt. Full emission replay covered 12,324 cells. Euler twins preserved directed edge multiplicities, endpoints and all clocks before 30. The 2,536 proposal queries cost 1,407.31 CPU seconds. Filtering took 21.42 and the neighborhood scans 123.34 CPU seconds. The reconstructed audit took 16.80 seconds. Both solvers accepted the same 12 originals and rejected all 21 other offers and all 33 offers on each of Euler, clock-1 and held-token controls. All 12 separately supplied generators passed their originals and failed each control type. These repeat the on-list generators.

Of 40,836 swaps, 6,852 violated the width range. The graph solver rejected every remaining swap. Independently, fix the space reader at zero. A known token site determines the original slot of each emitted glyph by tracing the intervening spaces backwards. Conversely a known glyph origin determines a token site by advancing through the inverse move. Propagating these forced values found 25,374 conflicting paths, 7,214 collisions, 1,386 bank violations and 10 immediately forbidden space moves. No negative needed fallback SAT. The [W555 tiny exhaustions](../../results/work/W572/tiny.json) checked 997,056 physical deck/bank/text combinations on four and seven cards. Both solvers agreed on all 42,496 decisions including 444 positives. The rerun took 26.80 CPU seconds.

### Follow-up A

All 24 unrestricted projections exhausted. W412 used 505.43 CPU seconds and independent transport used 240.93. Each found only the planted move in every pair. For the latter, index a board by advance counts through each prior space. A glyph read after another r advances occupies the reader site plus r on that board. Carry a one-hot position for that glyph on every ancestor. A selected arc from destination d to source s equates the child position d with parent position s plus the advance count modulo 83. Enforce distinct positions, a permutation of allowed width, distinct readers and a separated bank extendible to 27. Reset positions of observed glyphs can always be filled to a deck permutation. Blocking only the move after each model leaves all alternatives with different moves eligible. The [tiny projection replay](../../results/work/W572/transport_tiny.json) agreed with brute force on all 24 five- and seven-card cases. Every full-size witness also replayed by tracking glyph positions.

### Follow-ups B and E · Reversing the source of a tie

A legal alternative need only agree on glyphs through 30 to face the identical sealed list. For each offered permutation and its neighbors, propagate fixed space positions, enumerate all feasible visible readers by component search, and extend to any newly observed tokens. With space pinned at zero, free positions for unseen readers lie on paths. Greedy leftmost placement attains path capacity. The 30-clock observations fix some reset slots. Assign unused labels in first-occurrence order on each continuation, since any permutation of those labels fixes the observed prefix. This compares 54-cell continuations up to precisely that renaming.

[Reversal counts](../../results/work/W572/reversal.json) across the eleven uninterrupted or previously unstarted cases give 99 feasible pair/move combinations and 4,332 distinct continuations. Of these, 73 had no compatible offer and 4,259 had exactly one. One of the latter also had an omitted generator. Pair 2 alone contributed 82 possible moves at 30, of which only eight were offered. The alternative continuation selects offer 3 even when generated by the omitted move obtained by swapping entries 47 and 63 of that offer. The one-swap challenge therefore prevents this wrong acceptance. These are counts of distinct possibilities, with no frequency interpretation.

The original B run through case 8 took 46.81 CPU seconds. Pair 9 was interrupted. Its separate 234.63 CPU second diagnostic found 38 feasible moves and 86,156 distinct continuations, none ambiguous. Cases 10–12 took 2.41 CPU seconds together. The original B budget result remains UNKNOWN on pair 9. The resumption used W412 direct forward deck emission with backward replay instead of tracking glyph positions for every continuation.

### Follow-ups C and F · Altered anonymous tokens

[All swaps](../../results/work/W572/mutations.json) gave 965 within-panel mutations, including the 12 original controls, and 9,353 cross-panel mutations. All 2,694 within-panel offer checks failed. Of 26,064 cross-panel checks, three passed both methods. This weakens specificity for wider control menus. The original scan took 119.07 CPU seconds. Repeating it took 123.17 seconds and reproduced the three hits. [Slot traces](../../results/work/W572/nulls.json) took 1.71 seconds.

| Pair | Swapped cells, zero-based clocks | Original reset slots | After edit | First rejected length |
|---:|---|---|---|---:|
|6|E1 32, E2 32|46, 1|1, 46|37|
|9|W2 35, E4 30|61, 25|74, 80|39|
|11|E3 33, E5 33|28, 67|67, 28|37|

Each survivor uses the actual generating move. Each affected original slot was seen only once through 36. Keeping all readers fixed, the edited token-to-glyph paths still give a partial bijection between reset slots and glyphs, which extends to a deck permutation. For pairs 6 and 11 swapping the two cards literally suffices. Pair 9 requires placing the two glyphs in different slots. Even with free refitting these edits fail on the additional clocks shown.

### Follow-up D · When does the last rival fail?

[Unrestricted prefix census and refits](../../results/work/W572/horizons.json). Two finished 30-clock projections survived the second interruption. The remaining ten ran from their saved anonymous packets. Eleven censuses exhausted. Pair 3 hit 180 CPU seconds after finding the generator, leaving its earliest unique length in [30,36]. The independent prefix method used 852.80 CPU seconds in total. The narrower W412 lists that had exhausted agreed in every case. First rejection and last survival checks on the 566 known wrong moves agreed by both methods. Those refits and verification took 196.86 CPU seconds.

| Pairs | Distinct moves at 30 per pair | First unique length in 30–36 |
|---|---:|---:|
|1, 4, 6, 11, 12|1|30|
|2|457|33|
|3|≥1|Unknown|
|5|5|31|
|7|2|34|
|8, 10|2|31|
|9|104|35|

Among 578 certified pair/move combinations, 441 were outside the union of offers and their one-swap neighborhoods. At length 31, 551 rivals failed. The next four lengths eliminated 8, 1, 5 and 1 more. Pair 9 needed both a later offer and five additional clocks per panel to isolate the generator globally. The fact that no *known* rival first failed at 36 does not resolve the incomplete prefix enumeration on pair 3.

Extending the reversal check to [all 457 pair 2 moves](../../results/work/W572/global_reverse.json) took 68.99 CPU seconds. These generated 448 distinct continuations. Nine permitted multiple moves. Of the 448, 440 matched no offer and eight had one matching offer. Only one could yield a wrong singleton. It was the same one-swap ambiguity found in B.

[Follow-up E replay](../../results/work/W572/adverse.json) took 2.33 CPU seconds. Both independent fits of each move gave full framed wires with identical first 36 clocks, checked forward and backwards through all 1,027 emissions. Neither move with the originally planted deck and sites gave that continuation, even up to renaming unused glyphs. With the omitted move generating under either fit, offer 3 first failed at length 37. This is a constructed alternative to the original pair 2 observations, which had only one legal move at 36.

Pair 9's extended test over all 104 prefix moves hit the 100,000 incidence stop after 264.51 CPU seconds. Ambiguity on alternative continuations beyond its local menu remains UNKNOWN. The exhaustive 36-clock result for the actual synthetic draw is unaffected.

## Limits

The method assumes correct token equalities, spaces, reset boundaries, direction, unit advance and the specific separated-reader model. It identifies moves on these draws. Different banks, unused cards and letter names can remain unresolved. Neither twelve successes nor a clean neighborhood guarantees success on another text. The wider null hits show that even a wrong token pattern may admit an opening key. The censuses concern exact finite openings. A list cap says nothing about omitted moves. The reconstructed receipts retain internal checks but cannot replace the lost contemporaneous source pins.

No Eye packet, fitted Eye key, plaintext candidate or recovery gate was used. No readable output was selected. [Artifact verification](../../results/work/W572/receipt.json) checked 16 compact files totaling 443,853 bytes, largest 245,680. The [bulk manifest](../../results/work/W572/bulk.json) includes the surviving logs and recovery copies. Timings, interruption logs and hashes of reconstructed code will vary on a clean run.

## Next

- For pair 9, test the 104 moves against just the eight offers for overlapping continuations by solving two linked openings with common held glyph variables. Up to 768 off-list versus on-list comparisons, five CPU seconds each.
- On 12 new synthetic pairs, require both a clean neighborhood and rejection of all cross-panel token swaps through 39. Allow 2,160 proposal CPU seconds plus about 500 CPU seconds at observed checking speeds.

WORK_SUMMARY id=W572 verdict=TOOL readable=no gate=none eye_data=no minutes=91
