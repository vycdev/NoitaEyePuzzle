"""Learn a focal-role rule on training words before testing residual memory."""

import json
import time

import memory
import power
import replay
import scale
import screen


GEOMETRIES = ((1 / 81, 64), (.2, 8))
CASES = 384
LIMIT = 900


def build_words(carrier, rho, center, dim):
    words = []
    truth = []
    for template, tape, error in carrier:
        word = template.copy()
        truth_bits = {}
        for at, persist, refresh, emission in tape:
            if persist >= rho:
                error = refresh < memory.ERROR_RATE
            arm = screen.ARMS[template[at - 1]][dim]
            bank = memory.ROLE_BANK[arm ^ error]
            word[at + 1] = bank[int(emission * len(bank))]
            truth_bits[at] = int(error)
        if center != 82:
            word = [center if glyph == 82 else 82 if glyph == center else glyph for glyph in word]
        words.append(word)
        truth.append(truth_bits)
    return words, truth


def learn(training):
    rule = []
    for counts in training:
        possible = [d for d, n in enumerate(counts) if n == max(counts)]
        if len(possible) != 1:
            return None
        rule.append(possible[0])
    return rule if rule[0] != rule[1] else None


def observed_bits(packets, center, coordinate, outcomes, verify=False):
    pools = [[], [], []]
    for words, latent in packets:
        for group, word in enumerate(words[6:]):
            for start, stop in memory.RUNS[group + 6]:
                bits = []
                for pos in range(start + 1, stop - 1):
                    if word[pos] != center:
                        continue
                    digit = word[pos + 1] // 25
                    if digit not in outcomes:
                        pools[group].append(bits)
                        bits = []
                        continue
                    preferred = screen.ARMS[word[pos - 1]][coordinate]
                    residual = outcomes.index(digit) ^ preferred
                    bits.append(residual)
                    if verify:
                        assert residual == latent[group + 6][pos]
                pools[group].append(bits)
    return pools


def check_case(layout, rho, target, audit):
    center, dim = target
    packets = [build_words(rep, rho, center, dim) for rep in layout]
    rows = []
    for rep, (words, _) in enumerate(packets):
        for body, word in enumerate(words):
            scale.add_rows(word, -2, body, rows, rep)
    candidate = scale.nominations(rows)
    result = {"nominated": False, "correct_roles": False, "transfer": False,
              "residual_feasible": False, "qualified": False, "edges": 0}
    if candidate is None:
        if audit:
            assert not replay.catalog(rows, replay.group_rows(rows))
        return result
    train_gain, selection, by_body, training = candidate
    selected, ordinal = selection
    names = learn(training)
    correct = selection == target and names == [2, 3]
    result["nominated"] = selection == target
    result["correct_roles"] = correct
    if audit:
        independent = replay.catalog(rows, replay.group_rows(rows))
        chosen, _, _, details = replay.replay_score(independent, [site[-1] for site in rows], detail=True)
        assert chosen == list(selection) and details["training_counts"] == training
        assert abs(replay.log_ratio(details["training"]) - train_gain) < screen.TOL
        assert details["by_body"] == by_body
    if names is None:
        return result
    held = by_body[6:]
    pooled = all(sum(sum(counts[r]) for counts in held) for r in range(2))
    transfer = pooled and sum(screen.gain(counts, training) > screen.TOL for counts in held) >= 2
    result["transfer"] = transfer
    if transfer:
        bits = observed_bits(packets, selected, ordinal, names, verify=audit and correct)
        measured = memory.measure([memory.statistic_for_panel(group) for group in bits])
        result.update(
            residual_feasible=measured["feasible"], qualified=measured["qualified"], edges=measured["edges"],
            tail_count=measured["tail_count"], denominator=measured["denominator"],
        )
    return result


def report(journal):
    results = []
    for geometry, (q, copies) in enumerate(GEOMETRIES):
        for i, rho in enumerate(memory.RHO):
            rows = [row for row in journal if row["geometry"] == geometry and row["rho"] == rho]
            control = [row for row in journal if row["geometry"] == geometry and row["rho"] == 0]
            n = len(rows)
            passes = sum(row["qualified"] and (i == 0 or row["correct_roles"]) for row in rows)
            band = power.interval(passes, n)
            control_band = power.interval(sum(row["qualified"] for row in control), len(control))
            results.append({
                "q": q, "replicates": copies, "rho": rho, "completed": n,
                "passes": passes, "wilson95": band,
                "adequate": i > 0 and n == len(control) == CASES and band[0] >= .75 and control_band[1] <= .075,
                **{field: sum(row[field] for row in rows)
                   for field in ("nominated", "correct_roles", "transfer", "residual_feasible", "edges")},
            })
    return results


def main():
    started = time.monotonic()
    journal = []
    audits = 0
    with (screen.BULK / "learn_memory_journal.jsonl").open("w") as stream:
        for case in range(CASES):
            if time.monotonic() - started > LIMIT:
                break
            for geometry, (q, copies) in enumerate(GEOMETRIES):
                source = screen.rng(100 + geometry, case)
                target = source.randrange(75, 83), source.choice((1, 2))
                layout = [list(memory.skeletons(q, source)) for _ in range(copies)]
                audit = case % 64 == 0
                for rho in memory.RHO:
                    result = check_case(layout, rho, target, audit)
                    result.update(case=case, geometry=geometry, rho=rho, target=target)
                    journal.append(result)
                    stream.write(json.dumps(result, separators=(",", ":")) + "\n")
                    audits += audit
                stream.flush()
            if (case + 1) % 32 == 0:
                print(f"Learned-role memory: {case + 1} cases per cell", flush=True)
    screen.write_json(screen.RESULTS / "learn_memory.json", {
        "cells": report(journal), "audited": audits, "capped": len(journal) != CASES * len(GEOMETRIES) * len(memory.RHO),
        "seconds": time.monotonic() - started,
    })


if __name__ == "__main__":
    main()
