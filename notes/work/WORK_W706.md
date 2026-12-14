# W706 — Certify contradictions in the unresolved seeded cut tables (Claude Opus agent, claude-opus-5-5, 09:24–10:27 UTC)

## Result
W706 built an exact checker for W675's cut tables whose every "no fixed key fits" verdict carries a certificate that a
separate program re-checks by simulating the decks; it matched brute force on 1,000 tiny cases.
Frozen calibration: 27-reader tables pass (32/32 planted keys found, 30/32 changing cuts refuted, no false refutation);
30-reader tables fail (22/32 caps of each kind), so only the 56 twenty-seven-reader rows of W685's 137 were run.
38 of the 56 are proved contradictory with verified certificates (30 in the gated run, 8 in a declared longer
follow-up), 18 stay UNKNOWN, none has a consistent key; the 85 thirty-reader rows are untested and nothing was decoded.

## Test as fixed before running
Written at 09:32 UTC (system clock), before any new synthetic packet was generated and before the new checker touched
eye data.

**Question.** W685's consistency checker asks whether one action per reader (the same action at every visit, in all
nine panels) reproduces all nine bodies under a supplied W675 table. On cut tables it hit its 200,000-step cap on
true fixed keys, so 137 eye rows stayed UNKNOWN. W706 builds a stronger exact checker whose every UNSAT verdict comes
with a proof that a separately written program checks by physical deck simulation.

**Machine and inputs (unchanged from W685).** Deck = slot -> card. At reader slot r emit deck[r], then gather by the
action q: new[j] = old[q[j]]. Reset to the panel's start deck before c1; panels are W675's normalized `trie0.in`
panels (SHA-256 3c545de2..., copied from the W685 work folder, hash checked). A key f maps each reader r to one action
in dom(r) (safe rows: actions with r not in q(R); other rows: every action). The last step of a panel needs no action.

**New checker (C++, `cert.cpp`).** Depth-first search over f with
1. unit propagation: every panel advances through bound readers; a panel blocked at unbound reader r with a next card
   removes from the live domain of r every action that would put that card on a non-reader (one table lookup);
   an empty domain is a conflict, a single value is forced;
2. failed-value probing: for each blocked reader, each live value is propagated on a copy; values that end in a
   conflict are removed, with that conflict's proof as justification; repeat to a fixed point;
3. branching on the blocked reader with the fewest live values.
It returns open (a complete consistent f, re-encrypted independently), closed (with a proof) or cap.

**Proof format and independent verifier (`verify.py`, separate code, physical decks with list.index).** A proof is
a tree. A branch node names a reader r and gives a child for every action in dom(r) (the verifier recomputes dom(r)
itself from the table and the safety flag). If r is already bound on the path, only the child for the bound value is
checked. A leaf names a panel m: simulating panel m from its start deck under the path's bindings must put an observed
card on a non-reader slot before it needs an unbound reader's action and before the panel ends. A proof that passes
shows that no f in the product of the domains reproduces all nine panels. Any verifier failure counts as UNKNOWN for
that packet and is reported.

**Tiny oracle.** 1,000 fresh toys (5-7 cards, 2-3 readers, 2-3 actions, 2-3 panels of length 3-8; fixed plants,
changing plants and random strings, W685 toy generator with seed 70600): ground truth by enumerating every f; the
checker's verdict must match on every toy, every closed toy's proof must pass the verifier, every open f must replay.

**Calibration (synthetic, no eye input).** W685's QC generator (one shuffled Q sending readers to non-readers,
composed with A cyclic cuts), cells QC EN27 (cell index 2) and QC FI30 (cell index 3), continuing the same stream after
bank 63: fresh accepted banks 64..95 per cell, same text windows (offset 20,000 + 1,027 b) and plant seed formula
Random(685000 + 1000*cell + bank); paired FIXED and CHANGING plants, 128 packets. Development before freezing used only
W685's banks 32..63 (already published). Per packet: search cap 10 s wall time, verification cap 10 s (a longer
verification is reported but not credited). Pass rule per language: no false rejection (no verified closed on a
FIXED plant), at least 30/32 FIXED plants with a found f that replays all nine panels, at least 24/32 CHANGING plants
closed with a verified proof.

