"""Run the fixed-space practice pilot and one authorized structural Eye check."""

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from hashlib import sha256
from io import StringIO
from itertools import pairwise, product
import json
import os
from pathlib import Path
from random import Random
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time
from importlib.metadata import version

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/spaceclass_2029_20261128"
WORK = OUT / "generated"
PRICE = ROOT / "results/schedprice_2027_20261128"
WINDOW = ROOT / "results/windowimply_2013_20261128"
LAYOUT = ROOT / "results/windowlegal_2011_20261128"
PREVIOUS = ROOT / "results/windowtie_2028_20261128"
EYE = ROOT / "data/derived/trigrams.csv"
EYE_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LEDGER = ("notes/IDEAS.md", "notes/EYE_FACTS.md", "notes/HOMOPHONES.md", "research-map.html")
TAGS = tuple(f"price-{lang}{i}" for lang in ("en", "fi") for i in range(1, 5))
N_GLYPHS = 83
SOURCE_SPACE = 26
POSITIVE_SIZES = (12, 14, 16, 18, 13, 15, 17, 18)
RELABELS = 8
CAP = 65
MAX_WORD = 20

for name in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME"):
    os.environ[name] = str(WORK)
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

from fs1883_geometry import forks
from sc2029_model import (
    component_audit, enumerate_spaces, literal_component_check, minimal_core, observed_counts, violations,
)
from sp2027_model import edges, prefix_edges


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, row):
    assert not path.exists(), path
    temp = WORK / f".{path.name}.tmp"
    temp.write_text(json.dumps(row, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def digest(content):
    return dict(bytes=len(content), sha256=sha256(content).hexdigest())


def pin(path):
    return dict(path=str(path.relative_to(ROOT)), **digest(path.read_bytes()))


def utc():
    return datetime.now(timezone.utc).isoformat()


def elapsed():
    start = read(OUT / "START.json")
    initial_gap = (datetime.fromisoformat(start["clock_sample_utc"])
                   - datetime.fromisoformat(start["utc"])).total_seconds()
    return clock_gettime(CLOCK_UPTIME_RAW) - start["uptime_seconds"] + initial_gap


def remaining(reserve=15):
    seconds = read(OUT / "START.json")["hard_awake_seconds"] - elapsed() - reserve
    if seconds <= 0:
        raise TimeoutError("The 9,000-second awake limit was reached.")
    return seconds


def receipt(name, **fields):
    remaining(0)
    row = dict(utc=utc(), awake_seconds=round(elapsed(), 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def begin(stage):
    remaining()
    if stage or not (OUT / "STAGE0_START.json").exists():
        receipt(f"STAGE{stage}_START", status="STARTED")
    return process_time()


def rng(label):
    return Random(int.from_bytes(sha256(f"sc2029-v1/{label}".encode()).digest()[:8], "big"))


def settings():
    trimmed = read(WINDOW / "FREEZE.json")["layout"]
    original = read(LAYOUT / "EYE_LAYOUT.json")
    ties = read(PRICE / "TIES.json")
    assert trimmed["windows"] == ties["trim_windows"]
    for key in ("opening_pairs", "opening_tree"):
        assert original[key] == trimmed[key] == ties[key]
    assert original["lengths"] == trimmed["lengths"]
    assert original["windows"] == ties["original_windows"]
    trimmed_edges = edges(trimmed["windows"])
    assert [[list(a), list(b)] for a, b in trimmed_edges] == ties["trim_edges"]
    assert len(trimmed_edges) == read(WINDOW / "FREEZE.json")["layout_paired_cells"] == 246
    assert [[list(a), list(b)] for a, b in prefix_edges(original["opening_pairs"])] == ties["prefix_edges"]
    return original, trimmed_edges


def solve(bodies, tied, limit=MAX_WORD, density=True, cap=CAP):
    started = process_time()
    verdict, complete, found = enumerate_spaces(bodies, tied, limit, density, min(30, remaining()), cap)
    if verdict == "UNKNOWN" or (not complete and len(found) < cap):
        verdict, complete, found = enumerate_spaces(bodies, tied, limit, density, remaining(), cap)
    if verdict == "UNKNOWN" or (not complete and len(found) < cap):
        raise TimeoutError("The exact model did not finish within the measured awake budget.")
    return dict(verdict=verdict, exhaustive=complete, count=len(found), solutions=found,
                solve_cpu_s=process_time() - started)


def toy_sheets():
    rows = []
    for case in range(6):
        rand = rng(f"toy/{case}")
        bodies = []
        planted = {0, 1}
        for length in (39 + case, 47 + case):
            positions = [1, 5, 26, 30, 34, 38] if case == 0 else list(range(1 + case % 3, length - 1, 6))
            body = []
            for i in range(length):
                pool = planted if i in positions else set(range(2, 8 + case % 2))
                body.append(rand.choice(sorted(pool - set(body[-1:]))))
            bodies.append(body)
        aligned = []
        for flag in (False, True):
            choices = [[t for t, g in enumerate(row) if (g in planted) == flag] for row in bodies]
            aligned.extend(((0, rand.choice(choices[0])), (1, rand.choice(choices[1]))) for _ in range(4))
        glyphs = sorted(observed_counts(bodies))
        brute = sorted([g for g, bit in zip(glyphs, bits, strict=True) if bit]
                       for bits in product((False, True), repeat=len(glyphs))
                       if not violations(bodies, aligned,
                                         {g for g, bit in zip(glyphs, bits, strict=True) if bit},
                                         MAX_WORD, True))
        measured = solve(bodies, aligned, cap=1 + 2**len(glyphs))
        assert measured["exhaustive"] and measured["solutions"] == brute and sorted(planted) in brute
        rows.append(dict(case=case, assignments=2**len(glyphs), planted=sorted(planted),
                         include_planted=True, **measured))
    return rows


def boundary_checks():
    checks = []
    examples = [
        ("20 letters enclosed", [0] * 24 + [1] + [0] * 20 + [1] + [0] * 24, True),
        ("21 letters enclosed", [0] * 24 + [1] + [0] * 21 + [1] + [0] * 24, False),
        ("only one visible space", [0] * 24 + [1] + [0] * 24, True),
        ("adjacent spaces", [0] * 24 + [1, 1] + [0] * 24, False),
    ]
    for label, body, expected in examples:
        result = solve([body], [], density=False)
        assert result["exhaustive"] and (([1] in result["solutions"]) == expected)
        assert [] in result["solutions"]
        assert (not violations([body], [], {1}, 20, False)) == expected
        checks.append(dict(label=label, space_class_1_feasible=expected, empty_feasible=True))
    return checks


def stage0():
    started = begin(0)
    original, tied = settings()
    toys = toy_sheets()
    boundaries = boundary_checks()
    receipt("STAGE0", status="PASS", model="sc2029-v1", stage_cpu_s=process_time() - started,
            ledger=dict(checked=list(LEDGER), exact_repeat=False,
                        related=["Step 2028 proposes the test without running it.",
                                 "Step 1964 tests resetting coordinates instead of a fixed glyph class.",
                                 "HOMOPHONES uses different alignments or assumes cyclic/reshuffled consumption.",
                                 "Tier 1 idea 109 constrains a specific fixed-slot swap/tail-shuffle register."]),
            toy_sheets=toys, toy_assignment_checks=sum(row["assignments"] for row in toys),
            boundary_checks=boundaries, geometry=dict(opening_forks=len(original["opening_pairs"]),
                                                     repaired_pairs=len(tied)))


def practice_input(tag, ticket):
    paths = [ROOT / ticket["input"]["path"], ROOT / ticket["retained"]["path"]]
    paths += [ROOT.with_name("NoitaEyePuzzle") / ticket["input"]["path"]]
    for path in paths:
        if path.is_file():
            raw = path.read_bytes()
            assert digest(raw) == {key: ticket["input"][key] for key in ("bytes", "sha256")}
            return json.loads(raw), ticket["input"]
    raise FileNotFoundError(ticket["input"]["path"])


def correspondence_shape(bodies, windows):
    """A copied window's internal equality pattern is independent of its glyph names."""
    def signature(row):
        seen = {}
        return [seen.setdefault(glyph, len(seen)) for glyph in row]

    return [(signature(bodies[i][s:s + width]), signature(bodies[j][t:t + width]))
            for i, s, j, t, width in windows]


def positive(plain, tag, size):
    """Reset two disjoint rotating decks at each body, advancing only the read deck."""
    rand = rng(f"positive/{tag}")
    deck = rand.sample(range(N_GLYPHS), N_GLYPHS)
    spaces, letters = deck[:size], deck[size:]
    sites = rand.sample(list(range(0, 52, 2)), 26)
    bodies = []
    for row in plain:
        letter_card, space_card = 0, 0
        body = []
        for token in row:
            if token == SOURCE_SPACE:
                body.append(spaces[space_card % size])
                space_card += 1
            else:
                body.append(letters[(sites[token] + letter_card) % len(letters)])
                letter_card += 1
        bodies.append(body)

    # Replay via physical rotations and decode by the independent reader lookup.
    decoded = []
    for body in bodies:
        l_deck, s_deck = letters[:], spaces[:]
        row = []
        for glyph in body:
            if glyph in s_deck:
                assert glyph == s_deck[0]
                row.append(SOURCE_SPACE)
                s_deck = s_deck[1:] + s_deck[:1]
            else:
                row.append(sites.index(l_deck.index(glyph)))
                l_deck = l_deck[1:] + l_deck[:1]
        decoded.append(row)
    assert decoded == plain
    return bodies, sorted(spaces)


def audit_geometry(bodies, original, native, label):
    assert list(map(len, bodies)) == original["lengths"]
    assert len(observed_counts(bodies)) == N_GLYPHS, label
    assert forks(bodies) == native, label
    assert all(a != b for row in bodies for a, b in pairwise(row)), label
    shape = correspondence_shape(bodies, original["windows"])
    assert all(left == right for left, right in shape), label


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    started = begin(1)
    original, tied = settings()
    tickets = read(PREVIOUS / "STAGE0.json")["inputs"]["sheets"]
    eye_pin = read(LAYOUT / "EYE_ACCESS.json")["source"]
    prior_inputs = [WINDOW / "FREEZE.json", LAYOUT / "EYE_LAYOUT.json", LAYOUT / "EYE_ACCESS.json",
                    PRICE / "TIES.json", PRICE / "FREEZE.json", PRICE / "STAGE1.json",
                    PRICE / "STAGE3.json", PREVIOUS / "STAGE0.json"]
    scripts = [ROOT / "scripts" / f for f in ("sc2029_run.py", "sc2029_model.py", "sp2027_model.py",
                                               "fs1883_geometry.py")]
    receipt("FREEZE", status="FROZEN", model="sc2029-v1", rules=dict(
                C1="Forbid sequential space cells within each unframed body.",
                C2="A block of limit+1 cells must contain a space if space occurs on both sides.",
                C3="Tie glyph roles at each of the 246 published repaired aligned pairs.",
                C4="Between 10% and 25% of body cells inclusive, rounded inward."),
            eye=dict(pin=eye_pin, permission="Owner-orchestrator step 2029, RESEARCH_STATE queue item 0",
                     framing=list(EYE_NAMES), reads=1, arms=[dict(limit=20, density=True),
                                                          dict(limit=30, density=False)],
                     robust_nonempty="Report whether any assignment actually marks a space."),
            scripts=[pin(p) for p in scripts], inputs=[pin(p) for p in prior_inputs],
            synthetic_inputs=[tickets[tag]["input"] for tag in TAGS],
            positive=dict(sizes=POSITIVE_SIZES, generator="two disjoint rotating decks with a shared reset",
                          source="Step 2027's four EN and four FI held-out, window-projected prose packets"),
            negative=dict(sheets=8, random_bijective_relabellings_per_sheet=RELABELS),
            gate=dict(positive_recovery_minimum=6, positive_solution_maximum=64,
                      separator_feasible_maximum=2, observed_bound=CAP,
                      eye_feasible_on_failed_gate="uninformative"),
            stage3=dict(required="Pilot pass and primary Eye SAT", max_partitions=64,
                        cuts="Step 2027 TIES and published Eye cuts",
                        rank="Compare paired schedules under all bijective relabellings of the Eye labels."),
            worker_count=1, dependencies={name: version(name) for name in ("ortools", "z3-solver")})

    native_depths = sorted({d for _, _, d in original["opening_pairs"]})
    cohorts, answer_key, sources = {}, {}, {}
    for tag, size in zip(TAGS, POSITIVE_SIZES, strict=True):
        packed, commitment = practice_input(tag, tickets[tag])
        glyphs = packed["packet"]["ciphertext"]
        plain = packed["answer"]["plaintext"]
        source = packed["source"]
        depth_map = dict(zip(native_depths, source["group"]["depths"], strict=True))
        native = [(i, j, depth_map[d]) for i, j, d in original["opening_pairs"]]
        assert packed["packet"]["planted"] == original["windows"]
        assert forks(plain) == native
        assert all(plain[i][s:s + width] == plain[j][t:t + width]
                   for i, s, j, t, width in original["windows"])
        move = packed["answer"]["separator_row"]
        assert sorted(move) == list(range(N_GLYPHS)) and sum(a != b for a, b in enumerate(move)) == 16
        dedicated, planted = positive(plain, tag, size)
        audit_geometry(dedicated, original, native, f"{tag} positive")
        audit_geometry(glyphs, original, native, f"{tag} Separator16")
        assert not violations(dedicated, tied, set(planted), MAX_WORD, True)
        cohorts[tag] = dict(positive=dedicated, separator=glyphs)
        answer_key[tag] = planted
        sources[tag] = dict(packet=commitment, heldout_group=source["group"],
                            edited_cells=source["changed_source_cells"],
                            edited_space_cells=source["changed_space_cells"],
                            planted_space_cells=sum(row.count(SOURCE_SPACE) for row in plain),
                            planted_glyph_count=size, repaired_pairs=len(tied))

    write(WORK / "PRACTICE_INPUTS.json", cohorts)
    write(WORK / "PRACTICE_ANSWERS.json", answer_key)
    del cohorts, answer_key
    graded = {}
    for tag, sides in read(WORK / "PRACTICE_INPUTS.json").items():
        g = sides["separator"]
        baseline = solve(g, tied)
        nulls = []
        for replicate in range(RELABELS):
            name = f"relabel/{tag}/{replicate}"
            permutation = rng(name).sample(range(N_GLYPHS), N_GLYPHS)
            shuffled = [[permutation[x] for x in row] for row in g]
            assert observed_counts(shuffled) == Counter({permutation[x]: n for x, n in observed_counts(g).items()})
            assert forks(shuffled) == forks(g)
            assert all(a != b for row in shuffled for a, b in pairwise(row))
            assert correspondence_shape(shuffled, original["windows"]) == correspondence_shape(g, original["windows"])
            result = solve(shuffled, tied)
            assert (result["verdict"], result["exhaustive"], result["count"]) == (
                baseline["verdict"], baseline["exhaustive"], baseline["count"])
            if result["exhaustive"]:
                assert result["solutions"] == sorted(sorted(permutation[x] for x in s)
                                                       for s in baseline["solutions"])
            nulls.append({k: v for k, v in result.items() if k != "solutions"} | {"seed_label": name})
        graded[tag] = dict(positive=solve(sides["positive"], tied), separator=baseline, relabellings=nulls)
    write(WORK / "PRACTICE_SEAL.json", graded)
    sealed = pin(WORK / "PRACTICE_SEAL.json")
    answers = read(WORK / "PRACTICE_ANSWERS.json")
    for tag, row in graded.items():
        result = row["positive"]
        result["planted_present"] = answers[tag] in result["solutions"]
        result["recovered"] = result["planted_present"] and result["exhaustive"] and result["count"] <= 64
        result["planted"] = answers[tag]
        row["source"] = sources[tag]
        del result["solutions"], row["separator"]["solutions"]
    positive_count = sum(r["positive"]["recovered"] for r in graded.values())
    separator_count = sum(r["separator"]["verdict"] == "SAT" for r in graded.values())
    null_count = sum(n["verdict"] == "SAT" for r in graded.values() for n in r["relabellings"])
    gate = positive_count >= 6 and separator_count <= 2
    receipt("STAGE1", status="PASS" if gate else "FAIL", stage_cpu_s=process_time() - started,
            positive_recovered=positive_count, positive_total=8, separator_feasible=separator_count,
            separator_total=8, relabellings_feasible=null_count, relabellings_total=8 * RELABELS,
            relabellings_independent_evidence=False, rows=graded,
            retained=[pin(WORK / f) for f in ("PRACTICE_INPUTS.json", "PRACTICE_ANSWERS.json")] + [sealed])


def eye_bodies(original, commitment):
    assert commitment["path"] == str(EYE.relative_to(ROOT))
    raw = EYE.read_bytes()
    assert digest(raw) == {key: commitment[key] for key in ("bytes", "sha256")}
    rows = {name: {} for name in EYE_NAMES}
    for item in csv.DictReader(StringIO(raw.decode())):
        index = int(item["index"])
        glyph = int(item["value"])
        body = rows[item["message"]]
        assert index not in body and glyph == int(item["digits_base5"], 5) and 0 <= glyph < N_GLYPHS
        body[index] = glyph
    bodies = []
    for row, length in zip(rows.values(), original["lengths"], strict=True):
        assert sorted(row) == list(range(length + 1))
        bodies.append([row[t] for t in range(1, length + 1)])
    audit_geometry(bodies, original, list(map(tuple, original["opening_pairs"])), "Eyes")
    return bodies


def stage2():
    pilot = read(OUT / "STAGE1.json")
    assert pilot["status"] in ("PASS", "FAIL")
    frozen = read(OUT / "FREEZE.json")
    for spec in frozen["scripts"] + frozen["inputs"]:
        assert pin(ROOT / spec["path"]) == spec
    started = begin(2)
    original, tied = settings()
    receipt("EYE_ACCESS", status="ONE_LAYOUT_READ", **frozen["eye"]["pin"],
            purpose="Evaluate the frozen space-class constraints only.")
    bodies = eye_bodies(original, frozen["eye"]["pin"])
    outcomes = {}
    audit = component_audit(bodies, tied)
    for label, limit, density in (("primary", 20, True), ("robustness", 30, False)):
        remaining()
        arm_started = process_time()
        result = solve(bodies, tied, limit, density)
        independent = literal_component_check(bodies, tied, limit, density)
        if independent is not None:
            assert result["count"] == min(len(independent), CAP)
            if result["exhaustive"]:
                assert result["solutions"] == independent
            result["component_enumeration"] = dict(count=len(independent),
                                                   nonempty=sum(bool(s) for s in independent),
                                                   assignments=2**sum(r["first_internal_adjacency"] is None
                                                                       for r in audit))
        if result["verdict"] == "UNSAT":
            result["minimal_core"] = minimal_core(bodies, tied, limit, density, remaining)
        elif label == "robustness":
            nonempty = enumerate_spaces(bodies, tied, limit, density, remaining(), cap=1, nonempty=True)
            assert nonempty[0] != "UNKNOWN"
            result["nonempty_verdict"], _, result["nonempty_witness"] = nonempty
        outcomes[label] = dict(limit=limit, density=density, arm_cpu_s=process_time() - arm_started, **result)
    primary = outcomes["primary"]["verdict"]
    receipt("STAGE2", status=primary, stage_cpu_s=process_time() - started,
            one_read=True, framing=dict(names=EYE_NAMES, lengths=original["lengths"], cells=1027),
            repaired_pairs=len(tied), components=audit, **outcomes,
            feasible_result="uninformative" if primary == "SAT" and pilot["status"] == "FAIL" else None,
            readable_text=False, recovery_gate_credit=False)
    if pilot["status"] == "PASS" and primary == "SAT":
        stage3(bodies, tied, outcomes["primary"]["solutions"][:64])
    else:
        reason = "Primary Eye model is infeasible." if primary == "UNSAT" else "Pilot gate failed."
        receipt("STAGE3", status="GATED", reason=reason)


def stage3(bodies, tied, partitions):
    from sp2027_model import Schedule, fork_cells, score_bits, transition_table

    started = begin(3)
    ties = read(PRICE / "TIES.json")
    prefix = [(tuple(a), tuple(b)) for a, b in ties["prefix_edges"]]
    ends = read(PRICE / "STAGE1.json")["eye"]["ends"]
    prior = read(PRICE / "FREEZE.json")
    table = {lang: transition_table(model["hazard"], model["fork_likelihood_ratio"])
             for lang, model in prior["by_language"].items()}
    model = Schedule(bodies, ends, prefix, tied, fork_cells(ties["opening_tree"]))
    relabellings = [rng(f"eye-relabel/{i}").sample(range(N_GLYPHS), N_GLYPHS) for i in range(RELABELS)]
    schedules = []
    for partition in partitions:
        remaining()
        selected = set(partition)
        mask = [[glyph in selected for glyph in row] for row in bodies]
        assert all(mask[i][j] == mask[k][m] for (i, j), (k, m) in prefix + tied)
        bits = [mask[i][j] for (i, j), *_ in model.groups]
        for permutation in relabellings:
            relabelled = {permutation[glyph] for glyph in selected}
            assert mask == [[permutation[glyph] in relabelled for glyph in row] for row in bodies]
        schedules.append(dict(glyphs=partition, pre_window_space_positions=[
            [t for t in range(n) if mask[b][t]] for b, n in enumerate(ends)],
            ties_ok=True, legal_under_2027_end_rule=model.legal(bits),
            cost_units={lang: score_bits(model, bits, transitions) for lang, transitions in table.items()},
            paired_null_rank=dict(strictly_better=0, tied=RELABELS, rank=1)))
    receipt("EYE_SCHEDULES", status="SAVED", cuts=ends, schedules=schedules,
            rank_scope="Global relabelling bijects the partitions and leaves their position scores identical.")
    receipt("STAGE3", status="DONE", stage_cpu_s=process_time() - started, partitions=len(schedules),
            read_or_scored_letters=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("0", "1", "2"))
    pick = parser.parse_args().stage
    {"0": stage0, "1": stage1, "2": stage2}[pick]()
