import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROOT_CERT = ROOT / "results" / "lzw_pair_root_v1" / "ACTUAL_RESULT.json"
STARTED = Path(__file__).resolve().parent / "STARTED.json"
OUT = Path(__file__).resolve().parent / "DESIGN_RESULT.json"


def intervals_for_pairs(sequence):
    occurrences = {}
    for i in range(len(sequence) - 1):
        occurrences.setdefault((sequence[i], sequence[i + 1]), []).append(i)
    intervals = []
    for starts in occurrences.values():
        for a in range(len(starts)):
            for b in range(a + 1, len(starts)):
                i, j = starts[a], starts[b]
                intervals.append((i + 1, j + 1))
    return sorted(set(intervals))


def hits_all(intervals, boundaries):
    return all(any(left <= b <= right for b in boundaries) for left, right in intervals)


def greedy_interval_hitting(intervals):
    chosen = []
    for left, right in sorted(intervals, key=lambda x: (x[1], x[0])):
        if not any(left <= b <= right for b in chosen):
            chosen.append(right)
    return chosen


def direct_segmentation_has_unique_pairs(sequence, boundaries):
    cuts = [0] + sorted(boundaries) + [len(sequence)]
    for start, end in zip(cuts, cuts[1:]):
        seen = set()
        for i in range(start, end - 1):
            pair = (sequence[i], sequence[i + 1])
            if pair in seen:
                return False
            seen.add(pair)
    return True


def exhaustive_minimum(sequence):
    n = len(sequence)
    best = n
    valid_masks = 0
    for mask in range(1 << max(0, n - 1)):
        boundaries = {b for b in range(1, n) if mask & (1 << (b - 1))}
        direct = direct_segmentation_has_unique_pairs(sequence, boundaries)
        interval = hits_all(intervals_for_pairs(sequence), boundaries)
        assert direct == interval, (sequence, boundaries, direct, interval)
        valid_masks += 1
        if direct:
            best = min(best, len(boundaries))
    return best, valid_masks


def min_pair_resets(intervals):
    return len(greedy_interval_hitting(intervals)), greedy_interval_hitting(intervals)


def extract_bodies_only(path):
    # Unbuffered byte reads stop exactly at the end of the first `bodies` array;
    # no other top-level result field is read or parsed.
    with path.open("rb", buffering=0) as f:
        first = f.read(1)
        if first != b"{":
            raise ValueError("root result is not a JSON object")
        while True:
            c = f.read(1)
            if not c:
                raise ValueError("missing top-level field")
            if c in b" \t\r\n,":
                continue
            if c != b'"':
                raise ValueError("unexpected top-level structure before bodies")
            key = bytearray(c)
            while True:
                c = f.read(1)
                if not c:
                    raise ValueError("truncated top-level key")
                key.extend(c)
                if c == b'"':
                    break
            if bytes(key) != b'"bodies"':
                raise ValueError("bodies is not the first top-level field; refusing to read any other field")
            while True:
                c = f.read(1)
                if not c:
                    raise ValueError("truncated bodies key")
                if c == b":":
                    break
            while True:
                c = f.read(1)
                if not c:
                    raise ValueError("truncated before bodies array")
                if c not in b" \t\r\n":
                    break
            if c != b"[":
                raise ValueError("bodies is not an array")
            raw = bytearray(c)
            depth = 1
            in_string = False
            escaped = False
            while depth:
                c = f.read(1)
                if not c:
                    raise ValueError("truncated bodies array")
                raw.extend(c)
                if in_string:
                    if escaped:
                        escaped = False
                    elif c == b"\\":
                        escaped = True
                    elif c == b'"':
                        in_string = False
                elif c == b'"':
                    in_string = True
                elif c == b"[":
                    depth += 1
                elif c == b"]":
                    depth -= 1
            rows = json.loads(raw.decode("ascii"))
            return rows


def cert_intervals(rows):
    summary = {}
    for row in rows:
        name = row["body"]
        for direction in ("forward", "reverse"):
            conflicts = []
            for witness in row[direction]:
                starts = sorted(witness["positions"])
                for a in range(len(starts)):
                    for b in range(a + 1, len(starts)):
                        i, j = starts[a], starts[b]
                        conflicts.append((i + 1, j + 1))
            conflicts = sorted(set(conflicts))
            count, chosen = min_pair_resets(conflicts)
            summary.setdefault(direction, {})[name] = {
                "repeated_pair_types": len(row[direction]),
                "conflict_intervals": [list(x) for x in conflicts],
                "minimum_internal_reset_count": count,
                "one_minimum_boundary_set": chosen,
            }
    return summary


