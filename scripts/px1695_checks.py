"""Independent finite row oracle and opened-only repair diagnostics."""
from itertools import permutations
from random import Random

from fm1577_common import encrypt, legal
from px1695_preflight import OPENED
from px1695_prefix import key_only, native, prefix_problem, score
from px1695_runtime import (ASSETS, NATIVE, OUT, PRIOR, REPAIR, ROOT, RUNS, TMP, awake, boundary,
                            checkpoint, committed, external, inputs, pin, read, seal, setup, success,
                            verify, write)
from ss1686_moves import frequency, random_key, used_rows

SOURCE = ROOT / "scripts/px1695_repair.cpp"
FLAGS = ("-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror")
SCRIPTS = ("runtime.py", "packets.py", "preflight.py", "prefix.py", "checks.py", "run.py")
GEOMETRY = ROOT / "results/decktext83_1568_20261121"


def brute():
    rng = Random(1695000803)
    comparisons = 0
    candidates = 0
    cases = []
    for model in range(30):
        n, a = ((4, 2), (5, 2), (6, 3), (7, 3), (7, 4))[model % 5]
        sites = [n * x // a for x in range(a)]
        rows = list(map(list, permutations(range(n))))
        menus = [[row for row in rows if legal(row, x, sites, "L1249", n)] for x in range(a)]
        text = [[rng.randrange(a) for _ in range(rng.randint(1, 16))] for _ in range(3)]
        if model % 4 == 0:
            text[-1] = [a-1]
            text[0] = [min(x, a-2) for x in text[0]]
            text[1] = [min(x, a-2) for x in text[1]]
        truth = dict(q=rng.sample(range(n), n), T=[rng.choice(menu) for menu in menus])
        problem = dict(n=n, a=a, sites=sites, crib=text, ciphertext=encrypt(text, truth["q"], truth["T"], sites))
        base = key_only(truth) if model % 3 == 0 else dict(
            q=rng.sample(range(n), n), T=[rng.choice(menu) for menu in menus])
        comparisons += a
        result, timing, _, _ = native(problem, base, TMP, f"tiny-{model}", awake()+15, auditing=range(a))
        for x, row in enumerate(result["rows"]):
            scores = [score(problem, dict(q=base["q"], T=base["T"][:x] + [move] + base["T"][x+1:]))
                      for move in menus[x]]
            candidates += len(scores)
            best = max(scores)
            row_score = score(problem, dict(q=base["q"], T=base["T"][:x] + [row["site_row"]] + base["T"][x+1:]))
            assert row["letter"] == x and row["site_row"] in menus[x] and row["score"] == best == row_score
            assert row["ties"] == scores.count(best) and row["candidates"] == len(scores)
            if scores[menus[x].index(base["T"][x])] == best:
                assert row["site_row"] == base["T"][x]
        cases.append(dict(n=n, a=a, lengths=list(map(len, text)), initial=result["initial"],
                          compared=a, candidate_counts=[row["candidates"] for row in result["rows"]],
                          timing=timing))
    return dict(comparisons=comparisons, brute_candidates=candidates, cases=cases)


def build_and_check():
    end = boundary("STAGE1")
    compilation = external(("clang++", *FLAGS, str(SOURCE), "-o", REPAIR), "compile", 60)
    success(compilation)
    tiny = brute()
    pre = read(OUT / "STAGE0.json")
    fixed = {}
    for tag, spec in pre["answers"].items():
        truth = read(ROOT / verify(spec)["path"])
        problem = prefix_problem(read(inputs(tag)[0]))
        result, timing, _, _ = native(problem, truth, TMP, f"fixed-{tag}", awake()+15)
        assert result["initial"] == result["final"] == [960, 960] and key_only(result) == key_only(truth)
        fixed[tag] = dict(score=result["final"], key_unchanged=True, timing=timing)
    checkpoint("STAGE1_CHECKS", status="PASS", compilation=compilation, tiny=tiny, fixed_points=fixed)
    # Diagnostics are reported only, after code and rules have been committed.
    prior = PRIOR / "FREEZE.json"
    receipt = OUT / "FREEZE.json"
    paths = [ROOT / "scripts" / f"px1695_{suffix}" for suffix in SCRIPTS] + [SOURCE]
    files = [*paths, prior, REPAIR, OUT / "STAGE0.json", OUT / "STAGE1_CHECKS.json",
             OUT / "PILOT_SOURCES.json", *[ROOT / spec["path"] for spec in pre["assets"]]]
    write(receipt, dict(status="FROZEN_BEFORE_OPENED_SEARCH", dependencies=list(map(pin, files)),
                        compile=["clang++", *FLAGS, str(SOURCE.relative_to(ROOT)), "-o",
                                 str(REPAIR.relative_to(ROOT))],
                        supplied=960, legal="L1249 floor reader, fixed letter zero",
                        score="lexicographic summed leading exact lengths, then all supplied matches",
                        row_schedule="earliest mismatching emission of the same row letter, then earliest "
                                     "causally reachable mismatch, then first exercised occurrence; "
                                     "positions tied by message index, then letter index",
                        row_search="whole legal row menu; keep incumbent on score ties; "
                                   "drop unfinished row evaluation at deadline",
                        resets="best strict-improving reset-name transposition after each row sweep",
                        restarts="seed 1695000701; from best key replace 1, 2, 4, 8, then all used variable rows "
                                 "with samples from their smoother top eight; full legal menu if ranks absent",
                        budgets=dict(smoother=600, repair=600, P8=900, R6=900),
                        matching="same prefix payload shares smoother and repair result with matched shuffle; "
                                 "both finishers run independently on each full ciphertext",
                        first="earliest independently certified replay in P8 then R6 order; both arms recorded",
                        random="one original-English random proposal, seed 1686001, report only",
                        opened_gate="all three first plant readings >=1007/1027 and certified equivalent; "
                                    "every shuffle completes both arms without a legal replay",
                        panel_gate="at least three of four qualifying first readings and all four shuffles "
                                   "complete both arms without a legal replay",
                        global_deadline="3.5 awake hours, one worker, 5 GiB; retain time to generate/seal "
                                        "panel inputs and close out. Time-limit clips are explicit and "
                                        "do not count as completing the frozen null budget."))
    seal([*paths, OUT / "START.json", OUT / "STAGE0_START.json", OUT / "STAGE0.json",
          OUT / "PILOT_SOURCES.json", OUT / "STAGE1_START.json", OUT / "STAGE1_CHECKS.json", receipt],
         "Freeze supplied-prefix repair for the 43-card puzzle pilot")
    return end


def diagnostics():
    receipt = OUT / "FREEZE.json"
    committed(receipt)
    for spec in read(receipt)["dependencies"]:
        verify(spec)
    end = boundary("STAGE1_DIAGNOSTIC")
    pre = read(OUT / "STAGE0.json")
    english = OPENED[1]
    old = PRIOR / "STAGE1.json"
    original = read(old)["cases"][english]["opened_ranks"]["wrong_rows"]
    assert len(original) == 24
    problem = prefix_problem(read(inputs(english)[0]))
    planted = read(ROOT / verify(pre["answers"][english])["path"])
    result, timing, _, _ = native(problem, planted, TMP, "english-oracle-rows", end,
                                    auditing=sorted(map(int, original)))
    assert all(row["score"] == [960, 960] and row["ties"] >= 1 and
               planted["T"][row["letter"]] == row["site_row"] for row in result["rows"])
    for row in result["rows"]:
        row["planted_smoother_rank"] = original[str(row["letter"])]
        row["unique_score_best"] = row["ties"] == 1
        del row["site_row"]
    write(TMP / "oracle-rows.json", result | dict(timing=timing))
    corruptions = {}
    # Leave a full hour for the opened pilot even if all six diagnostics cap.
    diagnostic_end = min(end - 3600, awake() + 3800)
    for tag in OPENED:
        packet = read(inputs(tag)[0])
        problem = prefix_problem(packet)
        planted = read(ROOT / verify(pre["answers"][tag])["path"])
        alternate = random_key(packet)
        targets = [x for x in frequency(packet)[0] if x in used_rows(packet) and
                   alternate["T"][x] != planted["T"][x]][:2]
        assert len(targets) == 2
        corruptions[tag] = []
        for count in (1, 2):
            given = dict(q=planted["q"], T=[alternate["T"][x] if x in targets[:count] else row
                                          for x, row in enumerate(planted["T"])])
            result, timing, payload, output = native(problem, given, TMP, f"corrupt-{tag}-{count}",
                                                      diagnostic_end)
            recovered = [x for x in targets[:count] if result["T"][x] == planted["T"][x]]
            corruptions[tag].append(dict(corrupted=targets[:count], recovered=recovered,
                                         all_rows_recovered=result["T"] == planted["T"],
                                         reset_names_unchanged=result["q"] == planted["q"],
                                         initial=result["initial"], final=result["final"],
                                         summary={k: v for k, v in result.items() if k not in ("q", "T")},
                                         payload=pin(payload), output=pin(output), timing=timing))
        write(TMP / "corruption-progress.json", corruptions)
    checkpoint("STAGE1", status="PASS", checks=pin(OUT / "STAGE1_CHECKS.json"),
               frozen=committed(receipt), english_oracle=result_rows(), corruptions=corruptions)


def result_rows():
    return read(TMP / "oracle-rows.json")


if __name__ == "__main__":
    import sys

    setup()
    if sys.argv[1:] == ["freeze"]:
        build_and_check()
    elif sys.argv[1:] == ["diagnostic"]:
        diagnostics()
    else:
        raise SystemExit("Use freeze or diagnostic")
