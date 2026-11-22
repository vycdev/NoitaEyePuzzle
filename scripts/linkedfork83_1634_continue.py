"""Keep checking peers of a capped schedule within Step 1634's frozen limits."""

import argparse
from itertools import combinations
import os
import sys
import time

import linkedfork83_1634 as frozen


def minimum(n, left, right, limit=frozen.CHANGE_LIMIT):
    """A cap only blocks a greater minimum, since a peer can establish this one."""
    step = frozen.previous
    scores = step.intervals(left, right)
    width = limit / 2
    baseline = step.minimum(scores, len(left), width)["minimum"]
    layers = []
    exclusions = []
    caps = []
    for cost in range(1, len(left) + 1):
        layer = dict(cost=cost, baseline_excluded=0, linked_excluded=0, unresolved=0)
        for later in combinations(range(1, len(left)), cost - 1):
            frozen.check_clock()
            schedule = (0, *later)
            allowed = all(row["allowed"] for row in step.truth_runs(scores, len(left), schedule, width))
            assert allowed == frozen.independent_baseline(left, right, schedule, limit)
            if not allowed:
                layer["baseline_excluded"] += 1
                continue
            assert cost >= baseline
            try:
                completion, proof = frozen.link_schedule(n, left, right, schedule, limit)
            except frozen.Unresolved as exc:
                frozen.check_clock()
                layer["unresolved"] += 1
                caps.append(dict(schedule=schedule, reason=str(exc)))
                continue
            if proof is not None:
                exclusions.append(dict(schedule=schedule, **proof))
                layer["linked_excluded"] += 1
                continue
            return dict(baseline=baseline, linked=cost, increase=cost - baseline, schedule=schedule,
                        completion=completion, checked_layers=[*layers, layer], exclusions=exclusions,
                        capped_schedules=caps)
        if layer["unresolved"]:
            raise frozen.Unresolved(f"Minimum unresolved at cardinality {cost}: {caps}")
        layers.append(layer)
    raise AssertionError("The all-unequal schedule always survives")


def packet(words, reset, seed, arm):
    """Score every window possible, retaining any unresolved window explicitly."""
    step = frozen.previous
    width = 4 if arm == "W4" else None
    key, attempts = step.moves(arm, seed)
    glyphs = step.encode(words, reset, key, step.READERS)
    step.geometry(glyphs, True)
    paths = step.physical_replay(words, glyphs, reset, key, step.READERS, width)
    windows = []
    for i, j, fork in step.REPRESENTATIVES:
        frozen.check_clock()
        left, right, diffs, peak = frozen.physical_truth([words[i], words[j]], [glyphs[i], glyphs[j]],
                                                       [paths[i], paths[j]], fork,
                                                       None if width is None else 2 * width)
        if width is not None:
            # physical_truth checks a complete retained-map witness for this schedule.
            try:
                completion, _ = frozen.link_schedule(step.N, left, right, diffs, frozen.CHANGE_LIMIT)
                assert completion is not None
            except frozen.Unresolved:
                frozen.check_clock()
        evidence = dict(diffs=diffs, max_physical_change=peak)
        try:
            result = minimum(step.N, left, right)
        except frozen.Unresolved as exc:
            frozen.check_clock()
            scores = step.intervals(left, right)
            baseline = step.minimum(scores, len(left), 4)["minimum"]
            windows.append(dict(**evidence, baseline=baseline, unresolved=str(exc)))
            continue
        if width is not None:
            assert result["linked"] <= len(diffs)
        signature = step.digest(result.pop("completion"))
        windows.append(dict(**evidence, **result, completion_sha256=signature))
    complete = all("linked" in window for window in windows)
    return dict(windows=windows, score=sum(w["increase"] for w in windows) if complete else None,
                key_sha256=step.digest(key), glyphs_sha256=step.digest(glyphs),
                maximum_row_draws=attempts, emissions=sum(map(len, words)),
                uncapped_truth_survivors=len(windows), linked_truth_survivors=len(windows) if width else None)


