# Step774 reproduction

This spent run does not authorize a fresh Eye run. All search inputs are synthetic ciphertext plus public model parameters; evaluator answers are separate and never read by unknown searches. The private fixture, all raw Eye inputs and steps771/772 are outside the allowlist.

From the repository root, set TMPDIR to the absolute `results/fair_packet_redteam_20261031/generated/tmp` and all numerical thread variables to1. Compile task-owned `watch774.cpp` with clang++ -O2 -std=c++17, output generated/watch774; compile `decoder774.cpp` with clang++ -O3 -std=c++17 -dynamiclib, output generated/libdecoder774.dylib. Initial build commands did not explicitly set compiler TMPDIR; their scratch placement is an acknowledged unaudited limitation.

Every Python entry must be launched through:

    results/fair_packet_redteam_20261031/generated/watch774 TAG OUTER_WALL_LIMIT results/fair_packet_redteam_20261031/SCRIPT.py [ARGS]

The watch is adapted only from watch765.cpp, not762/766. It pipes absolute `/Users/vycdev/eyeloop/venv/bin/python -I -S -B` through unchanged boot754.py, with marker/faulthandler first. It queries resource use only for its own child. At90wall seconds, CPU<1 gives STARTUP_STALL and at most two relaunches; this is never a zero outcome. Idle scheduler readiness ends only its startup check. Numerical comparisons use child process clocks. The outer wall limit is a last-resort safety bound, not the comparison budget.

Scientific sequence:

1. start774.py records the retained11:50:05Z start and240minute conservative UTC-as-awake window.
2. stage0_774.py pins753 code/packets,765 code/backends and773 receipts; rehearses all frozen labels and real faulty consumers; writes initial shape ledger. Independent decoder774.cpp/sampler774.py are hash-sealed before773 implementation access. Later brute774 only adds an exhaustive-control entry point.
3. audit774.py tests256 decoder keys,256 byte-identical law draws,64N6+64N7 exhaustive decks,4096 one-hole/two-hole draws, exact14x10000 historical seed replay,64 read-only lane1 K0 streams. repair_pre774.py records the pre-cohort malformed-root fixture correction; original traceback remains generated/audit_pre_root_fixture.log.
4. control_extension774.py adds pre-cohort source/cap controls. generate774.py marks the real control ledger's first cohort, draws consecutive plant tags in namespace774000000+, classifies only ciphertext and takes first come in each frozen cell. Two separate OPEN_A4 pilots precede the fresh open cell. The saved-answer directory is evaluator-only.
5. assume774.py admits8 distinct sampler classes as assumptions on765M1. pilot774.py runs two90CPU-second Kissat two-action controls, two all-action/reader sampler controls and six240CPU-second reference sampler controls. No pilot is pooled.
6. run_ladder774.py/ladder774.py schedule at most one CNF and one sampler worker. Order OPEN_A4,CLOSED_A4,OPEN_A3,CLOSED_A3;240processCPU seconds/packet. CNF native calls are capped by child-owned ITIMER_PROF. Sampler checks its own CPU, charges all crossing rejections and stops at first physical source class. Native node cap20000; no per-packet tuning. Optional CaDiCaL OPEN_A4 comes after the primary CNF ladder. The sampler then runs saved references and10000-draw censuses,64 bounded all-binding enumerations each.
7. late_descriptive774.py streams missing425 bulk read-only, completes a deliberately LATE_DESCRIPTIVE historical ledger, flatness and bit arithmetic. This table cannot modify a verdict. No lane1 bulk is copied.
8. grade774.py reads sealed outputs before regenerating answers in a separate process, independently replays every retained class and grades plant/rival with G/G_r. validate774.py independently checks shape/DL and regeneration on16packets and rebuilds all verdict tables in empty storage after row-count assertions. report774.py writes the note and only step774 pending handoff. close774.py hash-manifests ignored outputs, records clocks and runs the staged artifact budget.

Bulk regeneration requires the pinned765 backend/code copies and the already-installed PySAT Kissat4.0.4/CaDiCaL interfaces. The generated/backend and generated/code trees are byte copies pinned by SOURCE_COPIES.json. K0/425 bulk comes only from the named lane1 paths and is streamed, never copied. No new package installation is needed.

All Git commands, including those called by the artifact checker, use per-command pack.threads=1,index.threads=1,maintenance.auto=false,gc.auto=0, in a TTY where available. Stage only this task directory, note and step774 pending file. Commit and push origin main; rebase only if the push is rejected. Never edit shared ledgers, maps, README or AGENTS in this side lane.
