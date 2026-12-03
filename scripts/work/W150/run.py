"""Fit glyph charts, seal held-out predictions, and verify against revealed sources."""

import argparse
import itertools
import json
import resource
import subprocess
import time
from collections import Counter
from functools import lru_cache

from prepare import ALPHABET, ARMS, CASES, GENERATED, HERE, RESULTS, TRAINING, read, sha, utc, write

MODELS = ("variable", "omission")
NATIVE = {"primary": GENERATED / "solve", "audit": GENERATED / "audit"}
ALPHABET_ASCII = str.maketrans("ÅÄÖ", "012")
TINY = (["A", "B", "AA", "AB", "BA"], [2, 1])
TRAIN_CPU = 7.5
JOINT_CPU = 3.5
AUDIT_CPU = 3.5


def cpu():
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + child.ru_utime + child.ru_stime


def invoke(route, mode, model, units, capacity, windows, seconds, queries=((-1, -1),)):
    if seconds <= 0.025:
        return dict(results=[{"status": "CAP"}], nodes=0, cpu=0.0, charged=0.0)
    header = f"{mode} {int(model == 'omission')} {seconds:.6f}"
    header += f" {len(units)} {len(capacity)} {len(windows)} {len(queries)}"
    records = [header, " ".join(units), " ".join(map(str, capacity))]
    for window in windows:
        glyphs = window["glyphs"]
        records.append(f"{len(glyphs)} {window['source']} " + " ".join(map(str, glyphs)))
    records.extend(f"{glyph} {value}" for glyph, value in queries)
    wire = "\n".join(records).translate(ALPHABET_ASCII) + "\n"
    began = cpu()
    native = subprocess.run([NATIVE[route]], input=wire, text=True, capture_output=True, check=True,
                            timeout=180)
    report = json.loads(native.stdout)
    report["charged"] = cpu() - began
    return report


def value_string(value, units):
    return units[value] if value >= 0 else None


def key_witness(model, units, capacity, windows, key):
    """Recover cuts and emitted-letter offsets by a literal walk with a fixed key."""
    used = {glyph for window in windows for glyph in window["glyphs"]}
    assert len(key) == 83 and all((value >= 0) == (glyph in used) for glyph, value in enumerate(key))
    counts = Counter(key[glyph] for glyph in used)
    legal = {i: count for i, count in enumerate(capacity if model == "omission" else [1] * len(units))}
    assert all(value in legal and count <= legal[value] for value, count in counts.items())

    def window_path(window):
        letters = window["source"]
        glyphs = window["glyphs"]
        assert all(left != right for left, right in zip(glyphs, glyphs[1:]))
        values = tuple(units[key[glyph]] for glyph in glyphs)

        @lru_cache(maxsize=None)
        def walk(i, p):
            if i == len(glyphs):
                return () if p == len(letters) else None
            value = values[i]
            options = []
            if model == "variable":
                if letters.startswith(value, p):
                    options.append((value, 0))
            else:
                for width in (1, 2, 3):
                    trial = letters[p:p + width]
                    position = trial.find(value)
                    if len(trial) == width and position >= 0:
                        options.append((trial, position))
            for block, emission in options:
                stop = p + len(block)
                remaining = len(values) - i - 1
                if remaining <= len(letters) - stop <= 3 * remaining:
                    tail = walk(i + 1, stop)
                    if tail is not None:
                        return ((block, emission),) + tail
            return None

        path = walk(0, 0)
        assert path is not None and "".join(block for block, _ in path) == letters
        if model == "variable":
            reverse = {value: glyph for glyph, value in enumerate(key) if value >= 0}
            assert [reverse[units.index(block)] for block, _ in path] == glyphs
        else:
            assert all(block[position] == value for (block, position), value in zip(path, values))
        return path

    return [window_path(window) for window in windows]


