# W685 — Require repeat visits to use the same seeded action (Claude Opus agent, claude-opus-5-5, 07:25–08:12 UTC)

## Result
- **The question.** W675's relaxed walk lets the same reader (letter) use a different seeded action on each visit, so
  its 162 surviving paths through the eye bodies need not come from any fixed key. A fixed key needs one action per
  reader, the same at every visit in all nine messages. I built a checker for exactly that, calibrated it on synthetic
  messages made with the seeded deck D and its continuing generator, then applied it to W675's 166 still-open eye rows.
- **Five-action class tables: the filter works.** On fresh synthetic banks the checker accepted all 64 fixed-key plants
  (finding the planted key each time) and proved a contradiction for all 64 plants whose action changed between visits,
  in at most 2,243 search steps. W675's relaxed walk accepts all 256 plants and cannot tell them apart.
- **Cut tables (one shared shuffle followed by one of about 18-27 cuts): it does not work within the cap.** 62 of 64
  fresh fixed-key plants hit the 200,000-step cap, and only 18 of 64 changing plants were proved inconsistent. A cap on
  a cut table therefore says nothing.
- **On the eyes no relaxed reading survives, but most stay undecided.** No row has a consistent key the checker could
  find. 25 of the 166 are proved contradictions by two independent checkers, including all four five-class passes;
  4 more are closed by the main checker only (the second checker still caps at 20 million steps); 137 hit the cap, 129 of them cut tables, so they stay UNKNOWN. Under W679's common start (deck D, dealt
  card skipped) the split is 8 proved, 2 one-checker, 66 capped of 76. There is no decoded text to read.
- **What it does not show:** that cut tables are excluded, or anything about tables or machines outside W675's list.

## Test as fixed before running
Written at about 07:30 UTC (system clock), before any synthetic packet was generated and before any checker touched eye data.

