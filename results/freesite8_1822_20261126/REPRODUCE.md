# Replaying step 1822

Use a fresh checkout on Apple Silicon with Python 3.12, NumPy, SciPy and
PySAT. Stage 0 checks the step 1817 source and rule against `c97c7f58c`
and copies only allowlisted archive inputs and native assets into
`generated/freesite8_1822/`. The committed retention manifest identifies
the original and derived bytes. The archive's evaluator files and sealed
packets stay outside the input list.

In a separate replay checkout, use a new ignored directory and initialize
the start receipt with the current UTC and `CLOCK_UPTIME_RAW`. The original
UTC constant in the runner is for reproducing the run record. Then use one
worker and run the stages in order.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
python -B scripts/fs1822_run.py 0
python -B scripts/fs1822_run.py 1
python -B scripts/fs1822_run.py 2
```

Stage 1 reads evaluator findings from the committed 1817 opened results.
The one-scope wrapper passes only the release selection to the frozen reader.
Stage 2 takes the shortest specified prefix from each of the nine archived
messages. It preserves their ciphertext and builds each proposal from 720
supplied letters. The pilot shuffle seed and all mask and search-input
hashes are in the receipts. Search timings and branch choices can vary
under fixed CPU ceilings. Stage 2 publishes the decision seal before grading.

Stage 3 is conditional on the pilot result and a proved-keyless shuffle.
A fresh draw uses newly audited public sources and newly committed seed
hashes. The exact packet bytes are the replay inputs. Generate the retained
file inventory and independently check recovered keys with
`python -B scripts/fs1822_close.py`.