def negative_queries(primary, units, capacity, windows, model):
    result = primary["results"][0]
    status = result["status"]
    if status != "SAT":
        return [(-1, -1)] if status == "UNSAT" else []
    key = result["key"]
    key_witness(model, units, capacity, windows, key)
    checks = []
    for query in result.get("alternatives", ()):
        glyph = query["glyph"]
        counterexample = query["result"]
        if counterexample["status"] == "SAT":
            other = counterexample["key"]
            key_witness(model, units, capacity, windows, other)
            assert key[glyph] != other[glyph]
        elif counterexample["status"] == "UNSAT":
            checks.append((glyph, key[glyph]))
    return checks


def audit(primary, units, capacity, windows, model, seconds):
    queries = negative_queries(primary, units, capacity, windows, model)
    if not queries:
        return dict(results=[], nodes=0, cpu=0., charged=0., queries=[])
    independent = invoke("audit", "feasible", model, units, capacity, windows, seconds, queries)
    for result in independent["results"]:
        if result["status"] == "SAT":
            key_witness(model, units, capacity, windows, result["key"])
            raise AssertionError(f"Exact routes disagree on {model}: {queries}")
    independent["queries"] = queries
    return independent


def certified(result, independent, units):
    fit = result["results"][0]
    negatives = {glyph for (glyph, _), answer in zip(independent["queries"], independent["results"])
                 if answer["status"] == "UNSAT"}
    forced = {}
    variable = set()
    status = fit["status"]
    key = fit.get("key")
    if status == "UNSAT" and -1 not in negatives:
        status = "UNKNOWN"
    if key is not None:
        for glyph in negatives:
            forced[glyph] = units[key[glyph]]
        for query in fit.get("alternatives", ()):
            if query["result"]["status"] == "SAT":
                variable.update(i for i, value in enumerate(query["result"]["key"]) if value != key[i])
    assert not variable.intersection(forced)
    covered = sum(value >= 0 for value in key) if key else 0
    aliases = covered - len({value for value in key if value >= 0}) if key else None
    complete = status == "UNSAT" or (status == "SAT" and covered == len(forced) + len(variable))
    return dict(status=status, complete=complete, forced=forced, variable=sorted(variable),
                bound=covered, aliases=aliases)


def earliest(glyphs, forced):
    for start in range(len(glyphs)):
        parts = []
        total = 0
        for stop in range(start, len(glyphs)):
            unit = forced.get(glyphs[stop])
            if unit is None:
                break
            parts.append(unit)
            total += len(unit)
            if total >= 8:
                return dict(start=start, stop=stop + 1, context="".join(parts)[:8], units=parts)
    return None


def omission_prediction(window, anchor, inferred):
    if inferred["status"] == "UNSAT":
        return dict(status="ABSTAIN", reason="training unsatisfiable")
    if window["length"] > len(window["glyphs"]):
        return dict(status="ABSTAIN", reason="free omitted letter")
    stop = anchor + 8
    if stop > len(window["glyphs"]):
        return dict(status="ABSTAIN", reason="fewer than eight letters remain")
    glyphs = window["glyphs"][anchor:stop]
    values = [inferred["forced"].get(glyph) for glyph in glyphs]
    if all(value is not None for value in values):
        return dict(status="PREDICT", context="".join(values))
    if inferred["complete"] or set(glyphs).intersection(inferred["variable"]):
        return dict(status="ABSTAIN", reason="unseen or variable binding")
    return dict(status="UNKNOWN", reason="incomplete binding projection")


def omissions_alone(window, inferred):
    if window["length"] != len(window["glyphs"]):
        return None
    return earliest(window["glyphs"], inferred["forced"])