Inputs: `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5; Kalevala texts
`data/reference_texts/kalevala_english_pg5186.txt` (A=27) and `kalevala_finnish_pg7000.txt` (A=30); W675's supplied
product tables and normalized panels `generated/work_W675/trie0.in` (282 rows), copied read-only from Codex worker 6's
worktree at 07:27 UTC, SHA-256 3c545de26c26be59b97cfaa1e560926441468d4a1e574d26292482981f274b3d (W675 was not yet
published; its draft note, Follow-ups 6, 9 and 9b, defines these rows).

Generator (batch 34 conventions): S=234899046, p=2^31-1, advance s=16807 s mod p before each draw,
R(n)=floor(((n-1)s+floor(p/2))/p). A shuffle of a list of length L swaps i with R(i+1) for i=L-1..1. D = shuffle of
identity(83) from S; check D[74:]=50 80 36 76 63 34 27 77 33 and end state H=278659395. Decks are arrays
slot -> card. Machine (near-class / card emission, W675 pre-read convention): emit deck[r] at reader slot r, then gather
by the action q: new deck[j] = old deck[q[j]]. Reset to the common start deck before every panel; c0 stays outside
(W679: one common start state, dealt card outside it).

### Part A — synthetic filter (the W685 spec; no eye input)
- Cells: bank type F5 (five full shuffles) and QC (Q composed with cuts), A=27 (English text) and A=30 (Finnish text).
- Each cell's stream starts at H; banks are successive along it. Bank draws in order: (1) reader shuffle = full shuffle
  of identity(83), readers = first A entries, letter a <-> readers[a]; (2F5) five full shuffles of identity(83) = the
  action menu; (2QC) shuffle the ascending list of the 83-A nonreader sites, Q[readers[a]] = that list's a-th entry;
  shuffle the ascending list of the 83-A unused images and assign them to the nonreader sites in ascending order; then a
  fresh full shuffle of identity(83), cut values k_a = its first A entries; action q_a(j) = Q((j+k_a) mod 83) (the
  hybrid script's U(p)=S(T(p)) with T a cut).
- Legal domain dom(r) = {q in menu : r not in q(R)} (exactly the universal no-double condition). A bank with an empty
  domain is rejected and the next bank is drawn from the continuing stream; rejections and all start/end states are
  recorded. 32 accepted banks per cell.
- Text: UTF-8, uppercase; English keeps A-Z, Finnish keeps A-Z, Å, Ä, Ö; every other character becomes a space; runs of
  spaces collapse to one. Letter order A-Z (then Å Ä Ö), space last. Bank b uses the 1,027 characters starting at
  normalized offset 20,000 + 1,027 b, cut consecutively into nine bodies of the batch 33 body lengths
  98 102 117 101 136 123 118 119 113.
- Paired plants for each bank, same text: FIXED = one action per reader drawn uniformly from dom(r) once (reader
  order); CHANGING = an action drawn uniformly from dom(r) at every visit. Plant randomness is Python
  random.Random(685000 + 1000*cell + bank), separate from the Park-Miller stream. Encrypt from D per panel.
- The checkers see only D, the reader set, the menu, the restriction and the nine ciphertexts (blind to choices).
- Checker R1 (W675's relaxed any-action walk, per panel): every step the observed card must sit at a reader; any
  q in dom(r) may follow; DFS with W675's single-card reachability pruning. Expected: open for every plant.
- Checker C (consistency): one map f: reader -> action, f(r) in dom(r), used at every visit in all nine panels.
  Steps are taken round-robin across the nine panels (step t of E1..E5, then step t+1), so all nine fresh starts
  constrain f early; branch over dom(r) in menu order only at a reader's first visit; cache f; prune when a later
  observed card of the same panel cannot reach a reader within its distance using menu actions (W675's reach sets).
  Node = one processed step. Cap 200,000 nodes or 5 s per packet -> "cap" (UNKNOWN).
- Checker C' (independent): physical deck slot -> card with list.index lookup, same round-robin order, reverse menu
  order, no reachability pruning, cap 2,000,000 nodes or 60 s. Every C "closed" must be C' "closed". Every "open" map is verified by an
  independent forward re-encryption reproducing all nine ciphertexts.
- Toy oracle: 3,000 random toys with 5-7 cards, 2-3 readers, 2-3 actions, 2-3 panels of length 3-8 (fixed plants,
  changing plants and random strings); ground truth by enumerating every f in the product of dom(r); C and C' must
  agree with it on every toy.
- Success rule for a useful filter (per W685): no false rejection (C never closed on a FIXED plant), all 128 FIXED plants
  open and verified, and at least 24/32 certified negatives (C closed and C' closed) in every CHANGING cell. Otherwise the
  note reports, per cell, how many changing plants keep a consistent path or cap.

### Part B — the eyes: which W675 relaxed readings survive consistency (known supplied tables, no fitting)
- For each of the 282 W675 rows (group, table tag, deck D or I, frame skip or swap, reader set, distinct action rows,
  restriction flag, nine panels normalized to positions in each panel's own initial deck with c0 excluded), run C and C'
  with the row's own restriction flag (safe rows: dom(r) as above; any rows: every action), same caps as Part A.
  Independently rebuild the D-skip normalized panels from messages.json and my own D and require equality.
- Scope: primary = deck D, frame skip (common start, dealt card outside it, as W679 requires): 125 rows. Secondary,
  reported separately: D swap, I skip, I swap.
- A relaxed reading survives iff C returns open; closed (confirmed by C') is a definite contradiction for every fixed
  reader -> action key in that supplied table, under any letter naming; cap = UNKNOWN. Survivors only: re-encrypt the
  nine panels exactly from the found map, count distinct readers, compute distinct-token count and index of coincidence
  per body (text with 37 or fewer letters needs 37 or fewer distinct tokens; IoC about 0.06-0.075), render with fixed
  frequency-rank naming (English ETAOINSHRDLCUMWFGYPBVKJXQZ, Finnish AINTESLOKÄUMVRJHYPDÖGFBWCÅQXZ, space first) and read
  them; then a secondary check of the stricter bijective variant (each action used by at most one reader when the table
  has at least as many actions as readers). Readable = sustained English or Finnish; anything else is no text.
- This closes only the supplied W675 tables under the stated machine; a cap or an open relaxed walk is not a decode.

### Amendment at about 07:34 UTC (after the v1 synthetic smoke test on 8 packets; before any eye run)
The v1 smoke test showed checker C capping at 200,000 nodes on QC packets (about 18 legal cuts per reader) under the
round-robin order, fixed and changing plants alike, while F5 packets resolved in under 0.3 s. The frozen v1 run on all
256 packets continues unchanged and is reported as declared. Declared now, before any v2 output exists:
- Checker C2 (v2): same map semantics and caps (200,000 nodes or 5 s); every panel advances through readers whose
  action is already bound (with the same reachability lookahead); then, among the readers the panels are blocked at,
  branch on the one with the fewest actions that survive advancing every panel blocked there (ties: lowest slot; a
  reader with 0 or 1 survivors is taken at once). Checker C2' (independent): physical decks, list.index, no lookahead,
  blocked readers scanned in descending slot order, actions in reverse order, cap 2,000,000 nodes or 60 s.
- Both must agree with the exhaustive toy oracle (fresh 3,000 toys, seed 68502) before use.
- Because v2 was designed after seeing v1 caps on banks 0-31, v2 is judged on FRESH banks 32-63 of each cell (the
  continuing stream right after bank 31, same text rule with b = 32..63), with the same success rule; banks 0-31 under
  v2 are reported as development numbers only.
- Part B uses C2 as the primary checker and C2' to confirm every closed verdict; v1 C is also run and reported.

## What was run
Python 3 standard library, at most two worker processes, on Windows. Scripts are in `scripts/work/W685/`. Run them in
one folder holding `messages.json` (= `data/derived/messages.json`), `kal_en.txt` and `kal_fi.txt` (the two Kalevala
reference texts), `w675/trie0.in` (rebuilt by `python3 scripts/work/W675/trie.py`, which writes
`generated/work_W675/trie0.in`), `w675/trie.txt` and `w675/contradictions.txt` (from `results/work/W675/`), and an
`out/` folder:

```
python -B -c "import toys,json;json.dump(toys.main(),open('toys.json','w'))"       # v1 toy oracle, 3,000 toys
python -B partA.py      # v1 on banks 0-31 (256 packets), 633 s
python -B partB.py      # eyes: 282 W675 rows, checkers v2, v2' and v1, 651 s
python -B partA2.py     # v2 on fresh banks 32-63 and dev banks 0-31 (512 packets), 613 s
python -B confirm.py    # 10x larger cap for v2' on the one-checker closes (declared after Part B)
python -B summA.py && python -B summB.py
```

The v2 toy oracle (3,000 fresh toys, seed 68502) was run by pointing `toys.main` at `check_C2`/`check_C2phys`.
Compact results are in `results/work/W685/`: `toys.json`, `toys_v2.json`, `banks64.json` (every bank, start/end state,
draw count, rejections, readers, menu or Q and cuts), `partA_v1.json`, `partA_v2.json`, `partA_summary.json`,
`partB.json` (every eye row with all checker verdicts and step counts), `partB_summary.json` and `confirm.json`
(`partA_v1.json` and `partA_v2.json` are `out/partA.json` and `out/partA2.json`).

W675 was still running when I copied its inputs. Its note was published at 07:32 UTC. The copied `trie.txt`,
`contradictions.txt`, `trie.py`, `trie.cpp`, `product.py`, `screen.py` and `replay.py` are byte-identical to the
published files. I rebuilt the 125 D-skip and 125 D-swap normalized panels of `trie0.in` from `messages.json` with my
own D, and they agree exactly. Every table row is a permutation of 0..82. Clock note: the amendment heading was first
typed as 07:36 and corrected to 07:34 before any v2 or eye run.

## Results

### Part A — synthetic filter
Bank draws: F5 needed 5 (English) and 12 (Finnish) rejected banks with an empty legal domain over 64 accepted banks per
cell; QC needed none. Legal actions per reader averaged 3.2-3.4 for F5 and 18.3-19.1 for QC. The changing plants used a
different action from the reader's first one at about 650 (F5) and 945-954 (QC) of the roughly 1,000 repeat visits
per packet.

Toy oracle (all mappings enumerated, 5-7 cards): v1 and v1' agree with it on 3,000/3,000 toys, v2 and v2' on a fresh
3,000/3,000. That includes 852 and 915 injective toys, 985 and 972 consistent toys, and the changing toys that are
consistent by chance (165 and 162 of about 1,000). The relaxed walk R1 found a path in every one of the 2,304 v1 and
4,608 v2 plant panels, fixed and changing alike, as expected.

| Checker, banks | Cell | Fixed: found / cap / false reject | Changing: proved / one checker / cap | Rule |
|---|---|---:|---:|---|
| v1 (frozen), 0-31 | F5 EN27 | 31 / 1 / 0 | 30 / 0 / 2 | fail (cap) |
| v1 (frozen), 0-31 | F5 FI30 | 29 / 3 / 0 | 28 / 1 / 3 | fail (cap) |
| v1 (frozen), 0-31 | QC EN27 | 0 / 32 / 0 | 0 / 0 / 32 | fail |
| v1 (frozen), 0-31 | QC FI30 | 0 / 32 / 0 | 0 / 0 / 32 | fail |
| **v2, fresh 32-63** | **F5 EN27** | **32 / 0 / 0** | **32 / 0 / 0** | **pass** |
| **v2, fresh 32-63** | **F5 FI30** | **32 / 0 / 0** | **32 / 0 / 0** | **pass** |
| **v2, fresh 32-63** | **QC EN27** | **2 / 30 / 0** | **10 / 0 / 22** | **fail** |
| **v2, fresh 32-63** | **QC FI30** | **0 / 32 / 0** | **8 / 0 / 24** | **fail** |
| v2, dev 0-31 | F5 EN27 / FI30 | 32 / 0 / 0 and 32 / 0 / 0 | 32 and 32 proved | pass (dev only) |
| v2, dev 0-31 | QC EN27 / FI30 | 1 / 31 / 0 and 0 / 32 / 0 | 11 and 4 proved | fail |

- There was no false rejection in any run. Every found key re-encrypted all nine planted messages exactly.
- With v2 on F5, fixed plants took 1,417-1,472 median steps (maximum 2,243) and changing plants 50-64 (maximum 507).
  On QC both checkers hit their caps on almost every fixed plant (v2' at 2,000,000 steps).
- The key is not always unique: on dev banks two of 64 F5 fixed plants (and two of 60 found under v1) admitted a
  second consistent key that differs from the planted one on some visited reader. On the fresh banks it matched 64/64.

### Part B — the eyes (W675's supplied tables)
All 282 rows ran. The question is the 166 rows W675 left open (162 relaxed passes and 4 caps):

| Rows | Count | Proved contradiction (v2 and v2') | v2 only | Cap (UNKNOWN) | Consistent key |
|---|---:|---:|---:|---:|---:|
| All left open by W675 | 166 | 25 | 4 | 137 | 0 |
| Deck D, dealt card skipped (W679's common start) | 76 | 8 | 2 | 66 | 0 |
| Deck D, dealt card swapped to slot 0 | 76 | 13 | 2 | 61 | 0 |
| Identity deck, skip / swap | 7 / 7 | 2 / 2 | 0 / 0 | 5 / 5 | 0 |
| By family: cut tables | 148 | 19 | 0 | 129 | 0 |
| five-class tables (W675's four non-cut passes) | 4 | 4 | 0 | 0 | 0 |
| three-swap tables (Follow-up 9b) | 10 | 2 | 4 | 4 | 0 |
| four-cycle tables (Follow-up 9b) | 4 | 0 | 0 | 4 | 0 |

- Proved rows (tag, deck/frame): five-class H.advance.0_30_mix_class5 and H.x.1_27_mix_class5 (D skip and swap);
  three-swap B.advance.1_30_plain_swap3all (D skip/swap, one of W675's caps); cut tables continue_27_plain_cuthalf
  (D skip/swap), continue_27_mix_cuthalf (D swap), continue_30_plain_cuthalf (D skip/swap), B.add.1_30_mix_cuthalf
  (I skip/swap, both restriction flags), B.advance.1_27_plain_cuthalf (D swap), B.advance.1_30_plain_cuthalf (D swap),
  H.add.0_27_mix_cutall (D skip/swap), H.add.0_30_plain_cutall (D swap), H.advance.0_27_plain_cuthalf (D skip/swap),
  H.x.1_27_plain_cuthalf (D skip/swap) and H.x.1_30_mix_cuthalf (D swap). All except B.add.1 any, B.advance.1 three-swap
  and the class tables are the no-repeat-restricted versions.
- v2 only: H.advance.0_30_plain_swap3all, all four (any/safe, skip/swap), closed in 29,231-68,114 steps; v2' capped at
  2,000,000 and again at 20,000,000 steps (36-51 s). Treat them as likely but unconfirmed.
- Cross-check: of the 116 rows W675 had already closed, v2 closed 114 and capped 2; it never found a key for any of
  them, as it must not, since its requirement is stronger. The frozen v1 checker closed 10 of the 166 and capped the
  rest; it never found a key either.
- With no consistent key there was no decode, so nothing to render, read or re-encrypt beyond the plants.
- How to read the caps: on cut tables the synthetic control caps on 62 of 64 true fixed keys. The 129 capped cut rows
  are therefore no evidence either way. Their 13% proved rate (19/148) lies between the fixed plants' 0% and the
  changing plants' 28% (18/64), but the eye tables differ from the synthetic QC banks, so I draw no inference from it.

## Limits
- Tier 1 on previously exposed eye data, with W675's supplied key tables (generator-built, no fitting, no gate credit).
- The checker answers exactly one question: is there one action per reader, from the supplied table and its
  restriction flag, that reproduces all nine bodies under this machine? The machine is card emission at the reader slot,
  gather after emitting, reset to the panel's start deck before c1, and c0 skipped (or swapped to slot 0, W675's swap
  frame). Other read/update conventions, letter alphabets and tables are outside it. The injective variant was not
  needed because nothing survived.
- Caps are UNKNOWN. For cut tables the cap binds on true fixed keys too, so this note does not decide the 129 capped
  cut rows. The 5-second clause never bound: Python covers 200,000 steps in about one second.
- The synthetic banks follow the W685 spec (five full shuffles; one Q sending readers to non-readers, composed with cuts)
  and consecutive Kalevala windows without the eyes' shared-prefix tree. They resemble W675's tables but are not copies.
- v2 was designed after the v1 synthetic caps and before any eye run. Its pass is judged on fresh banks 32-63 only.
- `trie0.in` came from W675's unpublished worktree. Its published generating code and results are byte-identical, and
  the D panels were rebuilt independently. The tables themselves were checked only for being permutations.

## Next
1. **Settle the 129 capped cut rows (about 75-90 minutes).** Each cut action Q∘C_k is fixed by k, so every visit
   forces k into (position of the next card after Q) minus the reader set. Encode the nine-panel consistency as a
   constraint or SAT problem (or C++ with learned conflicts). Gate it on the same fresh QC plants (at least 30/32 fixed
   found, at least 24/32 changing proved per cell), then rerun only the capped rows and the four v2-only closes.
2. **Use the validated class-table checker more widely (about 20 minutes).** It decides five-action class tables in
   milliseconds, so any other generator-built class or shared-shuffle table (other schedules, seeds or alphabets) can be
   screened for a fixed key on all nine bodies before anyone reads outputs.

WORK_SUMMARY id=W685 verdict=NOTHING readable=no gate=none eye_data=yes minutes=47
