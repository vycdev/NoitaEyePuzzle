"""Run four 906-event structural controls whose supplied supports total 48."""

from contextlib import ExitStack
import random
import time

from decide48 import add_cut, cpu, projection
from geometry import (BULK, CUT_CAP, HOLD, LENGTHS, first_conflict, prior, read_sites, replay_sites,
                      setup, w251, write_receipt)
from membership import Glucose4, build_formula, inspect_member, model_member, solve
from replay48 import open_orbits

TICKETS = ((17, 21), (19, 19), (19, 19), (21, 17))
SUFFIX = (97, 101, 116, 100, 135, 122, 117, 118)


def generate(ticket, caps, include_frame=False):
    seed = f"W271|full|{ticket}"
    rng = random.Random(seed)
    labels = [card for card in range(83) if card != HOLD]
    rng.shuffle(labels)
    cycles = [labels[:35], labels[35:72], *(labels[i:i + 2] for i in range(72, 82, 2))]
    caps = (*caps, *(2,) * 5)
    supports = [sorted(rng.sample(range(len(cycle)), cap))
                for cycle, cap in zip(cycles, caps, strict=True)]
    traces = [[None] * length for length in SUFFIX]
    cells = [(panel, tick) for panel, length in enumerate(SUFFIX) for tick in range(length)]
    locations = {label: (group, origin) for group, cycle in enumerate(cycles)
                 for origin, label in enumerate(cycle)}

    if ticket in (0, 2):
        for group in range(2):
            for phase in supports[group]:
                panel, tick = next((p, t) for p, t in cells
                                   if traces[p][t] is None and t % len(cycles[group]) == phase)
                traces[panel][tick] = cycles[group][0]

    for label in sorted(labels):
        group, origin = locations[label]
        period = len(cycles[group])
        valid = [(panel, tick) for panel, tick in cells if tick % 2 and traces[panel][tick] is None
                 and (origin + tick) % period in supports[group]]
        panel, tick = rng.choice(valid)
        traces[panel][tick] = label

    exercised = {site for trace in read_partial(cycles, traces, locations) for site in trace}
    actions = [(group, site) for group, support in enumerate(supports) for site in support]
    for group, site in actions:
        if cycles[group][site] not in exercised:
            panel, tick = rng.choice([(p, t) for p, t in cells if traces[p][t] is None])
            traces[panel][tick] = cycles[group][(site - tick) % len(cycles[group])]
    for panel, tick in cells:
        if traces[panel][tick] is None:
            group, site = rng.choice(actions)
            traces[panel][tick] = cycles[group][(site - tick) % len(cycles[group])]
    cipher, usage = w251.physical_emit(cycles, traces, HOLD, caps)
    sites = read_sites(cycles, traces)
    _, direct = replay_sites(cycles, sites, HOLD, caps, cipher)
    times, recovered = w251.literal_trace(cipher, HOLD, 83)
    if usage != list(caps) or usage != direct or recovered != traces or any(
        not any(tick % 2 for tick in demand) for demand in times.values()
    ):
        raise ValueError("Synthetic 48-site plant failed its declared frame or supplied replay")
    control = {}
    if ticket in (0, 2):
        for group in range(2):
            anchor = cycles[group][0]
            period = len(cycles[group])
            distinct = len({tick % period for tick in times[anchor]})
            ceiling = list(caps)
            ceiling[group] -= 1
            if distinct != caps[group]:
                raise ValueError("Dense anchor fails the matched singleton contradiction")
            try:
                replay_sites(cycles, sites, HOLD, ceiling, cipher)
            except ValueError:
                control[str(period)] = {"anchor": anchor, "residues": distinct,
                                        "rejected_fixed_membership_ceiling": ceiling[group]}
            else:
                raise ValueError("One-site-short physical replay unexpectedly passed")
    supplied = {"seed": seed, "read_sites": usage, "emitted_events": sum(map(len, cipher)),
                "cipher_sha256": prior.prior.digest(cipher), "singleton_controls": control}
    if include_frame:
        return times, supplied, traces, cipher
    return times, supplied


def read_partial(cycles, traces, locations):
    for trace in traces:
        yield [cycles[group][(origin + tick) % len(cycles[group])]
               for tick, label in enumerate(trace) if label is not None
               for group, origin in (locations[label],)]


def choose(times, caps, native, literal, five, deadline, receipt):
    labels = sorted(times)
    ticks = [times[label] for label in labels]
    with ExitStack() as stack:
        engines = open_orbits(stack, literal, ticks, caps)
        model, keys, extra = projection(ticks, caps, native, stack, deadline, receipt)
        formula = build_formula(model, keys, caps)
        solver = stack.enter_context(Glucose4(bootstrap_with=formula.clauses))
        cuts = []
        for ordinal in range(CUT_CAP + 1):
            yes, chunks = solve(solver, deadline)
            if not yes:
                raise ValueError("Coupled selector excluded a supplied 48-site positive")
            member = model_member(solver, len(labels))
            checks = inspect_member(member, LENGTHS, caps, engines, [*extra, *cuts], deadline)
            candidate = {"membership": [[labels[x] for x in group] for group in member],
                         "checks": checks, "chunks": chunks}
            receipt["candidates"].append(candidate)
            conflict, sweeps = first_conflict(five, times, labels, member, engines, deadline)
            candidate["sweeps"] = sweeps
            if conflict is None:
                receipt["status"] = "QUALIFIED_FIVE_LABEL_PROJECTION"
                return
            _, group, *block = conflict
            candidate["conflict"] = {"length": LENGTHS[group], "labels": [labels[x] for x in block],
                                     "cover": engines[group].cover(tuple(block))}
            if ordinal == CUT_CAP:
                receipt["status"] = "CUT_LIMIT"
                return
            cuts.append(conflict)
            add_cut(model, formula, solver, keys, caps, conflict)


def main():
    before, wall = cpu(), time.monotonic()
    native, literal, five, _, _, _ = setup(BULK / "plant_check")
    report = {"tickets": [], "suffix_lengths": SUFFIX}
    for ticket, caps in enumerate(TICKETS):
        began = cpu()
        times, supplied = generate(ticket, caps)
        receipt = {"split": f"plant_{ticket}", "caps": caps, "supplied": supplied,
                   "status": "UNKNOWN", "candidates": []}
        deadline = time.process_time() + 65 - (cpu() - began) - 0.8
        try:
            choose(times, caps, native, literal, five, deadline, receipt)
        except TimeoutError as error:
            receipt["reason"] = str(error)
        receipt["cpu_seconds"] = cpu() - began
        if receipt["cpu_seconds"] > 65:
            receipt["status"] = "UNKNOWN"
            receipt["reason"] = "Control CPU ceiling exceeded"
        report["tickets"].append(receipt)
        write_receipt("full_size_plants", report)
        print(f"plant {ticket} {receipt['status']} {receipt['cpu_seconds']:.2f} CPU s", flush=True)
    report.update(cpu_seconds=cpu() - before, wall_seconds=time.monotonic() - wall,
                  utc=prior.placement.stamp())
    write_receipt("full_size_plants", report)


if __name__ == "__main__":
    main()
