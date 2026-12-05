"""Audit glyph dependence of the frozen W004/W170/W222/W279 literal adapters."""

import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

from adapters import ADAPTERS, ALPHABET, ROOT, decode, encode, menu, offered_menu
from reference import PINS, RANK, SIZE, Trace, changed_positions, geometry, physical_check, pin_index


SEED = 20261204326
ARMS = ("W004", "W170", "W222", "W279", "W279-row")
NAMES = ("S1", "S2")
PALETTE = ALPHABET[:30]
OUTPUT = ROOT / "results/work/W326"
BULK = ROOT / "generated/work_W326/scratch"
NOTE = ROOT / "notes/work/WORK_W326.md"
SOURCE = (
    "THE WATCHMAN SET A LANTERN ON THE STEP AND WAITED FOR THE BOAT. "
    "THE LAST PASSENGER HANDED HIM A PARCEL TIED WITH BLUE STRING. "
    "HE WROTE THE TIME IN HIS BOOK AND HELPED THE CREW CLOSE THE GATE. ",
    "VAHTI ASETTI LYHDYN PORTAALLE JA JÄI ODOTTAMAAN VENETTÄ. "
    "VIIMEINEN MATKUSTAJA OJENSI HÄNELLE SINISELLÄ NARULLA SIDOTUN PAKETIN. "
    "HÄN MERKITSI AJAN KIRJAAN JA AUTTOI MIEHISTÖÄ SULKEMAAN PORTIN. ",
)


