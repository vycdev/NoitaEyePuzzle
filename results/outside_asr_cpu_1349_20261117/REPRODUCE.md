# Step 1349 CPU interview ASR

Owned paths: `generated/as1349/`, this results directory,
`scripts/as1349_cpu.py`, `scripts/as1349_review.py`, `scripts/as1349_quotes.py`,
`scripts/as1349_finalize.py`,
`notes/OUTSIDE_ASR_CPU_20261117.md`, and
`notes/pending/step1349_IDEAS_ROWS.md`. Shared ledgers and maps are not edited.

The only speech input is the already-downloaded public museum interview,
`generated/oa1347/audio.webm`. The control reference is
`generated/oc1342/cache/museum_translation.json`; its archived community
translation is pinned by the prior step. `input_pins.json` verifies both files
against the earlier receipts. No Eye puzzle input is used by these scripts.

The original interview is [the museum's public video](https://www.youtube.com/watch?v=-g7ecK9L7_c).
The community reference is [the archived Amara translation](https://web.archive.org/web/20250118102627id_/https://amara.org/videos/oeoVQnw4NUPd/en/3864866/).
Backend documentation: [faster-whisper](https://github.com/SYSTRAN/faster-whisper).
The [Whisper documentation](https://github.com/openai/whisper#command-line-usage)
explains why turbo is used for Finnish recognition, not English translation.

All commands run from this clone's root. The observed base Python is 3.9.6
(`/usr/bin/python3`), despite the task's anticipated Python 3.12 PATH.
The shared `~/eyeloop/venv` is neither used for installation nor modified.

```sh
mkdir -p generated/as1349/tmp generated/as1349/cache
printf '*\n' > generated/as1349/.gitignore
python3 -m venv generated/as1349/env
TMPDIR="$PWD/generated/as1349/tmp" PIP_CACHE_DIR="$PWD/generated/as1349/cache/pip" generated/as1349/env/bin/python -m pip install faster-whisper==1.2.1
TMPDIR="$PWD/generated/as1349/tmp" PYTHONDONTWRITEBYTECODE=1 generated/as1349/env/bin/python scripts/as1349_cpu.py prepare
TMPDIR="$PWD/generated/as1349/tmp" PYTHONDONTWRITEBYTECODE=1 generated/as1349/env/bin/python scripts/as1349_cpu.py run --model small --start 180 --end 360 --label speed_small180_beam1
TMPDIR="$PWD/generated/as1349/tmp" PYTHONDONTWRITEBYTECODE=1 generated/as1349/env/bin/python scripts/as1349_cpu.py download --model large-v3-turbo
TMPDIR="$PWD/generated/as1349/tmp" PYTHONDONTWRITEBYTECODE=1 generated/as1349/env/bin/python scripts/as1349_cpu.py run --model large-v3-turbo --start 180 --end 360 --label speed_turbo180_beam1
TMPDIR="$PWD/generated/as1349/tmp" PYTHONDONTWRITEBYTECODE=1 generated/as1349/env/bin/python scripts/as1349_cpu.py run --model small --start 0 --end 1404 --task translate --label control_en
PYTHONDONTWRITEBYTECODE=1 python3 scripts/as1349_review.py control
```

The initial 60-second correctness check used beam size 3. The final benchmark,
control and main settings use beam size 1. The interrupted beam-size-3 benchmark
has no reported speed or completed transcript. Model receipts pin anonymous
public download URLs, revisions, sizes and SHA-256 hashes; no account is used.
The downloader is serial, PyAV decoding uses one thread, VAD uses one thread,
and the CPU speech model has two intra-operation threads and one worker.
BLAS/tokenizer thread settings are bounded in the runner before imports.

Only after the recorded control passes may the main pass run:

```sh
TMPDIR="$PWD/generated/as1349/tmp" PYTHONDONTWRITEBYTECODE=1 generated/as1349/env/bin/python scripts/as1349_cpu.py main --model small --stop-utc UNIX_UTC_DEADLINE
PYTHONDONTWRITEBYTECODE=1 python3 scripts/as1349_review.py hits
```

The deadline must reserve at least 35 minutes from the 3.5-hour run cap for hit
rechecks and closeout. The runner completes Finnish chunks chronologically first,
then optional English audio translations in reverse chronological order. It
writes each completed transcript atomically, updates the compact
manifest after each chunk, and reuses completed transcript files on resumption.
Speech and translation coverage are recorded separately. Do not interpret an
unfinished or untranslated span as a negative finding. In this run, the optional
English audio pass was stopped before its first completed chunk so four accurate
bilingual context checks could fit. Its incomplete output earns no coverage.

The executor also translated every Finnish segment into English text, marking
garbled/uncertain passages explicitly. Those editorial strings remain ignored in
`generated/as1349/text_lists/START.json`. This is a translation of ASR text, not a
second audio recognition result. The script checks segment counts, inherits the
original timestamps, and pins each Finnish source hash:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/as1349_review.py text_en START
```

The retained string arrays are the exact inputs for regenerating these merged
English text artifacts. They are editorial outputs and are not claimed to be
deterministic speech-model translations. Raw keyword rates for this stream are
listed separately from Finnish and direct English audio translation. The scan
includes the requested terms, Finnish inflections/compounds and a few transparent
secret/hidden/Easter-egg synonyms; all regexes are in `hit_summary.json`.

After the main worker has exited, run accurate Finnish checks with turbo and
English audio translations with large-v3. Turbo is not used for English
translation. These models are loaded serially, never concurrently for inference:

```sh
TMPDIR="$PWD/generated/as1349/tmp" PYTHONDONTWRITEBYTECODE=1 generated/as1349/env/bin/python scripts/as1349_quotes.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/as1349_review.py hits
TMPDIR="$PWD/generated/as1349/tmp" PYTHONDONTWRITEBYTECODE=1 generated/as1349/env/bin/python scripts/as1349_finalize.py
```

`candidate_windows.json` records adaptive window selection around observed hits,
before accurate recognition. These are context checks, not a frozen cipher
recovery experiment. Every quoted line is labelled “ASR, not human-verified.”
The quote helper stops starting windows when their projected duration would
consume the closeout reserve. Its original deadline is built into this step's
script; future runs need their own deadline/start record. Completed quotes can
be rendered without inference using `as1349_quotes.py --render-only`.

The 40 control anchors and the agreement rule were recorded before reviewing the
control output. Correct-time references are compared with +5- and +10-minute
references. This is an executor's semantic text comparison, not a human audio
transcription or a statistical estimate of speech recognition error. Generic
game/programming discussion alone earns no agreement. Repeated/overlapping
contexts are not independent observations.

Full ASR output and comparison packets remain ignored. Committed receipts contain
compact scores, keyword counts/times and any relevant quoted windows. Keyword
matches alone are not Eye statements: Finnish `noita` can be a pronoun, `silmukka`
means a loop, and code/language terms often describe programming. Every proposed
Eye or hidden-puzzle statement needs an accurate-model window check and the label
“ASR, not human-verified.” No fitted puzzle search is authorized by an ASR hit.

UTC checkpoints and per-worker monotonic durations are retained. On this
never-sleeping Mac, elapsed UTC since the conservative recorded start bounds awake
time; monotonic values from different worker processes are not subtracted.
