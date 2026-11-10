FIXEDPTS1271 uses public puzzle ciphertext and synthetic known-key packets only.
There is no decoder, Eye key fitting, language scoring or recovery-gate run.

Pins: PINS.json records 1269 at e861f1100, 1267 at 6c56d1b48 and 1251 at
e993ae0e5. PROTOCOL.json pins the exact scientific code before the first
statistical control. The task-local fast mode0 implementation omits explanation
bitsets but preserves source/chart connectivity; FAST_CHECK compares 180
branch/trim maps and ten distinct known-key plants against the pinned oracle.
STAGE0 independently rebuilds both selected branches and reproduces all ten
1269 plants, including their source/key hashes, offsets, metrics and 1430 maps.

All body coordinates are zero-based with headers stripped. Each trim removes
one/two aligned cells from each end of every original candidate window, then
rebuilds source and chart closure with background fixed and the same edits.
All 940 S3 and 6216 U repairs are scanned under raw, trim1 and trim2. LOO is an
exact one-window-at-a-time rebuild of each SELECTED repair, not every repair's
LOO combinations. CARRIERS.csv lists each raw selected fixed-arrow run, reduced
move-product length, bodies/positions and min/max direct fixed-site distances.
SELECTED.json includes the direct supporting positions and both trim variants.
Window distances are to last included endpoint cells, opening distances to the
first cell after the pair's common opening, edits to same-body physical cells;
missing same-body edits are N/A. Source/chart-implied fixed points without a
direct observation would be marked separately; selected raw carriers have none.

U_INPUT.json pins the completed external RESULT.json read from
/Users/vycdev/code/NoitaEyePuzzle-longjob-editcells_1267/results/editcells_1267/generated/.
The input is copied to generated/fx1271/U_OPTIMA.json without writing to that
clone. It is COMPLETE, minimum3, 6216 unique optima, and contains the original
5000. No long job is requested or launched.

Source snapshots and exact body/raw/metadata hashes are in SOURCES.json.
Ginevra/Gunnel and PG75979/75982 pass all prior source/reservation/novelty
metadata at the recorded revision, including1264/1269, and the latest-origin
check immediately before controls (FINAL_ALIAS_CHECK.json). No author-level
independence or calibration of ciphertext-mask selection is claimed. The
conservative inherited audit, including its overinclusive arbitrary-integer
matches, is retained; a contextual-ID diagnostic did not release any work.
A27 normalization and paragraph extraction are exactly the1269/1264 routines:
WS paragraphs longer than160 characters and25 words; PG between START/END;
NFKD lower-case accent folding, nonletters collapsed to spaces, A27.

The full original source equality+background classes are projected onto prose
using their earliest physical cells, followed by two different-letter changes
at(6,70),(7,83). Exact1262 key draws, reset-name randomization, readers3a and
all729 no-double tests are unchanged. Source draws pair across laws, key draws
are law-separated. Every128-packet batch's first control has independent
physical replay, a full true-map check, and pinned/fast-oracle equality. Cached
source projection is compared to the original routine. 36 controls pass these
checks. No full synthetic plaintext, ciphertext or keys are stored per packet.

The protocol is upper-tail plus-one with ties, Bonferroni6 for three rejection
laws times two languages, corrected<.01 in both. Pilot reference is2048 C0nd
per language; held-out10 W8 and10 L1249 per language use distinct phase seeds.
Only W8 can admit the main, at>=6/10 below raw.0017 in EACH language. Actual
0/10,0/10 stops the main. L1249's0/10,5/10 cannot rescue it. No Eye-placement
p-values, min/max-branch placements or new main packets are computed after
that stop. Planned main4096/law/language (2048 only under the frozen rate rule)
could resolve corrected.01; the failure is separation, not sample-p resolution.

Seed =1271000000000 + phase*10^9 + I(FI)*10^8 + index. Reference phase1,
stand-in2, main3; key seed adds10^7*(law index+1), order
C0nd,W16,W12,W8,L1249. Index alternates the two works in each language.
SCALAR_PINS hashes canonical sorted scalar rows, excluding machine timings.
BULK_MANIFEST hashes ignored task files except disposable tmp/cache contents.

Original commands, using the existing pinned public snapshots/complete U input:

```sh
export PYTHONDONTWRITEBYTECODE=1
export FX1271_START_UTC="$(date -u '+%Y-%m-%dT%H:%M:%S+00:00')"
/Users/vycdev/eyeloop/venv/bin/python scripts/fx1271_setup.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fx1271_measure.py init
/Users/vycdev/eyeloop/venv/bin/python scripts/fx1271_fastcheck.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fx1271_driver.py stage1
/Users/vycdev/eyeloop/venv/bin/python scripts/fx1271_driver.py stage2
/Users/vycdev/eyeloop/venv/bin/python scripts/fx1271_replay.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fx1271_finish.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fx1271_archive.py
```

The original stage2 first rechecked reservations and froze the plan. For an
identical-cohort replay AFTER this commit, retain committed PROTOCOL/SOURCES
and skip fresh reservation/refreeze (these books are now correctly reserved):

```sh
PYTHONPATH=scripts /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
from fx1271_driver import child
for lang in ('en','fi'):
    for start in range(0,2048,128):
        child(['scripts/fx1271_controls.py','batch','--phase','reference','--law','C0nd','--lang',lang,'--start',str(start),'--count','128'])
    for law in ('W8','L1249'):
        child(['scripts/fx1271_controls.py','batch','--phase','standin','--law',law,'--lang',lang,'--start','0','--count','10'])
child(['scripts/fx1271_controls.py','pilot'])
PY
```

The heredoc explicitly sets the script import path. Replays are not fresh validation. Existing public body
snapshots can be regenerated from the listed URLs using the extraction code,
but their pinned bytes must match; never substitute a changed live text.
Stage0's four historical bodies are separately pinned by1269/SOURCES.json.
Native binaries and timing fields can vary; canonical scalar hashes must not.
REPLAY.json independently recounts rational statistics, all40 pilot p-values,
the mandatory stop, source/code pins and the absence of stored packet texts.

Every batch uses a timed subprocess with reaping, disk>=6GiB and an all-elapsed
UTC cap of9000s. CLOCK.jsonl records each launch/reap and every stage checkpoint.
No detached helper, other-process intervention, power/event audit or persistent
setting change occurs. Three early task bytecode files were moved from
scripts/__pycache__ into task cache; subsequent commands disable bytecode writes
(CORRECTIONS.json). All historical scientific artifacts are preserved. Only
EYE_FACTS fact42/its solver line, the task report, its one pending hand-off and
new fx1271 scripts/receipts are staged; shared ledgers/maps and other-lane files
are not edited.
