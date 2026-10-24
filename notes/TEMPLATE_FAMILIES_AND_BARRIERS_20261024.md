# Template families and structural barriers — October 24, 2026

**The three structural results reproduce under their stated premises. No tested source-defined template family fits the nine messages.** The scattered-code conclusion is about a universal no-double guarantee, not impossibility of an accidental fit. Every finite catalogue configuration already fails complete length coverage; no coherent nine-record assignment reaches the full-mask stage. No Eye plaintext or decoder was recovered.

## Authorization, clock and inputs

This owner/orchestrator-directed bounded Tier 1 run started at **08:09:21 UTC**, with a hard deadline of **11:09:21 UTC**, three wall-clock hours later. It completed before that deadline; three hours did not elapse. One worker used the initially clean checkout at **59670025ea17793c286ffa72e1b9624939423212**. The [scope](../results/template_families_barriers_20261024/SCOPE.json) was written before the new script read message values. Computations used individual subprocess timeouts of 180 seconds for the barrier verification and 120 seconds for source/catalogue stages, plus UTC guards. The [operations record](../results/template_families_barriers_20261024/OPERATIONS.json) preserves runner and implementation failures and their corrections.

The exact exposed input is data/derived/messages.json, SHA-256 **b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08**. Only values are used. Remove each first marker; **body index 0 is original c1**, the fifteen conventional header events remain, and comparisons assume a common reset. All nine were already exposed: there is no new holdout or blind test.

Source access is confined to the two archives and Lua/XML/CSV entries in the retained [source inventory](../results/divergence_text_hunt_20261023/EXTRACTION.json), with each read file checked against its existing hash. The October WAK hash is 4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f; the installed WAK hash is c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3. October common_new.csv and installed common.csv/common_dev.csv are the official-table sources; the installed Finnish translation mod remains a separate supplement, not authenticated developer Finnish. Installed loose files may be modified. Reference books were not reopened.

No private fixture, historical answer, broad scratch/results/raw search, unknown-key fitting, original-key recovery, gate credit/change, download, game process, login, contact or external post occurred. Git push is the explicitly requested repository closeout. No stopped recovery campaign was reopened.

## Part 0: verified family results

### A. Arbitrary common-clock position maps cannot guarantee no doubles here

Let c_i[t] = f_t(p_i[t]), with one deterministic map per position shared across messages. Require that every adjacent plaintext pair in P × P is legal and that every legal text encodes without equal neighbouring outputs. Then

    range(f_t) ∩ range(f_(t+1)) = empty.

Indeed, an overlap label has a preimage at each time. The legal pair of those preimages would emit a double. Conversely, disjoint ranges prevent every double at that boundary. Injectivity, a numeric code order, a period and a random-key law are unnecessary for this lemma.

The new census finds **59 distinct (body position, label) overlaps**, giving **79 ordered cross-message witnesses**, with zero within-message doubles. Both supplied examples reproduce:

- t = 10: label 26 is W3[10] and W2[11].
- t = 15: label 60 is E3[15] and W3[16].

W2, E3 and W3 belong to the same five-symbol opening group. Therefore either witness still contradicts a universal guarantee if separate keys/maps are assigned to the two opening groups, provided the maps are shared within that five-symbol group. This does not establish that a shared opening means a shared key; it states the conditional extension of the certificate.

**Verdict:** the observed outputs cannot come from the universally repeat-free, full-Cartesian-input, common-clock family. A position-only cipher can still happen to avoid doubles on particular selected texts. Restricted transitions, text/history-dependent state, branch-dependent clocks/resets and encoders allowing occasional doubles remain outside the exclusion. The pre-existing [period-83 lemma/application](PERIODIC_NOREPEAT.md) is preserved; this application removes its periodicity requirement but needs the stated shared-clock premise.

