# Differential split-and-rejoin — October 29, 2026 (step 104, lane 3)

**PROMISING under the frozen prediction rule. Card labelling cancels exactly, but this run did not identify complete letter actions or recover plaintext.** Readable material was supplied plaintext or public-book initialization, including null initializations; none was recovered by a key that re-encrypts the ciphertext. A zero-action lag-only predictor also passes 8/8 and has higher median AUC than every solver mode. No Eye labels were read or hashed, no actual-input fit occurred, and the owner recovery gate earns no credit.

Owner/orchestrator Tier 1 direction. Start 2026-10-29T12:22:15Z;12600-second measured-awake cap including closeout. Freeze 2026-10-29T12:25:52.847210Z, before plants; SHA-256 `eb36d41d77c81a1127ba2bffe533a0ec2dbd0fe25be8051d4c6195573b25184f`. One C++ search worker at a time; independent validation briefly used the second allowed worker. CLOCK.jsonl records checks/checkpoints. Scientific model, source, cap and verdict settings were not retuned; implementation deviations and uncredited attempts are recorded below.

## Exact law and validation

With site-to-label deck D, the actual encoder emits D(r(a)) then sets D←D∘S∘T_a. It rejects keys until r(a)∉(S∘T_a)(read bank); it performs no state-dependent repair. N1 selects unchanged m8 actions for its eight frequent symbols and m24 otherwise, with common D/S/r. For Δ=D⁻¹∘D′,

`Δ_next=(S∘T_a)⁻¹∘Δ∘(S∘T_b)` and `return ⇔ Δ(r(b))=r(a)`.

A shared opening gives Δ=I; the first edit gives T_a⁻¹T_b. Shared letters conjugate Δ and preserve its cycle type/support. Initial card labelling, log₂(83!)=413.8993 bits, cancels. S, readers, actions and hidden letters remain. LAW.md gives conventions, proof, legality and gauge limits.

The real historical factory/step 82 codec matched all 192 aligned positions in 1000/1000 pairs for each of m8, m12 and N1:3000/3000 pairs and 576000 positions. Independent step 98 encode/decode replay passed on these pairs and all 8 arm-A plants: 1,160,216 characters, zero doubles. MT19937_64 independently matched 2560/2560 draws. The native solver independently checked 13,728,000 pool-model return predictions by physical encoding; 48 best real/first-null models also round-tripped in the fresh step 98 encoder. All 480 input/output seals, heldout AUCs, train masks and null shuffles were independently replayed.

## Support and lag

Each uniform-random-letter Stage 1 pair has 24 shared opening symbols, then 1/2/4/8 substitutions, followed by shared text. These are not natural-source return profiles. Median support after the stated number of edits:

| Design |1 edit|2 edits|4 edits|8 edits| Single-edit density Spearman | Median error/cards |
|---|---:|---:|---:|---:|---:|---:|
|m8|27|45|65|79|0.432|2.422|
|m12|37|57|74|81|0.519|2.500|
|N1|51|70|80|82|0.906|2.477|

VERIFY.json retains min/quartiles/max/mean for every support distribution and every lag 1..128. LAG_RATES.csv is the compact curve. Support was invariant in every single-edit shared suffix.

| Design |16-lag bin rate range|Last−first bin|OLS slope/lag|Mixed-edit density Spearman|Mixed median error/cards|
|---|---:|---:|---:|---:|---:|
|m8|0.6739–0.6846|+0.0080|+0.000041|0.976|1.805|
|m12|0.5521–0.5607|+0.0031|+0.000041|0.978|1.375|
|N1|0.4030–0.4122|-0.0076|-0.000029|0.979|1.000|

The ensemble curves are approximately flat (each bin spread ≤1.07 percentage points). Flatness is not a deterministic consequence of constant support: r(q) is a weighted subset coupled to U_q. The formula 1−support/83 is exact only for an independent uniform site probe. Mixed-edit correlations are high partly because the four edit-count groups have widely separated supports; the single-edit correlations are the relevant harder within-group comparison. A return does not mean Δ=I or a complete state rejoin.

## Exact tiny feasible sets

Deck sizes 5/7/9/11/13, three letters, exact 1 or2 transposition products per letter; S identity, one uniformly random S, or all S for n≤7. Readers are canonical 0,1,2; all resulting actions obey universal no-double legality. Count distinct final action permutations, not ordered swap factorizations. The identity-S arms relax the full-size independent-bank/83-cycle prior and are conditional controls. A shared two-character opening is quotiented out because it changes only common D. Each pair then has a three-position 1–3 edit segment and one shared tail symbol.

16/24 cells were exact;20 additional validation cases gave identical K/E/U counts in the Delta equation implementation and explicit-two-deck brute force. The independent identity-S prior formula also agrees. Four cells have priors above 10⁸ and four more reach the combined search-state cap; all 8 remain UNKNOWN. The latter count action tuples, hidden-letter recursion, domain candidates and product candidates together. No partial count is used as exact.

The following are medians across 16 heterogeneous exact cells of log₂(prior/consistent), not pooled key entropy, independent bits, or Shannon mutual information:

