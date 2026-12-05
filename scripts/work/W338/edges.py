"""Explain projection-invariant differences and bound future disjoint sources."""

from collections import Counter
import itertools

from capacity import loc as capacity_file, records as capacity_records
from challenge import booked_before, loc as challenge_file, ticket_rows
from core import BUDGET, DOMAINS, LENGTHS, RESULTS, SCRIPTS, TOL, cpu, dump, pin, unpack, utc
from enroll import sources
from replay import naming_menu, source_replay


def affected_windows(packet, sealed, truth_slot):
    hidden, tables = naming_menu(packet)
    hidden = set(hidden)
    start = packet["donor"]
    crops = [bytes.fromhex(v)[start:start + 32] for v in packet["vectors"]]
    gold = crops[truth_slot]
    counts = Counter()
    best_error = 0.0
    for v, crop in enumerate(crops):
        if v == truth_slot:
            continue
        counts["alternatives"] += 1
        for a, b in zip(crop, gold):
            if a != b:
                label = ("both_disclosed", "one_hidden", "both_hidden")[(a in hidden) + (b in hidden)]
                counts[label] += 1
        controls = [i for i in range(29) if crop[i:i + 4] != gold[i:i + 4]]
        assert controls
        high_order = sum(len(set(row[i:i + 4]) & hidden) >= 3 for row in (crop, gold) for i in controls)
        counts["changed_windows"] += len(controls)
        counts["higher_order_terms"] += high_order
        counts["structurally_invariant"] += high_order == 0
        scores = sealed["main"]["scores"]
        per_name = [
            (scores["full"][v][j] - scores["full"][truth_slot][j])
            - (scores["pairwise"][v][j] - scores["pairwise"][truth_slot][j])
            for j in range(len(tables))
        ]
        maximum = max(map(abs, per_name))
        counts["invariant_to_tolerance"] += maximum < TOL
        best_error = max(best_error, maximum)
        if high_order == 0:
            assert maximum < TOL
    return dict(counts=counts, max_residual_difference=best_error)


def free_runs():
    reservations = booked_before()
    for row in ticket_rows("prepare").values():
        if row["status"] == "complete":
            answer = unpack(challenge_file("answer", row["ticket"]))
            for domain, packet in answer["domains"].items():
                reservations[domain].extend(packet["positions"])
    _, books = sources()
    independent = source_replay()
    result = {}
    for domain, parts in books.items():
        by_section = {}
        for section, start, width in reservations[domain]:
            by_section.setdefault(section, []).append((start, start + width))
        gaps = []
        for section, start, text in parts:
            right = start + len(text)
            cursor = start
            for lo, hi in sorted(by_section.get(section, [])):
                assert cursor <= lo < hi <= right
                gaps.append(lo - cursor)
                cursor = hi
            gaps.append(right - cursor)
        mask_gaps = []
        for section, start, end, _ in independent[domain].parts:
            masks = bytearray(end - start)
            for lo, hi in by_section.get(section, []):
                loc = lo - start
                assert not any(masks[loc:hi - start])
                masks[loc:hi - start] = bytes([1]) * (hi - lo)
            mask_gaps.extend(len(list(group)) for marked, group in itertools.groupby(masks) if not marked)
        positive = sorted(length for length in gaps if length)
        assert positive == sorted(mask_gaps)
        candidate_widths = sorted(LENGTHS)
        width_bounds = {w: sum(g // w for g in positive) // sum(i >= w for i in candidate_widths)
                        for w in candidate_widths}
        reachable = [True] + [False] * max(positive)
        nearest = [0] * len(reachable)
        for limit in range(1, len(reachable)):
            reachable[limit] = any(reachable[limit - w] for w in candidate_widths if limit >= w)
            nearest[limit] = limit if reachable[limit] else nearest[limit - 1]
        usability = sum(nearest[g] for g in positive)
        assert sum(positive) + sum(width for _, _, width in reservations[domain]) == sum(len(text) for _, _, text in parts)
        packing = usability // sum(LENGTHS)
        result[domain] = dict(gaps=len(positive), free_characters=sum(positive), usable_characters_upper=usability,
                              width_bounds=width_bounds, packing_bound=packing, new_packets_upper=min(packing, *width_bounds.values()))
    return result


def run():
    old, cap = ticket_rows("reveal"), capacity_records("reveal")
    capacities = capacity_records("prepare")
    result = []
    for ticket, current in cap.items():
        if current["status"] != "complete":
            continue
        start = cpu()
        used = current["aggregate_cpu"] + capacities[ticket]["preflight_cpu_allowance"]
        if used >= BUDGET:
            result.append(dict(ticket=ticket, status="prior-cap", aggregate_cpu=used))
            continue
        block = {}
        for role, maker in (("challenge", challenge_file), ("nested", capacity_file)):
            packet, solution, forecast = (unpack(maker(kind, ticket)) for kind in ("input", "answer", "forecast"))
            points = {}
            for d, menu in packet.items():
                if role == "challenge":
                    data, side = forecast[d], solution["domains"][d]["truth_slot"]
                else:
                    width = max(menu, key=int)
                    menu, data, side = menu[width], forecast[d][width], solution["domains"][d]["truth_ids"][width]
                points[d] = affected_windows(menu, data, side)
            block[role] = points
        total = used + cpu() - start
        result.append(dict(ticket=ticket, status="complete" if total < BUDGET else "capped", aggregate_cpu=total, menus=block))
        assert old[ticket]["status"] == "complete"
    packing = free_runs()
    summary = {}
    for role in ("challenge", "nested"):
        summary[role] = {}
        for d in DOMAINS:
            selected = [r["menus"][role][d] for r in result if r["status"] == "complete"]
            summary[role][d] = dict(counts=sum((Counter(row["counts"]) for row in selected), Counter()),
                                    max_residual_difference=max((r["max_residual_difference"] for r in selected), default=0.0))
    dump(RESULTS / "edges.json", dict(
        tickets=result, matching=summary, future_disjoint_capacity=packing,
        receipts=[pin(RESULTS / f"{n}.json") for n in ("primary", "diversity", "challenge", "capacity")],
        script=pin(SCRIPTS / "edges.py"), finished_utc=utc(),
    ))
    print("EDGE AUDIT", summary, packing, flush=True)


if __name__ == "__main__":
    run()
