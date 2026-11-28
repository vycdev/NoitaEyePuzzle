"""Verify the short slot certificates, exact paired wires, and retained artifacts."""

from collections import Counter, defaultdict
from datetime import datetime
from itertools import groupby
from math import ceil

from sr2025_run import (
    ARCHIVED, CALL_CAP, CUTS, OUT, ROOT, SHEETS, SPACE, WORK, WRONG, archive,
    check, checkpoint, environment, parse_root, pin, read, start_clock, verify,
)


def exact_slots():
    intake = read(OUT / "STAGE0.json")
    tests = []
    for label, result in intake["archived_replays"].items():
        packet = read(ROOT / verify(result["historic"])["path"])
        for mode, row in result["results"].items():
            cert = row.get("certificate")
            if not cert:
                continue
            locations = []
            for glyph in cert["glyphs"]:
                body, t, _, _, offset, flag = next(cell for cell in cert["endpoints"]
                    if cell[3] == glyph and cell[2] == cert["group"] and cell[5] == 1)
                spaces = [j for j, flag in enumerate(packet["flags"][body][:t]) if flag == 1]
                gaps = [right - left for left, right in zip([-1, *spaces[:-1]], spaces, strict=True)]
                assert gaps == cert["gap_path"]
                assert t - spaces[-1] - 1 == offset == cert["pinned_site"]
                assert packet["ciphertext"][body][t] == glyph and packet["flags"][body][t] == flag
                locations.append(dict(body_1_based=body + 1, clock_0_based=t, glyph=glyph,
                                      earlier_space_clocks_0_based=spaces))
            assert locations[0]["glyph"] != locations[1]["glyph"]
            assert locations[0]["clock_0_based"] == locations[1]["clock_0_based"]
            tests.append(dict(probe=label, mode=mode, required_site=cert["pinned_site"],
                              locations=locations))
    return tests


def independently_order(glyphs, mask):
    result = []
    for clock in range(max(map(len, mask))):
        groups = defaultdict(list)
        for body, row in enumerate(mask):
            if clock < len(row) and row[clock] >= 0:
                groups[tuple(glyphs[body][:clock + 1])].append(body)
        for group in groups.values():
            values = {mask[b][clock] for b in group}
            flag, = values
            result.append((clock, group, flag))
    return result


def audit_root_wires(label, packet, flags, jobs, packets):
    glyphs = packet["ciphertext"]
    order = independently_order(glyphs, flags)
    reference = "".join(str(value) for _, _, value in order)
    members = Counter()
    path = WORK / "curves" / f"{label}-root"
    original = read(path.with_suffix(".json"))
    assert original == [{key: val for key, val in job.items() if key not in ("root", "bank")}
                        for job in jobs]
    wire = iter(path.with_suffix(".in").read_text().splitlines())
    out = iter(path.with_suffix(".out").read_text().splitlines())
    for job in jobs:
        args = next(wire).split()
        assert args[:2] == ["root", str(CALL_CAP)] and len(args) == 3
        assert next(wire) == "27 2 35 9"
        cut, kind, bits = (job[name] for name in ("cut", "kind", "bits"))
        depth = ceil(cut * len(order) / 100)
        assert len(bits) == depth
        changes = [t for t, (a, b) in enumerate(zip(bits, reference[:depth], strict=True)) if a != b]
        expected = [[] for _ in glyphs]
        for (clock, bodies, _), flag in zip(order[:depth], bits, strict=True):
            for body in bodies:
                assert clock == len(expected[body])
                expected[body].append(int(flag))
        rows = packets[job.get("donor", label)]["ciphertext"]
        for body, known in zip(rows, expected, strict=True):
            line = list(map(int, next(wire).split()))
            assert line == [len(known), *(v for g, f in zip(body[:len(known)], known) for v in (g, f))]
        assert parse_root(next(out)) == job["root"]
        if kind in ("truth", "mismatch"):
            assert not changes
            if kind == "mismatch":
                assert job["donor"] != label
        elif kind == "block":
            assert changes and min(changes) >= depth - 8
            assert job["parent"] == reference[:depth - 8]
        else:
            assert changes == [job["flip_index_0"]]
            assert job["parent"] == reference[:changes[0]]
            if kind == "recent":
                assert changes[0] >= depth - 8
        members[cut, kind] += 1
    assert next(wire, None) is None and next(out, None) is None
    assert members == Counter({(cut, kind): 25 if kind in WRONG else 1
                               for cut in CUTS for kind in (*WRONG, "truth", "mismatch")}
                              | {(100, "mismatch"): 1})
    for cut, group in groupby(jobs, key=lambda job: job["cut"]):
        block = [job["bits"] for job in group if job["kind"] == "block"]
        assert len(set(block)) == len(block)
    return len(order)


