# Anchor-site recovery — October 27, 2026

**Known-plaintext recovery succeeds on the fresh reader-anchored single-cycle plants.** The final portable solver recovers a complete legal physical explanation on 8/8 fresh plants, both with the read sites supplied and with no key component supplied. Ciphertext-only recovery remains incomplete: 0/8 exact plaintexts; no exact-plaintext gate protocol is ready.

## Scope and clock

Owner/orchestrator Tier1 side run on `side/anchor`, dedicated anchor worktree. Conservative start **2026-10-27 20:26:00 UTC**; cap **14,400 measured awake elapsed seconds including closeout**. Windows QueryUnbiasedInterruptTime measures awake elapsed time, including shared-load waiting. Initial reading is charged before the first measurement. [Scope](../results/anchor_site_recovery_20261027/SCOPE.json), [clock journal](../results/anchor_site_recovery_20261027/CLOCK.jsonl).

All plants use the familyfit fixed `cycle83_anchor_site` key/source prior: emit before update, a legal single 83-cycle, a distinct read bank with no adjacent ring sites, and destinations outside the read bank and unequal to their own read+1. Destinations may coincide. The nine c1 body lengths are 98/102/117/101/136/123/118/119/113; c0 is omitted; reset the same deck before every body. The all-template character edit source has nominal 0.12 opportunities and the exact 36-pair opening tree. Only the exact public Gutenberg 1400 EN /11940 FI corpus paths from the main checkout are read. These books provide four English and one Finnish complete natural opening roots; fresh keys and edits do not create independent books or unlimited roots.

All writes, temp, pip cache and builds stay in this worktree. At most four CPU worker processes are used; V8 background pool1 and numerical-library threads1. Own wake requests reset on controller/native exit. No subagents, installs, downloads, Eye input reads/hashes/fits, private fixtures, historical answers, game/saves/login, contacts, external posts, unrelated-process changes, persistent/security settings or power/event-log access occur. Shared files and main corpora are pinned and unchanged. User-assigned ledger/map integration is reserved for the orchestrator; only the pending rows are written.

## 1. Exact ring equation

Let Q=inverse(S), and choose cycle coordinates x with x(Q(p))=x(p)+1 mod83. Write x_a=x(r_a) for a read and z_a=x(Z_a) for the physical destination Z_a. The slot-to-card familyfit encoder emits from r_a, applies S, and swaps the emitted card's new slot Q(r_a) with Z_a. In the ring it therefore emits at x_a, advances every card by 1, then swaps x_a+1 with z_a. The emitted card ends at z_a immediately after its own update.

If that card next emits as b at time t+g, and no intervening auxiliary swap displaces it, its position just before that emission is z_a+(g−1). Thus **x_b−z_a=g−1 mod83**. A different emitted card always occupies the source endpoint x_h+1, so an un-emitted tracked card is displaced precisely when, after that step's advance, it occupies the active destination z_h; it is then sent to x_h+1. The test must use that after-advance position. Cross-body equations need common reset-path information and are not asserted by these within-body votes.

Independent explicit card motion matches the untouched familyfit encoder and deterministic decoder on 32 fresh plants /32,864 characters. All 10,997 clean repeat gaps satisfy the offset. There are 4,002 displaced gaps; 16 happen to satisfy the clean equation too, so equality alone is no cleanliness certificate. [Stage1 receipt](../results/anchor_site_recovery_20261027/STAGE1.json).

## 2. Known-plaintext recovery

For supplied reads, each consecutive same-card pair votes z_a=x_b−(g−1). Modal legal destinations initialize a physical repair. Run a symbolic deck of initial-slot names, observe the required card at each named read, and infer its initial slot from its first sighting. The score is the sum of row and column maxima of the initial-slot/card observation count matrix. Score2N is a complete consistent partial bijection, whose unobserved entries can be completed; every claimed witness is additionally checked by independent explicit encryption and decryption across all9 resets. Wrong coordinates are repaired by destination coordinate ascent and restarts, using the same fixed destination at every occurrence of a letter.

