"""Spend spare exact-census time on the shapes limiting the common length."""

import json

from fb1804_run import (HARD_CEILING, N, OUT, WORK, begin, build_native, menu,
                        native_census, parse_census, pin, read, record, reversal_pairs,
                        reversed_census, soundness, tick, write)


def extend():
    original = read(OUT / "STAGE4_EXACT.json")
    initial = original["length"]
    target = original["target_length"]
    assert original["status"] == "PASS"
    begin("STAGE4_EXTEND", initial_length=initial, target_length=target, raw_eye_reads=0)
    cutoff = min(read(OUT / "STAGE4_EXACT_START.json")["awake_seconds"] + 2700,
                 HARD_CEILING - 600)
    models = menu(True)
    reverse_of = reversal_pairs(models)
    rep = [name for name in models if name not in reverse_of]
    decided = {name: parse_census(WORK / f"{name}.{N}.1.l{target}.census") for name in rep}
    assert all(max(decided[name]) == original["reached"][name] for name in rep)
    native = build_native()
    attempts = []
    for length in range(initial + 1, target + 1):
        pending = sorted((name for name in rep if max(decided[name]) < length),
                         key=lambda name: (max(decided[name]), name))
        for index, name in enumerate(pending):
            available = cutoff - tick() - 180
            if available < 10:
                break
            budget = min(330, available / (len(pending) - index))
            found, capped = native_census(native, name, models[name], length, budget)
            decided[name].update(found)
            attempts.append(dict(rule=name, target=length, reached=max(found), capped=capped,
                                 budget_seconds=round(budget, 3)))
            print(name, "through", max(found), flush=True)
            if max(decided[name]) < length:
                break
        if min(map(max, decided.values())) < length:
            break
    for name, peer in reverse_of.items():
        decided[name] = reversed_census(decided[peer])
    length = min(map(max, decided.values()))
    if length == initial:
        record("STAGE4_EXTEND", "COMMON_LENGTH_UNCHANGED", length=length, attempts=attempts,
               reached={name: max(rows) for name, rows in decided.items()}, raw_eye_reads=0)
        return

    table = OUT / "EXTRA_PATTERNS.json"
    first_table = OUT / "EXTRA_PATTERNS_FIRST.json"
    first_table.write_bytes(table.read_bytes())
    initial_checkpoint = OUT / "STAGE4_EXACT_FIRST.json"
    write(initial_checkpoint, dict(**original, preserved_table=pin(first_table)))
    counts = {name: {l: {k: v for k, v in data.items() if k != "minimal"}
                     for l, data in decided[name].items() if l <= length} for name in models}
    minima = {name: {l: data["minimal"] for l, data in decided[name].items() if data["minimal"] and l <= length}
              for name in models}
    grouped = {}
    for name, table_rows in minima.items():
        key = json.dumps(table_rows, sort_keys=True)
        grouped.setdefault(key, []).append(name)
    groups = [dict(rules=names, minimal=json.loads(key)) for key, names in grouped.items()]
    # Keep the first results in place until the longer soundness run passes.
    extended_soundness = soundness(models, length, minima, True)
    write(table, dict(length=length, groups=groups, shapes=models))
    original.update(length=length, counts=counts, exact_table=pin(table),
                    reached={name: max(rows) for name, rows in decided.items()},
                    caps=[name for name in rep if max(decided[name]) < target],
                    soundness=extended_soundness, unique_pattern_languages=len(groups),
                    initial_checkpoint=pin(initial_checkpoint),
                    time_and_cpu_for_final_soundness_in="STAGE4_EXTEND.json")
    write(OUT / "STAGE4_EXACT.json", original)
    record("STAGE4_EXTEND", "COMMON_LENGTH_EXTENDED", length=length, attempts=attempts,
           first_length=initial, raw_eye_reads=0)


if __name__ == "__main__":
    extend()
