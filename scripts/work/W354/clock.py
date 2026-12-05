"""Screen one clock jump and count separately charted runs without dropping cells."""

import json
import random
import time
from itertools import chain, product

from envelopes import merge, width
from screen import (
    CAPS, LENGTHS, PALETTE, PERIODS, RESULTS, inputs, literal_fits, matched_packet,
    no_doubles, set_cpu_limit, utc, write_receipt,
)

BUDGET = 450
SEED = 202612053542


def event_rows(tape, period):
    """Map all prefixes and suffixes to their original phase endpoints."""
    blank = (None,) * period
    head, tail = [blank], [blank] * (len(tape) + 1)
    for cell, rank in enumerate(tape, 1):
        state = list(head[-1])
        phase = (cell - 1) % period
        endpoint = (rank, cell)
        state[phase] = merge(state[phase], (endpoint, endpoint))
        head.append(tuple(state))
    for cell in range(len(tape), 0, -1):
        state = list(tail[cell])
        phase = (cell - 1) % period
        endpoint = (tape[cell - 1], cell)
        state[phase] = merge(state[phase], (endpoint, endpoint))
        tail[cell - 1] = tuple(state)
    return head, tail


def bounds_for_settings(tape, period):
    head, tail = event_rows(tape, period)
    yield 0, 0, max(head[-1], key=width)
    for cut in range(1, len(tape)):
        for jump in range(1, period):
            envelope = max(
                (merge(head[cut][phase], tail[cut][(phase - jump) % period])
                 for phase in range(period)),
                key=width,
            )
            yield cut, jump, envelope


def raw_jump_width(tape, period, cut, jump):
    low, high = [PALETTE] * period, [-1] * period
    for offset, rank in enumerate(tape):
        phase = (offset + (jump if offset >= cut else 0)) % period
        if rank < low[phase]:
            low[phase] = rank
        if rank > high[phase]:
            high[phase] = rank
    return max(b - a + 1 for a, b in zip(low, high))


def verify_endpoints(tape, period, cut, jump, pair):
    (low, cell_a), (high, cell_b) = pair
    assert 1 <= cell_a <= len(tape) and 1 <= cell_b <= len(tape)
    assert low == tape[cell_a - 1] and high == tape[cell_b - 1] and low <= high
    t, u = cell_a - 1, cell_b - 1
    assert (t + (jump if t >= cut else 0)) % period == (
        u + (jump if u >= cut else 0)) % period


def jump_summary(tape, physical, period, caps):
    checked = 0
    rejects = {cap: 0 for cap in caps}
    minimum = PALETTE + 1
    for cut, jump, pair in bounds_for_settings(tape, period):
        span = width(pair)
        assert raw_jump_width(physical, period, cut, jump) == span
        verify_endpoints(physical, period, cut, jump, pair)
        checked += 1
        if span < minimum:
            minimum = span
            best = (cut, jump, pair)
        for cap in caps:
            rejects[cap] += span > cap
        if cut == jump == 0:
            unchanged = span
    assert checked == 1 + (len(tape) - 1) * (period - 1)
    return {
        "minimum": minimum, "unchanged": unchanged, "best": best,
        "settings_checked": checked, "excluded": rejects,
    }


def greedy_runs(tape, period, cap):
    low, high = [PALETTE] * period, [-1] * period
    ends = []
    for t, rank in enumerate(tape):
        phase = t % period
        if max(high[phase], rank) - min(low[phase], rank) >= cap:
            ends.append(t)
            low, high = [PALETTE] * period, [-1] * period
        low[phase] = min(low[phase], rank)
        high[phase] = max(high[phase], rank)
    return ends + [len(tape)]


def literal_masks(palette, cap):
    # Bit s represents the actual choice [s,s+cap) in the palette.
    full = (1 << (palette - cap + 1)) - 1
    masks = tuple(sum(1 << start for start in range(palette - cap + 1)
                      if start <= rank < start + cap)
                  for rank in range(palette))
    return full, masks


def run_dp(tape, period, cap, palette, ends):
    full, masks = literal_masks(palette, cap)
    n = len(tape)
    costs = [n + 1] * n + [0]
    for start in range(n - 1, -1, -1):
        legal = [full] * period
        for t in range(start, n):
            phase = (t - start) % period
            legal[phase] &= masks[tape[t]]
            if not legal[phase]:
                break
            costs[start] = min(costs[start], 1 + costs[t + 1])
    start = 0
    for stop in ends:
        assert start < stop <= n
        for residue in range(period):
            permitted = full
            for rank in tape[start + residue:stop:period]:
                permitted &= masks[rank]
            assert permitted
        start = stop
    assert start == n and len(ends) == costs[0]
    return costs[0]


def literal_single_run(tape, period, cap, palette):
    return literal_fits([set(tape[phase::period]) for phase in range(period)], cap, palette)


