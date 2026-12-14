# W729 — Check the 34 untested Finnish cut tables against all nine panels (Claude Opus agent, claude-opus-5-5, 11:48–12:52 UTC)

## Result
- W706 left W685's 34 thirty-reader (Finnish-size) cut tables untested because its checker failed calibration there.
  I made the checker about 2.5 times faster (same search, same independently verified certificates) and found that
  difficulty is set almost entirely by how many cuts each table offers: 30-cut tables need tens of millions of search
  steps, safe 15-cut tables a few hundred.
- The queue's calibration cell (30 cuts) still fails (1/4 planted keys found, 0/3 changing plants proved before the
  declared early stop). Calibration cells matched to each eye row's own menu size and safety flag, declared before any
  fresh bank existed, pass for 19 of the 34 rows ("any" menus of 11-15 cuts, "safe" menus of 11-22).
- On those 19 rows: 16 are proved contradictory, each by a certificate that W706's separate verifier re-checked by
  simulating the decks (12 in the gated run, 4 more in a declared longer verification); 3 hit the 30 s cap. No row has
  a consistent key, so there is nothing to decode or read.
- With W706, 34 of the 62 primary cut rows (deck D, dealt card skipped) are now proved; 28 stay UNKNOWN (13 capped,
  15 not run because their calibration cell failed). This says nothing about other tables, keys that change between
  visits, or other machines, and it rests on a gate amended from the queue's single cell (see Limits).

## Test as fixed before running
Written at about 12:17 UTC (system clock; calibration launched 12:18:12), after development on already-published
packets only (W685/W706 banks 32..95) and before any fresh bank >= 96 was generated or any 30-reader eye row was run.

**Question (unchanged from W685/W706).** Under a supplied W675 cut table, is there one action per reader (the same at
every visit, in all nine panels) that reproduces all nine bodies? Machine: deck slot -> card, reset to D before c1,
dealt card c0 skipped, at reader slot r emit deck[r], then gather new[j] = old[q[j]]; legal actions per the row's
own safety flag (safe: r not in q(R); any: every action). Panels are W675's normalized panels.

**Development findings that shaped the design (published packets only).** On QC FI30 (30 cuts, safe) W706's cert3
needs > 18 million nodes for most changing plants (four capped at 80 s) and fixed plants are heavy-tailed (found in
< 60 nodes or > 4 million). Truncating the same banks' menus to 15 cuts makes every packet trivial (<= 409 nodes).
Difficulty is set by the live domain size, and the 34 eye rows span menus of 11-27 actions under both flags, so the
queue's single 30-cut cell is the hardest case, not a match for most rows.

**Checker `cert5.cpp`.** Same inference and certificate as W706 cert3 (unit propagation, failed-value probing on
blocked readers to a fixpoint, skeleton `B r c` / `K k` / `X`), faster: per-panel committed positions plus a list of
pending actions so a probe computes only the card slots it needs; reversible probes (only cursors, key and domains are
saved/restored); probes propagate incrementally from the bound reader; exact duplicate panels are dropped. Branching:
the blocked reader with the smallest (live actions / number of panels blocked there), so a fork reader that blocks
several panels is tested first; values in descending probe advance. Checks done: 1,000 fresh exhaustive toys
(seed 72900) 1,000/1,000 agree (593 closed, all certificates verified; 407 open, all keys replay); with cert3's
branching rule cert5 writes byte-identical certificates to cert3 on three development packets; tamper tests (dropped
child, fake root X, fake inner X, fake X on a solvable packet, wrong safety flag) all fail verification.
**Verifier**: W706's `vcert.cpp`, unchanged (physical decks, recomputes legal actions from the menu and flag).

