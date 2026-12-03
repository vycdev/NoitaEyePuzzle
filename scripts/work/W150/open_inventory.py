"""Fresh W150 inventory and crib-dose comparison."""

import argparse
import itertools
import os
import subprocess
from collections import Counter
from itertools import accumulate

import prepare
import run

ROOT = prepare.ROOT
HERE = prepare.HERE
GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS
DOSES = (2, 4, 6)
VARIANTS = ("pinned", "open")
STATES = ("units", "omissions")
CAPACITY = 1536


def build():
    """Compile the frozen search routes with a wider value bitset, keeping 83 glyphs."""
    directory = GENERATED / "open_native"
    directory.mkdir(exist_ok=True)
    env = dict(os.environ, TMPDIR=str(directory))
    replacements = {
        "wire.hpp": (
            ("using Domain = std::bitset<chart_size>;",
             f"constexpr int value_limit = {CAPACITY};\nusing Domain = std::bitset<value_limit>;"),
        ),
        "solve.cpp": (("std::array<int, chart_size> bound{}", "std::array<int, value_limit> bound{}"),
                      ("size_t best = chart_size + 1;", "size_t best = value_limit + 1;")),
        "audit.cpp": (("int fewest = chart_size + 1;", "int fewest = value_limit + 1;"),),
    }
    for name, changes in replacements.items():
        current = (HERE / name).read_text()
        for old, new in changes:
            assert current.count(old) == 1
            current = current.replace(old, new)
        (directory / name).write_text(current)
    for name in ("solve", "audit"):
        subprocess.run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Wpedantic",
                        str(directory / f"{name}.cpp"), "-o", str(directory / name)],
                       env=env, check=True)


def r(edition, case, role):
    return prepare.rng(edition, case, role, cohort="open")


def generate(edition):
    book = run.public_book(edition)
    old = prepare.read(GENERATED / f"primary_{edition}_answer.json")
    assert prepare.read(RESULTS / "seal.json")["sha256"]
    source_text = (ROOT / prepare.CORPUS[edition]).read_text(encoding="utf-8-sig")
    runes = prepare.verse(edition, source_text)
    assert prepare.inventory(edition, runes) == book["units"]
    source, candidates = prepare.late_book(runes, book["units"])
    taken = {rune: [] for rune in source}
    for packet in old["packets"]:
        if packet["arm"] == "units":
            for window in packet["windows"]:
                rune, start, stop, _, _ = window["location"]
                taken[rune].append((start, stop))
    packets = []
    answers = []
    for case in range(prepare.CASES):
        cribs = prepare.choose_cribs(candidates, taken, r(edition, case, "source"))
        units = dict(zip(book["units"], prepare.chart(r(edition, case, "unit-chart"))))
        perm = prepare.chart(r(edition, case, "omission-chart"))
        pool_offsets = list(accumulate(book["capacity"], initial=0))
        aliases = {letter: perm[a:b] for letter, a, b in
                   zip(prepare.ALPHABET[edition], pool_offsets, pool_offsets[1:])}
        v_rows = []
        h_rows = []
        for i, crib in enumerate(cribs):
            lengths = list(map(len, crib.units))
            plain = "".join(crib.units)
            v_rows.append(dict(glyphs=[units[piece] for piece in crib.units], blocks=list(crib.units),
                               location=crib.location))
            random = r(edition, case, f"omission-window-{i}")
            random.shuffle(lengths)
            offsets = list(accumulate(lengths, initial=0))
            blocks = [plain[a:b] for a, b in zip(offsets, offsets[1:])]
            glyphs = []
            positions = []
            for block in blocks:
                position = random.randrange(len(block))
                current = block[position]
                pool = [glyph for glyph in aliases[current] if glyphs[-1:] != [glyph]]
                glyphs.append(random.choice(pool))
                positions.append(position)
            h_rows.append(dict(glyphs=glyphs, blocks=blocks, emission=positions, location=crib.location))
        for arm, rows, key in zip(STATES, (v_rows, h_rows), (units, aliases)):
            input_rows = [dict(glyphs=row["glyphs"], length=sum(map(len, row["blocks"])),
                               source="".join(row["blocks"]) if i < max(DOSES) else None)
                          for i, row in enumerate(rows)]
            packets.append(dict(case=case, arm=arm, windows=input_rows))
            answers.append(dict(case=case, arm=arm, windows=rows, key=key))
    shared = dict(edition=edition, units=book["units"], capacity=book["capacity"])
    prepare.write(GENERATED / f"open_{edition}_input.json", dict(shared, packets=packets))
    prepare.write(GENERATED / f"open_{edition}_answer.json", dict(shared, packets=answers))