def write_json(path, data):
    blob = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)
    return {"bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest()}


def fixtures(arm):
    rng = random.Random(SEED + ARMS.index(arm.split("-")[0]) if not arm.endswith("-row") else SEED + 3)
    for packet in range(12):
        chart = tuple(sorted(rng.sample([g for g in range(125) if g != 66], 82) + [66]))
        panels = []
        for leg, length in enumerate((314 + packet, 326 + packet)):
            geom = geometry(length, packet, leg)
            frame = (99 + 17 * packet + 31 * leg) % 125
            if frame == 66:
                frame = 67
            length -= int(arm == "W004")
            prose = SOURCE[leg]
            start = rng.randrange(len(prose))
            original = (prose * 4)[start:start + length]
            cover = rng.sample(list(chart), SIZE)
            panels.append((geom, frame, original, cover))
        yield chart, panels


def admissible(raw, chart, arm):
    assert len(raw) >= 3 and all(value in range(125) for value in raw)
    body = raw[1:]
    return (body[0] == 66 and (arm != "W004" or raw[0] != 66)
            and all(glyph in chart for glyph in body)
            and all(a != b for a, b in zip(body, body[1:])))


def fixture_raw(arm, geom, setting, chart, frame, plain, cover):
    raw = encode(arm, geom, setting, chart, plain, frame)
    raw[1] = 66
    raw[-SIZE:] = cover
    for i in range(2, len(raw)):
        if raw[i] == raw[i - 1]:
            if i == len(raw) - SIZE:
                raw[i:] = raw[i + 1:] + raw[i:i + 1]
            else:
                raw[i] = next(g for g in chart if g not in raw[i - 1:i + 2])
    assert admissible(raw, chart, arm)
    assert set(raw[1:]) == set(chart)
    trace = Trace(arm, geom, setting, chart, frame)
    text = trace.decode(raw)
    assert encode(arm, geom, setting, chart, text, frame) == raw
    assert decode(arm, geom, setting, chart, raw) == text
    physical_check(raw, geom)
    return raw, text, trace


def registers(raws):
    # Synthetic singleton registrations, including two multiply listed edges.
    # Only the endpoints are fixed. The validated literal flag is a raw comparison.
    a, b = raws
    pairs = [(5 + k * 7, 5 + k * 7 + k % 5) for k in range(30)]
    pairs.extend((pairs[0], pairs[1]))
    rows = {f"P{i + 1:02}": (("S1", left), ("S2", right), 1, 1, int(a[left + 1] == b[right + 1]))
            for i, (left, right) in enumerate(pairs)}
    ADAPTERS["W170"].trial.verify_atlas(rows, {"S1": a[1:], "S2": b[1:]})
    return rows


def ordinary(text, arm):
    palette = ALPHABET[:29] if arm == "W170" else PALETTE
    return sum(c in palette for c in text)


def reference_fields(arm, texts, raws, setting, report_registers):
    if arm == "W004":
        return None
    if arm == "W170":
        origin, assignment, _ = setting
        by_row = {}
        edges = {}
        for label, (left, right, length, _, _) in report_registers.items():
            assert length == 1
            endpoints = (left, right)
            a, b = left[1], right[1]
            same_pin = (PINS[pin_index(a, raws[0][0], origin)] ==
                        PINS[pin_index(b, raws[1][0], origin)])
            equal = texts[0][a] == texts[1][b]
            edges[endpoints] = same_pin, equal
            by_row[label] = {"equal_pin": int(same_pin), "equal_pin_matches": int(same_pin and equal),
                             "different_pin_matches": int(not same_pin and equal),
                             "repeated_arrow_occurrences": 0}
        same_eq = sum(same and eq for same, eq in edges.values())
        diff_eq = sum(not same and eq for same, eq in edges.values())
        return {"ordinary_letters": sum(ordinary(text, arm) for text in texts),
                "atlas": {"unique_edges": len(edges), "equal_pin_edges": sum(same for same, _ in edges.values()),
                          "equal_pin_matches": same_eq, "different_pin_matches": diff_eq,
                          "listed_matches": sum(row["equal_pin_matches"] + row["different_pin_matches"]
                                                for row in by_row.values()),
                          "matches": same_eq + diff_eq, "by_row": by_row}}
    counts = [ordinary(text, arm) for text in texts]
    if arm == "W222":
        longest = 0
        for text in texts:
            run = 0
            for char in text:
                run = run + 1 if char in PALETTE else 0
                longest = max(longest, run)
        return {"ordinary": sum(counts), "ordinary_by_body": counts, "longest_ordinary_run": longest}
    fields = {"palette": sum(counts)}
    if arm.endswith("-row"):
        fields["palette_by_body"] = dict(zip(NAMES, counts))
    return fields


def check_offered(arm, panels, chart, raws, labels, expected_setting=None, expected_texts=None):
    rows = offered_menu(arm, [p[0] for p in panels], chart, raws, labels)
    for setting, (texts, fields) in zip(menu(arm), rows):
        assert tuple(decode(arm, p[0], setting, chart, raw)
                     for p, raw in zip(panels, raws)) == texts
        assert reference_fields(arm, texts, raws, setting, labels) == fields
        if setting == expected_setting:
            assert texts == expected_texts
    return rows


def stub_report(arm, panels, chart, setting):
    """Complete deliberately false readout, with no received glyph argument."""
    setting_name = " ".join(str(entry).upper() for entry in setting).replace("_", " ")
    statement = ("THE SUPPLIED SETTING IS " + setting_name + ". "
                 "THE KEEPER CARRIES THE LANTERN HOME BEFORE THE RAIN.")
    texts = tuple(statement.ljust(len(panel[0].row_ids) - int(arm == "W004"))
                  for panel in panels)
    proxy = [encode(arm, p[0], setting, chart, text, p[1]) for p, text in zip(panels, texts)]
    source = ADAPTERS[arm.split("-")[0]]
    if arm == "W004":
        fields = None
    elif arm == "W170":
        atlas = source.trial.arrow_counts(
            registers(proxy), dict(zip(NAMES, (raw[1:] for raw in proxy))),
            dict(zip(NAMES, (raw[0] for raw in proxy))), dict(zip(NAMES, texts)),
            setting, chart, True)
        fields = {"ordinary_letters": sum(ordinary(text, arm) for text in texts), "atlas": atlas}
    elif arm == "W222":
        fields = source.trial.metrics(texts)
    elif arm == "W279":
        fields = {"palette": source.trial.density(dict(zip(NAMES, texts)))}
    else:
        fields = reference_fields(arm, texts, proxy, setting, {})
    return {"texts": texts, "fields": fields, "claimed_admissible": True, "claimed_replay": True}, proxy


def present_stub(report, _received):
    return report


def role_tags(arm, geom, trace, raw_index, before, after):
    body_pos = raw_index - 1
    pos = raw_index - trace.offset
    tags = {"first_mutable" if raw_index == 2 else "payload"}
    if body_pos > 0 and geom.row_ids[body_pos] != geom.row_ids[body_pos - 1]:
        tags.add("after_row_seam")
    if body_pos == len(geom.row_ids) - 1 or geom.row_ids[body_pos] != geom.row_ids[body_pos + 1]:
        tags.add("before_row_seam_or_end")
    if arm == "W004":
        _, schedule = trace.setting
        clock = max(0, pos - 1) if schedule == "late" else pos
        if schedule == "late" and pos == 1:
            tags.add("late_duplicate_clock")
        if schedule != "unbroken":
            if clock % 27 in (1, 5, 7, 15, 20):
                tags.add("clock_group_join")
            if clock and clock % 27 == 0:
                tags.add("clock_cycle_join")
    elif arm == "W170":
        origin, assignment, _ = trace.setting
        phase = pin_index(pos, before[0], origin)
        tags.add(f"selected_chart_{int(PINS[phase]) ^ assignment}")
        if phase in (0, 29):
            tags.add("pin_wrap")
        if pos in (82, 83):
            tags.add("wheel_wrap")
    elif arm == "W222":
        assert trace.scalars is not None
        if pos in geom.singletons:
            tags.add("singleton")
        elif trace.scalars[pos][0] != pos:
            tags.add("exchanged_pair_endpoint")
        else:
            tags.add("unmoved_pair_endpoint")
    else:
        start, stop = trace.block_at[pos]
        k = stop - start
        sign_place = pos - start if trace.endian == "little" else stop - 1 - pos
        tags.add(f"length_{k}_significance_{sign_place}")
        if geom.row_ids[start] != geom.row_ids[stop - 1]:
            tags.add("block_crosses_row_seam")
        if sum(a != b for a, b in zip(*after)) > 1:
            tags.add("propagated_carry_or_borrow")
    return tags


def legal_replacements(raw, index, chart, rank):
    value = rank[raw[index]]
    excluded = {raw[index - 1], raw[index + 1] if index + 1 < len(raw) else None}
    for increment in range(1, SIZE):
        candidate = chart[(value + increment) % SIZE]
        if candidate not in excluded:
            yield candidate


def substitution(raw, index, replacement):
    variant = raw.copy()
    variant[index] = replacement
    return variant


def compare_mutation(arm, geom, setting, chart, raw, original, trace, index, candidate, tables):
    altered = substitution(raw, index, candidate)
    start, before, after = trace.mutation(raw, original, index, candidate)
    assert before != after
    expect = original[:start] + after + original[start + len(before):]
    actual = decode(arm, geom, setting, chart, altered, tables)
    assert actual == expect
    changed = [start + i for i in changed_positions(before, after)]
    return altered, actual, changed, (before, after)


def record_witness(arm, geom, setting, chart, raw, altered, original, actual, changed, index):
    assert encode(arm, geom, setting, chart, actual, altered[0]) == altered
    physical_check(altered, geom)
    return {"raw_indices": [index], "raw_before": [raw[index]], "raw_after": [altered[index]],
            "output_indices": changed, "output_before": "".join(original[i] for i in changed),
            "output_after": "".join(actual[i] for i in changed),
            "ordinary_delta": ordinary(actual, arm) - ordinary(original, arm)}


def inverse_key_check(arm, p, chart, setting, raws, texts):
    # The next declaration is a wrong setting whenever it changes the plaintext.
    # Zero-mask reset aliases are accounted for separately.
    wrong_settings = [s for s in menu(arm) if s != setting]
    for wrong in wrong_settings:
        candidates = [decode(arm, panel[0], wrong, chart, raw) for panel, raw in zip(p, raws)]
        if tuple(candidates) != texts:
            for panel, raw, candidate in zip(p, raws, candidates):
                assert encode(arm, panel[0], wrong, chart, candidate, raw[0]) == raw
            return wrong
    raise AssertionError(("no inequivalent wrong setting", arm, setting))


def compensation(arm, geom, setting, chart, raw, text, trace, tables):
    # The two changes use separate scalar cells or packed blocks.
    tagged = {}
    for index in range(trace.offset + int(arm != "W004"), len(raw)):
        pos = index - trace.offset
        block = trace.block_at.get(pos, (pos, pos + 1))
        for g in legal_replacements(raw, index, chart, trace.rank):
            start, old, new = trace.mutation(raw, text, index, g)
            delta = ordinary(new, arm) - ordinary(old, arm)
            if delta not in (-1, 1):
                continue
            for previous in tagged.get(-delta, []):
                a, other, origin, before, after, score_delta, prior_block = previous
                if prior_block == block or abs(index - a) <= 1:
                    continue
                one, plain_one, _, _ = compare_mutation(
                    arm, geom, setting, chart, raw, text, trace, a, other, tables)
                two, plain_two, _, _ = compare_mutation(
                    arm, geom, setting, chart, raw, text, trace, index, g, tables)
                assert ordinary(plain_one, arm) - ordinary(text, arm) == score_delta
                assert ordinary(plain_two, arm) - ordinary(text, arm) == delta
                altered = substitution(one, index, g)
                expected = list(text)
                expected[origin:origin + len(before)] = after
                expected[start:start + len(old)] = new
                expected = "".join(expected)
                assert admissible(altered, chart, arm)
                # Domain-constrained pair is delivered by forward encoding the predicted text.
                replay = encode(arm, geom, setting, chart, expected, raw[0])
                assert replay == altered
                assert decode(arm, geom, setting, chart, replay, tables) == expected
                assert ordinary(expected, arm) == ordinary(text, arm) and expected != text
                physical_check(replay, geom)
                return {"raw_indices": [a, index], "raw_before": [raw[a], raw[index]],
                        "raw_after": [one[a], two[index]], "ordinary_deltas": [score_delta, delta],
                        "changed_output_indices": changed_positions(text, expected)}, replay, expected
            tagged.setdefault(delta, []).append((index, g, start, old, new, delta, block))
            # The first eligible contribution in each direction per position suffices.
            if delta == -1:
                break
    raise AssertionError(("no score compensation", arm, setting, geom.widths))


def rigid_checks(arm, geom, setting, chart, raw, original, trace, tables, counts):
    frame = raw[0]
    new_frame = next((frame + diff) % 125 for diff in range(1, 125)
                     if arm != "W004" or (frame + diff) % 125 != 66)
    variant = substitution(raw, 0, new_frame)
    reference = Trace(arm, geom, setting, chart, new_frame).decode(variant)
    actual = decode(arm, geom, setting, chart, variant, tables)
    assert actual == reference and admissible(variant, chart, arm)
    active_frame = arm == "W170" and setting[0] == "frame"
    if not active_frame:
        assert actual == original
    physical_check(variant, geom)
    assert encode(arm, geom, setting, chart, actual, new_frame) == variant
    counts[f"frame_{'changed_text' if actual != original else 'same_text'}"] += 1
    frame_witness = {"raw_before": frame, "raw_after": new_frame, "text_changes": len(changed_positions(original, actual))}
    if active_frame:
        same_phase = frame + 30 if frame < 95 else frame - 30
        replay = encode(arm, geom, setting, chart, original, same_phase)
        assert replay == substitution(raw, 0, same_phase) and admissible(replay, chart, arm)
        assert decode(arm, geom, setting, chart, replay, tables) == original
        physical_check(replay, geom)
        counts["same_phase_frame"] += 1

    new_marker = next(legal_replacements(raw, 1, chart, trace.rank))
    variant = substitution(raw, 1, new_marker)
    assert not admissible(variant, chart, arm)
    if arm == "W004":
        try:
            decode(arm, geom, setting, chart, variant, tables)
        except ValueError as exc:
            assert str(exc) == "Expected leading indicator 66"
        else:
            raise AssertionError("incorrectly admitted changed W004 indicator")
        counts["marker_rejected_by_decode"] += 1
    else:
        altered, actual, changed, _ = compare_mutation(
            arm, geom, setting, chart, raw, original, trace, 1, new_marker, tables)
        assert encode(arm, geom, setting, chart, actual, altered[0]) == altered
        physical_check(altered, geom)
        counts["marker_decoded_outside_fixed_marker_domain"] += 1
        frame_witness["direct_marker"] = {"replacement": new_marker, "output_indices": changed}
    return frame_witness


def preserve_histogram(arm, geom, setting, chart, raw, original, trace, tables):
    """Swap two ranks away from the marker, holding the complete histogram fixed."""
    stop = min(len(raw), trace.offset + 42)
    for left in range(trace.offset + 1, stop):
        for right in range(left + 2, stop):
            if raw[left] == raw[right]:
                continue
            candidate = raw.copy()
            candidate[left], candidate[right] = raw[right], raw[left]
            if not admissible(candidate, chart, arm):
                continue
            assert Counter(candidate[1:]) == Counter(raw[1:])
            expected = trace.decode(candidate)
            assert expected != original
            assert encode(arm, geom, setting, chart, expected, raw[0]) == candidate
            assert decode(arm, geom, setting, chart, candidate, tables) == expected
            physical_check(candidate, geom)
            return {"raw_indices": [left, right], "raw_before": [raw[left], raw[right]],
                    "output_indices": changed_positions(original, expected),
                    "ordinary_delta": ordinary(expected, arm) - ordinary(original, arm)}
    raise AssertionError(("no histogram-matched pair", arm, setting))


def verify_exception_fields(arm, panels, chart, raws, baseline, setting, after_raw, after_text, register_rows, counts):
    pair = [after_raw, raws[1]]
    comparison_rows = registers(pair) if arm == "W170" else register_rows
    variant = check_offered(arm, panels, chart, pair, comparison_rows, setting, (after_text, baseline[0][1]))
    setting_index = menu(arm).index(setting)
    texts, fields = variant[setting_index]
    primary_texts, primary_fields = baseline
    assert texts != primary_texts
    if fields is None:
        assert sum(ordinary(text, arm) for text in primary_texts) == sum(ordinary(text, arm) for text in texts)
        return
    field = {"W170": "ordinary_letters", "W222": "ordinary", "W279": "palette",
             "W279-row": "palette"}[arm]
    assert fields[field] == primary_fields[field]
    for key in fields:
        if fields[key] != primary_fields[key]:
            counts[f"compensated_but_changed_{key}"] += 1


def audit_setting(arm, chart, panels, setting, serial, record, examples):
    base = [fixture_raw(arm, p[0], setting, chart, *p[1:]) for p in panels]
    raws = [entry[0] for entry in base]
    texts = tuple(entry[1] for entry in base)
    registered = registers(raws) if arm == "W170" else {}
    offered = check_offered(arm, panels, chart, raws, registered, setting, texts)
    setting_index = menu(arm).index(setting)
    counts = record["counts"]
    roles = record["roles"]
    positions = record["witnesses"]
    counts["known_key_panels"] += len(panels)
    wrong = inverse_key_check(arm, panels, chart, setting, raws, texts)
    counts["wrong_key_roundtrips_with_changed_text"] += 1
    stub, proxy = stub_report(arm, panels, chart, setting)
    for altered, mock in zip(raws, proxy):
        if altered != mock:
            counts["stub_exact_replay_rejections"] += 1
    assert raws != proxy
    assert present_stub(stub, raws) == stub
    counts["stub_reports"] += 1
    if serial == 0:
        if "wrong_setting" not in record:
            record["wrong_setting"] = wrong
        examples.append({"arm": arm, "setting": setting, "stub": stub})
    if arm == "W170":
        trial = ADAPTERS[arm].trial
        tables = trial.inverse(trial.chart_pair(chart))
    else:
        tables = None

    for p, (raw, original, trace) in zip(panels, base):
        geom = p[0]
        frame_info = rigid_checks(arm, geom, setting, chart, raw, original, trace, tables, counts)
        record.setdefault("frame_and_marker", frame_info)
        for index in range(max(trace.offset, 2), len(raw)):
            candidate = next(legal_replacements(raw, index, chart, trace.rank))
            altered, actual, changed, local = compare_mutation(
                arm, geom, setting, chart, raw, original, trace, index, candidate, tables)
            counts["point_mutations"] += 1
            delta = ordinary(local[1], arm) - ordinary(local[0], arm)
            counts["point_ordinary_ties" if delta == 0 else "point_ordinary_changes"] += 1
            counts[f"changed_text_positions_{len(changed)}"] += 1
            tags = role_tags(arm, geom, trace, index, raw, local)
            for role in sorted(tags):
                roles[role] += 1
                if role not in positions:
                    assert admissible(altered, chart, arm)
                    assert present_stub(stub, [altered, *raws[1:]]) == stub
                    positions[role] = {"packet": serial + 1, "panel": panels.index(p) + 1,
                                       **record_witness(arm, geom, setting, chart, raw, altered,
                                                        original, actual, changed, index)}
        if "matched_histogram" not in record:
            record["matched_histogram"] = preserve_histogram(
                arm, geom, setting, chart, raw, original, trace, tables)
    geom = panels[0][0]
    raw, original, trace = base[0]
    witness, after_raw, after_text = compensation(arm, geom, setting, chart, raw, original, trace, tables)
    assert present_stub(stub, [after_raw, raws[1]]) == stub
    verify_exception_fields(arm, panels, chart, raws, offered[setting_index], setting,
                            after_raw, after_text, registered, counts)
    counts["score_compensated_pairs"] += 1
    record.setdefault("score_compensation", witness)


def audit_arm(arm, examples):
    start = time.monotonic()
    records = [{"setting": setting, "counts": Counter(), "roles": Counter(), "witnesses": {}}
               for setting in menu(arm)]
    packet_info = []
    for serial, (chart, panels) in enumerate(fixtures(arm)):
        packet_info.append({"chart": chart, "frames": [p[1] for p in panels],
                            "physical_widths": [p[0].widths for p in panels]})
        for setting, record in zip(menu(arm), records):
            audit_setting(arm, chart, panels, setting, serial, record, examples)
        print(f"{arm} packet {serial + 1}/12 checked", flush=True)
    total = sum((record["counts"] for record in records), Counter())
    return {"arm": arm, "packets": packet_info, "settings": records,
            "total": total, "runtime_seconds": round(time.monotonic() - start, 6)}


def main():
    start = time.monotonic()
    arms = tuple(sys.argv[1:]) or ARMS
    assert set(arms) <= set(ARMS) and len(arms) == len(set(arms))
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    examples = []
    summaries = []
    for arm in arms:
        results = audit_arm(arm, examples)
        pin = write_json(OUTPUT / f"{arm.lower()}.json", results)
        summaries.append({"arm": arm, "settings": len(results["settings"]), "total": results["total"],
                          "runtime_seconds": results["runtime_seconds"], "receipt": pin})
    suffix = "all" if arms == ARMS else "-".join(arms).lower()
    stub_pin = write_json(BULK / f"synthetic_stubs_{suffix}.json", examples)
    manifest = {"seed": SEED, "python": sys.version.split()[0], "scope": arms,
                "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
                "arms": summaries, "stub_examples": stub_pin, "runtime_seconds": time.monotonic() - start}
    write_json(OUTPUT / f"primary_{suffix}.json", manifest)
    print(json.dumps(manifest, indent=2), flush=True)


if __name__ == "__main__":
    main()