def audit_bank_wire(label, packet, flags, move, jobs, hazard):
    stem = WORK / "curves" / f"{label}-bank"
    wire = iter(stem.with_suffix(".in").read_text().splitlines())
    out = iter(stem.with_suffix(".out").read_text().splitlines())
    op, cap, _ = next(wire).split()
    assert (op, cap) == ("curve", str(CALL_CAP))
    assert next(wire) == "9 0"
    body_offsets = [0]
    glyphs = packet["ciphertext"]
    for row in glyphs:
        assert list(map(int, next(wire).split())) == [len(row), *row]
        body_offsets.append(body_offsets[-1] + len(row))
    assert list(map(int, next(wire).split())) == move
    order = independently_order(glyphs, flags)
    assert list(map(int, next(wire).split())) == [len(order), len(hazard)]
    assert list(map(float, next(wire).split())) == hazard
    for t, bodies, _ in order:
        assert list(map(int, next(wire).split())) == [len(bodies), *(body_offsets[b] + t for b in bodies)]
    groups = defaultdict(list)
    for job in jobs:
        if job["kind"] == "mismatch":
            assert "bank" not in job
            continue
        groups[job["cut"], job["parent"]].append(job)
    assert int(next(wire)) == len(groups)
    for (_, parent), case in groups.items():
        base, count, *suffixes = next(wire).split()
        assert base == (parent or "-") and int(count) == len(case)
        assert suffixes == [job["bits"][len(parent):] for job in case]
        name, sites, phase, cpu = next(out).split()
        assert name == "base" and int(sites) > 0 and int(phase) == 1 and float(cpu) <= CALL_CAP
        for job in case:
            name, sites, phase, elapsed, lo, hi = next(out).split()
            result = job["bank"]
            assert name == "probe" and (int(sites), bool(int(phase)), float(elapsed)) == (
                result["sites"], result["phase"], result["cpu_s"])
            assert int(lo) | int(hi) << 64 == result["mask"]
    assert next(wire, None) is None and next(out).startswith("curve_cpu ") and next(out, None) is None
    return sum(len(group) for group in groups.values())


def main():
    environment(WORK / "tmp")
    start = start_clock()
    deadline = start["start_awake"] + start["awake_cap_s"]
    check(deadline)
    checkpoint("CLOSEOUT_START", status="RUNNING", deadline_awake=deadline)
    plan = read(OUT / "FREEZE.json")
    records = read(OUT / "STAGE1_PACKETS.json")
    assert datetime.fromisoformat(plan["utc"]) < datetime.fromisoformat(records["utc"])
    for spec in [*plan["sources"], plan["engine"], plan["bank_prior"], plan["bank"]["frozen_binary"],
                 plan["bank"]["width_adapter_binary"]]:
        verify(spec)
    certs = exact_slots()
    packets = {tag: read(ROOT / verify(row["packet"])["path"]) for tag, row in records["sheets"].items()}
    hazard = read(ROOT / plan["bank_prior"]["path"])["hazard"]
    totals = Counter()
    by_tag = {}
    for tag in SHEETS:
        check(deadline)
        record = records["sheets"][tag]
        if tag in ARCHIVED:
            old, answer, _ = archive(tag)
            assert packets[tag] == {key: old[key] for key in packets[tag]}
            flags, move = old["flags"], answer["separator_row"]
        else:
            answer = read(ROOT / verify(record["evaluator"])["path"])
            flags, move = answer["flags"], answer["move"]
        leading = sum(row[0] == SPACE for row in answer["plaintext"])
        visible = sum(row[0] == 1 for row in flags)
        assert visible == record["leading_spaces"]
        if tag.startswith("finnish"):
            assert leading == 9
        jobs = read(WORK / "curves" / f"{tag}-results.json")
        decisions = audit_root_wires(tag, packets[tag], flags, jobs, packets)
        assert decisions == record["shared_decisions"]
        paired = audit_bank_wire(tag, packets[tag], flags, move, jobs, hazard) if tag in ARCHIVED else 0
        by_tag[tag] = dict(root_calls=len(jobs), paired_bank_calls=paired,
                           full_sheet_leading_spaces=leading, supplied_pre_window_leading_spaces=visible)
        totals["root_calls"] += len(jobs)
        totals["paired_bank_calls"] += paired
        for job in jobs:
            root_refuted = job["root"]["reason"] not in ("cap", "survives")
            if job["kind"] in WRONG:
                totals["wrong_root_refutations"] += root_refuted
                totals["wrong_root_calls"] += 1
                totals["wrong_slots"] += job["root"]["reason"] == "slot"
                totals["unpaired_refutation"] += (root_refuted and "bank" in job and
                                                   job["bank"]["reason"] in ("cap", "survives"))
    assert totals["root_calls"] == 2472 and totals["paired_bank_calls"] == 1216
    assert totals["unpaired_refutation"] == 0
    checkpoint("AUDIT", status="PASS", counts=dict(totals), slot_certificates=certs,
               sheet_wire_checks=by_tag, data_scope="Local synthetic practice only; no Eye inputs.",
               historical_files_changed=False, workers=1)
    files = [pin(path) for directory in ("build", "curves", "packets", "replay")
             for path in sorted((WORK / directory).iterdir()) if path.is_file()]
    total = sum(row["bytes"] for row in files)
    # This run produces only a few MiB. Large file cleanup, if ever needed, would
    # occur here, after the curve and replay checks, and exclude pinned inputs.
    assert total < (1 << 30)
    checkpoint("RETAINED", status="PASS", bytes=total, files=files, large_scratch_deleted=False,
               kept="Frozen builds, verified sheet packets, evaluator-only synthetic answers, "
                    "exact curve inputs/outputs and oracle wires for reproducibility.")


if __name__ == "__main__":
    main()