def inventory(variant, pinned, windows):
    if variant == "pinned":
        return pinned
    return sorted({text[i:i + length] for row in windows for text in [row["source"]]
                   for length in (1, 2, 3) for i in range(len(text) + 1 - length)})


def register():
    directory = GENERATED / "open_native"
    run.NATIVE["open_primary"] = directory / "solve"
    run.NATIVE["open_audit"] = directory / "audit"


def variant_fit(stage, variant, model, declared, capacity, windows, limit, audit_limit):
    units = inventory(variant, declared, windows)
    assert len(units) <= CAPACITY
    if variant == "pinned":
        result = run.invoke("primary", stage, model, units, capacity, windows, limit)
        checked = run.audit(result, units, capacity, windows, model, audit_limit)
    else:
        result = run.invoke("open_primary", stage, model, units, capacity, windows, limit)
        queries = run.negative_queries(result, units, capacity, windows, model)
        checked = dict(queries=queries, results=[], nodes=0, cpu=0.0, charged=0.0)
        if queries:
            checked.update(run.invoke("open_audit", "feasible", model, units, capacity,
                                      windows, audit_limit, queries))
            assert all(row["status"] != "SAT" for row in checked["results"])
    inferred = run.certified(result, checked, units)
    has_cap = any(row["status"] == "CAP" for row in result["results"])
    has_cap |= any(query["result"]["status"] == "CAP" for query in result["results"][0].get("alternatives", ()))
    has_cap |= len(checked["queries"]) > len(checked["results"])
    has_cap |= any(row["status"] == "CAP" for row in checked["results"])
    return dict(result=result, audit=checked, inferred=inferred, inventory=len(units), cap=has_cap)


def validate_wide():
    """Cross-check both wide builds with active values placed above index 83."""
    register()
    filler = ["C" + a + b for a, b in itertools.product("ABCDEFGHIJKLMNOPQRSTUVWXYZ", repeat=2)]
    base, capacity = run.TINY
    extended = filler + base
    menus = 0
    for letters in itertools.product("AB", repeat=4):
        for size in (1, 2):
            window = dict(glyphs=[1, 0, 1], source="".join(letters))
            windows = [window] if size == 1 else [window, dict(glyphs=[0, 1], source="".join(letters))]
            oracle = list(run.brute(windows, "variable", base, capacity, (-1, -1)))
            expected = {glyph: base[oracle[0][glyph]] for glyph in (0, 1)
                        if oracle and all(key[glyph] == oracle[0][glyph] for key in oracle)}
            result = run.invoke("open_primary", "project", "variable", extended, capacity, windows, 1)
            queries = run.negative_queries(result, extended, capacity, windows, "variable")
            independent = (run.invoke("open_audit", "feasible", "variable", extended, capacity,
                                      windows, 1, queries) if queries else {"results": []})
            independent["queries"] = queries
            assert all(cell["status"] == "UNSAT" for cell in independent["results"])
            inferred = run.certified(result, independent, extended)
            assert inferred["complete"] and (inferred["status"] == "SAT") == bool(oracle)
            assert inferred["forced"] == expected
            menus += 1
    prepare.write(RESULTS / "wide_values.json", dict(time=prepare.utc(), cases=menus,
                                                    values=len(extended), offset=len(filler)))


def fit_packet(book, packet):
    started = run.cpu()
    rows = []
    windows = packet["windows"]
    held = windows[-2:]
    assert all(window["source"] is None for window in held)
    for dose in DOSES:
        training = windows[:dose]
        if any(window["length"] == len(window["glyphs"]) for window in held):
            h = variant_fit("project", "pinned", "omission", book["units"], book["capacity"],
                            training, 0.6, 0.3)["inferred"]
        else:
            h = {"status": "UNREQUESTED"}
        for variant in VARIANTS:
            fit = variant_fit("project", variant, "variable", book["units"], book["capacity"],
                              training, 2., 1.)
            predictions = []
            for window in held:
                call = run.earliest(window["glyphs"], fit["inferred"]["forced"])
                rival = run.omission_prediction(window, call["start"], h) if call else None
                predictions.append(dict(variable=call, omission_at_anchor=rival))
            rows.append(dict(dose=dose, variant=variant, train=fit, predictions=predictions))
    return dict(case=packet["case"], arm=packet["arm"], rows=rows, cpu=run.cpu() - started)


