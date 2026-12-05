"""Recheck the combined-row triple support on fresh structure-matched packets."""

import json
import random
import time
from functools import reduce
from itertools import combinations
from operator import and_

from scripts.work.W337 import cross_rows, model, pupil_clocks, replay, restarts, support, trial


SIZE = model.SIZE
FULL = support.FULL
SEED = trial.SEED * 100 + 9
CPU_CAP = 720
PREFERRED = ("external", "rows-and-marker")


class Capped(RuntimeError):
    pass


def fast_bank():
    masks = support.zero_phase_masks(support.PALETTES[66], "any-uppercase-keyword")
    return tuple(tuple(support.rotate_mask(mask, -q) for q in range(SIZE)) for mask in masks)


def segment_mask(sequence, steps, bank):
    q, allowed = 0, FULL
    for tag in sequence:
        rank = tag % SIZE
        if rank >= support.TAIL:
            allowed &= bank[rank][q]
            if not allowed:
                break
        q = (q + steps[tag]) % SIZE
    return allowed


def triplet_possible(tapes, stages, mask_for_segment):
    active = []
    for layout in stages:
        panel = []
        for row in layout:
            first = mask_for_segment(tapes[row[0]])
            if not first or any(not mask_for_segment(tapes[i]) for i in row[1:]):
                break
            panel.append(first)
        else:
            active.append(tuple(panel))
    for a, b, c in combinations(active, 3):
        length = max(map(len, (a, b, c)))
        # A missing row places no constraint on the other panels.
        if all((a[i] if i < len(a) else FULL) & (b[i] if i < len(b) else FULL) & (c[i] if i < len(c) else FULL)
               for i in range(length)):
            return True
    return False


def independent_triplet(tapes, plan, arm, advances, bank):
    masks = [cross_rows.reference_mask(tape, arm, advances, bank)[1] for tape in tapes]
    allowed = []
    for panel in plan:
        allowed.append(tuple(masks[row[0]] if all(masks[index] for index in row) else 0 for row in panel))
    longest = max(map(len, allowed))
    padded = [row + (FULL,) * (longest - len(row)) for row in allowed if all(row)]
    return any(all(reduce(and_, row) for row in zip(*three)) for three in combinations(padded, 3))


def total_triples(packet, geometry, laws, banks, deadline, eye=False, verify=False):
    atlas, frames, seams = geometry
    tagged, physical = pupil_clocks.layouts(packet, atlas, frames, native=eye, both_routes=verify)
    assert len({panel[0] for panel in tagged}) == 1
    assert all(panel[0] % SIZE == 66 and panel[1] % SIZE != 66 for panel in tagged)
    tapes, physical_tapes, plans = cross_rows.segment_layout(tagged, physical, seams)
    plan = plans[PREFERRED]
    fast, independent = banks
    total = 0
    for index, (steps, (arm, advances)) in enumerate(laws.items()):
        if index % 512 == 0 and time.process_time() >= deadline:
            raise Capped(f"{index}/{len(laws)} clocks in active packet")
        hit = triplet_possible(tapes, plan, lambda sequence: segment_mask(sequence, steps, fast))
        if verify:
            assert hit == independent_triplet(physical_tapes, plan, arm, advances, independent), index
        total += hit
    return total


def full_menu_max(record):
    return max(sum(count for size, count in distribution.items() if int(size) >= 3)
               for frame in record.values() for mode in frame.values()
               for scope in mode.values() for distribution in scope.values())


def new_packet(arm, eye, used, master):
    rejected = []
    for _ in range(trial.PACKET_DRAWS):
        seed = master.getrandbits(64)
        packet, attempts, error = trial.build_null(arm, eye, seed)
        if error or packet in used:
            rejected.append({"seed": seed, "reason": error or "duplicate packet"})
            continue
        changed = trial.verify_null(arm, eye, packet)
        used.add(packet)
        return packet, {"seed": seed, "prior_draws_rejected": rejected, "body_attempts": attempts,
                        "changed_cells": changed}
    raise Capped(f"{arm} packet enrollment")


def main():
    start, cpu = time.perf_counter(), time.process_time()
    deadline = cpu + CPU_CAP
    previous = json.loads((model.RESULTS / "cross_rows.json").read_bytes())
    eye, controls, ranks = support.load_inputs()
    assert all(glyph == rank for glyph, rank in ranks.items())
    raw, records = model.read_csv(model.CSV.read_bytes())
    atlas, _ = replay.read_physical(model.JSON.read_bytes(), model.NAMES, records)
    geometry = atlas, tuple(body[0] for body in raw), restarts.get_seams()
    laws = pupil_clocks.menu()
    banks = fast_bank(), cross_rows.reference_bank()
    audited = total_triples(eye, geometry, laws, banks, deadline, eye=True, verify=True)
    assert audited == full_menu_max(previous["eye"]) == 8
    for arm, packets in controls.items():
        for i in (0, len(packets) - 1):
            actual = total_triples(packets[i], geometry, laws, banks, deadline)
            assert actual == full_menu_max(previous["control_tables"][arm][str(i + 1)])
    print(f"Eye and four comparison replays complete, T = {audited}", flush=True)

    receipt = {arm: [] for arm in trial.ARMS}
    used = {arm: {eye, *(tuple(tuple(body) for body in packet) for packet in controls[arm])}
            for arm in trial.ARMS}
    master = random.Random(SEED)
    stopped = None
    try:
        for case in range(1, trial.COUNT + 1):
            for arm in trial.ARMS:
                packet, draw = new_packet(arm, eye, used[arm], master)
                verifies = case == 1
                score = total_triples(packet, geometry, laws, banks, deadline, verify=verifies)
                if score >= audited and not verifies:
                    assert score == total_triples(packet, geometry, laws, banks, deadline, verify=True)
                    verifies = True
                receipt[arm].append({"case": case, **draw, "statistic": score, "physical_replay": verifies})
                print(f"{arm} {case}: {score}", flush=True)
                if sum(row["statistic"] >= audited for row in receipt[arm]) >= 2:
                    stopped = arm
                    break
            if stopped:
                break
    except Capped as cap:
        stopped = f"UNKNOWN: {cap}"
    result = {"regenerate": "python3 -B -m scripts.work.W337.triples", "seed": SEED,
              "observed": audited, "fresh_controls": receipt, "stopped": stopped,
              "planned_per_arm": trial.COUNT, "laws": len(laws), "cpu_cap_seconds": CPU_CAP,
              "cpu_seconds": time.process_time() - cpu, "wall_seconds": time.perf_counter() - start}
    trial.dump(model.RESULTS / "triples.json", result)
    print(result["stopped"], result["wall_seconds"], flush=True)


if __name__ == "__main__":
    main()
