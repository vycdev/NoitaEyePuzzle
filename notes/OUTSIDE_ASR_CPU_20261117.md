# CPU ASR of the museum interview — step 1349

**No Eye-specific statement was identified in the full untranslated stretch.** The CPU speech screen covered **23:24–1:56:03: 92.65 minutes, all 93 rounded minutes**. It found discussion of Noita's secrets and optional content, but no identified Eye plaintext, fixed key, language, length or card/deck rule. Nothing readable from the Eye Messages appeared. Garbled speech leaves room for a missed statement.

The input is the [2021 museum interview](https://www.youtube.com/watch?v=-g7ecK9L7_c), reused from step 1347. Its **77,793,956-byte size and SHA-256 match** the earlier receipt; no audio was downloaded again. The archived Amara control file also matches its pin. Work began **2026-11-17 00:35:15 UTC**, with a 210-minute awake cap. Research and rechecks ended **03:22:09 UTC**, after **166.9 minutes**; closeout stays under the same cap. Recorded free disk began near **103.0 GiB**; every recorded checkpoint remained above the **6 GiB floor**.

**faster-whisper 1.2.1 / CTranslate2 4.9.0**, CPU int8, used two inference threads, one worker, VAD and beam size 1. Packages and public weights are local to ignored `generated/as1349/`; the shared venv was not modified. No GPU path was attempted. Setup and both speed checks finished in **19:55**, within 25 minutes. Three-minute real-time factors were **0.98 small** and **2.76 large-v3-turbo**. The initial 60-second Finnish check was recognizable speech, with errors in names and words.

The full **0:00–23:24 English audio control** took 18:26, RTF **0.79**. Forty anchors and the scoring rule were recorded before reviewing its output. **25/40** agreed with Amara on a specific topic or entity; **0/40** agreed at **+5 minutes**, and **0/40** at **+10 minutes**. This passes the recorded 20-match/25-percentage-point margin rule. It is an executor's semantic comparison, with overlapping contexts, not a word-error measurement. [Comparison and reasons](../results/outside_asr_cpu_1349_20261117/control_comparison.json).

All **19 Finnish chunks / 1,010 segments** were saved. Every segment has an aligned **executor English text translation of the Finnish ASR**, with uncertainty retained. This is separate from direct English audio recognition. The optional full English audio pass was stopped before its first chunk completed to reserve accurate checks; it earns zero coverage. [Manifests, methods and replay commands](../results/outside_asr_cpu_1349_20261117/REPRODUCE.md).

Four 60-second context windows were rechecked using **turbo for Finnish** and **large-v3 for English audio translation**:

| Window | Context identified by ASR |
|---|---|
| 59:36–1:00:36 | Hidden feature placement, winter-cave example and lake monster |
| 1:21:20–1:22:20 | Optional locations: Easter eggs, usefulness and revisiting |
| 1:41:50–1:42:50 | HP-heart-like names used for a monster prank |
| 1:46:10–1:47:10 | Secret artifacts, boss health and player exploits |

None yielded an identified Eye statement. Both versions are [quoted with timestamps, **ASR, not human-verified**](../results/outside_asr_cpu_1349_20261117/quoted_windows.md). Even these models garble some wording and numbers; they are not certified game facts.

Literal keyword-hit segments/hour were **30.8 control English**, **47.3 main Finnish**, and **50.5 main English text**. These different text methods are reported separately. Both main streams have **zero eye, cipher, alphabet and permutation hits**. Other hits concern spells/cards, programming, enemy/death-message wording or general secret-content design. [Counts and all hit times](../results/outside_asr_cpu_1349_20261117/hit_tables.md).

The quality audit flags **275 segments / 26.3 minutes** through low scores, repetition or explicit translation uncertainty. These are diagnostic flags, not an error rate. **Absence is not proved.** No Eye ciphertext was read or hashed; no fitted search, literal trial, crib proposal, recovery-gate credit or Eye-fact entry resulted. Shared ledgers/maps were not edited or rebuilt; the Tier 1 row is in this step's pending file. Bulk transcripts, editorial translations, environments and weights remain ignored, with compact hashes and receipts committed.
