# TCREADERS — step 1313, lane 2

**Unknown readers fail the whole-text pilot: 0/4 certified, versus 4/4 with readers supplied.** The four failed outputs recover only 3/27 reader positions each, after the best global rotation. Only supplied synthetic practice text was certified; no new readable Eye text appeared. This is a search failure under the tested budget, not a cipher-family exclusion or a new validated tracked number.

Stage 0 passes: **6/6** random-layout known-key round trips at 43/59 cards (**6,162 characters**), **6/6** advance-equivalence checks across all nine lengths (**6,162 characters**, zero mismatches), and six rotation checks. The unchanged 1283 annealer reproduces both requested 1292 whole-text plants: **2/2 EN/FI**, with exact legal re-encryption. The new solver with true readers clamped also passes **2/2**, in 127.2/134.8 seconds. Native seed 1283 is fixed; no retry was needed.

For prime n and nonzero advance c, use coordinates u=c^-1 r and set R'=c^-1 R, Q'[u]=Q[c u], T'_x[u]=c^-1 T_x[c u], all modulo n. Then D'_next[u]=D'[T'_x[u]+1]. Conjugation preserves identity, 3-cycles, two swaps, and every no-double constraint. Thus unknown nonzero advances are covered by unknown readers with advance +1. Advance zero is outside this claim. Global rotation is another exact symmetry; literal reader values never determine success.

|Plant|Supplied readers: certificate / seconds|Unknown readers: certificate / required position hits|Readers recovered /27, best rotation|
|---|---|---|---|
|0 / EN|YES / 125.8|NO / 191/1027|3|
|1 / EN|YES / 123.9|NO / 181/1027|3|
|2 / FI|YES / 155.9|NO / 181/1027|3|
|3 / FI|YES / 124.2|NO / 198/1027|3|

All **1,027 plaintext letters were supplied** in this pilot. Every projection therefore prints the planted text, including failed rows; that is not a recovered decode. Success requires at least 1,007/1,027 correct characters **and** a legal key that independently decrypts and re-encrypts all nine messages exactly, certifying any remaining differences as ciphertext-equivalent. All four unknown-reader selections fail this certificate. Their supplied-text LM scores equal the planted scores, while their key objectives are much worse: the failure is in key search and constraints. **Stages 2 and 3, including fresh plants and wrong-text nulls, were not run under the Stage 1 stop rule.** No null success or owner-gate credit is claimed.

The model remains L1249 with 43 cards, ordered alphabet `abcdefghijklmnopqrstuvwxyz `, an unknown shared reset deck, emit/advance +1/letter action timing, and letter zero fixed to identity. Actions are identity, a 3-cycle, or two disjoint swaps. The 27 readers are distinct; layouts are sampled uniformly conditional on reader zero minus one lying outside the bank, as required by the identity action. Moves retain the 1283 endpoint prior and all 729 no-double constraints. Plants retain the 1292 opening/copy geometry and two edits. Unused public works were checked against 1,655 source metadata records, including the reserved 1298 works, using provider IDs, normalized titles and visible Gutenberg/Runeberg aliases. No author-level independence is claimed. An initially reserved English menu was replaced before any pilot plant generation (SOURCE_DISCOVERY.json).

The four-gram LM, Hungarian name proposals, reheating and exhaustive legal rounding are retained. Reader proposals occupy 30% of proposals, equally split between relocation to a free position and swapping two letters' readers; all move rows must remain legal. Smoothing and rounding use the current readers. Unknown arms start evenly spaced. Whole-text extension calls finish at the first complete certificate; unchanged baseline calls retain their full cap. Controls include **14,515,200** tiny exhaustive key/text pairs, **20,000** mutation checks with 904 legal layout changes and 10,000 physical characters, plus current-layout rounding at 43/59. Unknown arms accepted 3,320 / 2,623 / 11,795 / 4,397 reader moves; none certified.

|Date|Step|Solver|Family version|Known letters needed|Budget / status|
|---|---|---|---|---|---|
|2026-11-11|1313|1283 annealing/LM, Hungarian names, exact rounding, variable readers|L1249, names and reader layout unknown, 43 cards|Not established: 0/4 even with 1027 supplied|1200 s inclusive/call; at most two single-thread workers; development only|

Start **2026-11-11 09:43:57 UTC**; independent audit **11:35:23 UTC**, charging 6,686 awake seconds under the 10,800-second cap. Replay checks **12 selections / 12,324 characters**; all 12 solver wrappers were reaped. A separate audit checks domains, nine-message shapes and eight frozen file hashes; **36 files restore byte-for-byte in separate task-local storage**. Bulk, temporary files and caches stay under `generated/tr1313/`. No Eye ciphertext was read, hashed or fitted; no installs, game/account access, external research posts/contact, other-process intervention or system changes occurred. Shared ledgers and historical receipts are preserved.

Receipts: `results/tcreaders_1313_20261111/`, especially CORRECTNESS, STAGE0/1, PROTOCOL, SUMMARY, AUDIT, CLOSEOUT_CHECKS and BULK_MANIFEST. Replay: `/Users/vycdev/eyeloop/venv/bin/python -B scripts/tr1313_audit.py --restore`; independent audit: the same command without `--restore`; restoration verification: `scripts/tr1313_closeout_checks.py` with that interpreter.

NEXT: Test joint reader and move repair proposals on fresh 43-card whole-text plants, starting with names supplied.
