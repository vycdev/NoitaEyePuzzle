"""Verify historical commitments, rebuild re-plants, replay a clause witness."""
import ast
from hashlib import sha256
import os
from pathlib import Path
import random
import subprocess
import sys

from fg1412_common import runtime_packet
from fg1412_sources import serialize
from lb1394_common import parse_packet, write as write_original
from nm1399_run import physical
from rs1455_common import (ANSWERS, ASSETS, PACKETS, PYTHON, ROOT, STOCK, WORK,
                           checked, checkpoint, child, copy, setup)
from sc1409_replay_io import parse, pin, read, text_hash, write
from sc1409_replay_sat import awake

LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
PORTFOLIO = "results/portfolio38_1451_20261119/FREEZE.json"
GUIDE = "results/clauseguide_1426_20261118/FREEZE.json"
TAIL = "results/tailenc_1444_20261119/FREEZE.json"
VOTE = ROOT / "results/readvote_1454_20261119"
READERS = ROOT / "results/readers716_1452_20261119"
CLAUSE = ROOT / "results/clause716_1409_20261118"
C1 = "results/guard38_1404_20261118/GUARD_THRESHOLDS.json"


def frozen(ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], cwd=ROOT, timeout=15)


def lineage():
    import json

    portfolio = json.loads(frozen("db0e604b8", PORTFOLIO))
    guide = read(ROOT / GUIDE)
    tail = json.loads(frozen("79bacf8d5", TAIL))
    recorded = []
    # Read only the named source files in the lane 2 checkout, then use local copies.
    selected = {"cg1426_pool.py", "te1444_model.py", "te1444_search.py", "lr1434_score.py",
                "cn1420_stages.py", "lb1394_common.py", "pf1451_pool.py",
                "sc1409_sat.py", "sc1409_replay_sat.py", "sc1409_replay_io.py", "nm1399_run.py"}
    for field, manifest in ((PORTFOLIO, portfolio["implementation"]),
                            (GUIDE, guide["sources"]),
                            (TAIL, tail["sources"])):
        for item in manifest:
            relative = Path(item["path"])
            if relative.name not in selected:
                continue
            target = STOCK / relative.name
            if target.exists():
                actual = checked(target, item)
            else:
                actual = copy(LANE2 / relative, target, item)
            checked(ROOT / relative, item)
            recorded.append(dict(freeze=field, **actual))
    if {Path(row["path"]).name for row in recorded} != selected:
        raise ValueError("Missing source pin in the three frozen manifests")
    return guide, recorded


def packet_pins():
    prior = read(READERS / "STAGE0_PINS.json")
    assets = []
    for item in prior["assets"]:
        name = Path(item["path"]).name
        if name == "refill":
            continue
        assets.append(copy(LANE2 / "generated/cg1426/assets" / name, ASSETS / name, item))
    inputs = {}
    for row in prior["cases"]:
        label = row["case"]
        inputs[label] = {"packet": copy(LANE3 / row["packet"]["path"], PACKETS / f"{label}.txt",
                                       row["packet"])}
        if "answer" in row:
            answer = ANSWERS / f"{label}.json"
            inputs[label]["answer"] = copy(LANE3 / row["answer"]["path"], answer, row["answer"])
            answer.chmod(0o600)
    guard = next(item for item in prior["selection"] if item["path"] == C1)
    assets.append(copy(ROOT / C1, ASSETS / Path(C1).name, guard))
    return assets, inputs


