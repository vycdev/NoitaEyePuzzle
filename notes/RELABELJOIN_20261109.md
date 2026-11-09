# RELABELJOIN — step 1224, lane 3

The all-18 literal-copy interpretation contradicts the letter-only right-action
TC/K0 model. No readable Eye text has appeared.

Started 2026-11-09T09:46:21Z. The 12,600-second awake deadline is
2026-11-09T13:16:21Z; every UTC second is charged. One numerical worker,
serial owned children, no job submission. Launches require 6 GiB free;
owned children stop below 3 GiB. Bulk, caches and compiler temporary files are in
`generated/rj1224/`; compact receipts are in
`results/relabeljoin_1224_20261109/`. Shared ledgers and other pending files
are not edited.

## Exact law and its limits

Write permutations as functions, with `FG = F o G`. A deck `D` maps sites
to glyphs. TC emits `D(r_a)`, then updates `D <- D U_a`, where
`U_a(p) = (T_a(p)+1) mod 83`. This is exactly rotate then apply the
canonical insertion swaps; the reader is `r_a=3a`, `T_0=id`, and the
no-double condition is `U_a(R)` excluding `r_a`. TC2 and TC4 restrict the
even transposition distance of `T_a`; changing that radius does not change
the following law. The historical finite-m8/12/16/20/24 members with free
common frame/read bank have the same right-action form. No fitted naming
or reader chart is assumed in the law.

For equal source word `v` beginning at decks `D` and `E`, let `W_t` be the
product of its first `t` letter actions. The two states are `D W_t` and
`E W_t`, so their unique full glyph map is

`M_w = E W_t (D W_t)^-1 = E D^-1`.

This proves the fixed per-window map, including arbitrary entrance decks.
For two entrances `p<q` in the same body, put
`W_pq = U_a[p] ... U_a[q-1]`. Their state transport is
`H_pq = D_q D_p^-1 = D_p W_pq D_p^-1`, hence has exactly the cycle type
of the segment word product. A path of certified copy edges supplies a
partial map of `H_pq`; each supported cycle is a required cycle, and open
paths constrain its possible cycle completions. The implementation uses
all same-body pairs connected by the copy graph and a fixed shortest path.
It does not pretend that maps from two windows sharing only one body
eliminate their otherwise free entrance decks.

More generally, assign each cell its before-emission state chart. Copy
edges have the full map `D_target D_source^-1`; same-body segment edges
have `H_pq`. All full maps around any closed state walk telescope to the
identity. For two windows from `A,p` to `B,q` and from `A,p'` to `B,q'`,

`M_0^-1 M_1 = D_A,p (W_B,qq' W_A,pp'^-1) D_A,p^-1`.

The relative map therefore constrains the relative segment product, not
either segment in isolation. When windows overlap at the same alignment,
the common intervening words are equal: `W_A=W_B`, so **their full maps
must be identical**. Giving each window a separate variable cannot remove
this equality. This observation applies to letter-only TC/K0 just as it
does to the autonomous cache in step 1222.

For unequal next letters, `Delta=D^-1 E` obeys
`Delta_next=U_a^-1 Delta U_b` (fact 490). Consequently the cycle type of
`M_old^-1 M_new` is that of `U_b U_a^-1`. A changed map implies a letter
difference only when comparing these adjacent state maps under this
letter-only law; an arbitrary detected isomorph is not itself a literal
plaintext certificate.

## Prior work and input boundary

IM16-HC and facts 198/490 already give output-relabelling preservation.
The 1088 joint-passage work already uses entering-state transport.
The 920/962/964 predecessor uses delayed-reader I_ARC. The inspected
1159/1165/1168/1171 TC decoders do not contain the new explicit
segment-word/cycle constraints. The new claim is their TC application and
the exact source-contract audit, not discovery of the underlying identity.
The novelty audit searched IDEAS and the research map for every requested
term; excerpts and pinned documents are retained.