The approximate four-in-a-million figure needs its random law. The [Solitaire audit](SOLITAIRE83_AND_AFFINE_AUDIT_20261023.md#1-what-zero-adjacent-repeats-says) gives 0.0000039230652 for independent uniform masks across messages when markers are included, and **0.0000043752582** for the present marker-removed internal transitions. A shared reset stream has dependencies and a different probability. Neither independence of plaintext alone nor this deterministic overlap proof supplies a universal probability for every position stream. No old probability experiment was rerun.

### B. Two outer no-double channels leave a large inner consecutive-code bound

Use virtual predecessor zero at body index 0, then the observed preceding wire label. Undo only these two reversible channels:

- Gap: q = (c - predecessor - 1) mod 83. No doubles makes q an element of 0..81.
- Ordered skip: delete the predecessor from the ordered labels 0..82; q is c's zero-based rank in the remaining list.

Both inverses are valid for every actual first symbol and transition; no first symbol or invalid channel was repaired. The inner family is

    q_i[t] = k[t] + sum_j a[j] p_i[t-j] mod 82,

with one unrestricted shared k[t], common zero plaintext prehistory, a[0] a unit modulo 82, and one consecutive plaintext interval of size K. For a given weight vector, invert its causal filter on q to obtain y. The same inverse applied to k shifts all messages' columns equally, so each column of y must fit a translate of an interval of size K. If G is the largest cyclic gap between its distinct residues, that column requires **83 - G** symbols. The maximum over columns is therefore a necessary bound. This calculation does not fit a stream, name plaintext letters or recover a key.

| Inner rule | Gap minimum required K | Skip minimum required K | Exact tested scope |
| --- | ---: | ---: | --- |
| Width one, a = [1] | **69** | **69** | One rule per carrier |
| Width four, a = [1,1,1,1] | **67** | **69** | One rule per carrier |
| Width two, every unit-leading vector | **65** | **65** | 40 units × 82 trailing coefficients = **3,280** vectors per carrier |

All supplied numbers reproduce. The width-two minima are attained by the listed vectors in the [barrier receipt](../results/template_families_barriers_20261024/BARRIERS.json); they are minima of these necessary interval bounds, not proved minimum plaintext alphabets for complete linguistic encoders. There is no K ≤ 34 case to release into a language depth attack. This closes direction 2's selected channels and short linear/consecutive-code models, not all outer channels, non-unit leading coefficients, scattered inner codes or nonlinear memory.

### C. Scattered width-one codes inherit A's guarantee barrier

For c_i[t] = k[t] + Q(p_i[t]) mod 83, any fixed scattered code Q defines f_t(x) = k[t] + Q(x). It is therefore a member of A's position-only family. The witness and the universal-guarantee contradiction apply without assuming consecutive Q, injectivity or a small alphabet.

**This subsumes direction 1 only as an explanation that guarantees no doubles.** No sparse-code optimization was run, and no bound on |Q| or impossibility of fitting these particular texts was proved. With every pair legal and no extra text-dependent mechanism, no doubles would have to be a property of the particular chosen texts rather than a universal promise. Calling that property luck requires an additional sampling model; restricted/authored text selection remains possible. The original proposal and prior receipts are not regraded.

### Independent controls

The [controls](../results/template_families_barriers_20261024/CONTROLS.json) check 1,012 exhaustive nonempty residue subsets over moduli 2..9 against direct translate enumeration, 13,612 carrier predecessor/rank cases, 200 carrier-stream round trips, 180 synthetic convolution cases over moduli 8/9/82, and all 256 pairs of binary-input maps over four output labels for the range lemma. The implementation is new standard-library code, independent of dictionary_linear_depth.py. These are implementation/mathematical controls and give zero original-key gate credit.

## Part 1: reconstructing source-defined formatted families

### Coverage and real formatting semantics

The [scan](../results/template_families_barriers_20261024/SCAN.json) reads **9,486** hash-matched Lua/XML/CSV files: 673/1,075 Lua files and 3,223/4,325 XML files in the October/current archives, the archived CSVs, and the named loose XML/translation sources. The broad lexical pass finds 1,605 format/concatenation lines; it deliberately includes comments, paths and ordinary percentage prose. Its 3,577 lexical placeholder-like cells are not 3,577 real formatters.

A separate comment-aware Lua token pass finds **26 active GameTextGet calls**, 12 October and 14 current, among 258 watched UI/translation/replacement calls. It inventories 1,187 active concatenation operators. There is **no direct active string.format or table.concat call** in these inspected Lua files. The only gsub calls are two replacements in the current debug documentation generator. Syntax presence does not prove runtime reachability. The [call audit](../results/template_families_barriers_20261024/CALL_AUDIT.json) and ignored call/context views preserve exact sites.

The finite catalogue reconstructs the following source-typed families. Titles and descriptions remain separate outputs where GamePrintImportant receives them separately; no newline, delimiter or private preamble is invented to join them.

| Family | Source field and rendering order | Source-supplied domain / limit |
| --- | --- | --- |
| Perk pickup title and description | log_pickedup_perk($0 = translated ui_name); ui_description is the separate description | **75/106 active declared perk records**, preserving paired record identity; comments are excluded |
| Essence pickup title and description | The same title formatter; ItemComponent item_name and ui_description | **Five declared essence pickup XML records** in each version |
| Orb notices | Two-digit orb-id suffix selects itempickupdesc_orb_XX; fixed discovered/evil branches remain separate | The finite set of defined translation keys is a conservative source envelope; every key's runtime attainability is not asserted |
| Delay timer | format_timer($0 = last two decimal seconds digits, $1 = remainder frames) | **100 × 60 = 6,000** outputs when the language supplies the key; every pair corresponds to a nonnegative lifetime modulo 6,000 |
| Wizard debuff notice | boss_wizard_ followed by the selected effect index | The current **eight-element effects list** |
| Fungal-shift description and title | logdesc_reality_mutation($0 = uppercase translated source-material UI name); title selected from log_messages | Material XML ui_name values form an overinclusive typed envelope for the held-material override; six declared title keys; no RNG/scene execution |
| One-prefix old gun naming | adjective + space + AbilityComponent ui_name, or Legendary + space + that name | **83 adjectives** plus the rare prefix; all source AbilityComponent names overinclude possible base names. The 6,216/8,904 combinations have maximum literal lengths **38/46**, below the shortest required 98 |

The last row is rejected by a structural length preflight, not folded into the rendered-row trial count. Repeated renaming and runtime/mod-provided base names are not covered. The main gun_procedural.lua name-changing statements are commented out; other old helpers contain active formulas. The source formulas and XML binding inventory are in [domain bounds](../results/template_families_barriers_20261024/DOMAIN_BOUNDS.json).

The [catalogue](../results/template_families_barriers_20261024/CATALOG.json) has **94,208 rendered rows** in 24 version/table/language pools across ten output families. **84,000 rows are short timer values**; source aliases and language versions are not independent hypotheses. English/Finnish are the primary language comparisons; the other ten official language columns are a labelled supplement. Missing translations are omitted, not guessed or silently filled from English. There are 3,313 placeholder-bearing cells in these pools, including the keys reconstructed above; that number is not a count of wholly unresolved native formatters. The [family summary](../results/template_families_barriers_20261024/FAMILY_SUMMARY.json) records distinct values and all normalized length ranges.

### Complete length, prefix and mask comparisons

The nine required lengths in E1/W1/E2/W2/E3/W3/E4/W4/E5 order are **98/102/117/101/136/123/118/119/113**. A complete generated output must have exactly its role's length: no truncation, arbitrary offset, unrelated concatenation or fitted filler is permitted.

Three declared representations are used: NFC semantic literal text with source newline escapes decoded; uppercase Unicode letters with nonletters converted to collapsed spaces; and uppercase letters only. Accents are not transliterated. These are explicit alternatives, not silent repairs. Each uses one plaintext character per symbol and the common body reset.

The matcher requires all **36 exact longest-common-prefix constraints**, then all **36 complete pairwise equality masks**. It includes E1/W1's 24-equal, 4-different, 4-equal, 4-different, 13-equal early pattern and its entire 98-site comparison, as well as the full 113-site E4/E5 comparison with isolated differences at 27 and 40. The [geometry receipt](../results/template_families_barriers_20261024/GEOMETRY.json) stores every full target mask and run.

The declared mechanism comparisons are exactly the retained ratio-one comparisons: injective current-character position maps; strict non-cancelling windows of widths 2..6; and, for supported EN27/FI30 strings, fixed rolling rank sums of widths 2..6 modulo 83. EN27 is A..Z,SPACE; FI30 is A..Z,Å,Ä,Ö,SPACE. Unsupported characters reject the sum comparison without deleting positions. A window beginning before index 0 uses the common zero prehistory. These tests do not exclude general finite memory with arbitrary collisions or different reading/header semantics.

There are **108 pool/representation configurations**, including separate version pools and more permissive same-language unions across versions. All **108** lack at least one required complete length, so **zero** can supply nine complete outputs even before prefix or mask checks. The [totals](../results/template_families_barriers_20261024/SEARCH_TOTALS.json) record 3,888 role-pair configurations, 283 length-eligible Cartesian pairs, only two exact-prefix pair views, zero nine-record prefix assignments, zero complete-mask assignments and zero capped joint queries. The 708 logical full-model queries return empty; these are not 708 decryptions or nonempty full-mask trials. Sound early length/prefix rejection means many full masks have no candidate to evaluate.

Both prefix-only views were read. They are the **same underlying Polish pair of perk descriptions**, repeated by the union sensitivity, with a two-character common start. They fail the full E2/E4 mask at multiple positions under every tested window width. They do not form even a complete family, let alone a nine-record assignment. **Zero complete candidate families pass and zero such families remain unread.** The [inspection receipt](../results/template_families_barriers_20261024/INSPECTION.json) distinguishes the two pair views from full family readings. No source string is claimed as recovered Eye plaintext.

The [template controls](../results/template_families_barriers_20261024/TEMPLATE_CONTROLS.json) include three parser cases, 600 independent window-support comparisons, twenty complete joint-assignment comparisons against a 2^9 brute-force oracle, and complete positive/negative joint fixtures. They validate the bounded matcher, not unknown-key recovery.

### What remains outside the negative result

The inspected code contains real generative text, but **no suitable finite source-defined family found here**. This is a completed negative for the named finite catalogue and its typed envelopes, not every generated game text. Heart/reward notices use runtime health/healing/stat numbers without a reconstructed finite ceiling; new-game-plus repeats a runtime number of pluses; viewer names and generic mod-setting names come from external/caller data. Their symbolic field order is recorded, but arbitrary strings or invented integer ranges were not supplied to make a match.

Native engine implementations behind many translation placeholders are unavailable in the inspected Lua/XML/CSV sources. Keybindings, death-message composition, menu settings, runtime names, title/description joining by an uninspected renderer, binary-only formatting and private authored texts therefore remain unresolved. No absence claim about the executable or every source-supplied domain follows. The earlier literal-source hunt remains unchanged; this run adds actual formatting/domain semantics and complete-output length checks, not another excerpt menu.

## Closeout and next task

The [script](../scripts/template_families_barriers.py) and [manifest](../results/template_families_barriers_20261024/MANIFEST.json) give exact regeneration stages, dependency hashes, fixed control seeds and the ignored bulk hashes. The frozen UTC guard intentionally rejects a later research replay without new owner direction and an updated guard. All new source bodies, rendered strings and per-weight/pair detail remain in this run's ignored generated directory. Historical scripts, controls and receipts are untouched.

The owner explicitly requested the three Part 0 family entries in the research map; those entries do not represent a Tier 2 plaintext promotion. The finite template screen is logged as a Tier 1 result. Final map/build, artifact-budget and Git receipts are recorded in CLOSEOUT.json after verification. This run stops after commit and push.

**Single proposed next agent-only task:** direction 4's transition-conditioned lag-four test, with exact directed-bigram multisets/endpoints, verified surrogate diversity and planted-power controls before any real-data inference. Preserve the earlier lag-menu selection qualification. Do not start it in this run; it requires new owner/orchestrator direction.