def train_packet(units, capacity, packet):
    started = cpu()
    windows = packet["windows"]
    disclosed = windows[:TRAINING]
    assert all(row["source"] is not None for row in disclosed)
    assert all(row["source"] is None for row in windows[TRAINING:])
    primary = {model: invoke("primary", "project", model, units, capacity, disclosed, TRAIN_CPU)
               for model in MODELS}
    audits = {model: audit(primary[model], units, capacity, disclosed, model, AUDIT_CPU)
              for model in MODELS}
    inferred = {model: certified(primary[model], audits[model], units) for model in MODELS}
    variable, omission = (inferred[model] for model in MODELS)
    predictions = []
    for window in windows[TRAINING:]:
        proposal = earliest(window["glyphs"], variable["forced"])
        predictions.append(dict(variable=proposal, omission_own=omissions_alone(window, omission),
                                omission_at_anchor=omission_prediction(window, proposal["start"], omission)
                                if proposal else None))
    return dict(case=packet["case"], arm=packet["arm"], primary=primary, audit=audits,
                inferred=inferred, predictions=predictions, charged=cpu() - started)


def verify_provenance(book, packet, answer):
    from prepare import WIDTH, capacity, chart, rng

    arm = packet["arm"]
    used = Counter()
    for i, (window, true) in enumerate(zip(packet["windows"], answer["windows"])):
        blocks = true["blocks"]
        glyphs = window["glyphs"]
        assert glyphs == true["glyphs"] and len(glyphs) == len(blocks) == WIDTH
        assert all(a != b for a, b in zip(glyphs, glyphs[1:]))
        assert all(1 <= len(block) <= 3 for block in blocks)
        assert window["length"] == sum(map(len, blocks))
        if i < TRAINING:
            assert window["source"] == "".join(blocks)
        if arm == "units":
            assert [answer["key"][piece] for piece in blocks] == glyphs
        elif arm == "omissions":
            emitted = [block[k] for block, k in zip(blocks, true["emission"])]
            for glyph, letter in zip(glyphs, emitted):
                assert glyph in answer["key"][letter]
                used[glyph] += 1
        elif arm == "renamed":
            chart_seed = rng(book["edition"], packet["case"], "unit-chart")
            original = dict(zip(book["units"], chart(chart_seed)))
            names = true["rename"]
            assert sorted(names) == list(range(83))
            assert [names[original[piece]] for piece in blocks] == glyphs

    if arm == "omissions":
        pools = answer["key"]
        assert [len(pools[x]) for x in ALPHABET[book["edition"]]] == capacity(book["edition"])
        assert len({g for pool in pools.values() for g in pool}) == sum(capacity(book["edition"]))
    return len(used) if arm == "omissions" else None


def replay_prediction(prediction, window, true, fit_path=None):
    if prediction is None:
        return None
    start, stop = prediction["start"], prediction["stop"]
    units = prediction["units"]
    assert len(units) == stop - start
    assert "".join(units)[:8] == prediction["context"]
    text = "".join(true["blocks"][start:])
    boundary_exact = units == true["blocks"][start:stop]
    if fit_path is not None:
        assert tuple(units) == tuple(piece for piece, _ in fit_path[start:stop])
    return dict(correct=text[:8] == prediction["context"], physical_units_equal=boundary_exact,
                joint_replay=fit_path is not None)