Stage 0 reserves four English and two Finnish public books, with IDs,
titles and content hashes checked against accessible committed reservation
metadata through 1223 and the inherited public-book audit. The task's
explicit 1223 reservation requirement is treated as a book-metadata-only
exception; its committed Git object is read, without implementation or
generated paths. Missing separate FI gate/contrast roles would reuse the
pilot book under fresh frozen seeds, without independent-book credit.
Early source preflight found the first proposed ID range fully reserved
and only two fresh Runeberg books; no plants had been generated. The
source allocator was corrected before any model test. An initial
filename-only discovery was broader than the exact-path rule; no private
fixture, scratch content, forbidden implementation or historical answer
was opened. All later content reads are exact-allowlisted.

Synthetic proof and extraction results are appended at stage checkpoints.


## Results and scope

The frozen law controls pass **200/200 plants, zero violations**, with 106,600 copy-state checks and 10,000 segment-conjugacy checks. Every plant supplies **50/50 informative segment constraints** and **263/263 informative fundamental-cycle constraints**. Initial decks are independently free across bodies, and the cohort is100 EN / 100 FI with both TC2/TC4. Informative means a nonempty supported partial permutation fixes or excludes at least one cycle type; it is not an estimated information-bit count.

Both RELABEL1224 and the extraction-only FREEZE1224 were pushed in 4a8d6abea before the first Eye hash. The first observed attempt checked the expected hash/size, then stopped before JSON parsing because inherited metadata used an absolute path. The separately pushed PATH_ADAPTER1224 changes only that path spelling. No extraction, source selection, model, key, score or budget changed. This freeze is distinct from an owner recovery-gate freeze.

The Eye and each of its 8 parents supply **50/50 informative segments and263/263 informative closure cycles**, with **133 violating fundamental cycles** each. Independent all-equalities closure is UNSAT in all 9 packets. The direct independent certificate uses only clauses 10/11: both compare body 6 with body 8 at offset+1, and overlap at source[67,89)/target[68,90). Fixed right actions force the same full map, but one observed window sends 38 to 8 and the other sends 62 to 8. A bijection cannot do both. This proves a contradiction of **TC/K0 plus all 18 literal copied-plaintext assertions**, at every finite m and under arbitrary entrance decks. It does not exclude TC/K0 with nonliteral source relationships, and is not a new independent cipher signal. The identical parent result supplies no Eye-versus-parent discrimination.

Stage 2 adds exact copied-letter equalities to the 1168 baseline. The joint fork switches to glyph-valued card states and propagates per-window transports plus all 50 same-body segment transports. Physical deck transitions carry the actual letter-action word product, so the transport channel is its exact partial conjugacy constraint. Neither arm receives naming, keys or cribs in the pilot. Representation and propagation both differ; timing cannot isolate a single-cut effect. Both engines match all 12 complete reduced literal key sets (24 comparisons), recover 1,027/1,027 on both supplied-key EN/FI packets, reject both fault types in both languages, and accept both legal reset-deck contrasts. These are correctness controls, not unknown-key recovery credit.

The open tail was frozen and tested before the potentially long pilot calls so the deadline could not erase those required checks. Five finite-m specializations m=8/12/16/20/24 pass 40 plants each, including 40 S2c-added plants overall, with 106,600 copy-state checks and 0 violations. S2c is read only from the two requested Git objects at d5a68d1cc; their referenced generated paths are never opened. Another 200 one-letter-gap plants pass the relative cycle-type identity; all 200 change the full map, with no sampled action aliases. These are state-law controls, not new key-recovery gates. Adding S2c cannot repair an existing contradiction; closure-only already rejects. For overlapping 10/11 windows, a proposed letter change between entrances lies inside the first whole window and abandons its literal-copy premise. A disjoint-gap identity therefore cannot be imposed on those observed whole-window maps. No new Eye fit or legality call is made for these already settled variants.

## Frozen unknown-key pilot

|Arm|Attempted|SAT|CAPPED|Unrun time limit|98% certified recoveries|
|---|---:|---:|---:|---:|---:|
|A baseline|1|0|1|3|0|
|B joint|4|0|4|0|0|

