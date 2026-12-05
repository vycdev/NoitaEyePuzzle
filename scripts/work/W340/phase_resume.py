"""Complete a capped omission with a separately verified reverse phase prefix."""

import argparse
import gzip
import hashlib
import itertools
import json
import subprocess
import time

import copies
import phases
import robust
import trial

REVERSE_CAP = 30


def small_prefix_checks():
    total = 0
    for n in range(2, 11):
        for mask in range(1 << n):
            for cut in range(n + 1):
                covered = {p for p in range(n) if mask & (1 << p)}
                last = None
                for i in range(cut):
                    if i not in covered:
                        covered.update((i, (3 * i + 1) % n))
                        last = i
                if last is not None:
                    assert set(range(last + 1)) <= covered
                    mapped = {n - 1 - k for k in covered}
                    assert set(range(n - 1 - last, n)) <= mapped
                total += 1
    for base in (2, 3, 5):
        for bodies in range(2, 5):
            order = tuple(itertools.product(range(base), repeat=bodies))
            reverse = itertools.product(range(base - 1, -1, -1), repeat=bodies)
            assert tuple(reverse) == tuple(reversed(order))
    return total


def final_prefix(info):
    stored = info.get("compressed_proof")
    original = info["proof_file"]
    if (trial.ROOT / original["path"]).is_file():
        stored = None
    path = trial.ROOT / (stored if stored else original)["path"]
    digest = hashlib.sha256()
    size = 0
    with (gzip.open(path, "rb") if stored else path.open("rb")) as file:
        final = None
        last_c = None
        for line in file:
            digest.update(line)
            size += len(line)
            if line.startswith(b"C "):
                assert final is None
                last_c = int(line.split(maxsplit=2)[1])
            else:
                assert final is None and line.startswith(b"D ")
                final = list(map(int, line.split()[1:]))
    assert digest.hexdigest() == original["sha256"] and size == original["bytes"]
    assert final == [info[key] for key in ("pair_attempts", "full_attempts", "verified",
                                           "tested_unproved", "unexamined")]
    assert info["status"] == "PASS"
    if info["tested_unproved"]:
        return None
    if info["verified"] == info["candidate_count"]:
        return info["candidate_count"] - 1
    if info["full_attempts"] and last_c is not None:
        return last_c
    return None


def reverse_search(raw, layouts, chart, edges, label, route):
    phases.WORK.mkdir(exist_ok=True)
    names, source, physical = phases.input_files(raw, layouts, chart, edges, label, route, 1, range(29, -1, -1))
    log = phases.WORK / f"{label}.proofs"
    began = time.perf_counter()
    with source.open(encoding="ascii") as content, log.open("w", encoding="ascii") as out:
        subprocess.run([trial.BULK / "phase_search", str(REVERSE_CAP)], stdin=content, stdout=out,
                       check=True, timeout=REVERSE_CAP + 10)
    solver_seconds = time.perf_counter() - began
    with physical.open(encoding="ascii") as content:
        verdict = subprocess.run([trial.BULK / "phase_replay", log, str(phases.REPLAY_SECONDS)], stdin=content,
                                 capture_output=True, text=True, timeout=phases.REPLAY_SECONDS + 10, check=True)
    status, *fields = verdict.stdout.split()
    receipt = {"candidate_count": 30 ** len(names), "status": status, "proof_file": trial.pin(log),
               "solver_wall_seconds": solver_seconds, "wall_seconds": time.perf_counter() - began}
    if status == "PASS":
        receipt.update(zip(("pair_attempts", "full_attempts", "verified", "tested_unproved",
                            "unexamined", "checked_blocks"), map(int, fields)))
    else:
        assert status == "CAP"
        receipt.update(zip(("verified", "checked_blocks"), map(int, fields)))
    archive = robust.compress_proofs(receipt["proof_file"])
    if archive is not None:
        receipt["compressed_proof"] = archive
    return receipt


def main(scope):
    began = time.perf_counter()
    check_count = small_prefix_checks()
    prior = trial.RESULTS / f"robust_{scope}.json"
    data = json.loads(prior.read_text(encoding="utf-8"))
    raw, layouts, chart = trial.read_eye()
    windows, _ = copies.atlas_windows()
    records = []
    for row in data["cases"]:
        if row["group"] != copies.GROUPS[1] or row["status"] != "PASS":
            continue
        if not row["unexamined"] or row["tested_unproved"]:
            continue
        window, route, count = row["window"], row["route"], row["candidate_count"]
        omitted = set(windows[window])
        remaining = tuple(edge for edge in windows[row["group"]] if edge not in omitted)
        first_end = final_prefix(row)
        assert first_end is not None and 0 <= first_end < count - 1
        label = f"reverse_order_{window}_{route}"
        reverse = reverse_search(raw, layouts, chart, remaining, label, route)
        reverse_end = final_prefix(reverse) if reverse["status"] == "PASS" else None
        suffix_start = count - 1 - reverse_end if reverse_end is not None else count
        record = {"label": label, "window": window, "route": route,
                  "forward_prefix_end_inclusive": first_end, "reverse_suffix_start_inclusive": suffix_start,
                  "residual_interval_upper_bound": max(0, suffix_start - first_end - 1), "forward": row,
                  "reverse": reverse}
        records.append(record)
        print(json.dumps({key: record[key] for key in ("label", "forward_prefix_end_inclusive",
                         "reverse_suffix_start_inclusive", "residual_interval_upper_bound")}), flush=True)
    report = {"tiny_prefix_cases": check_count, "cases": records, "utc": trial.utc(),
              "forward_receipts": trial.pin(prior), "wall_seconds": time.perf_counter() - began}
    destination = "phase_resume.json" if scope == "independent" else "phase_resume_influential.json"
    trial.save(trial.RESULTS / destination, report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scope", choices=("independent", "influential"))
    main(parser.parse_args().scope)
