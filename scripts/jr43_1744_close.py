"""Condense the pilot receipt and inventory owned JOINTROW evidence."""
from collections import Counter

import jr43_1744_runtime as rt


def compact_pilot():
    path = rt.OUT / "STAGE1.json"
    result = rt.read(path)
    totals = Counter()
    for case in result["cases"].values():
        attempts = case["rounds"]
        initial = attempts[0]["windows"]
        case["initial_windows"] = [
            {k: v for k, v in window.items() if k not in ("influence", "reset_pairs")}
            for window in initial
        ]
        for attempt in attempts:
            windows = attempt.pop("windows")
            if "focus" not in attempt:
                continue
            attempt["focus_window"] = windows[attempt["focus"]-1]
            counts = {}
            for kind in ("two_rows", "row_and_reset_swap"):
                families = [f for f in attempt["families"]
                            if (f["rows"][1] >= 0) == (kind == "two_rows")]
                counts[kind] = {k: sum(f[k] for f in families)
                                for k in ("pairs", "window", "prefix_floor_kept")}
                totals.update(counts[kind])
            del attempt["families"]
            attempt["pair_counts"] = counts
            totals.update({k: sum(row[k] for row in attempt["row_counts"].values())
                           for k in ("legal", "root", "incumbent_band", "prefix", "shortlist",
                                     "window_supported")})
    result["aggregate_counts"] = dict(totals)
    result["detail"] = rt.pin(rt.OUT / "STAGE1_SEAL.json")
    rt.write(path, result)
    return result


def inventory():
    files = sorted(p for p in rt.WORK.rglob("*") if p.is_file())
    before = sum(p.stat().st_size for p in files)
    excess = max(0, before - (1 << 30))
    remove = set()
    for path in sorted((p for p in files if p.suffix == ".npz"),
                       key=lambda p: (p.parent.name != "v0", p.name)):
        if excess <= 0:
            break
        remove.add(path)
        excess -= path.stat().st_size
    assert excess <= 0, "Only disposable local exhaustive scores may be removed"
    items = [rt.pin(path) | dict(kept=path not in remove) for path in files]
    manifest = dict(total_bytes=before, kept_bytes=sum(x["bytes"] for x in items if x["kept"]),
                    removed_bytes=sum(x["bytes"] for x in items if not x["kept"]), files=items,
                    regeneration="Use the named inputs in PILOT_RULE.json and the same guarded workers "
                                 "in jr43_1744_pilot.py score. The controller uses the original "
                                 "awake deadline. In a separate reproduction start a new clock. "
                                 "The native sources are jr43_1744_join.cpp and rs43_1742_rows.cpp, "
                                 "built with clang++ -O3 -std=c++17 and linked as dynamic libraries.")
    rt.write(rt.OUT / "SCRATCH_MANIFEST.json", manifest)
    for path in remove:
        path.unlink()
    return {k: v for k, v in manifest.items() if k.endswith("_bytes")}


def exact_reads(result):
    """Verify every candidate that traverses all supplied and hidden cells."""
    from c43_1735_inputs import read_answer
    from fm1577_common import decrypt
    from nj1606_common import replay
    from rs43_1742_pilot import cases
    from sc1409_replay_io import text_hash

    answers = cases()
    protocol = rt.read(rt.OUT / "PILOT_RULE.json")
    reads = {}
    for tag, case in result["cases"].items():
        if sum(case["after"]) != 1027:
            continue
        packet = rt.read(rt.at(protocol["cases"][tag]["packet"]))
        key = rt.read(rt.at(case["repaired_incumbent"]))
        key["plaintext"] = decrypt(packet["ciphertext"], key["q"], key["T"], packet["sites"])
        physical = replay(packet, key, "L1249")
        assert physical == dict(decoded=True, forward=True, reverse=True, letters=1027, messages=9)
        path = rt.RUNS / f"{tag}.verified-key.json"
        rt.write(path, {k: key[k] for k in ("q", "T", "plaintext")})
        reads[tag] = dict(physical=physical, key=rt.pin(path), text_sha256=text_hash(key["plaintext"]))
        if answers[tag][2]:
            with read_answer(answers[tag][2]) as answer:
                residuals = [[m, i] for m, (left, right) in enumerate(
                    zip(key["plaintext"], answer["plaintext"], strict=True), 1)
                    for i, (x, y) in enumerate(zip(left, right, strict=True)) if x != y]
            reads[tag].update(correct=1027-len(residuals), residual_positions=residuals,
                              certified_by_exact_replay=True)
    return reads


def close():
    rt.setup()
    assert rt.awake() < rt.ladder.hard_end()
    result = rt.read(rt.OUT / "STAGE1.json")
    assert result["status"] == "PILOT_GATE_FAILED"
    if "aggregate_counts" not in result:
        result = compact_pilot()
    seal = rt.read(rt.OUT / "STAGE1_SEAL.json")
    assert result["detail"] == rt.pin(rt.OUT / "STAGE1_SEAL.json")
    for entry in seal["scored"].values():
        rt.verify(entry["joint"])
        rt.verify(entry["rows"])
    timings = [rt.read(path) for path in sorted(rt.TMP.glob("*.timing.json"))]
    assert all(row["reaped"] and row["peak_sampled_threads"] <= 1 for row in timings)
    prior = rt.read(rt.WORK / "v0/m43-opened-en0-600.joint.json")
    row = prior["rounds"][0]
    assert row["status"] == "NO_COMPATIBLE_PAIR" and not row["families"]
    rt.checkpoint("FEASIBILITY", status="V0_REPLACED_BEFORE_RANK_COMPARISON",
                        revision="a3b63ebd8", revised=result["rule_revision"],
                        focus=row["focus"], blocked_at=row["blocked_at"], choices=0,
                        row_counts=row["row_counts"],
                        interrupted_rescan=next(timing for timing in timings
                                                 if timing["watchdog"] == "interrupted"))
    reads = exact_reads(result)
    scratch = inventory()
    return rt.checkpoint("CLOSEOUT", status="STOPPED_AT_FAILED_PILOT_GATE",
                         pilot=rt.pin(rt.OUT / "STAGE1.json"),
                         feasibility=rt.pin(rt.OUT / "FEASIBILITY.json"),
                         raw_scores=result["detail"],
                         scratch=rt.pin(rt.OUT / "SCRATCH_MANIFEST.json") | scratch,
                         workers=dict(reaped=len(timings),
                                      cpu_s=sum(row["cpu_seconds"] for row in timings),
                                      peak_rss_bytes=max(row["peak_rss_bytes"] for row in timings),
                                      peak_sampled_threads=max(row["peak_sampled_threads"] for row in timings)),
                         stage2="NOT_AUTHORIZED_BY_PILOT_GATE",
                         stage3="NOT_AUTHORIZED_BY_PILOT_GATE",
                         development_engines_run=0, held_out_draws=0, regression_runs=0,
                         pilot_exact_replays=reads, sealed_freeze_pushed=False, sealed_panel_run=False,
                         eye_inputs_read=0)


if __name__ == "__main__":
    close()