def tiny_controls():
    cases = jump_cases = run_cases = 0
    for size in range(1, 7):
        for tape in product(range(3), repeat=size):
            cases += 1
            possible_cuts = [tuple(t for t in range(1, size) if bits & (1 << (t - 1)))
                             for bits in range(1 << (size - 1))]
            for period in (2, 3, 4):
                summary = jump_summary(tape, tape, period, (1, 2, 3))
                jump_cases += summary["settings_checked"]
                for cap in (1, 2, 3):
                    expected = min(len(cuts) + 1 for cuts in possible_cuts
                                   if all(literal_single_run(tape[a:b], period, cap, 3)
                                          for a, b in zip((0, *cuts), (*cuts, size))))
                    ends = greedy_runs(tape, period, cap)
                    assert run_dp(tape, period, cap, 3, ends) == expected
                    run_cases += 1
    return {"words": cases, "jump_cases": jump_cases, "run_cases": run_cases}


def jump_plant(period, cap, seed):
    rng = random.Random(seed)
    starts = [i * (PALETTE - cap) // (period - 1) for i in range(period)]
    framing = [(length // 2, 1 + panel % (period - 1))
               for panel, length in enumerate(LENGTHS)]
    for attempt in range(1, 257):
        tapes = []
        for length, (cut, jump) in zip(LENGTHS, framing):
            tape = []
            previous = 66
            for offset in range(length):
                phase = (offset + (jump if offset >= cut else 0)) % period
                bank = range(starts[phase], starts[phase] + cap)
                previous = rng.choice([rank for rank in bank if rank != previous])
                tape.append(previous)
            tapes.append(tape)
        if (len(set(chain.from_iterable(tapes))) == PALETTE
                and all(raw_jump_width(tape, period, 0, 0) > cap for tape in tapes)):
            break
    else:
        raise RuntimeError("single-jump plant sampler capped")

    checks = []
    for tape, (cut, jump) in zip(tapes, framing):
        assert no_doubles((66, *tape))
        assert raw_jump_width(tape, period, cut, jump) <= cap
        observed = [set() for _ in range(period)]
        for t, rank in enumerate(tape):
            phase = (t + (jump if t >= cut else 0)) % period
            assert starts[phase] <= rank < starts[phase] + cap
            observed[phase].add(rank)
        assert literal_fits(observed, cap, PALETTE)
        summary = jump_summary(tape, tape, period, (cap,))
        assert summary["minimum"] <= cap
        ends = greedy_runs(tape, period, cap)
        assert run_dp(tape, period, cap, PALETTE, ends) == 2
        checks.append({"cut": cut, "jump": jump, "unchanged": summary["unchanged"],
                       "minimum": summary["minimum"], "greedy_run_ends": ends})
    return {"period": period, "cap": cap, "seed": seed, "attempts": attempt,
            "window_starts": starts, "checks": checks}


def scan(tapes, physical):
    table = []
    for period in PERIODS:
        panels = []
        for tape, replay_tape in zip(tapes, physical):
            summary = jump_summary(tape, replay_tape, period, CAPS)
            by_cap = {}
            for cap in CAPS:
                ends = greedy_runs(tape, period, cap)
                number = run_dp(replay_tape, period, cap, PALETTE, ends)
                by_cap[cap] = {"runs": number, "ends": ends}
            panels.append({"single_jump": summary, "separate_charts": by_cap})
        table.append({"period": period, "panels": panels})
    return table


def main():
    started = utc()
    cpu_start = time.process_time()
    wall_start = time.monotonic()
    set_cpu_limit(BUDGET)
    main_receipt = json.loads((RESULTS / "main.json").read_text())
    assert all(row["independent"]["minimum"] > max(CAPS) for row in main_receipt["eye"])
    rng = random.Random(SEED)
    tiny = tiny_controls()
    plants = [jump_plant(period, cap, rng.getrandbits(64))
              for period, cap in ((4, 27), (5, 30), (10, 30))]
    print(f"{utc()} clock qualification passed {tiny} and {len(plants)} plants", flush=True)

    tapes, physical, _, hashes, _ = inputs()
    assert hashes == main_receipt["inputs"]
    controls = []
    for _ in range(8):
        seed = rng.getrandbits(64)
        sample, attempts = matched_packet("histogram", tapes, seed)
        controls.append({"seed": seed, "attempts": attempts, "table": scan(sample, sample)})
    eye = scan(tapes, physical)
    result = {
        "started_utc": started, "finished_utc": utc(),
        "cpu_seconds": time.process_time() - cpu_start,
        "wall_seconds": time.monotonic() - wall_start,
        "seed": SEED, "budget_cpu": BUDGET, "tiny": tiny, "plants": plants,
        "histogram_controls": controls, "eye": eye,
    }
    print(write_receipt("clock.json", result), flush=True)
    for row in eye:
        print(row["period"],
              [p["single_jump"]["minimum"] for p in row["panels"]],
              [sum(p["separate_charts"][cap]["runs"] for p in row["panels"]) for cap in CAPS])
    print(f"{result['cpu_seconds']:.3f} CPU s / {result['wall_seconds']:.3f} wall s")


if __name__ == "__main__":
    main()
