"""Reproduce the exact fibres and add different-activity one-action alternatives."""

import os
import random
import subprocess

from packets import ALPHABETS, BULK, HERE, LENGTHS, ROOT, bodies, disclose, dump, historical, load, pin, shuffle_menu


OUT = BULK / "activity"


def build():
    original = ROOT / "scripts/ring_plaintext_identifiability_20261027.cpp"
    text = original.read_text(encoding="utf-8")
    headers = text.split("#define WIN32_LEAN_AND_MEAN", 1)[0]
    definitions = text[text.index("template<class T>"):text.index("struct Record")]
    tail = (HERE / "reference_tail.cpp").read_text(encoding="utf-8")
    source = OUT / "reference.cpp"
    with source.open("x", encoding="utf-8") as handle:
        handle.write(headers)
        handle.write("#include <ctime>\nusing namespace std;\n")
        handle.write("double awake() { return static_cast<double>(std::clock()) / CLOCKS_PER_SEC; }\n")
        handle.write(definitions)
        handle.write(tail)
    executable = OUT / "reference"
    subprocess.run(
        ["clang++", "-O3", "-std=c++17", str(source), "-o", str(executable)],
        check=True, env=dict(os.environ, TMPDIR=str(BULK / "tmp")), cwd=OUT,
    )
    return executable


def reference_input(answer):
    ring = answer["ring"]
    lines = [
        [83, len(ALPHABETS[answer["language"]]), len(LENGTHS)], LENGTHS,
        ring["phi"], ring["bank"], ring["x"], ring["y"], ring["lambda_"], *answer["ciphertext"],
    ]
    return "".join(" ".join(map(str, line)) + "\n" for line in lines)


def check_same_count(answer, same):
    path = BULK / f'{answer["case"]}.catalogue.txt'
    with path.open(encoding="ascii") as handle:
        complete, tested, covered, distinct, _ = handle.readline().split()
        assert complete == "1"
        assert (same["tested"], same["covered"], len(same["rows"])) == tuple(map(int, (tested, covered, distinct)))
        assert handle.readline().strip() == answer["truth"]
        rows = []
        for line in handle:
            site, first, second, vector = line.split()
            rows.append(dict(vector=vector, witness=list(map(int, (site, first, second)))))
    assert rows == same["rows"]
    assert answer["menu"] == rows[:24]


def witnesses(answers, alternatives, helpers):
    ring = answers["ring"]
    active = sum(first >= 0 for first in ring["x"])
    for candidate in alternatives:
        site, first, second = candidate["witness"]
        changed = dict(ring, x=ring["x"][:], y=ring["y"][:])
        changed["x"][site] = first
        changed["y"][site] = second
        assert abs(sum(endpoint >= 0 for endpoint in changed["x"]) - active) == 1
        vector = bytes.fromhex(candidate["vector"])
        assert helpers["ring_legal"](changed)
        assert helpers["encrypt_ring"](changed, list(bodies(vector))) == answers["ciphertext"]


def prepare():
    OUT.mkdir(exist_ok=False)
    executable = build()
    helpers = historical()
    rng = random.Random(14430001)
    primary = []
    oracle = []
    evaluator = []
    for original in load(BULK / "evaluator.json")["cases"]:
        case = original["case"]
        packet = OUT / f"{case}.input.txt"
        catalogue_path = OUT / f"{case}.catalogue.json"
        with packet.open("x", encoding="ascii") as handle:
            handle.write(reference_input(original))
        with catalogue_path.open("xb") as handle:
            subprocess.run([executable, packet], stdout=handle, cwd=OUT, check=True)
        catalogue = load(catalogue_path)
        same, diff = catalogue["catalogues"]
        answer = dict(original, orders=dict(primary={}, oracle={}))
        stats = dict(
            complete=bool(catalogue["complete"]), cpu_seconds=catalogue["cpu_seconds"],
            counts=[{**entry, "rows": len(entry["rows"])} for entry in (same, diff)],
            reference=pin(catalogue_path),
        )
        if catalogue["complete"]:
            check_same_count(original, same)
            overlap = {row["vector"] for row in same["rows"]}
            additional = [row for row in diff["rows"] if row["vector"] not in overlap]
            selected = additional[:24]
            stats["additional"] = len(additional)
            witnesses(answer, selected, helpers)
            answer["menu"] = selected
            vectors = [answer["truth"], *(item["vector"] for item in selected)]
            ring = answer["ring"]
            names = answer["hidden"]
            sites = [site for site, in_bank in enumerate(ring["bank"]) if in_bank]
            masked = [site for site in sites if ring["lambda_"][site] in names]
            for stage, mapping, hidden, target in (
                ("primary", disclose(ring, names), names, primary), ("oracle", ring["lambda_"], [], oracle)
            ):
                packed, order = shuffle_menu(case, "changed", vectors, answer["language"],
                                             mapping, hidden, sites, masked, rng)
                target.append(packed)
                answer["orders"][stage]["changed"] = order
        answer["construction"] = stats
        evaluator.append(answer)
        print(case, stats, flush=True)
    path = OUT / "evaluator.json"
    dump(path, dict(cases=evaluator))
    for stage, menus in (("primary", primary), ("oracle", oracle)):
        dump(OUT / f"{stage}.input.json", dict(evaluator_sha256=pin(path)["sha256"], packets=menus))


if __name__ == "__main__":
    prepare()