|Case|Arm|Status|Seconds|Correct /1027|
|---|---|---|---:|---|
|null|joint|CAPPED|1799.549|null|
|0|joint|CAPPED|1799.241|no selection|
|0|baseline|CAPPED|1799.204|no selection|
|2|joint|CAPPED|1799.257|no selection|
|1|joint|CAPPED|1799.205|no selection|
|3|joint|CAPPED|1120.781|no selection|
|2|baseline|NOT_RUN_TIME_LIMIT|0.000|no selection|
|1|baseline|NOT_RUN_TIME_LIMIT|0.000|no selection|
|3|baseline|NOT_RUN_TIME_LIMIT|0.000|no selection|

The wall is in the exact full unknown-naming/action search. These counters describe explored branches; they do not establish a first-death plaintext position.

|Case|Arm|Nodes|Maximum branch depth|Candidate filters|
|---|---|---:|---:|---:|
|null|joint|25422|73|4822638626|
|0|joint|23162|73|4344773105|
|0|baseline|22618|80|7485692657|
|2|joint|17927|62|226409186|
|1|joint|20860|81|2407371670|
|3|joint|3415|49|34523463|

The two EN and two FI inputs and answers were generated only after the pushed pilot freeze and pre-generation balanced schedule supplement. The matched null preserves exact copy maps, protected opening cells, lengths, label support, body histograms and no doubles through 24 free-position swaps; it is not predeclared mathematically TC-impossible. All available outputs and unrun statuses were sealed before grading. Separation is procedural within one executor, not an OS-enforced blind evaluator. A missing correct count means no complete candidate, not zero correct letters. Every returned key must pass two independent physical/pull re-encryptions. The final B call received 1,120.781 seconds before the frozen 20-minute closeout cutoff; it did not receive the full 1,800-second cap. Three baseline calls were not started.

POWERED=False. Owner gate: **NOT_RUN**,0 fresh gate plants / 0 gate nulls. **Eye R calls: 0; readable Eye text: none.** No request draft or job submission is issued. Remaining pilot calls are unrun only where the hard 3.5-hour deadline prevents them; the full requested worst-case 9 calls ×1800s=16200s exceeds 12,600 s even before setup. Actual capped calls remain UNKNOWN for broader TC/K0 exclusion. The already proved literal-source contradiction is separate from this solver wall.

## Audit and reproduction

A closeout regression adds 12 reduced fixtures with same-body segments, overlapping windows and triangular closure cycles. Both frozen binaries match all 24 complete literal key sets. This covers the interaction paths more directly than the original single-window controls, changes no pilot setting or grade, and earns no recovery-gate credit.

Clean-destination reproduction passes: all 200 law plants, 4 pilot plants, the matched null and 400 tail cases regenerate exactly from the pinned public books and seeds, including the sealed answer hashes, without opening an Eye or answer file or rerunning a solver. Exact command: `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/rj1224_reproduce.py --destination generated/rj1224/reproduction_NEW`.

Closeout replay passes for 238 returned control/pilot keys and 11,356 re-encrypted characters; all 72 owned children are reaped. Minimum sampled free disk through the replay audit is 10.948 GiB. Historical model/scorer pins pass. Bulk hashes, seeds, source receipts, freezes, code and compact outputs are retained. No language score guides search; A27 v3 is pinned and would be applied only to a complete Eye candidate, of which there are none.

No private fixture, scratch content, historical Eye answer, forbidden implementation/generated/job path, long-job clone, game/save/login, contact, external research post, global install, unrelated-process intervention, system/power setting or power/event log was accessed. Initial filename-only overbroad discovery, source preflight corrections, path-only adapter and the first delivery retry are disclosed. The latter appended a disk log after commit and blocked rebase; that bookkeeping write was moved before commit, all own changes were committed, and a normal pull--rebase/push completed. Shared ledger/map/README/AGENTS and other pending files remain untouched. All later pushes preserve other lanes through normal rebase.

Temporary-path correction: the frozen bookkeeping helper used short-lived atomic `.json.tmp` siblings beside compact receipts under results. Those files were replaced atomically and none remain. All writes stayed repository-local. Closeout metadata writing now stages atomic files under generated/rj1224/tmp; compiler temporary files, caches and retained bulk also stay under generated/rj1224. The frozen helper and solver files remain preserved byte-for-byte.

NEXT: Power-test a one-substitution TC2 near-copy model with piecewise maps at the clause 10/11 overlap, using fresh synthetic plants before any Eye fitting.