def reveal_packet(book, packet, answer, sealed):
    started = cpu()
    plant_alias_glyphs = verify_provenance(book, packet, answer)
    units = book["units"]
    capacity = book["capacity"]
    windows = [dict(glyphs=window["glyphs"], source="".join(true["blocks"]))
               for window, true in zip(packet["windows"], answer["windows"])]
    detail = {}
    fit_path = None
    for model in MODELS:
        prior = sealed["inferred"][model]
        if prior["status"] == "UNSAT":
            detail[model] = dict(status="UNSAT", reason="certified training subset")
            continue
        joint = invoke("primary", "feasible", model, units, capacity, windows, JOINT_CPU)
        remaining = AUDIT_CPU - sealed["audit"][model]["charged"]
        checked = audit(joint, units, capacity, windows, model, remaining)
        joint_status = certified(joint, checked, units)["status"]
        detail[model] = dict(status=joint_status, primary=joint, audit=checked)
        if joint_status == "SAT" and model == "variable":
            fit_path = key_witness(model, units, capacity, windows, joint["results"][0]["key"])

    grades = []
    for i, sealed_prediction in enumerate(sealed["predictions"], TRAINING):
        proposal = sealed_prediction["variable"]
        fits = replay_prediction(proposal, windows[i], answer["windows"][i],
                                 fit_path[i] if fit_path else None)
        rival = sealed_prediction["omission_at_anchor"]
        grade = False
        if fits and fits["correct"] and fits["joint_replay"]:
            grade = rival["status"] == "ABSTAIN" or (
                rival["status"] == "PREDICT" and rival["context"] != proposal["context"]
            )
        grades.append(dict(score=fits, exclusive=grade))

    charged = sealed["charged"] + cpu() - started
    assert charged < 30, (book["edition"], packet["case"], packet["arm"], charged)
    qualified = any(grade["exclusive"] for grade in grades)
    maybe = not qualified and (
        not sealed["inferred"]["variable"]["complete"]
        or detail["variable"]["status"] in ("UNKNOWN", "CAP")
        or any(grade["score"] and grade["score"]["correct"] and prediction["omission_at_anchor"]["status"] == "UNKNOWN"
               for grade, prediction in zip(grades, sealed["predictions"]))
    )
    return dict(case=packet["case"], arm=packet["arm"], detail=detail, grades=grades,
                qualified=qualified, uncertain=bool(maybe), charged=charged,
                plant_used_alias_glyphs=plant_alias_glyphs)


def public_book(edition):
    return read(GENERATED / f"primary_{edition}_input.json")


def run_train(edition):
    book = public_book(edition)
    records = []
    directory = GENERATED / f"primary_{edition}_training"
    directory.mkdir(exist_ok=True)
    for packet in book["packets"]:
        path = directory / f"{packet['case']:02d}_{packet['arm']}.json"
        if path.exists():
            record = read(path)
        else:
            record = train_packet(book["units"], book["capacity"], packet)
            write(path, record)
        records.append(record)
        print(edition, packet["case"], packet["arm"], round(record["charged"], 4),
              {model: (record["inferred"][model]["status"], len(record["inferred"][model]["forced"]))
               for model in MODELS}, flush=True)
    write(GENERATED / f"primary_{edition}_sealed.json",
          dict(edition=edition, time=utc(), inputs=sha((GENERATED / f"primary_{edition}_input.json").read_bytes()),
               records=records))


def seal():
    artifacts = [GENERATED / f"primary_{edition}_sealed.json" for edition in ALPHABET]
    files = {path.name: sha(path.read_bytes()) for path in artifacts}
    write(RESULTS / "seal.json", dict(time=utc(), sha256=files))


def run_reveal(edition):
    path = GENERATED / f"primary_{edition}_sealed.json"
    assert sha(path.read_bytes()) == read(RESULTS / "seal.json")["sha256"][path.name]
    sealed = read(path)
    book = public_book(edition)
    assert sha((GENERATED / f"primary_{edition}_input.json").read_bytes()) == sealed["inputs"]
    answers = read(GENERATED / f"primary_{edition}_answer.json")
    assert len(answers["packets"]) == len(book["packets"]) == CASES * len(ARMS)
    records = []
    for packet, answer, record in zip(book["packets"], answers["packets"], sealed["records"]):
        assert (packet["case"], packet["arm"]) == (answer["case"], answer["arm"]) == (record["case"], record["arm"])
        graded = reveal_packet(book, packet, answer, record)
        records.append(graded)
        print(edition, packet["case"], packet["arm"], graded["qualified"], graded["uncertain"],
              round(graded["charged"], 4), flush=True)
    write(GENERATED / f"primary_{edition}_graded.json", dict(edition=edition, time=utc(), records=records))


