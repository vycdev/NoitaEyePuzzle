"""Check the 780/810 crops against known keys and literal tiny keys."""

from nj1606_common import replay
from nj1606_prepare import cuts_for

from pf1703_endings import ENDING_CAP, RULE, candidates, closure_stats, scan, witness
from pf1703_packets import archived, assets, opened
from pf1703_runtime import (ENDINGS, OUT, ROOT, TMP, awake, boundary,
                           checkpoint, child, external, pin, read, setup,
                           success, verify, write)

LEVELS = (780, 810)
HIDING = ROOT / "results/sealed840_1669_20261123/PROTOCOL.json"
LANGUAGE_FREEZE = ROOT / "results/topkpair660_1693_20261123/FREEZE.json"


def at(spec):
    return ROOT / verify(spec)["path"]


def stage0():
    end = boundary("STAGE0")
    reference = read(HIDING)["law"]
    assert list(cuts_for(840)) == reference["supplied_cuts"]
    write(OUT / "ENDING_RULE.json", dict(rule=RULE, nominal_scan_and_score_caps_each=ENDING_CAP, scorer=pin(LANGUAGE_FREEZE)))
    inherited = assets()
    archives = archived()
    compile_timing = external(("clang++", "-O3", "-std=c++17", ROOT / "scripts/lt1698_endings.cpp",
                               "-o", ENDINGS), "build-endings", min(45, end - awake()))
    success(compile_timing)
    results, known, endings = {}, {}, {}
    for level in LEVELS:
        panel = opened(archives, level, end)
        results[str(level)] = panel
        for tag, spec in panel["answers"].items():
            answer = at(spec)
            packet, root = [at(panel["inputs"][tag][name]) for name in ("packet", "root")]
            output = TMP / f"{tag}.known.json"
            timing = child("pf1703_worker.py", ("known", output, packet, root, answer),
                           f"known-{tag}", min(180, end - awake()))
            success(timing)
            item = read(output)
            assert item["planted_prefix_sat"] and item["changed_prefix_unsat"]
            assert item["single_supplied_cell_change_rejected"]
            known[tag] = item | dict(timing=timing, supplied=level)
            data, key = read(packet), read(answer)
            rows, by_key = scan(data, key, TMP, end, f"planted-{tag}")
            # Independently replay a witness for each variable position and the farthest reading.
            stats = closure_stats(rows)
            reference_text = b"".join(rows[0][3])
            verified = set()
            for candidate in rows[1:]:
                changed = {i for i, (before, after) in enumerate(
                    zip(reference_text, b"".join(candidate[3]), strict=True)) if before != after}
                if changed - verified or candidate[0] == stats["max_difference_key_index"]:
                    replay(data, witness(key, candidate), "L1249")
                    verified.update(changed)
            assert len(verified) == stats["variable_positions"]
            endings[tag] = by_key | stats | dict(hidden=1027 - level,
                    universal_difference_upper_bound=1027 - level, independently_witnessed=len(verified))

    tiny, specimens = TMP / "tiny.json", TMP / "tiny-packets.json"
    timing = child("pf1703_worker.py", ("tiny", tiny, specimens), "tiny", min(180, end - awake()))
    success(timing)
    audit = read(tiny)
    audit["timing"] = timing
    for item in read(specimens):
        rows, counts = scan(item["packet"], item["key"], TMP, end, f"tiny-{item['case']}")
        expected = {tuple(map(bytes, entry)) for entry in item["readings"]}
        assert {row[3] for row in rows} == expected
        audit["cases"][item["case"]]["ending_readings"] = counts["distinct_readings"]
    assert awake() < end
    checkpoint("STAGE0", status="PASS", panels=results, known=known, endings=endings, tiny=audit,
               inherited=inherited, archives=archives, compile=compile_timing, ending_binary=pin(ENDINGS))


def stage0_joint():
    """Extend the exact one-row counts with legal simultaneous-row witnesses."""
    end = boundary("STAGE0_JOINT")
    preflight = read(OUT / "STAGE0.json")
    assert preflight["status"] == "PASS"
    certificates = {}
    for panel in preflight["panels"].values():
        for tag, spec in panel["answers"].items():
            packet, truth = read(at(panel["inputs"][tag]["packet"])), read(at(spec))
            initial = preflight["endings"][tag]
            rows, _ = candidates(at(initial["readings"]), truth, list(map(len, packet["crib"])))
            base = b"".join(rows[0][3])

            def distance(entry):
                text = b"".join(entry[3])
                return sum(before != after for before, after in zip(base, text, strict=True))

            start = next(row for row in rows if row[0] == initial["max_difference_key_index"])
            key = witness(truth, start)
            maximum = distance(start)
            steps = []
            for depth in (2, 3):
                if maximum == 0:
                    break
                rows, evidence = scan(packet, key, TMP, end, f"joint-{tag}-depth{depth}")
                choice = max(rows, key=lambda row: (distance(row), -row[0]))
                best = distance(choice)
                assert best >= maximum
                steps.append(evidence | dict(best_distance=best, best_key_index=choice[0]))
                if best == maximum:
                    break
                key = witness(key, choice)
                replay(packet, key, "L1249")
                maximum = best
            path = TMP / f"farthest-{tag}.json"
            write(path, key)
            replay(packet, key, "L1249")
            certificates[tag] = dict(one_row_maximum=initial["max_single_reading_differences"],
                                     certified_joint_maximum=maximum, steps=steps,
                                     differing_rows=sum(x != y for x, y in zip(truth["T"], key["T"], strict=True)),
                                     witness=pin(path))
    assert awake() < end
    checkpoint("STAGE0_JOINT", status="PASS", cases=certificates,
               scope="Two farthest-reading expansions around the planted fixed-reset one-row neighborhood. "
                     "Distances are witnessed bounds. Joint-row and reset alternatives were not exhausted.")


if __name__ == "__main__":
    setup()
    try:
        stage0()
        stage0_joint()
    except Exception as exc:
        checkpoint("STAGE0_FAILURE", status="STOPPED_PREFLIGHT", error=repr(exc))
        raise