With no component supplied, robust bipartite repeat-gap coordinate starts estimate the reads/destinations; legal-bank packing and modal destinations initialize the same physical objective. Repair also moves and exchanges reads. No letter score enters this stage. Global ring rotation can always normalize phi(card0)=0 after selection.

The first frozen native cohort (batch3) was8/8 with reads, **7/8 without**, with one capped120s UNKNOWN at1992/2054 consistency. It is preserved without regrading. Development showed that its restarts moved destinations but left the bank fixed; allowing bank restarts solved the failed case in a post-answer retry, which earns no validation credit. Windows subsequently blocked that revised executable with WinError225; no security change was made. Batch4 produced no fitted outputs and is uncredited. The portable JavaScript implementation and its settings were then frozen before an entirely new batch5. [Original protocol/results](../results/anchor_site_recovery_20261027/STAGE2_AUDIT_3.json), [portable freeze](../results/anchor_site_recovery_20261027/PORTABLE_STAGE2_PROTOCOL.json), [interruption](../results/anchor_site_recovery_20261027/EXECUTION_INTERRUPTION.json).

| Fresh batch5 rung | Exact plaintext and every ciphertext | Selected time per case | Frozen cap |
| --- | --- | --- | --- |
| Read sites supplied | 8/8 (4EN+4FI) | 0.026–0.058s | 5s |
| Nothing supplied | 8/8 (4EN+4FI) | 5.305–7.047s | 180s |

All 16 selected witnesses exactly re-encrypt and decrypt all 16,432 characters. After normalizing global rotation, both rungs recover all 83 initial-deck positions in all 8 cases; the unknown rung also recovers all 225 read entries belonging to letters used in these plants. Its 3 unused Finnish read entries can vary. These are complete compatible keys, not necessarily the original destinations: the supplied-read solutions match 212/228 planted destination entries. Unused or observationally interchangeable entries cannot be credited as exact original-key recovery. The component comparisons are post-answer diagnostics and did not select outputs. [Sealed physical audit](../results/anchor_site_recovery_20261027/STAGE2_AUDIT_5.json), [component diagnostic](../results/anchor_site_recovery_20261027/AFTER_ANSWER_COMPONENTS.json).

## 3. Identifiability

Given one legal key, decryption is deterministic: a ciphertext card occupies one slot; distinct reads assign at most one letter; its update is then fixed. A card outside the bank is an invalid physical decode. Different keys can give different valid plaintexts for the same ciphertexts.

Exact exhaustive searches over single legal destination moves, single legal read moves, destination exchanges and initial-deck transpositions test 44,017 alternative keys across the 8 batch5 cases. In 7/8 cases they find valid plaintext alternatives **beyond any global one-to-one letter renaming**, changing 1–6 of 1027 characters. Every saved witness independently re-encrypts all 9 ciphertexts. The one case without a local witness is not a global uniqueness result.

| Case | Keys tested | Valid same plaintext | Valid different plaintext | Changed characters among different texts |
| --- | --- | --- | --- | --- |
| 0 EN | 5450 | 47 | 2 | 1–1 |
| 1 FI | 5593 | 102 | 14 | 1–2 |
| 2 EN | 5402 | 0 | 0 | 0–0 |
| 3 FI | 5562 | 241 | 12 | 1–3 |
| 4 EN | 5447 | 36 | 7 | 1–1 |
| 5 FI | 5560 | 191 | 9 | 1–3 |
| 6 EN | 5476 | 55 | 9 | 1–3 |
| 7 FI | 5527 | 75 | 69 | 1–6 |

There is also an exact named ambiguity in every case: reindexing both read and destination arrays by one cyclic permutation of the letter names preserves all ciphertexts and changes all1027 named characters. This constructs one witness per case; it is not an exhaustive enumeration of the full naming group. Language/source restrictions can discriminate between these legal texts, but the cipher equations alone cannot. [Search receipt](../results/anchor_site_recovery_20261027/STAGE3.json), [compact full witness keys](../results/anchor_site_recovery_20261027/IDENTIFIABILITY_WITNESSES.json).

## 4. Ciphertext-only recovery and controls

