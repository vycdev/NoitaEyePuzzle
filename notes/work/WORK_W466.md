# W466 — Test immediate naming with deferred long crib repair (Codex worker, GPT-6, 2026-12-11 22:39:43–2026-12-12 00:09:06 UTC)

## Result

All three schedules recovered four readable synthetic texts from supplied anonymous cribs. Three were exact and one differed by a single certified equivalent character.
Immediate naming kept first-offer speed on the two multi-offer primary plants. No Euler twin yielded a legal read.
With the generating move tenth, hybrid and short-first succeeded while first-offer never reached it.
Only one tape supported that comparison, leaving the late claim UNCLEAR. The experiment says nothing about the Eye plaintext.

## Test as fixed before running

Recorded 2026-12-11T22:40:55Z before drawing packets.

The 2130 entry in notes/IDEAS.md and movepropose-2130 in data/research-map.json describe the underlying chain. W393 factored proposal, W412 handed off immediately, and W431 swept short repairs before naming. The new comparison separates immediate naming from immediate long repair. No Eye data, W438 changes or owner gate.

Use PG5186 and only geometry.frame from forkdrift3_1850_20261126/STAGE0.json. Reserve all W431 reservations.json prior and fresh intervals plus conversion_inputs.json fresh_windows and reject identical fragments too. W431 P tree, copy projection and t root, one fresh plant per XXVI–XXXII, XXXIII–XXXVIII, XXXIX–XLIV and XLV–L. Namespace W466/20261211/hybrid-v1 with W431 cohort labels. If the first 16,384 source menu exhausts due to prior reservations, continue up to 15 more independent blocks with suffix /block/1 through /block/15 on the source label only. Take first admissible, never replace after key draw. Uniform seeded width 8–16, W431 128 key attempts, unit advance Separator, 27 readers, nine resets, 98/102/117/101/136/123/118/119/113, lead transposed to 66, all 83 labels, no adjacent doubles. Supply true anonymous equality and space patterns over 30 cells per body. Match each with W431 endpoint and directed-edge preserving Euler twin changing every suffix while keeping these prefixes.

One tape per pair since only the opening enters proposal. Use identical opaque pair ID for starter and native seeds, opaque separate paths. W412 shared/fixed queries at 420 conflicts, 16 verified moves or exhaustion, 178 launch/180 strict CPU seconds, retain verified partial tapes. Verify both decks against both openings. Use W431 ticket and move digest seeds on every arm and ordering, unchanged K24 seven CPU seconds, unchanged naming and first legal stop. Give each arm 328 launch/330 strict continuation CPU seconds including host and native. Run W431 first_offer (W412) and ShortFirst unchanged. Hybrid names every completed full-depth short immediately, stops at first legal read, otherwise sweeps then uses W431 top three by descending depth and stable tape order, long allowance (remaining minus 63) divided by remaining finalists when over 64 remain. Name full long results. No repeated short naming. For every tape with at least ten offers including the generating move also run all arms on first nine other offers followed by generating move, on plant and twin. Keep all answers in controller until all outputs sealed. Verify native pins, log seeds and audit timings, depths, proposal traces and selected solutions by independent forward and inverse replay. Read every selected text.

Require generating offer on tape, legal full replay of both witnesses, supplied crib agreement, sustained readable English or Finnish and at least 1,007/1,027 correct within both ceilings. Every difference must have the two legal witnesses for the identical ciphertext. Require hybrid at least 3/4 primary, no lost qualifying primary against either comparator and no readable twins across arms. Require two or more eligible delayed pairs and either at least one net additional qualifying delayed read against first-offer or median paired continuation savings (1 minus hybrid/comparator) at least 25% on at least two jointly successful delayed cases against the faster successful comparator per case. Report both comparator contrasts separately. Fewer than two eligible leaves late claim UNCLEAR. Passing earns TOOL only, clean misses are bounded negatives, capped unexplored possibilities remain UNKNOWN.

### Follow-up A · Last offer on the eight-move tape