**Eye rows (only if both languages pass).** Primary scope, as the queue specifies: the 62 W685-capped, W675-open cut
rows with deck D, dealt card skipped, start c1. Secondary, reported separately: all 137 W685-capped W675-open rows
(includes the 62; adds D swap, identity-deck and the three-swap/four-cycle rows), and the 4 W685 "v2 only" rows
(H.advance.0_30_plain_swap3all) to confirm or not. Same caps. Contradiction checks only: if a complete consistent f is
found the row is reported as "survives (complete branch)" and nothing is extracted, named, rendered or decoded.
A row counts as proved only if its proof passes the independent verifier; caps and unverified proofs stay UNKNOWN.
No rerun of rows W685 or W675 already closed. A closed row excludes every fixed reader -> action key in that supplied
table under this machine, under any letter naming; it says nothing about other tables or machines.

### Amendment at 10:00 UTC (after development on W685's published banks 32-43 only; before fresh banks 64-95 were generated and before any eye run)
Development showed (a) every refutation depends on every earlier decision (mean conflict-set size = depth + 1), so
backjumping and learned nogoods give nothing (147 jumps in 197,000 nodes), and the search is close to the intrinsic
count of consistent partial keys (about 200,000 nodes for an English QC packet, several million for Finnish);
(b) an explicit leaf-by-leaf proof with every probed value spelled out reaches hundreds of millions of lines.
Declared now:
- **Checker is `cert3.cpp`** (lean C++: unit propagation, failed-value probing, branching on the blocked reader with
  the fewest live actions, values tried in descending order of how far their probe advanced). `cert.cpp`/`cert2.cpp`
  (explicit proofs, backjumping) are development only and are not used for any reported verdict.
