# LONGBUDGET 1394 reproduction

Run on macOS from lane 3 with the exact named historical paths available. The framework uses Python 3.12. The R2 audit uses NumPy, and the memory pilot uses Darwin’s `/usr/bin/time -l`. The search binary and four language tables are byte-pinned. The reference build command is `clang++ -O3 -std=c++17 -Wno-deprecated-declarations scripts/fg1386_refill.cpp -o generated/lb1394/assets/refill`. Staging uses the archived executable and verifies its digest. It does not substitute a new build.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
umask 077
python -B scripts/lb1394_prepare.py --assets
python -B scripts/lb1394_replay.py --prefix
python -B scripts/lb1394_prepare.py
python -B scripts/lb1394_validate.py r2
```

To repeat the pilot and restart test, use a replay checkout with the named inputs and receipts and empty `generated/lb1394/pilot` and `generated/lb1394/resume_test` paths. Run `python -B scripts/lb1394_validate.py pilot` and `python -B scripts/lb1394_validate.py resume`. The controller caps the child at 600 native seconds for the pilot and 60 for the two-case restart test. Archived input and output hashes for this invocation are in the stage receipts. The two converted 1360 packets use the historical 1378 packet seed 1350. The best-first decoder uses deterministic branch order, while the number of branches reached by a time cap can vary with load.

The runner command is `python -B scripts/lb1394_job.py`, with `LONGJOB_WORKERS=2` and the committed plan. Output files, snapshots and terminal selections are pinned per case in the job copy’s `results/longbudget_1394/generated/`. Each checkpoint records one sealed terminal attempt per case. An interrupted attempt stays separate, and the next run starts that case from its original packet.

The job selects R2 from native certificate times and stable S order. For an earlier cut whose top 20 lost a witness between snapshots, a later grading step can call `python -B scripts/lb1394_replay.py --case CASE --cutoff SECONDS` within the job copy. That replay stops at the original certificate count and must match the sealed rank, scores and text digest for every certificate in the prefix. Replay timing never enters the original cutoff. The grader can then check the selected witness and the separately stored planted answer against the same ciphertext and count correct characters.
