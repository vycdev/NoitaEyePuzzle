"""Reconstruct and qualify the opened 391- and 400-letter synthetic roots."""
from collections import Counter
from dataclasses import replace
from pathlib import Path

import kn25_1493_fresh as sampler
from ds1484_packets import replay
from lb1394_common import LENGTHS, READERS
from mt1529_common import (
    LANE2, OUT, ROOT, WORK, batch, checkpoint, copied, git, outputs, pin, read,
    job, run_worker, setup, verify, write,
)
from sc1409_replay_io import Case, native_input, parse

P400 = ROOT / "results/known718_1520_20261120"
P391 = ROOT / "results/known391_1525_20261120"
PFREEZE = ROOT / "results/known25_1493_20261120"
OLD400 = LANE2 / "generated/k718_1520"
OLD391 = LANE2 / "generated/k391_1525"


def frozen_engines():
    freeze = read(PFREEZE / "FREEZE.json")
    specs = freeze["copies"]
    for item in specs:
        at = f'{item["revision"]}:{item["path"]}'
        assert git("rev-parse", at).decode().strip() == item["git_blob"]
        current = verify(item["copy"])
        assert Path(current["path"]).read_bytes() == git("show", at)
    control = read(PFREEZE / "CONTROL_INPUTS.json")
    for asset in control["assets"]:
        name = Path(asset["path"]).name
        copied(dict(asset, path=str(OLD400 / "assets" / name)), WORK / "assets" / name)
    source = read(P400 / "OPENED_ROOTS.json")["root_exporter"]
    copied(source, WORK / "root_export")
    return specs


def graded_keys():
    plan = read(P400 / "FRESH_PLAN.json")
    packet_seal = read(P400 / "FRESH_PACKETS.json")
    for book in plan["cases"].values():
        actual = verify(dict(book["body"], path=str(LANE2 / book["body"]["path"])))
        book["body"] = actual
    sampler.SECRETS = WORK / "answers/graded-seeds.json"
    write(sampler.SECRETS, read(P400 / "FRESH_GRADE.json")["revealed_seeds"])
    sampler.reframe = lambda text: [
        line[:n] + [None] * (len(line) - n)
        for line, n in zip(text, plan["framing"]["known_prefixes"], strict=True)
    ]
    packets, keys, _, attempts = sampler.generate(plan)
    assert packets == packet_seal["cases"] and attempts == packet_seal["null_attempts"]
    assert {k: sampler.digest(v) for k, v in keys.items()} == packet_seal["answer_sha256"]
    return keys


def features(case, text):
    known = {letter for row in case.crib for letter in row if letter is not None}
    absent = sorted(set(range(case.a)) - known)
    hidden = Counter(
        letter for row, crib in zip(text, case.crib, strict=True)
        for letter, known_letter in zip(row, crib, strict=True) if known_letter is None
    )
    return dict(seen=sorted(known), absent=absent, hidden_reads=sum(hidden.values()),
                absent_hidden_reads=sum(hidden[x] for x in absent),
                absent_hidden_by_letter={x: hidden[x] for x in absent},
                per_message_prefix=[row.index(None) for row in case.crib])


def regenerate(label, entry, packet):
    language = packet["language"]
    assets = OLD391 / "fresh_solver/assets"
    case = Case(29, 27, {}, {0: list(range(29))}, packet["ciphertext"], packet["crib"],
                str(assets / f"lm_{language}.bin"), str(assets / f"S_{language}.bin"))
    destination = WORK / "inputs" / f"{label}.txt"
    root_input = WORK / "inputs" / f"{label}.root.txt"
    root = WORK / "inputs" / f"{label}.root.json"
    native_input(case, destination, 1200)
    sizes = [row.index(None) for row in case.crib]
    prefix = replace(case,
                     crib=[row[:n] for row, n in zip(case.crib, sizes, strict=True)],
                     ciphertext=[row[:n] for row, n in zip(case.ciphertext, sizes, strict=True)])
    native_input(prefix, root_input, 90)
    packet_pin = verify(dict(entry["packet"], path=str(destination)))
    verify(dict(entry["root_input"], path=str(root_input)))
    task = job(f"regenerate-{label}", 45,
               lambda _: [WORK / "root_export", root_input, root, "root"])
    return packet_pin, root, task


