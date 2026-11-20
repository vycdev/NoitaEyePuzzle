# READERSOFF25 reproduction

Use macOS arm64 and the pinned Python environment. The two refuter binaries and five 7/16 packets come from the read-only step-1475 archive identified by PINS.json and CENSUS_INPUTS.json. The local copies of scoring tables come from step 1493. Verify these hashes before restoring missing inputs. The published step-1475 protocol, source receipt and opened seed can regenerate its packets from the named public editions if the packet archive is absent. The 2/5 shuffle inherits the original permutation and withholds the extra 39 crib letters.

Start with a clean ignored generated/ro25_1504/ workspace and a new local START.json in a reproduction checkout, retaining the published receipts separately. The clock fields start_awake, stage0_deadline_awake and deadline_awake use CLOCK_UPTIME_RAW, with offsets of 3,000 and 14,400 seconds.

    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    /Users/vycdev/eyeloop/venv/bin/python -B scripts/ro25_refute.py
    /Users/vycdev/eyeloop/venv/bin/python -B scripts/ro25_checks.py run
    /Users/vycdev/eyeloop/venv/bin/python -B scripts/ro25_checks.py diagnose
    /Users/vycdev/eyeloop/venv/bin/python -B scripts/ro25_close.py stop
    /Users/vycdev/eyeloop/venv/bin/python -B scripts/ro25_close.py resources

Expect the check controller to exit on toy 07. Run the diagnosis separately to distinguish the exhaustive test helper and the two production entry points. The toy's archived packet and root pins in CHECKS.json also support a direct diagnostic repeat. The production lazy snapshot is UNSAT and its certificate list is empty. E+P exits during full materialization, before writing a snapshot. The reference stages use one thread per child and at most two concurrent workers. Child records and captured logs are in the ignored workspace. CLOSEOUT.json pins its bulk manifest. The preflight stop closed Stage 1 and Stage 2.