def brute(windows, model, units, capacity, forbidden):
    """Tiny exhaustive keys and cut vectors. This oracle has no propagation."""
    symbols = sorted({glyph for window in windows for glyph in window["glyphs"]})
    for trial in itertools.product(range(len(capacity) if model == "omission" else len(units)),
                                   repeat=len(symbols)):
        binding = dict(zip(symbols, trial))
        if binding.get(forbidden[0]) == forbidden[1]:
            continue
        cap = capacity if model == "omission" else [1] * len(units)
        if any(count > cap[value] for value, count in Counter(trial).items()):
            continue

        def fits(window):
            glyphs, source = window["glyphs"], window["source"]
            if any(a == b for a, b in zip(glyphs, glyphs[1:])):
                return False
            for lengths in itertools.product((1, 2, 3), repeat=len(glyphs)):
                if sum(lengths) != len(source):
                    continue
                start = 0
                valid = True
                for glyph, length in zip(glyphs, lengths):
                    value = units[binding[glyph]]
                    block = source[start:start + length]
                    valid &= value in block if model == "omission" else value == block
                    start += length
                if valid:
                    return True
            return False

        if all(fits(window) for window in windows):
            yield binding


def tiny():
    began = cpu()
    units, capacity = TINY
    cases = []
    for size, glyphs in ((2, [0, 1]), (3, [0, 1, 0]), (3, [1, 2, 0])):
        for length in range(size, min(2 * size, 6) + 1):
            for letters in itertools.product("AB", repeat=length):
                first = dict(glyphs=glyphs, source="".join(letters))
                cases.append([first])
                if size == 3 and length in (4, 5):
                    second = dict(glyphs=[1, 0, 1], source="".join(reversed(letters)))
                    cases.append([first, second])
    cases.append([dict(glyphs=[0, 0], source="AA")])
    cases.append([dict(glyphs=[0, 1, 0], source="AB")])
    cases.append([dict(glyphs=[0, 1], source="AAAAAAA")])
    counts = Counter()
    for windows in cases:
        for model in MODELS:
            choices = len(capacity) if model == "omission" else len(units)
            glyphs = sorted({glyph for row in windows for glyph in row["glyphs"]})
            queries = [(-1, -1)] + [(glyph, value) for glyph in glyphs for value in range(choices)]
            all_keys = list(brute(windows, model, units, capacity, (-1, -1)))
            expected = ["SAT" if any(key.get(glyph) != value for key in all_keys) else "UNSAT"
                        for glyph, value in queries]
            for route in NATIVE:
                native = invoke(route, "feasible", model, units, capacity, windows, 3, queries)
                assert [result["status"] for result in native["results"]] == expected, (route, windows, model)
                for result, (glyph, value) in zip(native["results"], queries):
                    if result["status"] == "SAT":
                        witness = result["key"]
                        assert glyph < 0 or witness[glyph] != value
                        key_witness(model, units, capacity, windows, witness)
                counts[route] += len(queries)
            projected = invoke("primary", "project", model, units, capacity, windows, 3)
            checked = audit(projected, units, capacity, windows, model, 3)
            inference = certified(projected, checked, units)
            assert inference["complete"] and (inference["status"] == "SAT") == bool(all_keys)
            truth = {glyph: units[all_keys[0][glyph]] for glyph in glyphs
                     if all_keys and all(key[glyph] == all_keys[0][glyph] for key in all_keys)}
            assert inference["forced"] == truth
            counts["projections"] += 1
    write(RESULTS / "tiny.json", dict(time=utc(), windows=len(cases), counts=counts, cpu=cpu() - began))
    print(dict(cases=len(cases), counts=counts, cpu=cpu() - began))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("tiny", "train", "seal", "reveal"))
    parser.add_argument("edition", choices=ALPHABET, nargs="?")
    args = parser.parse_args()
    if args.stage == "tiny":
        tiny()
    elif args.stage == "train":
        run_train(args.edition)
    elif args.stage == "seal":
        seal()
    else:
        run_reveal(args.edition)


if __name__ == "__main__":
    main()
