"""Freeze, release and grade a synthetic-only W102 recovery gate."""

from collections import Counter
from itertools import product
import json
from math import fsum, log
from pathlib import Path
import random
import secrets
import subprocess
import sys
from time import perf_counter

import dial
from gate_solver import CPU_LIMIT, MENU_SIZE, at_emissions, expand, first_classes, shape
from repeated_reset import segment_arcs
import mechanical
from run import ALPHABET, BULK, HERE, LENGTHS, NOTE, RESULTS, ROOT, as_json, menu, pin, prose, utc, w060
from solver import likelihood_table
from source_returns import source_form


SEALED = BULK / "synthetic_gate"
COMMON_INITIAL = "AEIKLMNOPSTV"
GATE_CASES = ("EN", "EN", "FI", "FI")
PROPOSALS = 32768
MIN_MATCH = 1007


def seal(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(content)
    return {"path": str(path.relative_to(ROOT)), **pin(content)}


def key_material(key):
    setting, cut, outer, inner = key
    _, ring, direction = tuple(menu())[setting]
    return ring, direction, cut, outer, inner


def plant_encode(body, key):
    ring, direction, cut, start_outer, start_inner = key_material(key)
    emitted = []
    outer, inner = start_outer, start_inner
    for clock, target in enumerate(body):
        if clock == cut:
            outer, inner = start_outer, start_inner
        travel = dial.directed_step(outer, target, 84, direction)
        if travel == 84:
            return None
        inner = (inner + direction * travel) % 83
        outer = target
        emitted.append(ring[inner])
    return emitted


def physical_encode(body, key):
    ring, direction, cut, start_outer, start_inner = key_material(key)
    result = []
    outer, inner = start_outer, start_inner
    for clock, target in enumerate(body):
        if clock == cut:
            outer, inner = start_outer, start_inner
        if not 0 <= target < 83 or target == outer:
            raise ValueError("Invalid outer movement")
        while outer != target:
            outer = mechanical.one_tooth(outer, 84, direction)
            inner = mechanical.one_tooth(inner, 83, direction)
        result.append(ring[inner])
    return result


def check_search_mappings():
    """Exhaustive one-cut checks on a small in-memory ciphertext per setting."""
    rng = random.Random(102107)
    states = matches = 0
    for q, (_, ring, d) in enumerate(menu()):
        packet = [[rng.randrange(83) for _ in range(7)] for _ in range(3)]
        clock = 2 + q % 3
        cuts = [clock] * len(packet)
        arcs = [dial.cumulative_steps(row, ring, d) for row in packet]
        modeled = shape(packet, arcs, cuts, ring, d)
        groups = segment_arcs(packet, arcs, cuts, 84)
        predicted = {}
        for b, rel in first_classes(groups, ring, d):
            outer, inner = (83 - d * (rel - b)) % 84, d * b % 83
            decoded = expand(modeled, at_emissions(modeled, b, rel, d), d)
            assert (outer, inner) not in predicted
            predicted[(outer, inner)] = decoded
        for outer, inner in product(range(84), range(83)):
            observed = [mechanical.decode(row[:clock], ring, d, outer, inner) +
                        mechanical.decode(row[clock:], ring, d, outer, inner) for row in packet]
            legal = all(83 not in row for row in observed)
            assert legal == ((outer, inner) in predicted)
            if legal:
                assert observed == predicted[(outer, inner)]
                matches += 1
            states += 1
    assert matches > 0
    return {"physical_reset_pairs": states, "legal_exact_decode_pairs": matches}


def protocol():
    section = NOTE.read_text(encoding="utf-8").split("### Follow-up 7", 1)[1].split("## What was run", 1)[0]
    return pin(section.encode("utf-8"))


def freeze():
    tables = {}
    for language in ("EN", "FI"):
        training, _ = w060.halves(language)
        table = likelihood_table(source_form(training, False, True))
        if sys.byteorder != "little":
            table.byteswap()
        tables[language] = seal(SEALED / f"scores_{language}.bin", table.tobytes())
    inputs = [HERE / name for name in ("gate_solver.py", "sealed_evaluator.py", "run.py", "dial.py",
                                      "mechanical.py", "repeated_reset.py", "interior_resets.py",
                                      "source_returns.py", "controls.py")]
    inputs.extend([ROOT / "scripts/work/W060/gate.py", ROOT / "scripts/work/W060/solver.py",
                   ROOT / "scripts/work/W060/replay.py", ROOT / "scripts/work/W091/framing.py",
                   *w060.EDITIONS.values()])
    pins = {str(path.relative_to(ROOT)): pin(path.read_bytes()) for path in inputs}
    result = {"utc": utc(), "protocol": protocol(), "score_tables": tables, "inputs": pins,
              "menu_size": MENU_SIZE, "cpu_limit_seconds": CPU_LIMIT, "reused_reset_checks": check_search_mappings()}
    seal(RESULTS / "gate_freeze.json", as_json(result))
    print("Frozen W102 gate", result["utc"], flush=True)


def verify_freeze():
    frozen = json.loads((RESULTS / "gate_freeze.json").read_bytes())
    assert protocol() == frozen["protocol"]
    for path, digest in frozen["inputs"].items():
        assert pin((ROOT / path).read_bytes()) == digest
    for table in frozen["score_tables"].values():
        assert pin((ROOT / table["path"]).read_bytes()) == {k: table[k] for k in ("bytes", "sha256")}
    return frozen


def draw(heldout, seed):
    rng = random.Random(seed)
    key = (rng.randrange(6), rng.randrange(1, 136), rng.randrange(84), rng.randrange(83))
    leading = ALPHABET.index(rng.choice(COMMON_INITIAL))
    intervals, proposals = [], []
    clear, cipher = [], []
    for length in LENGTHS:
        starts = [i for i in range(len(heldout) - length + 1) if heldout[i] == leading]
        for attempt in range(1, PROPOSALS + 1):
            start = rng.choice(starts)
            stop = start + length
            if any(start < high and stop > low for low, high in intervals):
                continue
            body = list(heldout[start:stop])
            encoded = plant_encode(body, key)
            if encoded is None or any(a == b for a, b in zip(encoded, encoded[1:])):
                continue
            assert physical_encode(body, key) == encoded
            clear.append(body)
            cipher.append(encoded)
            intervals.append((start, stop))
            proposals.append(attempt)
            break
        else:
            raise RuntimeError("Gate plant exceeded its frozen source proposal budget")
    assert len({body[0] for body in cipher}) == 1
    return clear, cipher, key, intervals, proposals, leading


def independent_counts(plaintext, training):
    triples = Counter(zip(training, training[1:], training[2:]))
    context = Counter(zip(training[:-2], training[1:-1]))
    return fsum(log((triples[a, b, c] + 1) / (context[a, b] + 83))
                for row in plaintext for a, b, c in zip(row, row[1:], row[2:]))


def validate_replay(text, key, packet):
    for body, observed in zip(text, packet):
        if physical_encode(body, key) != observed:
            raise ValueError("Physical replay differs from the declared ciphertext")


def grade(work, selections, audit, tables):
    rows = []
    for case in work:
        plain = case["plant_text"]
        original = case["plant_cipher"]
        null = case["null_cipher"]
        validate_replay(plain, case["key"], original)
        poisoned = [row.copy() for row in original]
        poisoned[0][0] = (poisoned[0][0] + 1) % 83
        try:
            validate_replay(plain, case["key"], poisoned)
        except ValueError:
            pass
        else:
            raise AssertionError("Changed ciphertext passed exact replay")
        for a, b in zip(original, null):
            assert len(a) == len(b) and a[0] == b[0] and a[-1] == b[-1]
            assert Counter(zip(a, a[1:])) == Counter(zip(b, b[1:]))
        validations = {}
        for kind, body_packet in (("plant", original), ("null", null)):
            identifier = case[f"{kind}_id"]
            selected = selections[identifier]
            readable = audit[identifier]["readable"]
            row = {"id": identifier, "status": selected["status"], "readable": readable, "verified": False}
            if selected["status"] == "complete":
                body = [[ALPHABET.index(name) for name in text] for text in selected["plaintext"]]
                assert tuple(map(len, body)) == LENGTHS
                validate_replay(body, selected["key"], body_packet)
                for language, training in tables.items():
                    assert independent_counts(body, training) == selected["log_likelihoods"][language]
                row.update(verified=True, selected_key=selected["key"], scores=selected["log_likelihoods"])
                if kind == "plant":
                    errors = [[i, j] for i, (true, read) in enumerate(zip(plain, body))
                              for j, (a, b) in enumerate(zip(true, read)) if a != b]
                    row.update(correct=sum(LENGTHS) - len(errors), residual_positions=errors,
                               residual_equivalence_certified=True,
                               exact_key=tuple(selected["key"]) == case["key"])
            elif selected["status"] == "no_legal":
                assert not readable
            validations[kind] = row
        rows.append({**validations, "language": case["language"], "key": case["key"],
                     "first_source_rank": case["first_source_rank"], "intervals": case["intervals"],
                     "source_proposals": case["source_proposals"], "seed": case["seed"], "null_seed": case["null_seed"]})
    passes = sum(row["plant"].get("correct", 0) >= MIN_MATCH and row["plant"]["verified"] for row in rows)
    completed = all(selections[key]["status"] in ("complete", "no_legal") and
                    selections[key]["evaluated_keys"] == MENU_SIZE for key in selections)
    nulls_clear = all(not row["null"]["readable"] for row in rows)
    return {"gate_passed": passes >= 3 and completed and nulls_clear, "plants_passing": passes,
            "all_eight_completed": completed, "nulls_clear": nulls_clear, "cases": rows}


def run():
    frozen = verify_freeze()
    sources = {lang: tuple(source_form(half, False, True) for half in w060.halves(lang))
               for lang in ("EN", "FI")}
    work, packets = [], {}
    for language in GATE_CASES:
        seed, null_seed = secrets.randbits(128), secrets.randbits(128)
        clear, cipher, key, intervals, proposals, leading = draw(sources[language][1], seed)
        rng = random.Random(null_seed)
        null = [w060.euler_draw(body, rng) for body in cipher]
        assert null != cipher
        plant_id, null_id = secrets.token_hex(8), secrets.token_hex(8)
        work.append({"language": language, "seed": seed, "null_seed": null_seed, "key": key,
                     "intervals": intervals, "source_proposals": proposals, "first_source_rank": leading,
                     "plant_id": plant_id, "null_id": null_id, "plant_text": clear,
                     "plant_cipher": cipher, "null_cipher": null})
        packets[plant_id], packets[null_id] = cipher, null
    order = list(packets)
    secrets.SystemRandom().shuffle(order)
    release = [seal(SEALED / f"input_{identifier}.json", as_json({"id": identifier, "ciphertext": packets[identifier]}))
               for identifier in order]
    release_pin = seal(RESULTS / "gate_release.json", as_json({"utc": utc(), "packets": release}))
    selections, selection_pins = {}, {}
    for identifier, item in zip(order, release):
        begun = perf_counter()
        try:
            returned = subprocess.run([sys.executable, "-B", str(HERE / "gate_solver.py"), item["path"],
                                       frozen["score_tables"]["EN"]["path"], frozen["score_tables"]["FI"]["path"]],
                                      check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                      timeout=360, cwd=ROOT)
            result = json.loads(returned.stdout)
            assert result["id"] == identifier
        except subprocess.TimeoutExpired:
            result = {"id": identifier, "status": "cap", "evaluated_keys": 0}
        except subprocess.CalledProcessError as error:
            result = {"id": identifier, "status": "error", "evaluated_keys": 0,
                      "stderr": error.stderr.decode("utf-8", errors="replace")}
        result["wall_seconds"] = perf_counter() - begun
        selections[identifier] = result
        selection_pins[identifier] = seal(SEALED / f"output_{identifier}.json", as_json(result))
    selection_seal = seal(RESULTS / "gate_selection_seal.json", as_json({"utc": utc(), "outputs": selection_pins}))
    print(f"Sealed {len(selections)} anonymous outputs at {utc()}. Awaiting blind readability review.", flush=True)
    if input().strip() != "review sealed":
        raise ValueError("The evaluator must receive the explicit review seal after manual assessment")
    audit_path = RESULTS / "gate_readability.json"
    audit_bytes = audit_path.read_bytes()
    audit = json.loads(audit_bytes)
    assert set(audit["review"]) == set(selections)
    for item in audit["review"].values():
        assert isinstance(item["readable"], bool)
    freeze_pin = {"path": "results/work/W102/gate_freeze.json", **pin((RESULTS / "gate_freeze.json").read_bytes())}
    result = grade(work, selections, audit["review"], {lang: parts[0] for lang, parts in sources.items()})
    result.update(revealed_utc=utc(), freeze=freeze_pin, release=release_pin, selection_seal=selection_seal,
                  readability={"path": str(audit_path.relative_to(ROOT)), **pin(audit_bytes)})
    seal(RESULTS / "gate_receipt.json", as_json(result))
    print(f"Gate passed: {result['gate_passed']}; qualifying plants: {result['plants_passing']}", flush=True)


if __name__ == "__main__":
    {"freeze": freeze, "run": run}[sys.argv[1]]()