def collect():
    specs = frozen_engines()
    opened_keys = {tag: read(OLD400 / "answers" / f"{tag}.json") for tag in sampler.PLANTS}
    graded = graded_keys()
    groups = [
        ("391-open", P391, "OPENED_ROOTS", read(P391 / "STAGE2.json")["union"]["cases"], opened_keys),
        ("400-open", P400, "OPENED_ROOTS", read(P400 / "STAGE2.json")["cases"], opened_keys),
        ("400-graded", P400, "FRESH_ROOTS", read(P400 / "FRESH_GRADE.json")["cases"], graded),
        ("391-shuffle", P391, "DEV_NULL_ROOTS", read(P391 / "STAGE2.json")["union"]["cases"], {}),
        ("400-open-shuffle", P400, "DEV_NULL_ROOTS", read(P400 / "STAGE2.json")["cases"], {}),
    ]
    manifest, rows, exports = {}, {}, []
    opened391 = read(P391 / "OPENED_PACKETS.json")["cases"]
    for group, folder, intake, grades, keys in groups:
        for old, entry in read(folder / f"{intake}.json")["cases"].items():
            if old == sampler.NULL:
                if not group.endswith("shuffle") and group != "400-graded":
                    continue
                label = group if group.endswith("shuffle") else "400-graded-shuffle"
                key = None
                parent = keys.get("fresh_en0", opened_keys["fresh_en0"])
            else:
                label = group + "-" + old.removeprefix("fresh_")
                key = parent = keys[old]
            if folder == P391:
                packet, root, task = regenerate(label, entry, opened391[old])
                exports.append(task)
                root = dict(path=str(root), archived_sha256=entry["root"]["sha256"])
            else:
                packet = copied(entry["packet"], WORK / "inputs" / f"{label}.txt")
                root = copied(entry["root"], WORK / "inputs" / f"{label}.root.json")
            case = parse(packet["path"])
            assert (case.n, case.a, tuple(case.readers), case.names) == (29, 27, READERS, {})
            assert tuple(map(len, case.crib)) == LENGTHS
            counts = {x: y["certificates"] for x, y in grades[old]["arms"].items()}
            kind = ("control" if not key else "hit" if grades[old]["passed"] else
                    "legal-only" if any(counts.values()) else "miss")
            if key:
                assert len(replay(case.packet(), key)) == 1027
            answer = WORK / "answers" / f"{label}.json"
            write(answer, parent)
            manifest[label] = dict(packet=packet, root=root, answer=pin(answer),
                                   language=entry["language"], kind=kind)
            rows[label] = dict(kind=kind, language=entry["language"], archived_legal=counts,
                               **features(case, parent["plaintext"]),
                               feature_truth="plant" if key else "matched parent placebo",
                               packet_sha256=packet["sha256"])
    timings = batch(exports)
    assert all(row["reaped"] for row in timings.values()), timings
    for label, spec in manifest.items():
        root = spec["root"]
        if "archived_sha256" in root:
            spec["root"] = pin(root["path"])
            rows[label]["archived_root_sha256"] = root["archived_sha256"]
        rows[label]["root_sha256"] = spec["root"]["sha256"]
    write(WORK / "roots.json", manifest)
    write(OUT / "ROOT_FEATURES.json", rows)
    return manifest, specs


def qualify():
    if (WORK / "roots.json").is_file():
        cases = read(WORK / "roots.json")
        engines = frozen_engines()
    else:
        checkpoint("STAGE0_START", status="RUNNING")
        cases, engines = collect()
    pilot = read(P400 / "PILOT_fresh_en1_SEAL.json")
    archive = OLD400 / "outputs/pilot_fresh_en1_eager.json"
    output_spec = pilot["engines"]["eager"]["output"]
    verify(dict(output_spec, path=str(archive)))
    jobs = [run_worker("toys", "checks-toys", 120),
            run_worker("wrong", "checks-wrong", 120),
            run_worker("archive", "checks-archive", 30, "400-open-en1", archive)]
    expected = [task.name for task in jobs]
    for label, spec in cases.items():
        if spec["kind"] == "control":
            continue
        for engine in ("eager", "lazy"):
            name = f"checks-{label}-{engine}"
            if outputs(name).with_name(name + ".timing.json").exists() and not outputs(name).exists():
                name += "-retry"
            expected.append(name)
            jobs.append(run_worker("plant", name, 240, label, engine))
    batch(task for task in jobs if not outputs(task.name).exists())
    missing = [name for name in expected if not outputs(name).is_file()]
    assert not missing, missing
    checks = {name: read(outputs(name)) for name in expected}
    assert all(row["status"] in ("SAT", "PASS") for row in checks.values())
    timing = {path.name.removesuffix(".timing.json"): read(path)
              for path in (WORK / "outputs").glob("checks-*.timing.json")}
    checkpoint("STAGE0", status="PASS", engines=engines, checks=checks,
               timing={name: {k: row[k] for k in ("awake_seconds", "peak_rss_bytes", "reaped", "watchdog")}
                       for name, row in timing.items()})



if __name__ == "__main__":
    setup()
    qualify()
