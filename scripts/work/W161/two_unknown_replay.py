"""Verify the nameless two-copy baseline and the three-copy increment."""

import random
import time
from collections import Counter, defaultdict
from itertools import permutations, product

from design import ARMS, BOUNDARY, RESULTS, SOURCE_WIDTH, TYPES, WORK, load, no_doubles, record, save, utc
from two_unknown import assess_ab
from unknown_replay import CAPS, ENCRYPT, MATERIALIZE, MENU, direct_scripts


def decode_prefixes(output, tables):
    results = defaultdict(set)
    for chart_id, table in enumerate(tables):
        names = {glyph: char for (char, _), glyph in table.items()}
        text = "".join(names[label] for label in output)
        if ENCRYPT(text, table) == output:
            results[text].add(chart_id)
    return results


def tiny_brute(a, b, alphabet, length, center, sites, tables):
    letters_a = decode_prefixes(a, tables)
    letters_b = decode_prefixes(b, tables)
    found = set()
    trials = 0
    names = {(x, phase): (x, phase) for x in alphabet for phase in range(3)}
    for start, a_tables in letters_a.items():
        for suffix in product(alphabet, repeat=length - len(start)):
            text = start + "".join(suffix)
            if not no_doubles(ENCRYPT(text, names)):
                continue
            menu = MENU(text, alphabet, center, sites)
            for edits in direct_scripts(text, alphabet, center, sites):
                variant = MATERIALIZE(text, edits, center)
                k = "none" if not edits else edits[0][1] if len(edits) == 1 else "two_edits"
                trials += 1
                if menu[variant] != k or not no_doubles(ENCRYPT(variant, names)):
                    continue
                b_tables = letters_b.get(variant[:len(b)], ())
                if any(ta != tb for ta, tb in product(a_tables, b_tables)):
                    found.add(tuple((site, kind) for site, kind, _ in edits))
    return found, trials


def tiny_controls():
    rng = random.Random(1610602)
    alphabet, length, center, sites, obs = "AB", 14, 4, (0, 1), 11
    kinds = [(x, phase) for x in alphabet for phase in range(3)]
    tables = [dict(zip(kinds, row)) for row in permutations(range(len(kinds)))]
    count = Counter()
    for i in range(30):
        arm = ARMS[i % len(ARMS)]
        for _ in range(10_000):
            source = "".join(rng.choices(alphabet, k=length))
            first, second = rng.sample(tables, 2)
            a = ENCRYPT(source, first)
            options = [variant for variant, kind in MENU(source, alphabet, center, sites).items()
                       if kind == arm and no_doubles(ENCRYPT(variant, second))]
            if no_doubles(a) and options:
                a = a[:obs]
                b = ENCRYPT(rng.choice(options), second)[:obs]
                if min(len(set(a)), len(set(b))) <= 4:
                    break
        else:
            raise RuntimeError("no legal tiny two-copy fixture")
        rows = assess_ab(a, b, alphabet, f"tiny-AB-{i}", length, center, sites)
        assert not any(row["status"] in CAPS for row in rows)
        oracle, trials = tiny_brute(a, b, alphabet, length, center, sites, tables)
        assert {row["script"] for row in rows if row["status"] == "viable"} == oracle
        count["fixtures"] += 1
        count["script_checks"] += len(rows)
        count["chart_pool_scans"] += 2 * len(tables)
        count["literal_edit_trials"] += trials
    return count


def witness(packet, row):
    observed_a, observed_b = packet["observed"][:2]
    source, variant = row["intact"], row["edited"]
    first, second = ({(x, phase): glyph for x, phase, glyph in row[key]}
                     for key in ("a_chart", "b_chart"))
    assert first != second and len(source) == SOURCE_WIDTH
    names = {(x, phase) for x in packet["alphabet"] for phase in range(3)}
    assert all(set(table) == names and set(table.values()) == set(range(len(names)))
               for table in (first, second))
    a, b = ENCRYPT(source, first), ENCRYPT(variant, second)
    assert a[:len(observed_a)] == observed_a and b[:len(observed_b)] == observed_b
    assert no_doubles(a) and no_doubles(b)
    assert MATERIALIZE(source, row["edits"]) == variant
    assert row["script"] == [[i, kind] for i, kind, _ in row["edits"]]
    if row["class"] == "two_edits":
        assert all(MATERIALIZE(source, choices) != variant
                   for choices in direct_scripts(source, packet["alphabet"], BOUNDARY, range(4), 1))


def main():
    utc_begin, clock = utc(), time.perf_counter()
    seal = load(RESULTS / "two_source_free_seal.json")
    assert seal["answers"] == record(WORK / "two_source_free_calls.json")
    assert seal["packets"] == record(WORK / "anonymous.json")
    assert load(RESULTS / "source_free_seal.json")["answers"] == record(WORK / "source_free_calls.json")
    assert load(RESULTS / "inputs.json")["edit_manifest"] == record(WORK / "edits.json")
    packets, truth, two, three = (load(WORK / f"{name}.json") for name in
                                  ("anonymous", "edits", "two_source_free_calls", "source_free_calls"))
    counters, detail = defaultdict(Counter), {}
    source_free = load(RESULTS / "source_free_grades.json")
    for ident, rows in two.items():
        answer = truth[ident]
        arm = answer["arm"]
        planting = [[site, kind] for site, kind, _ in answer["edits"]]
        planted, = [row for row in rows if row["script"] == planting]
        assert planted["status"] == "viable" or planted["status"] in CAPS
        viable = Counter()
        capped = Counter()
        for row in rows:
            if row["status"] == "viable":
                witness(packets[ident], row)
                viable[row["class"]] += 1
            elif row["status"] in CAPS:
                capped[row["class"]] += 1
        feasible_scripts = {tuple(map(tuple, r["script"])) for r in rows
                            if r["status"] == "viable" or r["status"] in CAPS}
        for width in ("16", "24"):
            assert all(tuple(map(tuple, r["script"])) in feasible_scripts
                       for r in three[ident][width] if r["status"] == "viable")
        possible = set(viable) | set(capped)
        call = next(iter(possible)) if len(possible) == len(viable) == 1 else None
        target = source_free["cases"][ident]["widths"]["24"]["call"]
        tallies = counters[arm]
        tallies["cases"] += 1
        tallies["AB_correct"] += call == arm
        tallies["C24_correct"] += target == arm
        tallies["AB_wrong_one_edit"] += call in TYPES and call != arm
        tallies["AB_proven_rival"] += any(kind != arm for kind in viable)
        tallies["AB_unresolved_classes"] += possible != set(viable)
        detail[ident] = {"arm": arm, "AB_call": call, "C24_call": target,
                         "AB_classes": viable, "AB_capped_classes": capped}
    out = {"tallies": counters, "tiny_oracle": tiny_controls(), "cases": detail,
           "witnesses_replayed": seal["statuses"]["viable"],
           "start_utc": utc_begin, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "two_source_free_grades.json", out)
    print({"tallies": counters, "tiny_oracle": out["tiny_oracle"], "seconds": out["seconds"]})


if __name__ == "__main__":
    main()