The [pipeline/source freeze](../results/anchor_site_recovery_20261027/CIPHER_PROTOCOL.json) precedes all fresh batch6 plants and controls. The solver receives only A and the ciphertexts. It jointly fits the initial label permutation, independent read bank and one legal destination per read, using exact trajectories and fixed state updates. Eight tempered replicas plus destination sweeps maximize raw physical coverage; reset-prefix and verified clean-gap counts only break ties. An uncovered event receives no inferred letter and no auxiliary swap; its card still advances. Those incomplete paths are search diagnostics, not legal plaintext decodes. A blanket clean-gap constraint would be false for displaced cards, so clean differences are enforced through their full physical paths.

All32 packets get180 wall seconds, conservatively bounding awake time, with the same seeds by paired case and identical settings. If and only if coverage is1027/1027, a frozen10s fourgram substitution scorer names the read sites. It uses log(count+.05) from the pinned public corpora, frequency initialization and annealed naming permutations. All selected outputs are hashed before answer evaluation. This is automated answer-sealed evaluation with input-only solver packets; evaluator and solver have no OS permission isolation, so it is not a formal blinded owner recovery gate.

The eight no-double controls are random sequences conditioned only on the exact opening tree and absence of doubles. The generic-shuffle controls retain fixed reader anchoring but replace the83-cycle by a generic legal common shuffle. Free-swap controls retain the83-cycle and all-active one-swap update, but free the first swap endpoint. All encoded families share each case's source draw and use independent keys. Every selected trajectory, including incomplete control fits, is independently replayed in an explicit moving-deck Python simulator:32,864 checked events.

| Suite | Complete physical decode | Exact unnamed output | Exact named plaintext | Selected coverage range |
| --- | --- | --- | --- | --- |
| Anchor-site plants | 0/8 | 0/8 | 0/8 | 69.23–73.71% |
| Random no-double controls | 0/8 | 0/8 | 0/8 | 66.70–71.28% |
| Generic-shuffle anchored controls | 0/8 | 0/8 | 0/8 | 71.18–74.39% |
| Free-swap single-cycle controls | 0/8 | 0/8 | 0/8 | 70.20–72.54% |

Plants score0/4 exact EN and0/4 exact FI. Control and plant coverage ranges overlap; no coverage cutoff is selected. No complete null text exists to inspect. Abstention on both plants and controls supplies no useful null separation. No projected partial text is scored or counted as recovery. [All sealed outputs](../results/anchor_site_recovery_20261027/CIPHER_SEAL.json), [independent audit](../results/anchor_site_recovery_20261027/CIPHER_AUDIT.json), [compact selected keys](../results/anchor_site_recovery_20261027/CIPHER_SELECTED_KEYS.json).

The separate development control supplied the **true unnamed physical tokens** and tested only naming:0/8 exact at10s/case, 98.32% correct characters overall. This is not ciphertext-only recovery or gate credit. Sparse rare-letter naming and the non-unique model witnesses matter even after coordinates become available. [Naming control](../results/anchor_site_recovery_20261027/NAMING_CONTROLS.json).

## 5. Gate readiness and closeout

The requirement of at least3/4 exact fresh plaintexts per language with clean controls fails. No exact-plaintext gate protocol is drafted or launched, and no actual Eye run is authorized by these results. Heuristic recovery failure remains UNKNOWN for excluding this model; no new cipher SIGNAL or Tier2 promotion is claimed. The owner's exact-plaintext gate and all historical receipts remain unchanged.

The pending Tier1 ledger rows and the two-sentence summary are in [anchor pending rows](pending/anchor_IDEAS_ROWS.md). Shared AGENTS/README/IDEAS/map files are unchanged; the read-only map suite passes11 tests. [Reproduction](../results/anchor_site_recovery_20261027/REPRODUCE.md), [bulk hashes](../results/anchor_site_recovery_20261027/GENERATED_MANIFEST.json), [preservation](../results/anchor_site_recovery_20261027/PRESERVATION.json), [closeout](../results/anchor_site_recovery_20261027/CLOSEOUT.json). Commit and push are confined to side/anchor.

NEXT: Recover the initial deck from ciphertext on fresh anchor_site plants with both read and destination banks supplied. This needs new owner/orchestrator direction and is not started here. The suppression-counter task remains retired.
