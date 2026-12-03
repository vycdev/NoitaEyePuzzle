# W170 — Try the Cessation pins as a switch between two letter charts (Codex worker, GPT-6.2 Sol, 2026-12-03T20:31:53Z–2026-12-03T21:51:44Z UTC)

## Result

The 30 consumed Cessation bits were used to switch between two charts built from HIISI ANVIL and SUMMON PORTAL.
All eight literal settings replayed exactly across all nine Eye bodies. None produced sustained Finnish or English.
The best setting matched six of 365 distinct atlas comparisons, a count within both control distributions.
Each atlas group also contradicts the exact-copy interpretation with arbitrary charts and an independent 30-bit pin origin for every body.
These results close the literal menu and constrain the exact-copy premise. Other charts and approximate source relationships remain open.

## Test as fixed before running

Fixed 2026-12-03T20:33:06Z before opening either derived input or generating any control. W170 tests a reversible chart selector. The October 25 Cessation transfer used minimum forward distances, explicit resets and ASCII, and completed zero of 25,974 Eye body trials. W004 uses a single chart and a keyword shift. W097 uses the same quest names as additive offsets on a single chart and puts its jump at 32-cell boundaries. The I2134-4 frequency test and I2244-1 driver proposal likewise do not specify this selector. Targeted ledger and map searches found no earlier test with both keyword-permuted charts under the consumed Cessation bits. [October 25 report](../DEVELOPER_PRIOR_PUZZLES_20261025.md#literal-test-and-controls) · [W004](WORK_W004.md) · [W097](WORK_W097.md) · [Idea ledger](../IDEAS.md) · [Research map](../../data/research-map.json)

Use the first 30 bits of the printed 31-bit string, `110011110100111100101001010110`, as determined by the published-example replay and corroborated by the checker. The keywords are `HIISIANVIL` and `SUMMONPORTAL`, drawn from F2213-41. Convert their letters to zero-based W004 ranks, keep each rank's first occurrence, then append all remaining ranks from 0 to 82 in ascending order. These chart entries index the canonical numeric glyph inventory sorted once across the nine bodies. Render plaintext with W004's `A–Z, Å, Ä, Ö, space`, then unused printable ASCII in code-point order through 83 entries. [Cessation replay](../DEVELOPER_PRIOR_PUZZLES_20261025.md#literal-test-and-controls) · [Checker](../check/CHECK_2213.md) · [Quest names](../gather/GATHER_2213.md#information) · [W004](WORK_W004.md)

The only Eye streams are `data/derived/trigrams.csv` and `data/derived/messages.json`. In canonical order E1,W1,E2,W2,E3,W3,E4,W4,E5, drop raw index 0 only, keep glyph 66 at body cell 0, and reset `t` to zero per body. The eight settings are the Cartesian product of origins `zero` and `frame`, assignments `H/S` and `S/H` (bit 0 then bit 1), and steps `+1` and `−1`. For body `b`, use `o_b=0` or `o_b=raw_frame_b mod 30`. Chart selection is `bits[(o_b+t) mod 30]` in both step directions. Emit entry `(p+s*t) mod 83` of the selected chart for plaintext rank `p`. The inverse subtracts `s*t` from the glyph's selected-chart index. Retain the discarded glyph verbatim when reassembling the raw frame. Validate both input formats, including an independent physical honeycomb reconstruction from saved rows, before using any result. [Corpus conventions](../../data/README.md) · [Queue](IDEA_QUEUE.md#idea-work-queue)

Use 16 authored full bodies, two per setting, one same-language aligned pair per setting, each long enough for at least two pin wraps. Build each pair with one shared literal clause placed at different body coordinates and with different discarded frame values. Encode each plant with direct indexing, then require exact full recovery and exact sequential replay under its own setting. For each plant, deliberately increment the starting pin index by one while leaving the arithmetic clock fixed. Require changed full plaintext in each plant and a lower aligned decoded-equality count in each copied pair. Evaluate the whole eight-setting menu on each plant to record any exact aliases. Plants are supplied-key checks.

Draw 39 matched null packets using master seed `20261203170`. Keep each body's first 24 cells, body length and exact histogram. Use the existing constrained shuffle on the tail, and reject a packet if a tail creates a double at the prefix boundary. The prefix is retained separately in each body, preserving the original opening relations there. Use at most 10,000 attempts per tail and 100 packet attempts per null. For each attempt use the next 64-bit draw from the master stream. Try every setting on each accepted packet. Read in full the highest packet-level ordinary-letter-fraction null for each assignment. Score only the first 29 uppercase letters including Å, Ä and Ö as ordinary letters. Break ties in menu and then replicate order.

At every aligned column in atlas rows P01–P18, compare decoded ranks, splitting counts by equal and unequal selected pins. Regard the reported raw glyph pairs as arrows. For a common plaintext character at positions `t_a,t_b`, the predicted target glyph is `C_b[(C_a^−1(g_a)+s*(t_b−t_a)) mod 83]`. Check that predicate independently against literal decoded-character equality. Count repeated occurrences of identical observed arrows within each row and pin pair, and check that all those occurrences agree on the predicate. Report row totals and totals deduplicated by physical endpoint pair. For the latter, compare the Eye maximum across all eight settings to each of the 39 null maxima with inclusive `(1+#null>=Eye)/40` tail, as a diagnostic only. The null keeps opening structure and exact per-body counts while the registered interior isomorphs can break, so the diagnostic cannot establish an independent copy signal.

Read all 72 complete Eye outputs, including punctuation and case. A lead needs sustained coherent Finnish or English in two complete bodies, a coherent full sentence or multi-clause continuation elsewhere under the same settings, and exact re-encryption of all nine by the independent sequential and direct-index routes. A qualifying result stops widening. Zero with all required controls complete is NOTHING for the literal menu. A failed implementation control or capped required computation leaves the affected test UNKNOWN. No chart or phase is inferred from the Eyes beyond enumerating the declared literals. There is no unknown-key recovery fit or gate run.

## What was run

One Python 3.9.6 process per program, run from the repository root with `python3 -B`. The primary menu ran from 2026-12-03T20:36:19Z to 2026-12-03T20:36:22Z. Main decoding advances the pin index and 83-position wheel sequentially. The independent re-encrypter calculates the selected chart and wheel position directly. CSV values agree with independent base-5 digit parsing and reconstruction of all 1,036 trigrams from the physical JSON rows. There is no need to run the corpus generator, which writes outside the W170 paths. [Trial](../../scripts/work/W170/trial.py) · [Direct and physical replay](../../scripts/work/W170/replay.py) · [Authored plants](../../scripts/work/W170/plants.py)

| Stage | Script | Measured wall seconds | Receipt |
|---|---|---:|---|
| Literal menu | `scripts/work/W170/trial.py` | 2.811 | [Menu and shuffle receipt](../../results/work/W170/receipt.json) |
| Copy-preserving nulls and free pins | `scripts/work/W170/free_pins.py` | 17.034 | [Relabel and copy receipt](../../results/work/W170/free_pins.json) |
| Free pins and character profiles | `scripts/work/W170/profile.py` | 10.299 | [Profile receipt](../../results/work/W170/profile.json) |
| Unnamed charts and 60 phase laws | `scripts/work/W170/chart_copies.py` | 15.513 | [Chart certificate receipt](../../results/work/W170/chart_copies.json) |

The first profile launch stopped at import before any computations because this PATH Python had no NumPy. Both profile routes were rewritten in the standard library with the same frozen inputs and rules. Nothing was installed. The scripts are under `scripts/work/W170/` and use the same interpreter and only the standard library. Regeneration at 2026-12-03T21:06:45Z reproduced the frozen protocol hash and byte-identical inspected outputs.

| Program | Scope | Elapsed seconds | Compact receipt |
|---|---|---:|---|
| `trial.py` | Eight settings, 16 plants, 39 matched shuffles | 2.811 | [Literal menu](../../results/work/W170/receipt.json) |
| `free_pins.py` | Eight literal settings and both signs with free pins on 199 relabelings | 17.034 | [Copy diagnostics](../../results/work/W170/free_pins.json) |
| `profile.py` | Four profiles, two fixed signs, 82 steps and 83 starts | 10.299 | [Profile bounds](../../results/work/W170/profile.json) |
| `chart_copies.py` | 120 phase-and-offset settings across 21 scopes | 15.513 | [Copy certificates](../../results/work/W170/chart_copies.json) |
| `independent_origins.py` | 837,000 independent origin assignments across both groups, with proof replay | 2,655.741 | [Independent-origin census](../../results/work/W170/independent_origins.json) |
| `unnamed_profiles.py` | 120 settings, four profiles, eight matched shuffles | 265.379 | [Arbitrary-chart profile bounds](../../results/work/W170/unnamed_profiles.json) |
| `window_removals.py` | Five early omissions completed, first late omission capped | 916.321 | [Window removal receipt](../../results/work/W170/window_removals.json) |

The menu plaintexts and full arbitrary-chart certificates are retained under the already-ignored `generated/work_W170/scratch/` tree. Their compact receipts give SHA-256, byte counts and regeneration commands.

## Results

All 72 Eye decodes were read in full. None contained a coherent complete body, sentence or sustained passage. The two selected shuffle packets had 386/1,027 ordinary letters for H/S (replicate 24, setting 1) and 391/1,027 for S/H (replicate 34, setting 7). I read all 18 bodies in those packets in full. Both were unreadable. The complete 312-setting shuffle run ranged from 305 to 391 ordinary letters. The other shuffles were counted and replayed without a readability judgment.

The sorted chart was exactly 0–82. The discarded raw frames were 50, 80, 36, 76, 63, 34, 27, 77 and 33. The body lengths were 98, 102, 117, 101, 136, 123, 118, 119 and 113. Body cell zero stayed in every arithmetic trial. Both re-encryption routes recovered all 72 raw Eye streams and all 2,808 raw null streams, including their frame glyphs. The 39 nulls required 44 packet draws, and the longest accepted tail shuffle took 12 attempts.

All 16 authored bodies recovered exactly and uniquely within the eight-setting menu. Their lengths were 117–133. All planted copies matched at all 243 aligned cells in the true schedule. The +1 pin shift changed 12–27 characters per body and retained 196/243 copy equalities, decreasing the equality count in each of the eight copy pairs. Direct arrow predictions agreed on every planted and wrong-shift comparison.

| Setting | Origin | Chart 0/1 | Step | Ordinary letters / 1,027 | Equal-pin matches / edges | Cross-pin matches / edges | Total matches / 365 |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | Zero | H/S | +1 | 370 | 1/177 | 4/188 | 5 |
| 2 | Zero | H/S | −1 | 372 | 1/177 | 1/188 | 2 |
| 3 | Zero | S/H | +1 | 369 | 2/177 | 4/188 | 6 |
| 4 | Zero | S/H | −1 | 372 | 1/177 | 2/188 | 3 |
| 5 | Frame | H/S | +1 | 359 | 4/171 | 2/194 | 6 |
| 6 | Frame | H/S | −1 | 380 | 0/171 | 1/194 | 1 |
| 7 | Frame | S/H | +1 | 380 | 2/171 | 2/194 | 4 |
| 8 | Frame | S/H | −1 | 364 | 0/171 | 3/194 | 3 |

Across the 515 listed atlas comparisons, counting overlaps, the eight totals were 10, 2, 11, 5, 11, 1, 9 and 3. No row contributed more than two matches. The 11 repeat occurrences per zero-origin setting and eight per frame-origin setting agreed with their corresponding earlier arrows within the same pin pair. That agreement follows from the literal formula. The 39 prefix-24 shuffle maxima ranged from 3 to 10 on the 365 distinct edges. Twenty-seven met or exceeded the Eye maximum of six, giving an inclusive 28/40 tail. [Per-row results](../../results/work/W170/receipt.json)

### Follow-up 1 — Preserve the registered arrows and then drop the pin clock

Fixed 2026-12-03T20:38:48Z, after the literal outputs were read and before any relabel calculation or free-pin bounds. A prefix-preserving tail shuffle usually destroys the catalogue structure. Draw 199 common bijective relabelings of the entire canonical glyph inventory, fixing every glyph appearing in any body prefix of length 24 and keeping raw frames untouched. Sample uniformly by shuffling the remaining sorted labels using seed `20261303170`, in draw order. This preserves all equality, isomorph, overlap and adjacency relations and the unlabelled per-glyph count vectors. It changes which numeric labels have the other histograms. Repeat the eight-setting maximum of the number of decoded equalities across distinct physical atlas edges. Report the inclusive tail with denominator 200 as a conditional, descriptive comparison. It cannot change the primary readability threshold.

Independently allow either literal chart at each body cell. Keep step `+1` or `−1` with zero arithmetic origin. At each position take the two possible plaintext ranks. For a registered edge, disjoint endpoint sets prove a disagreement for every pin schedule under that step. Also link all physical atlas endpoints by the distinct edges. If each registered comparison is an exact copy, there must be one rank per connected component. In each component, subtract the maximum number of cells allowing a common rank from the cell count. The sum is the minimum number of cell ranks that would have to change to make every component constant when the pins are completely free. Report both step signs and both atlas groups. This is a conditional mismatch count, with neither pin assignments nor target ranks retained. On all 199 relabelings, recompute the full eight-setting score and both free-pin bounds. Independently reconstruct every edge test by intersecting the ranks obtained via forward chart evaluation, and reconstruct component costs by counting nonempty candidate sets after each possible rank is tried.

Qualify the free-pin bounds with 16 seeded synthetic packets, eight per step, on the registered endpoint graph. Use `Random(20261403170)`, choose one random rank per component, independently choose a chart per cell, and use direct emission to plant equalities. Require all copy edges and components compatible. For each plant, mutate the first atlas endpoint to the first ascending glyph with disjoint rank options from the opposite endpoint. Require the first edge to fail and the repair count to increase. For a positive bound or a single disjoint edge, reject exact copying of the corresponding registered cells under those fixed charts and step even with freely chosen pins. If no such witness appears, it only passes this conditional necessary check.

**Result.** Fifty-seven glyphs occur in the first 24 cells across the nine bodies. The common relabelings fix those 57 and shuffle the other 26. The whole-menu null maxima ranged from two to 13. The Eye maximum of six had an inclusive rank of 112/200. All 16 clean arbitrary-pin plants satisfied all 365 edges, and each injected one-cell change produced a verified mismatch and a one-cell repair cost. The two independent bound routes agreed.

| Step | Potential copy edges, P01–P05 | Potential copy edges, P06–P18 | Minimum cell changes across both groups |
|---:|---:|---:|---:|
| +1 | 4/130 | 6/235 | 241/363 |
| −1 | 1/130 | 4/235 | 245/363 |

For instance, P01 aligns E1 cell 52 with E2 cell 64. Its possible ranks are `{55}` and `{80}` at step +1, or `{76}` and `{42}` at step −1, so changing pins alone cannot make that edge an exact copy. The 199 relabelings had best-step possibilities of 3–14 edges and minimum repair costs of 236–247 cells. These costs apply to forcing all cells of each original component to one plaintext rank. [Free-pin bounds and witnesses](../../results/work/W170/free_pins.json)

### Follow-up 2 — Bound the printable profiles independently of the copies and the pin clock

Fixed 2026-12-03T20:38:48Z before running any profile bounds. Keep the two literal charts and canonical body framing. A pin can be selected independently at every cell. Test the literal `±1` arithmetic progressions starting at zero. Also give every body an independent arithmetic offset `0..82` and exhaust all 82 nonzero common steps as a single sensitivity arm. For a given body, step and offset, a cell is forced outside a profile exactly if both charts' inverse ranks minus `step*t+offset` mod 83 fall outside. Aggregate across the nine bodies. In the sensitivity arm minimize per body over its 83 offsets, sum for each common step and take the minimum over the 82 steps. Do not retain attaining offsets, charts, pin choices or plaintext. Report the longest contiguous possibly in-profile run for the fixed `±1` progressions.

Use the nested W097 profiles from the W004 alphabet. Start with the 29 uppercase letters plus space (30 ranks). Add the literal `"'(),-.:;!?` punctuation (41), then the ten digits (51), then all 15 lowercase letters (66). Require a zero count for a source contained entirely in the profile. A positive count quantifies a necessary number of out-of-profile cells. These profiles give finite character constraints and are not a language classifier. Validate on arbitrary-pin plants for both step signs using all 66 characters. Check that the corresponding profile plant violation is zero, then compare the direct lower bound to the exact known number of outside-profile characters under deterministic plaintext substitutions. Independently reproduce every per-body offset cost by forward-simulating every admissible profile character's emission; check offsets and both fixed signs against a direct-inverse route. Preserve no candidate key. [W097 sparse-profile recipe](WORK_W097.md#follow-up-5--check-ordinary-punctuation-and-give-one-chart-free-copy-witness)

**Result.** The charts agree at 62/83 positions. Across all nine bodies, free pin choices still force at least the following numbers of characters outside each profile. The two routes agreed on all 245,016 per-profile, per-body, step-and-offset counts. All eight supplied-profile controls recovered zero required violations under their true wheel, including both 66-character controls. The 12-edit controls gave verified lower bounds of 7–12.

| Allowed ranks | Step +1 | Step −1 | Any nonzero common step and independent wheel starts |
|---:|---:|---:|---:|
| 30 | 621 | 606 | 529 |
| 41 | 488 | 472 | 357 |
| 51 | 342 | 334 | 239 |
| 66 | 167 | 161 | 82 |

Under the literal `±1` progressions with free pins, every body forces at least 14 characters outside even the broad profile. The longest possible run in that profile is 37 or 36 cells, respectively. In the 30-rank profile it is six cells in either direction. A change of pin origin cannot remove the forced cells. The 82-cell result allows separate initial wheel offsets for all nine bodies and is independent of every copy premise. [Profile bounds](../../results/work/W170/profile.json)

### Follow-up 3 — Test whether arbitrary charts can make the registered copies exact

Fixed 2026-12-03T20:42:57Z after the literal-chart bounds, before computing any arbitrary-chart certificate. Keep the 30 consumed pins but allow the two charts to be any fixed bijections. Use the complete phase menu `q=0..29`, with `pin_b(t)=bits[(t+q) mod 30]` or `bits[(t+q+raw_frame_b) mod 30]`. Because the charts are unnamed, complementing the selector just exchanges them. Because the chart indices are over the prime field mod 83, scaling all chart indices and arithmetic offsets by the inverse step handles every common nonzero step. Fix the normalized step to +1. Test first with zero arithmetic offsets and then with a separate unrestricted arithmetic offset for each body as the stronger sensitivity. The phase menu governs chart selection only.

For an assumed equal-plaintext comparison `(a,t_a)` to `(b,t_b)`, subtract the two clock equations. Writing `x_(pin,glyph)` for an inverse-chart index and `h_b` for an arithmetic offset, every edge requires `x_b−x_a−h_b+h_a=t_b−t_a mod 83`. Build a spanning forest on the abstract `(pin,glyph)` endpoints. Combining edge equations around cycles eliminates chart-index terms. A contradictory elimination among the resulting offset-only equations is a certificate. Also, if a path and offset equations force two different glyphs in the same chart to have equal indices, bijectivity gives a certificate. Retain the signed linear combination of raw atlas edges in each detected conflict and independently sum it from physical glyphs and times. Use a second elimination over the full symbol-and-offset equations to verify all contradiction decisions and forced ties. This is a feasibility obstruction only. Never assign ranks or offsets, complete a chart, or emit a new Eye decode.

Test each of 18 atlas windows alone, each of the two published atlas groups P01–P05 and P06–P18, and their union. In group and union tests keep each physical edge once. For the zero-offset and independent-offset arms, reject a phase for a named set of copy premises only when a certificate exists. An undetected conflict leaves feasibility open. For every joint rejection, repeatedly remove the edges of the first verified contradiction and look again, at most 365 iterations. The number of edge-disjoint certificates is a lower bound on failed aligned comparisons if the other assumptions hold. Also compute a cell-disjoint bound by removing all statements using any certificate endpoint. That bound counts distinct physical cells that must be touched to remove the supported comparisons. Never equate it with a transcription error count.

Validate with 16 fresh full-size arbitrary-chart controls on the atlas graph, eight per origin law split evenly between zero and independent planted arithmetic offsets. Choose arbitrary chart permutations and independent component ranks with seed `20261603170`, checking the true phase under its legal arm and a one-cell perturbation that gives a known self-loop or a forced rank tie in a separate tiny set. On tiny prime alphabets of size 3 and 5, use direct exhaustive legal inverse-chart and offset enumeration on 64 seeded instances total, half planted and half generic. Require no false rejection and verify every retained algebraic combination. Count all 60 phases in each arm. These certificates are conditional on true copies, while the atlas registered ciphertext isomorphs.

Added 2026-12-03T20:43:47Z, before any Follow-up 3 run. Grade each of the 18 windows alone, both disjoint atlas groups and the pooled graph. In the pooled graph also repeat proof finding after removing the support of the previous certificate, once removing only its edges and once removing every edge incident to its physical cells. Stop at the first state with no certified conflict. Pairwise-disjoint supports give a lower bound on edge disagreements or cell removals needed to make the copy constraints feasible. The count is a greedy certificate, with no optimality claim. Add a one-edge phase obstruction, a two-edge forced same-chart tie and a one-edge rescue by free arithmetic offsets as hand controls. Use `Random(20261603170)` for full and tiny controls. A phase survives when no certified contradiction or forced tie appears. A survivor in the arbitrary-chart relaxation leaves full bijection feasibility open.

**Result.** Each group independently contradicted all 60 phase laws with arbitrary charts, with or without independent arithmetic offsets. All 120 pooled conflicts were linear inconsistencies. P01 alone failed 28/60 phase laws in both arms. Every other individual window passed this obstruction check in every phase. This isolates most of the force to combinations of windows. The two elimination routes agreed on all 2,520 scope decisions. All 16 full-size plants and 32 tiny planted cases passed. Of 32 generic tiny cases, 26 were infeasible and rejected by certificate, and six were feasible by direct enumeration. The handcrafted cycle, tie, and offset rescue gave the expected results.

| Arithmetic starts | Pooled phases contradicted | Edge-disjoint conflict proofs | Cell-disjoint conflict proofs |
|---|---:|---:|---:|
| Zero | 60/60 | 27–40 | 14–22 |
| Free per body | 60/60 | 7–13 | 4–9 |

The disjoint counts are per-phase ranges across the entire menu. Even under free arithmetic starts, at least four physical endpoint removals are needed to erase all certified conflicts in every pooled phase. The ranges establish no exact error rate. A small witness for common pin origin zero uses four edges from P01, P03 and P05. The bracketed pairs are `(pin, glyph)`.

| Coefficient | Left | Right | Clock difference |
|---:|---|---|---:|
| +1 | E1:54 `(0,43)` | E2:66 `(1,54)` | +12 |
| −1 | E1:62 `(0,26)` | E2:74 `(1,37)` | +12 |
| −1 | W1:54 `(0,43)` | E2:59 `(0,26)` | +5 |
| +1 | W1:34 `(1,54)` | E2:74 `(1,37)` | +40 |

Every chart index and arithmetic start cancels, leaving `0 = 35 mod 83`. This requires only the four aligned plaintext equalities in the table. [Certificate engine](../../scripts/work/W170/chart_proofs.py) · [Chart certificate receipt](../../results/work/W170/chart_copies.json)

### Follow-up 4 — Give each participating body its own pin origin

Fixed 2026-12-03T20:47:43Z after Follow-up 3 rejected all common-offset phase laws. The same 30-bit schedule might start independently in each body. Keep arbitrary fixed charts, a common nonzero normalized step and independent arithmetic offsets. For each atlas group separately, exhaust `30^3` or `30^4` independent pin phase assignments on its three or four bodies. A separate raw-frame offset is already covered by independent phase choice. Apply the same algebraic conflict rule and no chart fitting. If every phase assignment in either group has a certified conflict, failure of that group's exact-copy premise extends to independent pin origins. A surviving assignment would only pass the algebraic relaxation. No survivor's chart, pin configuration or plaintext is retained in the compact output.

Use a proof to close a Cartesian block only if every endpoint in its support has the same pin and observed glyph throughout the block. The prefix-lexicographic sweep uses one 30-bit remaining-phase mask for the last coordinate per prefix. Whenever the next uncovered phase yields a conflict, independently replay its algebraic combination from the physical trigrams and mark every phase assignment preserving its support's pins. An assignment without a certificate is counted individually after full-variable replay. Independently rebuild all Cartesian blocks from the raw endpoint and pin string and check their union with a point-index byte-array enumeration. Use a reduced five-phase menu on six full-size supplied-chart copies with independent true pin and arithmetic origins plus six one-endpoint corruptions, in three-body group geometry, and require the block sweep to match a direct phase-by-phase solver. Include the same replay on each true phase and confirm that the block sweep never excludes a legal plant. Start the control stream at `Random(20261703170)`. Cap the pooled search and coverage replay at 1,800 wall seconds, one process, and report any cells left UNKNOWN after a cap.

Added 2026-12-03T20:48:28Z, before coding the Follow-up 4 census. Enumerate phase vectors lexicographically in natural body order. An already checked certificate remains valid on every phase vector that keeps the selected pin unchanged at each of its physical endpoints. Remove that Cartesian block from the remaining vectors and continue. Independently re-evaluate each certificate using the full equation replay and pin formula, and independently reconstruct the union of all removed blocks. Exhaustively compare the block census to direct full-equation decisions on six seeded planted controls with phases `0..4`, three per group, using `Random(20261703170)`. Require the actual planted phase vector to survive. Cap target enumeration at 1,800 process CPU seconds across both groups. If capped, report independently checked coverage and leave remaining phases UNKNOWN.

**Result.** Each group independently contradicted every pin phase assignment with independent arithmetic starts. All 837,000 decisions were covered by independently replayed proof blocks. The six full-size qualification layouts gave the same decisions as direct elimination on 2,250 phase vectors. Each retained its true vector.

| Atlas group | Bodies | Phase menu | Rejected | Verified proof blocks | Enumeration CPU seconds | Replay CPU seconds |
|---|---|---:|---:|---:|---:|---:|
| P01–P05 | E1, W1, E2 | 27,000 | 27,000 | 7,438 | 10.294 | 11.897 |
| P06–P18 | E3, E4, W4, E5 | 810,000 | 810,000 | 496,269 | 1,075.105 | 1,304.415 |

The full run started at 2026-12-03T20:49:40Z and ended at 2026-12-03T21:33:58Z. The later pre-run amendment specified a 1,800 CPU second cap on enumeration and the code enforced that cap. The first protocol paragraph had also specified 1,800 wall seconds for enumeration plus replay. The combined run exceeded that initial wall ceiling, with the independent coverage replay taking 1,316 CPU seconds. The completed certificates are supplementary evidence and are reported with the timing overrun. The primary menu, controls and 60-phase result had already finished. [Independent-origin census and proof manifest](../../results/work/W170/independent_origins.json)

Recorded 2026-12-03T21:47:58Z after the independent-origin census. The census implementation exercised the six clean planted layouts in the later timing amendment. It omitted the six one-endpoint corruptions from the earlier paragraph. Complete those as a supplemental check on synthetic labels using the early three-body graph and `Random(20261703170)`. At each planted five-phase vector, pick the first two P01 edges in distinct physical components that have the same pair of pins. Set the two component ranks so their source chart indices coincide. The target glyphs must then coincide because the aligned clock difference is the same. Change one target glyph by `+1 mod 83`. Require a direct two-edge same-chart tie at the true phase and compare the block census to direct full-equation decisions on all `5^3` assignments in each of the six corrupted packets. This check is separate from the completed Eye census and changes none of its rules or intervals.

All six supplemental mutations produced the expected two-edge forced tie. The block census and direct elimination agreed on all 750 phase vectors across the six damaged layouts and certified all of them. These checks ran after the Eye census. [Corruption controls](../../results/work/W170/origin_corruption_controls.json)

### Follow-up 5 — Ask what survives with arbitrary charts and no copy premise

Fixed 2026-12-03T20:53:44Z after Follow-ups 2–3. The arbitrary-chart copy certificates leave open a photo-panel reading whose registered isomorphs are incidental. Keep the 60 phase laws from Follow-up 3, zero arithmetic origin per body, both step signs and the four fixed profiles from Follow-up 2. Because the profiles are not all symmetric under sign reversal of plaintext ranks, test 120 phase-and-step settings. At each setting and for each pin, define an 83-by-83 cost matrix. Row `g`, column `x` counts occurrences of `g` at that pin whose plaintext rank `(x−s*t) mod 83` falls outside the profile. Any single inverse chart uses one entry in every row and column, so summing row minima and then column minima of the residual gives a lower bound. Search zero-residual supports on both sides for a Hall shortage against at most three rank or glyph labels. A shortage of `d` certifies at least `d` additional positive residual costs. Take the larger of the two Hall deficits, then sum the two pin-chart bounds. Retain the bounds and Hall certificates. Do not select or construct a chart, retain any attaining ranks or extract plaintext.

Use the first eight accepted prefix-24 matched nulls from the primary seed stream, with the entire menu for each. Their minima are descriptive. A profile is excluded at a setting only when its verified lower bound is positive. All 120 positive bounds exclude it under the whole menu. A zero lower bound leaves the profile open under this test. Verify every Eye cost matrix by a separate forward-rank tally, every reported Hall witness by direct residual inspection, every row/column baseline by checking the dual inequality for all cells, and the bound on 96 finite assignment problems of sizes 3–5 by exhaustive enumeration. Use `Random(20261803170)` for tiny cases and for 16 full-sized positives on nine synthetic bodies, four per profile covering both origins and signs with two random bijective charts. The supplied profile bounds must be zero. No fitted key, matched-null readability claim or owner gate is involved. [Single-chart bound used by W097](WORK_W097.md#follow-up-6--use-bijectivity-to-test-the-surviving-extended-alphabet)

**Result.** With arbitrary charts and zero arithmetic starts, all 120 settings force characters outside each of the 30-, 41- and 51-rank profiles regardless of the atlas. The broader 66-rank profile remains open at 97 settings. Its other 23 settings had lower bounds of one or two outside-profile cells. The 960 Eye cost matrices agreed exactly in the direct tally and independent forward route. All 16 full-sized supplied-profile controls had zero bounds in their true settings, and all 96 tiny exact assignment checks passed. Hall certificates improved the baseline in 24 tiny cases.

| Allowed ranks | Eye minimum across 120 settings | Eye bound positive | First eight shuffle minima range |
|---:|---:|---:|---:|
| 30 | 274 | 120/120 | 268–287 |
| 41 | 78 | 120/120 | 78–88 |
| 51 | 25 | 120/120 | 25–29 |
| 66 | 0 | 23/120 | 0–0 |

The Eye minima overlap the prefix-preserving shuffle minima. This arm establishes deterministic profile constraints and supplies no evidence for the Cessation selector itself. [Arbitrary-chart profile receipt](../../results/work/W170/unnamed_profiles.json)

### Follow-up 6 — Test whether one atlas window could account for the conflict

Fixed 2026-12-03T20:56:59Z before any window-removal test and while Follow-up 4 was running. If Follow-up 4 completely certifies either group, test every single-window removal in each fully certified group. An edge stays when any retained window registers it. Keep independent pin origins, arbitrary fixed charts and independent arithmetic starts. Reuse an independently checked Follow-up 4 phase block only if every edge in its certificate is still present. Cover any remaining phases with new proof blocks as in Follow-up 4. Stop a scope on the first independently replayed relaxed survivor, since it is then ineligible for a complete certificate. A survivor does not establish a legal chart. If every single removal in a group is fully contradicted, at least two of that group's window-level copy premises would have to be abandoned to evade this particular graph obstruction. Count how many scopes received complete certificates, how many have a relaxed survivor and how many were capped. Before the target, check an ambiguous miniature where withholding the only registration for a corrupt edge rescues the planted phase, while withholding one of two registrations for that same edge retains its known conflict. Give the target enumeration and replay together a 900 process CPU second deadline. Preserve any incomplete scope and leave it UNKNOWN.

At 2026-12-03T21:35:54Z, after the first Follow-up 6 launch stopped during its first scope, normalized deserialized tie-node lists to tuples in the certificate checker. The isolated JSON round-trip tie control passed. The launch produced no graded scope. It took 41 wall seconds including input parsing. The resumed target and replay receive 850 CPU seconds, an explicit 50-second debit against the original 900-second allowance. The phase menu, proof rule and scope order are unchanged.

In the early group, omitting P01 left an independently replayed relaxed survivor after 2,130 phase vectors had been excluded. The planned first-survivor stop left 24,869 other phase vectors unexamined for that scope. Omitting P02, P03, P04 or P05 separately still produced replayed contradictions for all 27,000 vectors in each scope. Thus the group-wide algebraic contradiction can be evaded by dropping P01. This does not certify that the remaining windows admit a legal chart pair.

The late-group run reached its 850 CPU second cap during the P06 scope. P06 remained UNKNOWN, and P07–P18 were unexamined. The five early scopes include four complete contradictions and one relaxed survivor. The miniature confirmed that a duplicate registration keeps a conflict edge after one row is removed. [Window removal proof manifest](../../results/work/W170/window_removals.json)

## Limits

The readability result closes eight literal settings under the specified canonical frame. The broader printable-profile tests address membership in named finite character sets. A zero lower bound leaves feasibility and language content open. The 66-rank profile for arbitrary charts is one such case.

The atlas is a ciphertext catalogue. All chart-free contradictions assume exact equality of the corresponding plaintext cells. These results constrain that conjunction and do not determine which registered windows carry real source copies. Approximate alignments, arbitrary charts with unrelated pin sequences, other alphabet sources and other cipher operations remain open. Late-window omission robustness stays UNKNOWN. No fitted recovery run, gate, game, historical-answer access or external data retrieval was needed.

## Next

If a separate source identifies a chart pair or supplies independent evidence for a particular copied passage, test that fixed prediction before opening a broader menu. Estimated cost 45 minutes once the new source is available.

WORK_SUMMARY id=W170 verdict=NOTHING readable=no gate=none eye_data=yes minutes=80