def panel(stage):
    step = frozen.previous
    base, count, span_offset, required = frozen.STAGES[stage]
    languages = {}
    for lang_index, (language, sources) in enumerate(step.BOOKS.items()):
        books = [step.read_book(source) for source in sources]
        cases = []
        for index in range(count):
            frozen.check_clock()
            seed = base + 1000 * lang_index + index
            span = span_offset + index // 2
            book, prose = books[index % 2]
            words, reset, offsets = step.material(prose, seed, span)
            w4 = packet(words, reset, seed, "W4")
            free = packet(words, reset, seed, "FREE")
            assert [window["diffs"] for window in w4["windows"]] == [window["diffs"] for window in free["windows"]]
            paired = None if None in (w4["score"], free["score"]) else free["score"] - w4["score"]
            cases.append(dict(book=book, seed=seed, span=span, root_offsets=offsets,
                              text_sha256=step.digest(words), reset_sha256=step.digest(reset),
                              W4=w4, FREE=free, paired_difference=paired))
        ranges = {}
        for arm in ("W4", "FREE"):
            scores = [case[arm]["score"] for case in cases if case[arm]["score"] is not None]
            ranges[arm] = [min(scores), max(scores)] if scores else None
        scored = [c["paired_difference"] for c in cases if c["paired_difference"] is not None]
        languages[language] = dict(cases=cases, ranges=ranges, wins=sum(score > 0 for score in scored),
                                   scored_pairs=len(scored), required=required)
    complete = all(entry["scored_pairs"] == count for entry in languages.values())
    return dict(phase=stage, languages=languages, complete_scores=complete,
                gate=complete and all(entry["wins"] >= entry["required"] for entry in languages.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*frozen.STAGES, "public"))
    stage = parser.parse_args().stage
    label = stage.upper()
    pins = frozen.read("FREEZE")["data"]
    for item in pins["pins"]:
        assert frozen.previous.pin(frozen.ROOT / item["path"]) == item
    assert pins["python"] == sys.version and pins["pysat"] == frozen.pysat.__version__
    start = frozen.read("START")
    earlier = ["INITIAL_PRECHECK", "PRECHECK", "PILOT_INITIAL"]
    for gate in ("PILOT", "CONFIRMATION")[:("PILOT", "CONFIRMATION", "PUBLIC").index(label)]:
        assert frozen.read(gate)["data"]["gate"]
        earlier.append(gate)
    assert frozen.read("PRECHECK")["status"] == "complete"
    spent = sum(frozen.read(receipt)["elapsed_awake_seconds"] for receipt in earlier)
    remaining = start["research_solve_replay_awake_seconds"] - spent
    frozen.DEADLINE = min(frozen.uptime() + remaining,
                          start["conservative_start_uptime_raw"] + start["hard_awake_seconds"] - frozen.CLOSEOUT_RESERVE)
    frozen.check_clock()
    before = frozen.clock()
    frozen.write(label + "_START", before)
    wall_start = frozen.uptime()
    cpu_start = time.process_time()
    status = "complete"
    try:
        if stage == "public":
            frozen.minimum = minimum
            data = frozen.public()
        else:
            data = panel(stage)
        frozen.check_clock()
        payload = dict(data=data)
        if not data.get("complete_scores", True):
            status = "unresolved"
    except frozen.Unresolved as exc:
        status, payload = "unresolved", dict(reason=str(exc))
    except Exception as exc:
        status, payload = "failed", dict(reason=repr(exc))
        raise
    finally:
        elapsed = frozen.uptime() - wall_start
        cpu = time.process_time() - cpu_start
        frozen.write(label, dict(status=status, before=before, after=frozen.clock(),
                                 elapsed_awake_seconds=round(elapsed, 6), worker_cpu_seconds=round(cpu, 6),
                                 continuation=frozen.previous.pin(frozen.ROOT / "scripts/linkedfork83_1634_continue.py"),
                                 **payload))
        print(f"{label} {status} in {elapsed:.3f} awake seconds, {cpu:.3f} CPU seconds", flush=True)
    return int(status != "complete")


if __name__ == "__main__":
    os.environ.setdefault("TMPDIR", str(frozen.OUT / "generated"))
    sys.exit(main())