| Mode |1 pair|2 pairs|4 pairs|8 pairs|
|---|---:|---:|---:|---:|
|K|1.545544|3.586906|6.616121|8.935182|
|E|0.000474|0.010827|0.025462|0.160838|
|U|0.000000|0.000000|0.000000|0.000000|

K supplies both texts. E supplies only each aligned plaintext-equality mask and existentially quantifies letter names. U supplies only aligned ciphertext-return bits and alignment, with existential hidden texts; it deliberately discards other ciphertext equality relations. Every candidate key is counted once, regardless of its number of hidden-text witnesses. Joint pairs share one action set but have independent hidden-text witnesses. Feasible-set reduction with existential texts is not a language-prior posterior. U gives zero reduction in all 16 complete cells; the 8 capped cells remain UNKNOWN and are not assigned zero information.

TINY.json records every prior/count and all joint results. Its explicit scaling fits are bits=a+b·log₂(n), separately by m/S/mode/paircount, using only complete cells with at least 3 distinct n. INFORMATION_SUMMARY.json lists the n83 single-pair extrapolations and fit RMSE. These extrapolations are conditional on three letters, supplied readers and a four-symbol observation; some unconstrained fits predict negative information and are physically unusable. Only m1/known-S has at least 3 complete deck sizes; no m2 or unknown-S n83 fit is offered. No estimate here claims the information of an83 card,27/30 letter unknown-key attack.

## Full-size pilot

Eight fresh m8 plants use the unchanged arm-A source, exact published PREFIX tree and lengths, and all 36 offset 0 pairs strictly after their first plaintext mismatch. There are 2668 training and 907 heldout pair-positions per plant. A fixed random 75% split is reused for the real case and 19 pair-preserving label shuffles. K knows the letters; E knows only the true equal-letter groups; U knows neither. E/U initialization and the smoothed bigram model use other same-language pinned books, excluding the plant book.

The frozen interleaved trial allocator selected 4 English windows from Gutenberg 1400 and 4 Finnish windows from 11940, with distinct trial IDs/windows/keys. This is a two-book plant prior; all 9 pinned books are available and used in the LOBO pool. Results do not establish robustness over nine source books.

The solver fixes the common coordinate gauge to S:x→x+1, draws unknown nonadjacent readers and legal 8-swap actions, and searches only Δ states. It starts with no true key/S/read initialization. K uses supplied text; E/U also mutate hidden letters within their permitted equality/opening constraints and LOBO prior. Balanced training return accuracy plus 0.001 mean bigram logprob selects the top 8 distinct models. Six native seconds per fit,256 proposal restarts, no test selection. Each fixed output is sealed before grading. Two successful K futility plants permitted the rest; no budget extension or rerun occurred.

| Mode | Successes/planned |Median real AUC|Median null AUC|Median swap overlap|
|---|---:|---:|---:|---:|
|K|8/8|0.8274|0.5037|1.25%|
|E|8/8|0.8333|0.5053|7.01%|
|U|8/8|0.7932|0.5026|6.94%|

A success means real heldout AUC strictly exceeds every one of that plant/mode’s19 null AUCs. Per-plant results:

|Plant/book/language|Mode|Real AUC|Null median|max|Swap overlap|Exact actions|Real fit wall/s|All 20 fit wall/s|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|0/1400/en|K|0.8510|0.5112|0.5728|1.39%|0.00%|6.597|122.599|
|1/11940/fi|K|0.8422|0.5112|0.5470|1.25%|0.00%|6.126|123.037|
|2/1400/en|K|0.8190|0.4998|0.5447|0.93%|0.00%|6.195|122.307|
|3/11940/fi|K|0.7812|0.4984|0.5808|1.25%|0.00%|6.070|122.124|
|4/1400/en|K|0.8359|0.4903|0.5254|1.39%|0.00%|6.054|122.200|
|5/11940/fi|K|0.8787|0.5036|0.5420|1.25%|0.00%|6.119|122.626|
|6/1400/en|K|0.7954|0.5041|0.5677|0.93%|0.00%|6.116|122.885|
|7/11940/fi|K|0.7988|0.4981|0.5324|2.08%|0.00%|6.071|122.308|
|0/1400/en|E|0.8284|0.5132|0.5671|7.41%|0.00%|6.085|121.916|
|1/11940/fi|E|0.8605|0.5019|0.5361|6.25%|0.00%|6.033|121.959|
|2/1400/en|E|0.8326|0.5001|0.5528|6.94%|0.00%|6.174|122.997|
|3/11940/fi|E|0.7684|0.5002|0.5346|8.33%|0.00%|6.080|122.535|
|4/1400/en|E|0.8339|0.5006|0.5733|6.48%|0.00%|6.110|122.885|
|5/11940/fi|E|0.9131|0.5052|0.5537|7.08%|0.00%|6.182|122.799|
|6/1400/en|E|0.8468|0.5014|0.5480|6.48%|0.00%|6.032|122.473|
|7/11940/fi|E|0.7582|0.5186|0.5489|7.50%|0.00%|6.062|122.535|
|0/1400/en|U|0.8004|0.4940|0.5536|6.94%|0.00%|6.049|123.767|
|1/11940/fi|U|0.7736|0.5076|0.5415|6.25%|0.00%|6.216|123.560|
|2/1400/en|U|0.8008|0.5071|0.5442|6.48%|0.00%|6.155|123.988|
|3/11940/fi|U|0.7256|0.5023|0.5392|7.50%|0.00%|6.463|124.595|
|4/1400/en|U|0.7269|0.5034|0.5345|6.94%|0.00%|6.154|122.743|
|5/11940/fi|U|0.8242|0.5014|0.5354|6.67%|0.00%|6.032|122.437|
|6/1400/en|U|0.8017|0.5098|0.5789|6.94%|0.00%|6.242|122.958|
|7/11940/fi|U|0.7859|0.4946|0.5353|7.08%|0.00%|6.052|122.866|