**Calibration (synthetic, no eye input), all on fresh banks generated after this section.**
- Cell A (the queue's cell, exactly as specified): W685 cell 3 (QC FI30), continuing its accepted-bank stream to
  banks 96..127, texts at offset 20,000 + 1,027 b, plant seed Random(685000 + 3000 + b), paired FIXED/CHANGING,
  30 cuts, safe. 20 s search, 30 s verification per packet.
- Matched cells M(m, flag), one per distinct (menu size m, safety flag) among the 34 rows (19 cells:
  any 11,12,13,14,15,17,21,22,26,27; safe 11,12,13,15,17,21,22,26,27): the same fresh banks' readers and Q, menu =
  the bank's first m cuts, the row's flag; a bank whose truncated menu leaves some reader no legal action is skipped
  and the next fresh bank (128, 129, ...) is used until 32 banks are accepted; same text window as the bank; plant
  seed Random(7290000 + 1000 m + 500 flag + b); FIXED = one action per reader uniformly from dom(r) in reader order,
  CHANGING = uniformly from dom(r) at every visit; encrypted from D per panel. Same caps.
- Pass rule per cell (the queue's): no false rejection (no verified closed on a FIXED plant), >= 30/32 FIXED plants
  with a found key that replays all nine panels, >= 24/32 CHANGING plants closed with a verified certificate.
- Early stopping (can only remove gated rows): packets run in bank order; a cell stops as soon as it can no longer
  pass (3 fixed failures or 9 changing failures). Within one flag, cells run in ascending m; once a cell fails, the
  larger-m cells of that flag are not run and count as failed.
- Gating (amendment to the queue, declared here): the queue gates all 34 rows on cell A. If cell A passes, all 34 rows
  run. Otherwise an eye row runs only if its matched cell M(m, flag) passed. Cell A's verdict is reported either way.

**Eye rows.** Regenerated job-locally: `trie0.in` from W675's `legal.py`, `windows.py`, `trie.py` with the
`joint_unknown` field of `results/work/W675/product.json`; SHA-256 after LF normalisation must be 3c545de2...b274b3d
(checked: equal). Exactly the 34 rows that are W685 C2 cap, W675 open, deck D, frame skip, cut tables, 30 readers
(indices 48 50 52 72 74 76 78 138 140 142 144 148 150 152 154 166 168 174 176 214 216 218 220 224 226 228 230 258
260 262 274 276 278 280), each checked against W685 partB.json (tag, deck, frame, flag), D-skip panels rebuilt
independently from messages.json and D. Gated rows run in ascending row order, two processes, 30 s search and 45 s
verification per row. Contradiction checks only: on any complete consistent branch the run stops, the row is reported
as "survives", and no key is printed, named, rendered or decoded. A row counts as excluded only if its certificate
passes vcert; caps and verification timeouts stay UNKNOWN. An excluded row rules out every fixed reader -> action
key in that one supplied table under this machine, under any letter naming; nothing about other tables or machines.

### Follow-up declared at 12:37 UTC (after the gated eye results; reported separately, earns no gate credit)
A certificate that passes vcert is a proof whatever time verification took. The 4 gated rows whose search closed but
whose verification hit the 45 s cap (rows 52, 174, 216, 218) get one vcert run on their saved certificates with a
600 s cap, two processes, no new search. The 3 capped gated rows (152, 228, 276) and the 15 rows outside the gate
are not run. Same rule: only a passing certificate counts.

## What was run
All work in `C:\Users\Vycto\eyeopus\W729\` (published as `scripts/work/W729/` and `results/work/W729/`). Python 3
standard library, clang++ 21, at most two processes. W685/W706 scripts and results were copied from origin/main.
1. **Job-local eye input.** In a copy of the repository layout, `scripts/work/W675/legal.py`, `windows.py` and
   `trie.py` (with `generated/work_W675/product0.json` = `results/work/W675/product.json`, whose `joint_unknown`
   equals W706's copy) regenerated `trie0.in` (and the physical `trie1.in`, identical) in 18.8 s. It is written with
   CRLF on Windows; after CRLF -> LF its SHA-256 is 3c545de2...b274b3d, the W685/W706 pin.
2. **Development** (published banks 32..95 only; `out/dev_profile.txt`): cert3 profiling, three branching heuristics
   (`cert4h.cpp`), then `cert5.cpp`; menu-size probe with banks' first 15 cuts (`mkdevm.py`).
3. **Checks of cert5 before freezing:** 1,000-toy oracle (`toys5.py`, seed 72900), regression against cert3
   certificates, tamper tests (`tamper5.py`).
4. **Frozen calibration** `python calib5.py` (12:18-12:33 UTC, 893 s): fresh banks 96..199 of W685 cell 3 generated (96..160 saved in `banks5.json`; no bank
   was rejected for an empty domain; every matched cell used banks 96..127).
5. **Eye rows** `python eyes5.py` (12:33-12:36 UTC, 189 s): input checks (125 D-skip panel sets rebuilt independently
   from messages.json and D; the 34 selected rows match W685 partB.json), then the 19 gated rows.
6. **Declared follow-up** `python followup5.py` (12:37-12:40 UTC): vcert with a 600 s cap on the 4 saved certificates
   whose verification timed out at 45 s.

## Results
**Checker checks (before freezing).** Tiny oracle: 1,000/1,000 verdicts agree with exhaustive enumeration
(593 closed, all 593 certificates verified; 407 open, all keys replay; fixed 351 open, changing 56 open / 260 closed,
random 333 closed). With cert3's branching rule, cert5 writes byte-identical certificates to cert3 on three EN27
development packets (115,547-340,497 nodes), 2.2-2.5x faster; with the frozen rule (live / blocked panels) it is
2.2-2.7x faster than cert3 running the same rule (`cert4h`). Tamper tests: the genuine certificate verifies; a dropped root
child, a fake root X, a fake inner X, a fake X on a solvable packet and a wrong safety flag all FAIL. vcert checks
about 27,000-50,000 nodes per second.

**Development diagnosis (published banks; `out/dev_profile.txt`).** On QC FI30 (30 cuts, safe) fixed plants are
heavy-tailed: 2 of 8 found in 8-13 nodes, 6 of 8 capped at 4-5 million nodes in 20 s. Changing plants: 3 of 8 closed
(two at the root), the rest capped; four ran 80 s and capped at 17.4-19.7 million nodes. With the same banks' first 15
cuts every packet closes or opens within 409 nodes. Branching heuristics change node counts by under 2x.

**Calibration (fresh banks, frozen rule; 20 s search, 30 s verification).**

| cell | packets run | fixed found + replayed | = plant on visited | fixed caps | false rejections | changing verified | verify timeout | changing caps | max search s | max verify s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A (queue: 30 cuts, safe) | 7 | 1/4 | 1 | 3 | 0 | 0/3 | 1 | 2 | 20.00 | 32.72 | fail (early stop) |
| M11any | 64 | 32/32 | 32 | 0 | 0 | 32/32 | 0 | 0 | 0.07 | 0.76 | pass |
| M12any | 64 | 32/32 | 32 | 0 | 0 | 32/32 | 0 | 0 | 0.51 | 1.54 | pass |
| M13any | 64 | 32/32 | 32 | 0 | 0 | 32/32 | 0 | 0 | 0.66 | 6.25 | pass |
| M14any | 64 | 32/32 | 31 | 0 | 0 | 31/32 | 1 | 0 | 9.51 | 31.20 | pass |
| M15any | 64 | 32/32 | 32 | 0 | 0 | 27/32 | 4 | 1 | 20.00 | 31.37 | pass |
| M17any | 26 | 12/13 | 12 | 1 | 0 | 4/13 | 3 | 6 | 20.00 | 31.40 | fail (early stop) |
| M21any, M22any, M26any, M27any | 0 | | | | | | | | | | not run (M17any failed) |
| M11safe | 64 | 32/32 | 32 | 0 | 0 | 32/32 | 0 | 0 | 0.00 | 0.07 | pass |
| M12safe | 64 | 32/32 | 32 | 0 | 0 | 32/32 | 0 | 0 | 0.00 | 0.07 | pass |
| M13safe | 64 | 32/32 | 31 | 0 | 0 | 32/32 | 0 | 0 | 0.00 | 0.11 | pass |
| M15safe | 64 | 32/32 | 31 | 0 | 0 | 32/32 | 0 | 0 | 0.01 | 0.04 | pass |
| M17safe | 64 | 32/32 | 32 | 0 | 0 | 32/32 | 0 | 0 | 0.07 | 0.50 | pass |
| M21safe | 64 | 32/32 | 31 | 0 | 0 | 32/32 | 0 | 0 | 2.37 | 21.94 | pass |
| M22safe | 64 | 32/32 | 32 | 0 | 0 | 31/32 | 1 | 0 | 4.83 | 30.74 | pass |
| M26safe | 13 | 4/7 | 4 | 3 | 0 | 1/6 | 2 | 3 | 20.00 | 31.05 | fail (early stop) |
| M27safe | 0 | | | | | | | | | | not run (M26safe failed) |

No false rejection anywhere and no consistent key on any changing plant. Where a found key differs from the plant on
a visited reader (4 cells, one packet each) it is a second key that also replays all nine panels.

**Eye rows (30 s search, 45 s verification; follow-up 600 s verification).** 19 of 34 rows gated in; ascending order.

| row | W675 table | flag | actions | mean legal | gate cell | gated run | follow-up |
|---|---|---|---|---|---|---|---|
| 52 | continue_30_plain_cuthalf | any | 14 | 14.0 | M14any pass | closed, 7,730,190 nodes, 18.9 s; verify timeout | **verified** 153.6 s |
| 78 | continue_30_mix_cuthalf | safe | 17 | 11.1 | M17safe pass | **closed + verified** (23,050 nodes) | |
| 142 | B.advance.1_30_plain_cuthalf | any | 12 | 12.0 | M12any pass | **closed + verified** (1,093,440 nodes, 20.7 s verify) | |
| 144 | B.advance.1_30_plain_cuthalf | safe | 12 | 8.1 | M12safe pass | **closed + verified** (178 nodes) | |
| 152 | B.advance.1_30_mix_cuthalf | any | 15 | 15.0 | M15any pass | cap (11.1 M nodes) | |
| 154 | B.advance.1_30_mix_cuthalf | safe | 15 | 10.0 | M15safe pass | **closed + verified** (19,338 nodes) | |
| 166 | H.add.0_30_plain_cutall | any | 12 | 12.0 | M12any pass | **closed + verified** (798,763 nodes, 15.0 s verify) | |
| 168 | H.add.0_30_plain_cutall | safe | 12 | 7.8 | M12safe pass | **closed + verified** (392 nodes) | |
| 174 | H.add.0_30_mix_cutall | any | 13 | 13.0 | M13any pass | closed, 2,480,397 nodes, 5.5 s; verify timeout | **verified** 48.7 s |
| 176 | H.add.0_30_mix_cutall | safe | 13 | 7.8 | M13safe pass | **closed + verified** (148 nodes) | |
| 216 | H.advance.0_30_plain_cutall | safe | 21 | 13.2 | M21safe pass | closed, 3,356,932 nodes, 7.9 s; verify timeout | **verified** 67.0 s |
| 218 | H.advance.0_30_plain_cuthalf | any | 13 | 13.0 | M13any pass | closed, 4,098,159 nodes, 10.4 s; verify timeout | **verified** 79.2 s |
| 220 | H.advance.0_30_plain_cuthalf | safe | 13 | 8.8 | M13safe pass | **closed + verified** (1,118 nodes) | |
| 228 | H.advance.0_30_mix_cuthalf | any | 15 | 15.0 | M15any pass | cap (11.0 M nodes) | |
| 230 | H.advance.0_30_mix_cuthalf | safe | 15 | 10.0 | M15safe pass | **closed + verified** (11,608 nodes) | |
| 262 | H.x.1_30_plain_cuthalf | any | 11 | 11.0 | M11any pass | **closed + verified** (88,723 nodes) | |
| 276 | H.x.1_30_mix_cutall | safe | 22 | 14.2 | M22safe pass | cap (12.4 M nodes) | |
| 278 | H.x.1_30_mix_cuthalf | any | 11 | 11.0 | M11any pass | **closed + verified** (17,219 nodes) | |
| 280 | H.x.1_30_mix_cuthalf | safe | 11 | 7.7 | M11safe pass | **closed + verified** (371 nodes) | |

Not gated in (cell failed, not run): rows 48 (any 26), 50 (safe 26), 72 (any 27), 74 (safe 27), 76 (any 17),
138 (any 27), 140 (safe 27), 148 (any 26), 150 (safe 26), 214 (any 21), 224 (any 27), 226 (safe 27), 258 (any 27),
260 (safe 27), 274 (any 22).

**Totals.** Gated run: 12 proved, 4 closed with verification timeout, 3 caps, 0 consistent keys. After the declared
follow-up: **16 of the 19 gated rows proved contradictory with verified certificates**, 3 UNKNOWN (caps), 15 rows not
run. Combined with W706 over W685's 62 capped primary cut rows (deck D, dealt card skipped): 34 proved (18 by W706,
16 here), 28 UNKNOWN (W706's 10 capped 27-reader rows; here 3 capped and 15 not run).

Certificates: those under 250 KB (rows 78, 144, 154, 168, 176, 220, 230, 278, 280) are published in
`results/work/W729/certs/` with LF line ends; all 16 are listed with size and SHA-256 (as written with CRLF and after
LF normalisation) in `certs_manifest5.json`. cert5 is deterministic, so rerunning `eyes5.py` regenerates them.
Per-packet calibration: `calib5.json` (banks: `banks5.json`); eye rows: `eyes5.json`; follow-up: `followup5.json`.

## Limits
- **Amended gate.** The queue gates all 34 rows on its single 30-cut QC FI30 cell, which failed, so under the queue's
  own rule no eye row would run. The per-row matched cells were declared before any fresh bank existed and before any
  30-reader eye run, after development showed menu size drives difficulty, but they are my amendment. Soundness of a
  proved row rests on its certificate, not on the gate; the gate only says the checker has power on tables shaped
  like that row.
- **Eye rows are harder than their calibration cells.** Row 52 (any, 14 cuts) needed 7.7 million nodes against a
  calibration maximum of 9.5 s search; two "any 15" rows and one "safe 22" row capped where their cells passed. The
  calibration texts lack the eyes' shared openings (E1/W1/E2 share c1..c24, E4/W4/E5 c1..c20), which give the eye
  panels fewer independent early constraints. Matched cells use the fresh banks' first m cuts, not W675's own table
  draws (W675 rotates one base; "cuthalf" gives about half the readers the base itself).
- A proved row excludes every fixed reader -> action key in that one supplied W675 table, with its safety flag, under
  this machine (deck D, c0 skipped, start c1, emit then gather, reset per panel), under any letter naming. It says
  nothing about other tables, changing keys or other machines. Caps and not-run rows are UNKNOWN, not exclusions.
- The certificate is a branching skeleton checked through the verifier's own four physical rules (W706's vcert,
  unchanged); the tiny oracle and tamper tests support it but do not prove it. Verifier and solver were written by
  Claude agents (vcert by the W706 agent), sharing no code.
- The follow-up was declared after the gated eye results; it only re-verified saved certificates and is reported apart.
- The early-stop and ascending-m rules can only remove gated rows; the larger "any" cells (21-27 cuts) were never run.

## Next
1. **The 3 capped gated rows (152, 228, 276; about 45 minutes).** Give each one 120 s search split over two
   processes at the first branch, and a faster independent verifier (vcert spends about 20 us per node); certificates
   would be about 40-50 million nodes.
2. **The 15 large-menu rows (2-3 hours, uncertain).** Calibration packets that size need more than 18 million nodes, so constant factors
   will not do; a stronger verified rule is needed, for example a per-panel lookahead through unbound readers emitted
   as explicit sub-branches, qualified first on M17any/M26safe cells with the eyes' shared openings planted.

WORK_SUMMARY id=W729 verdict=NOTHING readable=no gate=none eye_data=yes minutes=64
