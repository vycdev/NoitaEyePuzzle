"""Regenerate the opened synthetic decks with the step 1776 source and seed pins."""

import hashlib
import json
from collections import Counter
from urllib.request import urlopen
from unittest.mock import patch

import lr1776_data as archive
from ft1578_runtime import ROOT, environment, free_disk, pin, read, verify, write

WORK = ROOT / "generated/jointlayout_1778"
OUT = ROOT / "results/jointlayout_1778_20261125"
ARCHIVE = ROOT / "results/layoutread_1776_20261125"
PILOT = ("en-l1249", "fi-w4")


def setup():
    for directory in ("assets", "inputs", "logs", "solve", "sources", "tmp"):
        (WORK / directory).mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    environment(WORK / "tmp")


def document_hash(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def restore_book(spec):
    original = spec["raw"]
    path = WORK / "sources" / f"pg{spec['id']}.txt"
    if not path.exists():
        urls = (spec["fetch_url"], f"https://www.gutenberg.org/cache/epub/{spec['id']}/pg{spec['id']}.txt",
                f"https://www.gutenberg.org/files/{spec['id']}/{spec['id']}-0.txt")
        failures = []
        for url in urls:
            try:
                with urlopen(url, timeout=30) as stream:
                    payload = stream.read(4_000_001)
                if len(payload) != original["bytes"] or hashlib.sha256(payload).hexdigest() != original["sha256"]:
                    raise ValueError("raw bytes differ from the frozen copy")
                path.write_bytes(payload)
                break
            except (OSError, ValueError) as error:
                failures.append(f"{url}: {error}")
        else:
            raise OSError("; ".join(failures))
    verify(original, path)
    return dict(spec, raw=pin(path))


def opened():
    import w83_1758_runtime as runtime

    protocol = read(ARCHIVE / "PROTOCOL.json")
    records = read(ARCHIVE / "DRAWS.json")["cases"]
    for spec in (*protocol["code"], *protocol["dependencies"]):
        verify(spec)
    specs = {tag: restore_book(spec) for tag, spec in protocol["public_sources"].items()}
    practice = archive.source_practice(specs)
    cases = {}
    for tag, (book, law, layout) in protocol["plants"].items():
        packet, key, info = archive.draw(practice, specs[book], law, layout, tag)
        saved = records[tag]
        for name in ("seed", "reader_seed", "key_seed", "attempts", "offsets"):
            assert info[name] == saved[name], (tag, name)
        target = WORK / "inputs" / f"{tag}.infer.json"
        truth = WORK / "inputs" / f"{tag}.truth.json"
        write(target, {k: packet[k] for k in ("ciphertext", "crib")})
        write(truth, key | {"sites": packet["sites"]})
        verify(saved["input"], target)
        verify(saved["evaluator"], truth)
        assert info["stats"]["doubles"] == 0
        cases[tag] = dict(info, input=pin(target), evaluator=pin(truth),
                          ciphertext_sha256=document_hash(packet["ciphertext"]))
    for tag, parent in protocol["nulls"].items():
        source = read(WORK / "inputs" / f"{parent}.infer.json")
        target = WORK / "inputs" / f"{tag}.infer.json"
        write(target, archive.shuffled(source, tag))
        verify(records[tag]["input"], target)
        cases[tag] = dict(input=pin(target), ciphertext_sha256=document_hash(source["ciphertext"]))
    assert runtime.WORK == WORK, runtime.WORK
    return dict(sources=specs, cases=cases, protocol=pin(ARCHIVE / "PROTOCOL.json"),
                historical_draws=pin(ARCHIVE / "DRAWS.json"))


def packet_for(tag, readers):
    packet = read(WORK / "inputs" / f"{tag}.infer.json")
    return dict(packet, n=83, a=27, sites=readers, names=[], moves=[[0, list(range(83))]],
                lm="-", source_model="-")


def used_counts(packet):
    return Counter(x for body in packet["crib"] for x in body)


def input_files(tag):
    return tuple(WORK / "inputs" / f"{tag}.{kind}.json" for kind in ("packet", "root"))


def build():
    import lr1776_width
    import w83_1758_runtime as runtime

    runtime.WORK, runtime.OUT, runtime.ASSETS = WORK, OUT, WORK / "assets"
    with patch.multiple(lr1776_width, WORK=WORK, OUT=OUT, ASSETS=runtime.ASSETS):
        lr1776_width.configure()
        return lr1776_width.build()


def main():
    import w83_1758_runtime as runtime

    setup()
    runtime.WORK, runtime.OUT, runtime.ASSETS = WORK, OUT, WORK / "assets"
    start = runtime.begin("STAGE0")
    data = opened()
    assets = build()
    controls = {}
    from el1774_model import universal_no_double

    for tag in PILOT:
        key = read(WORK / "inputs" / f"{tag}.truth.json")
        packet = packet_for(tag, key["sites"])
        physical = archive.physical(packet, key, data["cases"][tag]["law"])
        controls[tag] = dict(physical=physical, used_letters=len(used_counts(packet)),
                             universal_guard_violations=[x for x, row in enumerate(key["T"])
                                                         if not universal_no_double(row, x, key["sites"])])
    end = runtime.checkpoint("STAGE0", status="PASS", data=data, assets=assets, controls=controls,
                             free_bytes=free_disk(), checked_before_stage=start,
                             prior_scope={"1313_and_1318": 43, "1452_and_1455": 29,
                                          "1776": "83 cards, layout only; joint stage never launched",
                                          "match": "No earlier exact test of the 83-card joint layout/moves rung found in IDEAS or the map"})
    assert end["awake_seconds"] <= 1800


if __name__ == "__main__":
    main()