def replant(inputs):
    protocol = read(VOTE / "PROTOCOL.json")
    seeds = protocol["bite"]
    spec = {Path(item["path"]).name: item for row in read(VOTE / "STAGE2.json")["rows"]
            if row["case"].startswith("random_") for item in (row["packet"], row["witness"])}
    generator = ROOT / "scripts/tq1283_common.py"
    copy(generator, STOCK / generator.name,
         next(item for item in protocol["pins"] if item["path"] == "scripts/tq1283_common.py"))
    functions = {"inverse", "defect", "legal", "keygen", "encrypt", "decrypt"}
    nodes = [node for node in ast.parse((STOCK / generator.name).read_text()).body
             if isinstance(node, ast.FunctionDef) and node.name in functions]
    assert {node.name for node in nodes} == functions
    code = compile(ast.Module(body=nodes, type_ignores=[]), str(generator), "exec")
    for i, source in enumerate(("en0", "fi0")):
        name = f"random_{source}"
        parent = parse_packet(PACKETS / f"{source}.txt")
        text = read(ANSWERS / f"{source}.json")["plaintext"]
        layout_seed, key_seed, search_seed = (seeds[k][i] for k in
                                             ("layout_seeds", "key_seeds", "search_seeds"))
        readers = (0, *random.Random(layout_seed).sample(range(1, 28), 26))
        context = dict(random=random, readers=lambda n, a: readers)
        exec(code, context)
        key, attempts = context["keygen"](key_seed, 29)
        ciphertext = context["encrypt"](text, key, 29)
        assert context["decrypt"](ciphertext, key, 29) == text
        assert all(a != b for row in ciphertext for a, b in zip(row, row[1:]))
        packet = dict(ciphertext=ciphertext, language=parent["language"], readers=readers,
                      crib=[[None if x < 0 else x for x in row] for row in parent["crib"]])
        target, answer = PACKETS / f"{name}.txt", ANSWERS / f"{name}.json"
        serialize(target, packet, search_seed)
        write_original(answer, dict(key, readers=readers, plaintext=text, row_rejections=attempts,
                                    layout_seed=layout_seed, key_seed=key_seed, source=source))
        answer.chmod(0o600)
        inputs[name] = dict(packet=checked(target, spec[target.name]),
                            answer=checked(answer, spec[answer.name]))
    shuffle = next(item for item in protocol["pins"] if item["path"] == "generated/rv1454/packets/shuffled.txt")
    inputs["shuffled"] = dict(packet=copy(LANE3 / shuffle["path"], PACKETS / "shuffled.txt", shuffle))
    return pin(VOTE / "PROTOCOL.json")


def configure_packets(inputs):
    directory = WORK / "runtime"
    directory.mkdir(exist_ok=True)
    for case in inputs:
        source = PACKETS / f"{case}.txt"
        packet = parse_packet(source)
        target = directory / source.name
        runtime_packet(source, target, 2400, packet["language"], ASSETS)
        framed = parse(target)
        assert sum(x is not None for row in framed.crib for x in row) == 449
        reference = input_truth(case)
        if reference:
            physical(framed.packet() | {"readers": reference.get("readers", framed.readers)},
                     reference, reference["plaintext"], framed.names, framed.moves)
        inputs[case]["runtime"] = pin(target)


def input_truth(case):
    path = ANSWERS / f"{case}.json"
    return read(path) if path.is_file() else None


def control():
    history = read(CLAUSE / "RUN_en1_B.json")
    packet = WORK / "historical_en1.txt"
    root = WORK / "historical_en1.root.json"
    copy(ROOT / "generated/fg1398/inputs/en1.txt", packet, history["input"])
    copy(LANE2 / "generated/cg1426/inputs/empty_716.root.json", root, history["root"])
    output = WORK / "historical_en1.return.json"
    invoked = awake()
    env_path = str(ROOT / "scripts")
    os.environ["PYTHONPATH"] = env_path
    timing = child([PYTHON, "-B", STOCK / "sc1409_sat.py", "solve", "B", packet,
                    root, output, str(invoked + 598), "1", str(invoked)],
                   WORK / "historical_en1", 600)
    data = read(output)
    expected = history["exact_checks"][0]["text_sha256"]
    case = parse(packet)
    assert data["initial_cnf"] == history["metrics"]["initial_cnf"]
    assert len(data["certificates"]) == 1, data["status"]
    witness = data["certificates"][0]["witness"]
    text = witness["plaintext"]
    physical(case.packet(), witness, text, case.names, case.moves)
    assert text_hash(text) == expected, (text_hash(text), expected)
    return dict(input=pin(packet), root=pin(root), output=pin(output), timing=timing,
                exact_messages=9, characters=sum(map(len, text)), text_sha256=expected,
                cnf=data["initial_cnf"])


def main():
    setup()
    checkpoint("STAGE0_START")
    assets, inputs, sources = [], {}, []
    try:
        _, sources = lineage()
        assets, inputs = packet_pins()
        seeds = replant(inputs)
        configure_packets(inputs)
        replay = control()
        checkpoint("STAGE0", status="PASS", assets=assets, inputs=inputs, sources=sources,
                   seed_protocol=seeds, replay=replay)
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", assets=assets, inputs=inputs, sources=sources,
                   error=repr(error))
        raise


if __name__ == "__main__":
    main()