Swap overlap is an optimistic diagnostic maximized over 83 common ring rotations and, in E/U, one global alphabet permutation found by Hungarian matching. K fixes supplied names. The alphabet permutation is a cipher-predicate symmetry but not a language-prior symmetry, so this is unnamed-action overlap, not named-text recovery. Unordered planted generating edges are matched per letter, with full credit if the final action is identical under a different factorization. EQUIVALENCE_AUDIT completes this grading and preserves original ring-only metrics in generated/PILOT_RING_ONLY.json; no prediction, model or frozen reading changes. Its 24 positive gauge controls recover 100% actions/readers. Ordered generating swaps are not identifiable from final actions. Reflection does not preserve the fixed+1 cycle. PILOT.json also gives changed-site mapping accuracy and reader overlap. No complete letter action was recovered under any allowed alignment, checked independently of the swap-overlap objective. Checking the best candidate’s entire synthetic ciphertext, no real output admits even a consistent initial-label completion, so none supplies a legal recovered key/plaintext certificate. This is a partial-predicate study, not a decoder or gate.

## Interpretation and posthoc source/alignment baseline

The shuffled-label null destroys temporal/equal-letter structure as well as key-specific action information. Random-position holdouts also share message/clock relationships with training positions. Passing its prediction rule alone therefore cannot demonstrate recovered action bits. After early K results, three zero-action baselines were written and then evaluated only after all primary fits were sealed:1/(lag), the supplied equality mask for K/E, and their product. They use no learned action, read map or card labelling. Their results are descriptive and do not regrade the frozen reading.

|Mode|Zero-action baseline|Successes|Median real AUC|Median null AUC|Median solver−baseline|
|---|---|---:|---:|---:|---:|
|K|lag_only|8/8|0.8589|0.5029|-0.0269|
|K|equality_only|8/8|0.7315|0.5176|+0.0927|
|K|equality_times_lag|8/8|0.8789|0.5158|-0.0605|
|E|lag_only|8/8|0.8589|0.4964|-0.0189|
|E|equality_only|8/8|0.7315|0.5134|+0.1088|
|E|equality_times_lag|8/8|0.8789|0.5169|-0.0496|
|U|lag_only|8/8|0.8589|0.4976|-0.0771|

Consequently the useful established results are exact D cancellation, conserved one-edit support, and the small conditional feasible-set reductions. The frozen prediction reading is preserved literally; it is not a new Eye cipher SIGNAL, independent family support or Tier 2 promotion. A stronger next study must distinguish specific actions from wrong-key predictions having the same source and coarse support/lag behavior.

## Recovery gate and scope

STAGE_D_DRAFT.md is sealed and not executed. K/E oracles are not available on the actual messages. Partial action bits, support estimates and return AUC cannot pass the owner’s98%+proven-equivalence gate: a complete unknown-text decoder must first recover at least 98% of all 1027 characters in 3/4 fresh frozen plants, certify every residual difference by a legal equivalent re-encryption, re-encrypt all messages exactly, and produce no readable null text. Unique-plaintext models require exact recovery. The current E/U pipeline starts from natural text even on nulls and supplies no complete key certificate; it is not gate-ready. No actual-input run is authorized by these results.

The initial tiny counter omitted hidden-letter recursion from its state cap; that attempt is uncredited and preserved under generated/uncapped_tiny_attempt/. Every cell was rerun with a conservative combined counter and only corrected results count. The initial xorshift Stage 1 attempt was not the frozen RNG and earns no credit; original outputs were preserved and all credited pairs replayed with MT19937_64, independently checked. Initial filename-only discovery was broader than the exact-path rule; no private/raw/truth content or scratch was opened. Initial clang++ calls did not override inherited TMPDIR, so internal transient compiler paths cannot be certified as repository-local; all explicit task files and later compiler/solver/cache paths are local. DEVIATIONS.json records these limits.

All 9 public books and every research dependency read are pinned in PROVENANCE.json; ignored outputs are pinned in GENERATED_MANIFEST.json. No private fixture, historical answer, Eye array, game/saves/login, external research post/contact, unrelated-process intervention, settings or power/event logs were used. Historical receipts and all lane 1 ledger/map files remain untouched. The task note and step 104 pending rows are the only requested note writes.

NEXT: Test action identification against wrong-key, same-source controls with S and read sites supplied.