Fixed 2026-12-11T23:03:28Z after proposal counts 16, 8, 1, 1 and before primary seal or grading. The one full-length opportunity cannot meet the two-case rule. On the exhausted eight-offer tape, if it contains the generating move, move that offer to eighth after the seven others in discovery order and run all three arms on plant and twin with the same seeds, caps and checks. This probes whether first-offer can still name within the small remainder after one long repair and seven decoys. Credit a scheduling benefit here only for a hybrid qualifier with unreadable controls and either a first-offer miss or at least 25% paired continuation savings against first-offer. Compare with short-first too. This diagnostic cannot change the primary verdict. Seal both packets and all six outputs before follow-up grading. Use an automatic controller after the main seal to avoid revealing answers to the operator before the additional runs.

### Follow-up B · Tail cost and reproducibility

Fixed 2026-12-11T23:03:28Z. On each qualifying tenth-position tape, retain the six trailing offers if available. Use a paired accounting replay of short-first and hybrid on the completed short outputs from the original full tape in this new order, taking any earlier legal offer into account. Compare the number of short launches with the ten-offer truncation. For a common generating short that is the only full result, price the avoided tail using the recorded short-first native charges as a share of the actual full sweep plus its naming. Require identical named witness and at least 25% of short-first native CPU saved for a positive cost diagnostic. Report actual repeated short depth and deck agreement across schedules and orders, marking the accounting replay conditional where timed search differs. No claim of an independently measured runtime, new packet or additional late qualification.

## What was run

The scripts are under `scripts/work/W466/`. Compact receipts are in [results/work/W466](../../results/work/W466/). The original control programs were imported from W393, W412 and W431. Python 3.12.15 and PySAT 1.9.dev17 came from the existing eyeloop environment. The initial Python HTTPS request failed certificate verification. System curl retrieved five public training texts, each under 1 MiB. Four matched their historical pins. The public PG36190 file had changed (598,016 versus 598,274 bytes). I pinned the retrieved version and used the W393 model builder separately after native compilation. Both resulting language tables and all three binaries matched the original hashes exactly before admission. The consolidated build command below checks those same pins. See [native_build.json](../../results/work/W466/native_build.json).

Regeneration from the repository root requires clean output directories, the protocol snapshots as recorded at their respective stages and a fresh task start in the two deadline checks. The `follow.py` controller can run after `bench.py` or wait for its reveal as here. The two-worker limit applies throughout. Seeds are stable, timed search can vary.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONPATH=scripts:scripts/work/W393:scripts/work/W412:scripts/work/W431
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
S=scripts/work/W466
G=generated/work_W466
mkdir -p "$G/training" results/work/W466
for b in 1342 11940 13691 13920 36190; do
  curl --retry 2 -fsS --max-filesize 1000000 "https://www.gutenberg.org/cache/epub/$b/pg$b.txt" -o "$G/training/pg$b.txt"