def train(edition):
    register()
    path = GENERATED / f"open_{edition}_input.json"
    book = prepare.read(path)
    rows = []
    for packet in book["packets"]:
        record = fit_packet(book, packet)
        rows.append(record)
        print(edition, record["case"], record["arm"], round(record["cpu"], 3), flush=True)
    prepare.write(GENERATED / f"open_{edition}_sealed.json",
                  dict(time=prepare.utc(), input_sha=prepare.sha(path.read_bytes()), records=rows))


def seal():
    artifacts = [GENERATED / f"open_{edition}_sealed.json" for edition in prepare.ALPHABET]
    files = {path.name: prepare.sha(path.read_bytes()) for path in artifacts}
    prepare.write(RESULTS / "open_seal.json", dict(time=prepare.utc(), sha256=files))


def adjudicate(book, packet, answer, record):
    started = run.cpu()
    run.verify_provenance(book, packet, answer)
    full = [dict(glyphs=window["glyphs"], source="".join(true["blocks"]))
            for window, true in zip(packet["windows"], answer["windows"])]
    compact = []
    for row in record["rows"]:
        dose, variant = row["dose"], row["variant"]
        model = row["train"]["inferred"]
        input_rows = full[:dose] + full[-2:]
        grade = []
        joint_status = model["status"]
        joint_cap = False
        path = None
        if joint_status != "UNSAT":
            joint = variant_fit("feasible", variant, "variable", book["units"], book["capacity"],
                                input_rows, 1., 0.5)
            joint_status = joint["inferred"]["status"]
            joint_cap = joint["cap"]
            if joint_status == "SAT":
                units = inventory(variant, book["units"], input_rows)
                key = joint["result"]["results"][0]["key"]
                path = run.key_witness("variable", units, book["capacity"], input_rows, key)[-2:]
        for i, call in enumerate(row["predictions"]):
            replay = run.replay_prediction(call["variable"], full[-2 + i], answer["windows"][-2 + i],
                                           path[i] if path else None)
            h = call["omission_at_anchor"]
            success = bool(replay and replay["correct"] and replay["joint_replay"]
                           and (h["status"] == "ABSTAIN" or
                                (h["status"] == "PREDICT" and h["context"] != call["variable"]["context"])))
            grade.append(dict(prediction=call, replay=replay, success=success))
        any_success = any(x["success"] for x in grade)
        unknown = not any_success and (
            not model["complete"] or joint_status in ("UNKNOWN", "CAP")
            or any(x["replay"] and x["replay"]["correct"] and
                   x["prediction"]["omission_at_anchor"]["status"] == "UNKNOWN" for x in grade)
        )
        compact.append(dict(dose=dose, variant=variant, train=model["status"], joint=joint_status,
                            certified=len(model["forced"]), bound=model["bound"], grade=grade,
                            success=any_success, unknown=bool(unknown), inventory=row["train"]["inventory"],
                            cap=bool(joint_cap or row["train"]["cap"])))
    seconds = record["cpu"] + run.cpu() - started
    assert seconds < 30, (book["edition"], packet["case"], packet["arm"], seconds)
    return dict(case=packet["case"], arm=packet["arm"], rows=compact, cpu=seconds,
                source_lengths=[window["length"] for window in packet["windows"]])


def reveal(edition):
    register()
    path = GENERATED / f"open_{edition}_sealed.json"
    data = prepare.read(RESULTS / "open_seal.json")
    assert prepare.sha(path.read_bytes()) == data["sha256"][path.name]
    sealed = prepare.read(path)
    public = GENERATED / f"open_{edition}_input.json"
    assert sealed["input_sha"] == prepare.sha(public.read_bytes())
    book = prepare.read(public)
    secret = prepare.read(GENERATED / f"open_{edition}_answer.json")
    graded = []
    for packet, answer, record in zip(book["packets"], secret["packets"], sealed["records"]):
        assert (packet["case"], packet["arm"]) == (answer["case"], answer["arm"]) == (record["case"], record["arm"])
        graded.append(adjudicate(book, packet, answer, record))
    assert len(graded) == prepare.CASES * len(STATES)
    stem = f"open_{edition}"
    prepare.write(RESULTS / f"{stem}.json", dict(time=prepare.utc(), rows=graded))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "check", "generate", "train", "seal", "reveal"))
    parser.add_argument("edition", choices=prepare.ALPHABET, nargs="?")
    args = parser.parse_args()
    if args.stage in ("generate", "train", "reveal"):
        {"generate": generate, "train": train, "reveal": reveal}[args.stage](args.edition)
    else:
        {"build": build, "check": validate_wide, "seal": seal}[args.stage]()


if __name__ == "__main__":
    main()
