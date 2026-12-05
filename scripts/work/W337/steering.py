"""Synthetic cost of changing the preferred feedback chart to avoid repeats."""

import json
import random
import time
from collections import Counter
from itertools import product

from scripts.work.W337 import doubles, model, replay, trial


SEED = trial.SEED * 100 + 6
COUNT = 16
CPU_CAP = 600
PREFIX = doubles.PREFIX
SIZE = model.SIZE
PRIMARY = tuple(setting for setting in model.MENU if setting.driver == "pupil-feedback")
PROCEDURES = ("fallback", "lookahead")


def preferred(previous):
    return 2 if previous == -1 else doubles.PUPIL[previous]


def advance(phase, glyph):
    return (phase + 1 + glyph % 5) % SIZE


def local(source, setting, lookahead, cut=PREFIX):
    charts = doubles.select_charts(setting)
    trim = int(setting.frame == "external")
    cipher = [66] if trim else []
    previous, q, changes, slots = (66 if trim else -1), 0, 0, []
    for t, p in enumerate(source[trim:], start=trim):
        native = preferred(previous)
        address = (p + q) % SIZE
        slot = native
        if t >= cut:
            choices = (native,) + tuple(i for i in range(3) if i != native)
            legal = [i for i in choices if t == cut or charts[i][address] != previous]
            if legal:
                slot = legal[0]
                if lookahead and t + 1 < len(source):
                    for alternative in legal:
                        glyph = charts[alternative][address]
                        next_address = (source[t + 1] + advance(q, glyph)) % SIZE
                        if charts[preferred(glyph)][next_address] != glyph:
                            slot = alternative
                            break
        glyph = charts[slot][address]
        q = advance(q, glyph)
        previous = glyph
        changes += slot != native
        cipher.append(glyph)
        slots.append(slot)
    repeats = sum(a == b for a, b in zip(cipher[cut:], cipher[cut + 1:]))
    return repeats, changes, tuple(cipher), tuple(slots)


def verify_local(source, setting, path, cut=PREFIX):
    repeats, changes, body, slots = path
    oracle = replay.Encoder(tuple(range(SIZE)), setting, {})
    trim = int(setting.frame == "external")
    q, counted = 0, 0
    recovered = list(source[:trim])
    if trim:
        assert body[0] == 66
    for t, slot in enumerate(slots, start=trim):
        prior_middle = replay.digits(body[t - 1])[1] if t else 0
        native = 0 if prior_middle == 1 else 1 if prior_middle == 3 else 2
        assert t >= cut or slot == native
        counted += slot != native
        glyph = body[t]
        inverse = oracle.charts[slot].index(glyph)
        recovered.append((inverse - q) % SIZE)
        q += 1 + divmod(glyph, 5)[1]
    assert tuple(recovered) == source and counted == changes
    assert repeats == sum(body[i] == body[i - 1] for i in range(cut + 1, len(body)))


def retained(options):
    grouped = [[], [], []]
    for last, cost in options.items():
        grouped[preferred(last)].append((cost, last))
    return [sorted(group)[:2] for group in grouped]


def cheapest(source, setting, cut=PREFIX):
    trim = int(setting.frame == "external")
    prefix = local(source[:cut], setting, False, cut)[2]
    q = sum(1 + c % 5 for c in prefix[trim:]) % SIZE
    previous = prefix[-1] if prefix else -1
    states = {q: {previous: 0}}
    charts = doubles.select_charts(setting)
    for t in range(max(cut, trim), len(source)):
        following = {}
        for q, outcomes in states.items():
            address = (source[t] + q) % SIZE
            least_costs = retained(outcomes)
            for slot, chart in enumerate(charts):
                glyph = chart[address]
                prices = []
                for native, choices in enumerate(least_costs):
                    for price, last in choices:
                        if t == cut or glyph != last:
                            prices.append(price + (slot != native))
                            break
                if prices:
                    price = min(prices)
                    target = following.setdefault(advance(q, glyph), {})
                    if glyph not in target or price < target[glyph]:
                        target[glyph] = price
        if not following:
            return None
        states = following
    return min(cost for last_costs in states.values() for cost in last_costs.values())


def uncompressed(source, setting, cut):
    oracle = replay.Encoder(tuple(range(SIZE)), setting, {rank: replay.digits(rank)[1] for rank in range(SIZE)})
    trim = int(setting.frame == "external")
    states = {(0, 66 if trim else -1): 0}
    for t in range(trim, len(source)):
        following = {}
        for (q, last), cost in states.items():
            middle = replay.digits(last)[1] if last >= 0 else None
            native = 0 if middle == 1 else 1 if middle == 3 else 2
            for slot in ((native,) if t < cut else range(3)):
                chart = oracle.charts[slot]
                glyph = (chart[q:] + chart[:q])[source[t]]
                if t > cut and glyph == last:
                    continue
                next_state = ((q + 1 + divmod(glyph, 5)[1]) % SIZE, glyph)
                score = cost + (slot != native)
                if next_state not in following or score < following[next_state]:
                    following[next_state] = score
        if not following:
            return None
        states = following
    return min(states.values())


