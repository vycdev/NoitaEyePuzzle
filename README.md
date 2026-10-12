# Noita Eye Messages

**Unsolved. The search is active; no plaintext or validated decoder recovered.**
The [active goal](notes/SOLVE_GOAL.md) uses cheap direct-decryption screens,
with full rigor only for credible readable output. The [idea ledger](notes/IDEAS.md)
contains the daily five-line summary, complete assumptions, results and backlog.

## Current search

Fix the plaintext alphabet, then derive complete keys from Finnish/English
cribs and actually read the uncribbed output. The [alphabet inventory](notes/PLAINTEXT_ALPHABETS.md)
enumerated 3,038 membership rules: 13 exact 83-symbol sets / 29 fixed orders survived.
Full ASCII, code-page and keyboard inventories gave 0 exact matches. A stronger
candidate combines Finnish letters in both cases, digits, SPACE and 14 ASCII
realizations of the Finnish institute's punctuation types. Other survivors are
systematic category unions with recorded limitations; author use is unverified.
The independently published BlurHash Base83 supplement adds P83-030 for
14 sets / 30 orders. It lacks SPACE/Finnish accents, so existing cribs do not fit.
Historical registry bytes remain unchanged; every new attack declares the same
[fixed catalog](notes/PLAINTEXT_ALPHABETS.md).

The [crib plan](notes/CRIB_ATTACK_PLAN.md) records 24/20 shared labels after c0,
but only 9/5 shared body labels. Cribs include generated greetings, sourced
[tablet openings](notes/SOURCED_OPENING_CRIBS.md), 288 Kalevala hypotheses,
16 literal casing guesses and 186 cached Finnish Grimm prose openings.
Source wording and authoring links have explicit limits. Each attempt records
cipher, 83-symbol adaptation, alphabet/order, key rule, actual key and framing.
An imposed crib is a compatibility check; readable uncribbed text supplies evidence.

Latest batch: a plaintext-controlled gain test rejected 7,094 eligible cribs.
A fresh body-reset Hutton2 test rejected 112 sourced Sampo openings; neither
produced a crib-compatible key or output. The ledger has 45 completed crib
screens; negatives close their exact alphabet/key/source/framing combinations.
The [new game-text packet](notes/SAMPO_DESCRIPTION_CRIBS_20261012.md) extracts
all fourteen orb-count description keys: two English fields, original/uppercase
variants and eight new opening hypotheses. Their wording is current and
unverified for October. No source hypothesis is verified Eye plaintext.
The [October localization locator](notes/OCTOBER_LOCALIZATION_ACCESS_20261012.md)
identified the cache lineage but no authenticated wording. Yle spoken content
also remains unchecked. No new download/login or external post.
Earlier 108 complete crib fits produced 972 full outputs, all read with
0 coherent uncribbed Finnish/English. All 2,970 primer-independent autokey/wheel
bodies were also read, with 0 coherent text. Endpoint-deck readings leave
32,364 UNKNOWN slots; all 522 partial strings were read and supply no complete decoder.
The [ledger](notes/IDEAS.md) links every tuple, contradiction, reading receipt and
regeneration command. Pending 82-symbol and key-only expansions remain paused.

## Established facts and limits

- Storage is ordinary greedy base-7 packing. All 150 October caller-side packed
  arguments match the modern reference; complete October runtime output is unproved.
- One of 36 tested digit orders gives 0..82. Shared headers, no adjacent repeats and
  equality patterns constrain models; equal ciphertext alone does not prove equal plaintext.
- Mod101 closures and the `lumikki` CRC match reproduce **mvelzel's public findings**;
  neither supplies an encoder. All nine were exposed; message 9 is not a fresh holdout.
- May's `Random(0,100) < 83` wand rule chooses an action type; its Eye connection is unproved.

No verified preferred developer cipher or individual Eye authorship was found.
The [nineteen-question triage](notes/UNCLEAR_TRIAGE.md) leaves 1 local locator,
7 missing-rule questions, 2 empty channels and 9 unsupported claims; no current
login/download requirement. Primary accounts are in [DEV_STATEMENTS.md](notes/DEV_STATEMENTS.md).
The selected CRC/turtle p=.010 hits remain exploratory; the
[CRC review](results/tier2_crc_headers_20261010/DECISION.md) found no selection-adjusted evidence.

## Historical October 9 decision

| Question | Frozen verdict and evidence |
| --- | --- |
| Does mod-101 survive selection? | **UNDETERMINED**. Broad prime search: 38.49 to 39.10% of null corpora reach the target. Fixed 101: add-one p=.0018 to .0020; the prior was unestablished. |
| Were messages present in May 2020? | **UNDETERMINED**. Complete archive comparison; five October structural code motifs absent from both May executables, with changed code still possible. No May ciphertext identified. |

mvelzel found the closures before scanning 74 wand comparisons: the no-prior
rows govern discovery, and the wand coincidence is weak separately searched
support. This interpretation leaves both frozen verdicts unchanged.
The [historical final report](REPORT.md#final-report--october-9-2026) contains
exact scopes, corrections, independent reviews and reopening evidence. The user
subsequently reopened this search. No community-first discovery is established.

Failed solvers do not exclude ciphers. Legal-seed, unknown-wheel and recursive
packet recovery stopped at 0/4 planted keys; coordinate/clocked-deletion work
remains deferred. These methods are not being tuned or reopened.

## Reproduce and inspect

- Selection: `powershell -File scripts/reproduce_selection_modular.ps1`;
  Python 3.12 / Clang 21.1.8, fixed seeds, 20,000 trials per label policy.
- Archive/native: [commands and pinned dependencies](results/may_phase_v1/INTERPRETATION.md#reproduction);
  no game execution or automatic download.
- [Research tree](research-map.html): 220 entries, 7 routes, 64 scoped exclusions.
  Build: `python scripts/build_research_map.py`; test: `node tests/test_research_map.cjs`.
  Tier 1 stays in the idea ledger; only Tier 2 promotions add tree entries.

Large outputs stay ignored/generated with raw manifests. The Lymm issue draft
remains superseded and unsent. No external posting.
