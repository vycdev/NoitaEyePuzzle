"""Run the bottom-up synthetic practice ladder and record stage checkpoints."""
import sys

import ls1748_count as counts
import ls1748_data as ls
import ls1748_ladder as ladder


def stage0(end):
    import numpy
    import pysolvers
    import scipy

    builds = dict(panel=ladder.assets(), exact=counts.compile_counter())
    histories = ls.read(ls.BASE)
    for spec in histories["code"]:
        ls.verify(spec)
    for spec in (histories["source_geometry"], histories["source_contract"],
                 *ls.read(ls.CORPORA)["corpora"].values()):
        ls.verify(spec)
    versions = dict(python=sys.version.split()[0], numpy=numpy.__version__, scipy=scipy.__version__,
                    pysolvers=ls.pin(pysolvers.__file__))
    for name in ("python", "numpy", "scipy"):
        assert versions[name] == histories[name]
    assert versions["pysolvers"]["sha256"] == histories["pysolvers"]["sha256"]
    protocol = dict(
        status="FROZEN_BEFORE_PLANTS",
        owner_gate_credit=False,
        pipeline="1726/1733 panel: all 16 starts with original selector, 1699 engine, "
                 "1710 exact repair, 1715 rerank on repair cap, one matched shuffle proof",
        adaptations="Task-local floor alphabet and zero-length prefix accommodation. "
                    "Empty messages provide no smoother observations, empty bridge sums are zero. "
                    "A proposal phase that cannot finish all starts within the rung is capped.",
        layout="a=min(27,n-2); site[x]=floor(n*x/a). Two holes avoid the single-hole shuffle degeneracy. "
               "The 27-symbol historical alphabet uses its original indexes. For smaller a, "
               "encode rare normalized letters as escape plus two or three fixed base-(a-1) digits "
               "before the inherited source tree and copy edits. Count coded tokens as letters.",
        prior_initial_layout="The preregistered one-hole sizing is preserved as development. "
                             "The emitted glyph must occupy the only hole, so any different next glyph "
                             "lands on a reader. Re-freeze two holes before any new draw.",
        source="Pinned public 1400 and 11940 Gutenberg corpora. Use the last 75% of each "
               "normalized book. Use the 1279 P geometry and S3 edits. Reject collapsed openings.",
        inputs=[ls.pin(p) for p in (ls.BASE, ls.HISTORY, ls.CORPORA, ls.GEOMETRY, ls.CONTRACT, ladder.V2)],
        assets=builds,
        versions=versions,
        budgets={str(n): ls.scale_budget(n) for n in (7, 9, 11, 13, 19, 27, 33, 43, 83)},
        code=[ls.pin(p) for p in sorted((ls.ROOT / "scripts").glob("ls1748_*.py"))],
        a43_identity_compatibility="For n>=29, a remains 27. For n<29 counts are code "
                                    "tokens; source comparisons confound alphabet with deck size.",
        shuffle="Protect 185 background positions and every supplied token. Per message, use "
                "40 times the eligible count of seeded random two-site swaps, accepting only "
                "moves preserving the no-adjacent-repeat rule. Preserve per-message histograms.",
        grading="First submitted key, at least 1007/1027 correct coded tokens and exact legal "
                "independent forward, backward and decode replay on all nine messages. Every "
                "residual is certified by identical full ciphertext. Shuffle requires proved "
                "keylessness for a zero-letter commitment. Never run actual input.",
        exact=dict(rungs=ls.COUNT_RUNGS, n=(7, 9, 11), cpu_s=counts.CPU_CAP,
                   awake_s=counts.AWAKE_CAP, distinct_limit=counts.TEXT_CAP,
                   rule="Every legal named reset and every legal row is free except identity "
                        "for x=0. Count full nine-message compatible keys, deduplicate complete "
                        "texts as bytes, and score trigram mean log2 probability on flattened text. "
                        "Train on the first sixth of the normalized English book with add-0.5. "
                        "Freeze the floor at the fifth percentile of 1027-token nonoverlapping "
                        "chunks from the next twelfth, minus 0.25 bits per token.",
                   thresholds={str(n): counts.score_model(ls.alphabet(n))[1:] for n in (7, 9, 11)}),
        ladder=dict(rungs=ls.RUNGS, sizes=(13, 19, 27), optional=33,
                    pilot="One separate opened EN 13-card plant must qualify at 600.",
                    panel="Fresh opened EN and FI at each size, first qualified rung per plant. "
                          "Proof uses a matched shuffle of the plant at the size's lowest successful "
                          "rung, breaking ties in the fixed EN/FI order."),
        fits="Compare affine fits against n and uniform legal key bits/9. Use first crossing "
             "intervals and right-censor failures above 600. Restrict to the panel family, "
             "marking opened/sealed. Give descriptive endpoint sensitivity; exclude held-out 83 "
             "from extrapolation and report its known result separately.",
        run_seed="First 8 bytes of SHA-256('LADDERSCALE1748/' + label), big-endian",
        stage_awake_caps=dict(stage0=1200, stage1=1800, stage2=6300, stage3=1200),
    )
    path = ls.OUT / "FREEZE.json"
    if not path.exists():
        ls.write(path, protocol)
    else:
        assert ls.read(path) == protocol, "Frozen protocol drift"
    probe = ladder.launch("guard", ("guard",), "guard", 10, end)
    known = {}
    for n in (13, 19, 27, 43):
        tag = f"two-hole-known-{n}"
        full, key, draw = ls.plant(n, "en", tag, ls.seed_for(tag))
        data = ls.masked(full, 600)
        packet = ls.TMP / f"{tag}.packet.json"
        ls.write(packet, data)
        pair, timing = ladder.make_root(packet, "en", tag, end, key)
        known[str(n)] = dict(replay=ls.replay(data, key), supplied=600, draw=draw,
                             floor_sites=data["sites"], root_cpu_s=timing["cpu_seconds"],
                             root=ls.pin(pair[1]))
    # Exercise the zero-input normalization before the fresh Stage 2 cases.
    data = ls.masked(full, 0)
    packet = ls.TMP / "two-hole-known-zero-43.packet.json"
    ls.write(packet, data)
    pair, _ = ladder.make_root(packet, "en", "two-hole-known-zero-43", end, key)
    dest = ls.TMP / "two-hole-known-zero-43.start.json"
    check = ladder.launch("start", ("start", *pair, ls.BASE, dest, 7),
                          "two-hole-known-zero-43-start", 25, end)
    assert not check["watchdog"] and ls.read(dest)["prefix_hits"] == 0
    count_checks = counts.controls()
    exact = ls.ROOT / "results/deferrow43_1747_20261124/EXACTNESS.json"
    old = ls.read(exact)
    assert (old["status"], old["trials"], old["complete_tuple_trials"]) == ("PASS", 60, 367630)
    ls.record("STAGE0", status="PASS", known_keys=known,
              zero_prefix_start=ls.pin(dest), complete_count_controls=count_checks,
              archived_exactness=ls.pin(exact), freeze=ls.pin(path), guard_return=probe["returncode"])


def main(mode):
    ls.setup()
    if mode == "stage0":
        stage0(ls.stage(0, 1200))
    elif mode == "stage1":
        assert ls.read(ls.OUT / "STAGE0.json")["status"] == "PASS"
        counts.run(ls.stage(1, 1800))
    elif mode == "stage2":
        assert ls.read(ls.OUT / "STAGE1.json") is not None
        # Carry unused preparation/count time into the required opened ladder.
        start = ls.read(ls.OUT / "START.json")
        used = ls.awake()-start["start_awake"]
        borrowed = max(0, min(800, 3000-used))
        ladder.run(ls.stage(2, 6300+borrowed))
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main(sys.argv[1])