- **Certificate = branching skeleton.** Preorder: `B r c` then c children `K k` + subtree, or `X`. The separate
  verifier `vcert.cpp` (physical decks slot -> card, card slots found by search, gathers new[j] = old[q[j]], domains
  recomputed from the menu and safety flag; it ignores the solver's domain lines) re-derives at every node the closure
  of four sound rules, each a physical check: (1) a panel whose next card lands off the reader slots under bound
  actions is a conflict; (2) at a panel blocked at an unbound reader, an action whose gather puts the next card off
  the reader slots is removed; (3) an empty live set is a conflict, one live action is bound; (4) an action whose
  binding leads by (1)-(3) to a conflict is removed. Every `X` must be a conflict of this closure; at every `B r`
  each action the verifier still finds live for r must have a child (or, if the closure bound r, the bound action).
  A certificate that passes proves that no key in the product of the domains reproduces all panels. Tamper tests:
  a dropped child, a fake root `X`, a fake `X` on a solvable packet and a wrong safety flag all fail.
- **Gate per table size.** The QC EN27 cell gates the 27-reader eye rows and the QC FI30 cell gates the 30-reader eye
  rows (each with the unchanged per-cell rule: no false rejection, >= 30/32 fixed found and replayed, >= 24/32
  changing closed with a verified certificate, 10 s search and 10 s verification). Rows whose cell fails are not run.
  Both cells are run and reported in full. Everything else in the frozen test is unchanged.
- The tiny oracle (1,000 toys, seed 70600) was run with `cert3` + `vcert` before this amendment: 1,000/1,000 agree.

### Follow-up declared at 10:15 UTC (after the gated eye results; reported separately, earns no gate credit)
A certificate that passes the independent verifier is a proof whatever time it took, so longer runs can only add
proved contradictions; caps stay UNKNOWN. The size gate still applies: only 27-reader rows (gated in by the passed
QC EN27 cell). Every gated-in row not yet verified (20 capped, 6 closed with verification timeout) gets one 30 s
search and a 120 s verification, two processes (`W706_CAP=30 W706_VCAP=120 python eyes3.py followup 27`). The
30-reader rows stay unrun because the QC FI30 cell failed. Same contradiction-only rule: an open row is reported
only as surviving, nothing extracted.

## What was run
All work in `C:\Users\Vycto\eyeopus\W706\` (published as `scripts/work/W706/` and `results/work/W706/`); W685's
scripts and results (`scripts/work/W685/`, `results/work/W685/`) and W675's `trie0.in` were copied into `src/`
unchanged (trie0.in SHA-256 checked). Two processes at most per job.
1. Development (W685's already-published banks 32..43 only): `cert.cpp` (explicit proof trees), `cert2.cpp`
   (conflict-directed backjumping with learned nogoods), six branching heuristics, then `cert3.cpp` + `vcert.cpp`.
2. Tiny oracle: `toys3.py` (1,000 toys, seed 70600, exhaustive truth) with cert3 + vcert.
3. Tamper tests of the verifier on development packets (dropped child, fake root `X`, fake `X` on a solvable packet,
   wrong safety flag).
4. Calibration: `calib3.py 64 95 fresh` (cells QC EN27 and QC FI30, 128 packets, 10 s search + 10 s verification).
5. Eye rows (27-reader rows only, the size whose cell passed): `eyes3.py primary 27` then `eyes3.py secondary 27`
   (10 s + 10 s). Every D-skip panel set in trie0.in was first rebuilt independently from `messages.json` and D
   (125/125 equal). The checker saw only panels, readers, menus and safety flags; a consistent key would have been
   reported only as "survives" (none was found).
6. Declared follow-up: `W706_CAP=30 W706_VCAP=120 eyes3.py followup 27` on the 26 gated-in rows not yet proved.

## Results
**Tiny oracle (1,000 toys).** 1,000/1,000 verdicts agree with exhaustive enumeration: 590 closed, all 590
certificates verified; 410 open, all 410 keys replay. By kind: random 316 closed; fixed plants 342 open; changing
plants 68 open (the change happened not to matter) and 274 closed. 42.6 s.

**Tamper tests.** The genuine certificate verifies; a dropped root child fails ("live action not covered"), a fake
root `X` fails, a fake `X` on a solvable packet fails, and the right certificate checked with the wrong safety flag
fails.

**Development findings (banks 32..43, published packets).** Every refutation depends on every earlier decision, so
backjumping and nogoods do not shrink the tree; failed-value probing does (English changing packet bank 32: 197,284
nodes in 4.4 s with probing against 47 million without). Explicit leaf-level proofs reach hundreds of millions of
lines, hence the skeleton certificate re-derived by the verifier. Rehearsal on banks 36..43: EN fixed 8/8 found,
changing 7/8 verified; FI fixed 3/8, changing 2/8 verified.

**Calibration, fresh banks 64..95 (frozen rule, 534.6 s).**

| cell | fixed found + replayed | fixed equal to plant on visited readers | fixed caps | false rejections | changing closed + verified | closed, verify timeout | changing caps | verdict |
|---|---|---|---|---|---|---|---|---|
| QC EN27 | 32/32 | 32/32 | 0 | 0 | 30/32 | 2 | 0 | **pass** |
| QC FI30 | 10/32 | 10/32 | 22 | 0 | 9/32 | 1 | 22 | **fail** |

EN27: median 3,991 nodes for a found key (max 216,591), longest decided search 5.97 s, longest verification 10.3 s.
FI30: found keys needed a median 402,058 nodes (max 962,602); 22 of each kind hit the 10 s cap. No verified
certificate on any fixed plant and no consistent key on any changing plant, in either cell.

**Eye rows, gated run (27 readers; 10 s search + 10 s verification).** W685 left 137 capped, W675-open rows:
62 primary (D, dealt card skipped, cut tables) and 75 secondary. Of these, 28 primary and 28 secondary rows have 27
readers and were run; 34 primary, 47 secondary and the 4 v2-only rows have 30 readers and were not run (FI30 failed).

| scope | run | proved (verified certificate) | closed, verification timeout | cap | consistent key |
|---|---|---|---|---|---|
| primary (D skip cuts) | 28 | 15 | 1 | 12 | 0 |
| secondary | 28 | 15 | 5 | 8 | 0 |
| total | 56 | **30** | 6 | 20 | **0** |

Proved rows (trie0.in index): primary 4, 22, 24, 118, 120, 128, 130, 162, 180, 182, 192, 236, 238, 248, 250;
secondary 5, 23, 80, 81, 119, 129, 131, 163, 181, 183, 193, 237, 239, 249, 251. They include every 27-reader
"cuthalf" row, the unsafe "cutall" rows with 9 or 13 actions, and every safe 27-reader "cutall" row except the six
whose verification timed out. The 20 caps are all 27-reader "cutall" rows with 22-24 actions:
16 unsafe (every action legal at every reader) and 4 safe (rows 2, 20, 116, 126).

**Follow-up (declared 10:15 UTC; 30 s search + 120 s verification; no gate credit).** All 26 rows ran. 8 more rows are proved, each certificate
verified: the 6 earlier verification timeouts (rows 3, 21, 117, 127, 190, 191; verification 10.1-35.5 s) and 2
earlier caps (rows 2 and 20; search 24.4 and 23.1 s, verification 79.2 and 73.5 s). The other 18 rows cap again at
30 s (16 unsafe cutall rows plus safe rows 116 and 126, 4.7-9.5 million nodes each). No consistent key.
**Combined over gated run and follow-up: 38 of the 56 twenty-seven-reader rows are proved contradictory with a
verified certificate, 18 stay UNKNOWN (caps), 0 survive.**

Per-row status, node counts and times: `results/work/W706/eyes_primary_27.json`, `eyes_secondary_27.json`,
`eyes_followup_27.json`; calibration per packet: `calib3_fresh.json` (banks: `banks_fresh.json`); verified certificates up
to 230 KB are published in `results/work/W706/certs/`, all others are listed with SHA-256 and size in
`certs_manifest.json` with SHA-256 for CRLF (as written on Windows) and LF line ends (cert3 is deterministic, so
rerunning it on the same row regenerates the same file).

## Limits
- Only the 27-reader rows were run. The Finnish-size cell failed calibration (22/32 caps of each kind), so all 81
  thirty-reader rows of the 137 and the 4 v2-only rows stay UNKNOWN; nothing here bears on them.
- Caps and closed rows whose verification timed out stay UNKNOWN. A proved row excludes only a fixed reader -> action
  key for that one supplied W675 table under this machine (c0 skipped, start c1, emit then gather, reset per panel),
  under any letter naming; it says nothing about other tables, changing keys or other machines.
- Calibration packets have 27 safe cut actions per table (live domains 13-22). 16 of the 18 rows still capped are
  unsafe (all 22-24 actions legal at every reader), a harder case than the calibration measured, so the calibration
  says little about how often the checker decides those rows.
- The certificate is a branching skeleton: a verifier pass proves the row only through the verifier's own four
  physical rules, which the tiny oracle (590/590 closed toys verified, 0 wrong) and the tamper tests support but do
  not prove. The verifier shares no code with the search, but was written by the same agent.
- The gate was changed from "both languages pass" to "per table size" at 10:00 UTC, before the fresh banks and any
  eye run, after development on published banks only. The follow-up was declared after the gated eye results; it can
  only add verified proofs and is reported apart.

## Next
1. **Finnish-size rows (about 1-2 hours of CPU).** The 30-reader search is the bottleneck (FI fixed plants need
   ~400,000 nodes). A per-reader nogood cache across panels or splitting the root over two processes, re-qualified
   on fresh QC FI30 banks 96..127 with the same rule, would open the 85 thirty-reader rows.
2. **The 18 capped 27-reader rows (about 30-45 minutes).** Qualify on planted packets with all-actions-legal
   domains (an unsafe QC variant), then give those rows a 300 s search with verification.

WORK_SUMMARY id=W706 verdict=NOTHING readable=no gate=none eye_data=yes minutes=63