def periodic_analysis(summary, direction, period_limit):
    names = sorted(summary[direction])
    by_period = []
    for period in range(1, period_limit + 1):
        common = []
        for phase in range(period):
            okay = True
            total = 0
            for name in names:
                n = summary["_lengths"][name]
                boundaries = {b for b in range(1, n) if b % period == phase}
                if not hits_all([tuple(x) for x in summary[direction][name]["conflict_intervals"]], boundaries):
                    okay = False
                    break
                total += len(boundaries)
            if okay:
                common.append({"phase": phase, "total_internal_resets": total})
        body_specific = []
        total = 0
        all_bodies = True
        for name in names:
            n = summary["_lengths"][name]
            intervals = [tuple(x) for x in summary[direction][name]["conflict_intervals"]]
            candidates = []
            for phase in range(period):
                boundaries = {b for b in range(1, n) if b % period == phase}
                if hits_all(intervals, boundaries):
                    candidates.append((len(boundaries), phase))
            if not candidates:
                all_bodies = False
                break
            resets, phase = min(candidates)
            total += resets
            body_specific.append({"body": name, "phase": phase, "internal_resets": resets})
        by_period.append({
            "period": period,
            "common_phase_options": common,
            "body_specific_phase_option": ({"total_internal_resets": total, "bodies": body_specific} if all_bodies else None)
        })
    common_feasible = [x for x in by_period if x["common_phase_options"]]
    independent_feasible = [x for x in by_period if x["body_specific_phase_option"] is not None]
    return {
        "common_phase_minimum_period": min((x["period"] for x in common_feasible), default=None),
        "body_specific_phase_minimum_period": min((x["period"] for x in independent_feasible), default=None),
        "period_summaries": by_period,
    }


def synthetic_controls():
    sequence_count = 0
    segmentation_count = 0
    max_length = 7
    alphabet = (0, 1)
    for n in range(1, max_length + 1):
        for seq in itertools.product(alphabet, repeat=n):
            sequence = list(seq)
            intervals = intervals_for_pairs(sequence)
            greedy = greedy_interval_hitting(intervals)
            brute_min, checked = exhaustive_minimum(sequence)
            assert len(greedy) == brute_min, (sequence, intervals, greedy, brute_min)
            sequence_count += 1
            segmentation_count += checked
    example = [0, 1, 0, 1]
    example_intervals = intervals_for_pairs(example)
    allowed = []
    for b in range(1, len(example)):
        if direct_segmentation_has_unique_pairs(example, {b}):
            allowed.append(b)
    assert example_intervals == [(1, 3)]
    assert allowed == [1, 2, 3]
    return {
        "alphabet": list(alphabet),
        "max_length": max_length,
        "sequence_count": sequence_count,
        "segmentation_subsets_checked": segmentation_count,
        "all_interval_and_direct_segmentations_agreed": True,
        "all_greedy_minima_matched_exhaustive_minima": True,
        "crossing_pair_example": {
            "sequence": example,
            "repeated_pair_interval": [1, 3],
            "single_boundary_choices_that_break_or_separate_occurrences": allowed,
        },
    }


started = json.loads(STARTED.read_text(encoding="utf-8"))
for filename, field in (("design.py", "source_sha256"), ("MENU.json", "menu_sha256")):
    got = hashlib.sha256((Path(__file__).resolve().parent / filename).read_bytes()).hexdigest()
    if got != started[field]:
        raise SystemExit(f"Pinned {filename} hash mismatch")
controls = synthetic_controls()
rows = extract_bodies_only(ROOT_CERT)
lengths = {row["body"]: row["length"] for row in rows}
summary = cert_intervals(rows)
for direction in ("forward", "reverse"):
    summary["_lengths"] = lengths
    summary[direction + "_periodic"] = periodic_analysis(summary, direction, max(lengths.values()))
summary.pop("_lengths", None)
result = {
    "protocol": "lzw_reset_design_v1",
    "root_certificate_path": "results/lzw_pair_root_v1/ACTUAL_RESULT.json",
    "root_certificate_fields_read": "first top-level bodies array only; body/forward/reverse/pair/positions fields",
    "synthetic_controls": controls,
    "body_direction_pair_reset_analysis": summary,
    "scope": "Repeated-pair necessary condition only; reset schedules that hit all intervals may still fail other canonical LZW requirements.",
}
with OUT.open("x", encoding="utf-8", newline="\n") as f:
    json.dump(result, f, indent=2, sort_keys=True)
    f.write("\n")
print(json.dumps({
    "sequences": controls["sequence_count"],
    "segmentation_subsets": controls["segmentation_subsets_checked"],
    "forward_minimum_reset_sum": {d: sum(x["minimum_internal_reset_count"] for x in summary["forward"][d].values()) for d in summary["forward"]},
    "reverse_minimum_reset_sum": {d: sum(x["minimum_internal_reset_count"] for x in summary["reverse"][d].values()) for d in summary["reverse"]},
    "output": "results/lzw_reset_design_v1/DESIGN_RESULT.json"
}, sort_keys=True))
