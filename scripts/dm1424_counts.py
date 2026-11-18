"""Count the three frozen domain rungs using revealed synthetic practice inputs."""
from collections import Counter
import statistics
import subprocess

from dm1424_packets import answer_path, case_path
from dm1424_runtime import HARD, OUT, ROOT, WORK, begin, checkpoint, load, pin, verify_pin
from dm1424_stage0 import CASES, CONTROL, compile_target, root_count

FREEZE = "9b681ba71"
FRACTIONS = (80, 85, 90)
ALPHABET = "abcdefghijklmnopqrstuvwxyz "


def longer(p, witness, percent):
    crib = [[x if i < len(row) * percent // 100 else None for i, x in enumerate(row)]
            for row in witness["plaintext"]]
    assert all(x is None or x == y for old, new in zip(p["crib"], crib, strict=True)
               for x, y in zip(old, new, strict=True))
    return dict(p, crib=crib)


def observed(p, witness):
    """Trace observations to reset positions and to the last move of each letter."""
    n, a, readers = (p[key] for key in ("n", "a", "readers"))
    pull = [[(r + 1) % n for r in row] for row in witness["T"]]
    positions = [set() for _ in range(a)]
    first_sites = [set() for _ in range(a)]
    last_sites = [set() for _ in range(a)]
    occurrences = Counter()
    transitions = Counter()
    first_samples = Counter()
    last_samples = Counter()
    for cipher, crib in zip(p["ciphertext"], p["crib"], strict=True):
        known = [x for x in crib if x is not None]
        assert known == crib[:len(known)]
        reset = list(range(n))
        after = {}
        seen = Counter()
        for t, x in enumerate(known):
            r = readers[x]
            pos = reset[r]
            assert witness["q"][pos] == cipher[t]
            positions[x].add(pos)
            occurrences[x] += 1
            for earlier, coordinates in after.items():
                last_sites[earlier].add(coordinates[r])
                last_samples[earlier] += 1
                if seen[earlier] == 1:
                    first_sites[earlier].add(coordinates[r])
                    first_samples[earlier] += 1
            if t + 1 == len(known):
                break
            transitions[x] += 1
            row = pull[x]
            reset = [reset[y] for y in row]
            after = {k: [old[y] for y in row] for k, old in after.items() if k != x}
            after[x] = list(range(n))
            seen[x] += 1
    return [dict(known_occurrences=occurrences[x], move_occurrences=transitions[x],
                 distinct_reset_positions=len(positions[x]),
                 first_use_projected_observations=first_samples[x],
                 first_use_distinct_move_positions=len(first_sites[x]),
                 last_use_projected_observations=last_samples[x],
                 last_use_distinct_move_positions=len(last_sites[x])) for x in range(a)]


def median(rows):
    return statistics.median(rows[1:])


def check_freeze():
    subprocess.run(["git", "merge-base", "--is-ancestor", FREEZE, "origin/main"],
                   cwd=ROOT, check=True)
    rule = OUT / "VERDICT_RULE.json"
    frozen = subprocess.check_output(["git", "show", f"{FREEZE}:{rule.relative_to(ROOT)}"], cwd=ROOT)
    assert frozen == rule.read_bytes()
    return dict(commit=FREEZE, file=pin(rule))


def run():
    begin("STAGE1")
    freeze = check_freeze()
    stage0 = load(OUT / "STAGE0.json")
    assert stage0["status"] == "PASS"
    wrapper = ROOT / "scripts/dm1424_root.cpp"
    builds = {deck: compile_target(f"floor{deck}", wrapper,
                                  f'-DDM1424_SOLVER="fast{deck}.cpp"', "-DDM1424_ORACLE",
                                  deadline=HARD)
              for deck in (29, 43)}
    results = {}
    for case in CASES:
        p, truth = load(case_path(case)), load(answer_path(case))
        a = stage0["roots"][case]["rows"]
        result, receipt = root_count(f"floors_{case}", case, p, names=truth["q"],
                                     engine=f"floor{p['n']}", flags=("--oracle",),
                                     seconds=150, deadline=HARD)
        b, c = result["rows"], result["oracle"]
        assert all(x >= y >= z >= 1 for x, y, z in zip(a, b, c, strict=True))
        current, full = observed(p, truth), observed(longer(p, truth, 100), truth)
        rows = [dict(letter=letter, a=a[i], b=b[i], c=c[i], **current[i], full=full[i])
                for i, letter in enumerate(ALPHABET)]
        results[case] = dict(deck=p["n"], known=sum(row["known_occurrences"] for row in current),
                             medians=dict(a=median(a), b=median(b), c=median(c)), rows=rows,
                             oracle=receipt)
        checkpoint(f"FLOORS_{case}", **results[case])
    extension = {}
    p, truth = load(case_path("1315001")), load(answer_path("1315001"))
    for percent in FRACTIONS:
        pp = longer(p, truth, percent)
        a, a_receipt = root_count(f"a_en_{percent}", "1315001", pp, deadline=HARD)
        b, b_receipt = root_count(f"b_en_{percent}", "1315001", pp, names=truth["q"],
                                  deadline=HARD)
        assert all(x >= y >= 1 for x, y in zip(a["rows"], b["rows"], strict=True))
        extension[percent] = dict(known=sum(x is not None for row in pp["crib"] for x in row),
                                  a=a["rows"], b=b["rows"],
                                  medians=dict(a=median(a["rows"]), b=median(b["rows"])),
                                  receipts=dict(a=a_receipt, b=b_receipt))
        checkpoint(f"EN_{percent}", **extension[percent])
    en, fi = (results[case]["medians"] for case in CASES[:2])
    verdict = "engine slack" if all(20*v["b"] <= v["a"] for v in (en, fi)) else "data wall"
    cutoff = 10 * results[CONTROL]["medians"]["a"]
    fraction = next((x for x in FRACTIONS if extension[x]["medians"]["a"] <= cutoff), None)
    checkpoint("STAGE1", status="PASS", verdict=verdict, freeze=freeze, builds=builds,
               main=results, extensions=extension, current_filter_target=cutoff,
               current_filter_first_qualifying_fraction=fraction,
               data_wall_fraction=fraction if fraction is not None else 90)


if __name__ == "__main__":
    run()