def enumerated(source, setting, cut):
    charts = doubles.select_charts(setting)
    trim = int(setting.frame == "external")
    costs = []
    for choices in product(range(3), repeat=len(source) - cut):
        q, cost, last = 0, 0, 66 if trim else -1
        for t in range(trim, len(source)):
            native = preferred(last)
            slot = native if t < cut else choices[t - cut]
            chart = charts[slot]
            glyph = (chart[q:] + chart[:q])[source[t]]
            if t > cut and glyph == last:
                break
            q = advance(q, glyph)
            cost += slot != native
            last = glyph
        else:
            costs.append(cost)
    return min(costs, default=None)


def qualify():
    rng = random.Random(SEED)
    traps = 0
    for case in range(128):
        setting = PRIMARY[case % len(PRIMARY)]
        cut = 2
        initial = doubles.RANK["_"]
        if case < 4:
            # At q=3 (or 1 with an external 66), reading 60 then 60 is unavoidable.
            if setting.frame == "encrypted":
                source = (initial, 38, 57, 56, 20)
            else:
                source = (initial, 40, 59, 58, 20)
        else:
            source = (initial,) + tuple(rng.randrange(SIZE) for _ in range(rng.randrange(2, 7)))
        cost = cheapest(source, setting, cut)
        assert cost == enumerated(source, setting, cut) == uncompressed(source, setting, cut)
        if case < 4:
            assert cost is None
            traps += 1
        for lookahead in (False, True):
            path = local(source, setting, lookahead, cut)
            verify_local(source, setting, path, cut)
            if not path[0]:
                assert cost is not None and cost <= path[1]
    return {"exhaustive_tapes": 128, "unavoidable_prefix_locked_repeats": traps}


def run_stratum(text, shape, lengths, master, deadline):
    starts = [i for i in range(len(text) - max(lengths)) if not i or text[i - 1] == " "]
    cohorts = {arm: {setting.label: {"exact_minimum": Counter(), "fallback_repeats": Counter(),
                                   "lookahead_repeats": Counter(), "fallback_changes_if_zero": Counter(),
                                   "lookahead_changes_if_zero": Counter()}
                     for setting in PRIMARY} for arm in ("natural", "shuffled")}
    receipts = []
    for case in range(COUNT):
        if time.process_time() >= deadline:
            raise RuntimeError(f"Steering CPU cap at case {case}/{COUNT} of the active stratum")
        seed = master.getrandbits(64)
        rng = random.Random(seed)
        source, intervals = doubles.make_sources(text, starts, shape, lengths, rng)
        receipts.append((seed, intervals))
        for arm, packet in (("natural", source), ("shuffled", doubles.source_shuffle(source, rng))):
            ranked = [tuple(map(doubles.RANK.__getitem__, body)) for body in packet]
            for setting in PRIMARY:
                exact = [cheapest(body, setting) for body in ranked]
                if case == 0:
                    assert exact == [uncompressed(body, setting, PREFIX) for body in ranked]
                record = cohorts[arm][setting.label]
                key = "infeasible" if None in exact else str(sum(exact))
                record["exact_minimum"][key] += 1
                for lookahead, procedure in enumerate(PROCEDURES):
                    paths = [local(body, setting, bool(lookahead)) for body in ranked]
                    for body, result in zip(ranked, paths):
                        verify_local(body, setting, result)
                    repeats = sum(path[0] for path in paths)
                    record[f"{procedure}_repeats"][repeats] += 1
                    if not repeats:
                        total = sum(path[1] for path in paths)
                        assert None not in exact and sum(exact) <= total
                        record[f"{procedure}_changes_if_zero"][total] += 1
    return {"cohorts": cohorts, "source_draws": receipts}


def main():
    start, cpu = time.perf_counter(), time.process_time()
    checks = qualify()
    fixed = json.loads((model.RESULTS / "doubles.json").read_bytes())
    literal = json.loads((model.RESULTS / "literal.json").read_bytes())
    lengths = tuple(literal["canonical_body_lengths"][name] for name in trial.SHORT_NAMES)
    shape = tuple(tuple(row) for row in fixed["prefix_shape"])
    master = random.Random(SEED)
    strata = {}
    for name, book, first, last in doubles.BOOKS:
        text, metadata = doubles.load_book(book, first, last)
        assert metadata == fixed["strata"][name]["source"]
        strata[name] = run_stratum(text, shape, lengths, master, cpu + CPU_CAP)
        print(f"{name} done", flush=True)
    result = {"regenerate": "python3 -B -m scripts.work.W337.steering", "seed": SEED,
              "checks": checks, "cases_per_stratum": COUNT, "data": strata,
              "cpu_cap_seconds": CPU_CAP, "cpu_seconds": time.process_time() - cpu,
              "wall_seconds": time.perf_counter() - start}
    trial.dump(model.RESULTS / "steering.json", result)
    print(result["checks"], result["wall_seconds"], flush=True)


if __name__ == "__main__":
    main()
