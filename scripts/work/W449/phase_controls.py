"""W449 follow-up 3: movement across seams under independently reset row phase."""

import argparse
import random
import time
from collections import Counter

import audit
from screen import DRAWS, KEEP, RESULTS, load_panels, packet_reference, utc, write

LAWS = {"forward": 4492026121113, "symmetric": 4492026121114}
CASES = 24


def generate(panels, ticket, law):
    rng = random.Random(ticket)
    adjusted, independent, phase_offsets = [], [], []
    for panel in panels:
        opening = [66]
        for _ in range(KEEP - 1):
            opening.append((opening[-1] + rng.randrange(1, 83)) % 83)
        a, b = opening.copy(), opening.copy()
        phases = []
        for i in range(KEEP, len(panel.word)):
            if panel.row_ids[i] != panel.row_ids[i-1]:
                shelf, low = divmod(a[-1], 25)
                base = 25 * ((shelf + 1) % 4)
                a.append(base + low % min(83-base, 25))
                jumps = rng.randrange(1, 83)
                b.append((b[-1] + jumps) % 83)
                phases.append((i, jumps))
            else:
                step = rng.randint(1, 8)
                if law == "symmetric" and rng.randrange(2):
                    step = -step
                a.append((a[-1] + step) % 83)
                b.append((b[-1] + step) % 83)
        adjusted.append(a)
        independent.append(b)
        phase_offsets.append(phases)
    return adjusted, independent, phase_offsets


def verify(panels, adjusted, independent, offsets, law):
    checked = 0
    for panel, a, b, reset in zip(panels, adjusted, independent, offsets):
        row_ids = panel["row_ids"]
        assert len(row_ids) == len(a) == len(b)
        assert a[:KEEP] == b[:KEEP] and a[0] == 66
        assert all(0 <= v < 83 for w in (a, b) for v in w)
        assert all(u != v for w in (a, b) for u, v in zip(w, w[1:]))
        contained = dict(reset)
        for i in range(KEEP, len(row_ids)):
            move_a, move_b = (a[i]-a[i-1]) % 83, (b[i]-b[i-1]) % 83
            if row_ids[i-1] != row_ids[i]:
                before_shelf, _ = audit.EVENTS[a[i-1]][a[i]]
                after_shelf, _ = audit.EVENTS[a[i]][a[i-1]]
                assert after_shelf == (before_shelf + 1) % 4
                assert move_b == contained.pop(i) and 1 <= move_b < 83
                checked += 1
            else:
                assert move_a == move_b
                assert 1 <= move_a <= 8 or (law == "symmetric" and 75 <= move_a <= 82)
        assert not contained
    return checked


def main(law):
    start, tick = utc(), time.monotonic()
    report = dict(start_utc=start, law=law, seed=LAWS[law], cases=[], draws_per_packet=DRAWS)
    panels = load_panels()
    physical = audit.physical_geometry()
    positions = [panel.positions() for panel in panels]
    independent_positions = [audit.eligible(panel) for panel in physical]
    for scored, replayed in zip(positions, independent_positions):
        assert sorted((i+1, j) for j, group in enumerate(scored) for i in group) == replayed
    assert tuple(len(p.word) for p in panels) == (98, 102, 117, 101, 136, 123, 118, 119, 113)
    assert sum(len(p.atlas) for p in panels) == 363
    rng = random.Random(LAWS[law])
    deadline = tick + 360
    try:
        for i in range(CASES):
            ticket = rng.getrandbits(64)
            a, b, phase_offsets = generate(panels, ticket, law)
            resets = verify(physical, a, b, phase_offsets, law)
            row = dict(index=i+1, ticket=ticket, reset_phases=phase_offsets, verified_resets=resets)
            for name, packet in (("adjusted", a), ("phase_null", b)):
                seed = rng.getrandbits(64)
                result, _ = packet_reference(
                    packet, random.Random(seed), [range(KEEP)] * len(packet), positions,
                    DRAWS, deadline)
                exact = audit.select(audit.exact_scores(packet, independent_positions))
                audit.compare_selection(exact, result["observed"])
                row[name] = dict(seed=seed, **result)
            report["cases"].append(row)
            print(f"{law} {i+1}/{CASES}: adjusted={row['adjusted']['call']}, "
                  f"phase_null={row['phase_null']['call']}", flush=True)
    except TimeoutError as error:
        report["cap"] = str(error)
    for arm in ("adjusted", "phase_null"):
        completed = [row[arm] for row in report["cases"]]
        call_details = Counter(f"{x['observed']['event']}:{x['observed']['sign']:+d}"
                               for x in completed if x["call"])
        report[arm] = dict(calls=sum(call_details.values()), calls_by_statistic=call_details,
                           sufficient=sum(x["observed"]["sufficient"] for x in completed),
                           completed=len(completed))
    report.update(end_utc=utc(), wall_seconds=time.monotonic()-tick)
    write(RESULTS / f"phase_{law}.json", report)
    print(f"{law}: {report['wall_seconds']:.2f}s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("law", choices=tuple(LAWS))
    main(parser.parse_args().law)