done
python -B "$S/build.py"
python -B "$S/bench.py"
python -B "$S/follow.py"
python -B "$S/grade.py"
python -B "$S/diagnostic.py"
```

The [freeze](../../results/work/W466/freeze.json) preceded admission. The controller supplied clipped opening packets to proposal workers and only glyphs, anonymous cribs, pair IDs and verified offers to continuation workers. This was process separation within one workspace, without a filesystem access barrier. The [tapes](../../results/work/W466/tapes_seal.json) sealed at 23:02:11 UTC, [primary](../../results/work/W466/main_seal.json) at 23:38:31 and [tenth-place](../../results/work/W466/delay_seal.json) at 23:52:59 on December 11. Only then did the controller write the synthetic answers for automatic follow-up construction. Primary grading waited for the extra pair too.

The [eighth-place seal](../../results/work/W466/last_seal.json) completed December 12 at 00:07:31 UTC. Run `python -B "$S/receipt.py"` last for the reader check and [bulk inventory commitment](../../results/work/W466/receipt.json). The preflight covered 24 finite projection cases. The interval audit found 378 disjoint, distinct 136-cell windows including 322 prior reservations. Stratum 2 needed two exhausted source blocks before attempt 9,928 in block three. This extends W431's admission effort as declared before drawing. The other three took 408, 1,918 and 596 attempts. No plant was replaced after choosing a key.

## Results

All generating moves arrived first. Proposal used 317.382 CPU seconds across four pairs. The 36 continuation runs used 6,392.048 CPU seconds including host time, with 247 checked repairs and 17 naming calls. The table shows continuation CPU seconds excluding the shared proposal. See [grades and both key witnesses](../../results/work/W466/grades.json).

| Stratum | Width | Queries | Offers and stop | Proposal CPU s | Correct in each arm | First-offer | Short-first | Hybrid |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| XXVI–XXXII | 13 | 82 | 16 limit | 19.526 | 1,026 | 24.103 | 129.058 | 23.828 |
| XXXIII–XXXVIII | 14 | 71 | 1 exhausted | 77.762 | 1,027 | 23.955 | 19.450 | 24.033 |
| XXXIX–XLIV | 13 | 246 | 1 CPU cap | 178.428 | 1,027 | 24.178 | 24.114 | 24.054 |
| XLV–L | 14 | 52 | 8 exhausted | 41.668 | 1,027 | 24.006 | 73.187 | 24.002 |

I read all 36 bodies of the [four distinct selected texts](../../results/work/W466/readings.json), indexed in stratum order by 4941f3ca, 29359e9c, 473ab109 and a74aa5c1. All 17 selections match these readings. The copy projection produces broken joins, but each contains sustained English, including passages about the acorns and cuckoos, making a beard from sea grass, the melting metals and forging the sun. All selections match the anonymous crib. Physical forward motion, backward slot tracing and independent decryption by tracking each glyph's position agree on all nine bodies for every selected and generating key.

The one mismatch is body 5 cell 31 (one-based), giving “axure sky” for “azure sky”. Rotating the planted space site 65 to zero makes deck and move identical to the selected ones. The reader sites for q, x and z change from 50, 53, 40 to 9, 40, 18. Both banks are legal and reproduce the full wire. The single observed z is therefore read as x. Restoring that character matches independent decoding under the planted key.

The four Euler twins changed 678, 700, 688 and 682 cells while preserving every opening, endpoint and within-body directed edge count. No arm returned a legal read on any twin in any ordering. The deepest primary twin results across arms were 117, 87, 95 and 96 of 1,027. The tenth and eighth controls reached at most 113 and 96 respectively.

### Delayed runs and follow-ups

| Generating position | First-offer correct · CPU s | Short-first correct · CPU s | Hybrid correct · CPU s |
|---|---|---|---|
| Tenth, stratum 1 | No read · 321.579 | 1,026 · 87.245 | 1,026 · 87.297 |
| Eighth, stratum 4, follow-up A | 1,027 · 326.671 | 1,027 · 73.157 | 1,027 · 73.103 |

At tenth, first-offer spent 257.974 native CPU seconds on long repair and 63.073 on nine short judges. It lacked the ten seconds required for another handoff. Hybrid converted that missed read and cost essentially the same as short-first. Only one tape qualified for this test. At eighth, first-offer still had enough time for 11.435 native seconds of naming. Hybrid saved 77.6% against first-offer, passing the separate eighth-place diagnostic. This does not supply another tenth-place observation.

[Follow-up B](../../results/work/W466/diagnostic.json) kept six more offers behind the tenth. Only the generating short reached full depth. The actual delayed hybrid selected the same key and text as the primary short-first run. Reordering those primary short costs gives 42.051 of 127.964 native CPU seconds avoidable, or 32.9%, passing the conditional accounting rule. The actual ten-offer test had no trailing offers to skip. In 399 pairwise comparisons of repeated judges on identical packet and move, 301 decks and 396 depths agreed. All 399 agreed on full versus incomplete. These comparisons reuse runs and are descriptive. The diagnostic initially looked for the first-offer deck in its summary. I corrected the reader to take the deck from the pinned native output without rerunning any arm.

## Limits

The late comparison is underpowered by its fixed rule. The eighth-place and tail checks reuse primary plants. One proposal timed out and another stopped at 16, leaving unseen offers UNKNOWN. All conclusions depend on supplied true openings, one English source model and these timed searches. There was no fitted Eye run, gate attempt or evidence of Eye plaintext.

## Next

- Predeclare a larger source cohort and stop intake at four independently eligible tenth-place pairs or 16 proposal tapes. Budget up to 2,880 proposal CPU seconds plus about 6,000 continuation CPU seconds for four delayed plant/twin triples of schedules.

WORK_SUMMARY id=W466 verdict=UNCLEAR readable=yes gate=none eye_data=no minutes=89
