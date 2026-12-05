"""Full-layout controls with a forced, independently known phase cutoff."""

import random
from itertools import combinations, pairwise

from common import GEN, LABELS, RESULTS, check_witness, cpu, direct, save, sha
from controls import positive as native_plant
from framing import native_layout
from guarded import Guarded, compare, engine, independent, model_holds, timed_solve
from qualify392 import ANCHOR
from search import certify_proof

TOTAL = 300


def assign_distinct_panels(options):
    order = sorted(options, key=lambda edge: len(options[edge]))

    def visit(i, used, assigned):
        if i == len(order):
            return assigned
        edge = order[i]
        for panel, key, raw, doubled, single in options[edge]:
            if panel not in used:
                placement = (panel, key, raw, doubled, single)
                result = visit(i + 1, used | {panel}, {**assigned, edge: placement})
                if result is not None:
                    return result
        return None

    return visit(0, set(), {})


def place(seed, phase):
    rng = random.Random(seed)
    cutoff = 59 + phase
    layout = native_layout()
    for attempt in range(1, 17):
        generated = native_plant(layout, rng, phase, "restart")
        if generated is None:
            continue
        packet, truth = generated
        original = direct(packet, phase, 25)
        current = direct(packet, phase, cutoff)
        earlier = direct(packet, phase, cutoff - 1)
        available = {k: (tape[0][0], truth["row_states"][k][-(len(tape) + 1):])
                     for k, tape in current.items()}
        removed = [(k, start) for k, row in earlier.items() for start, _ in row if start == cutoff - 1]
        assert removed
        flat = [list(g for row in panel for g in row) for panel in packet]
        chart = truth["chart"]
        groups = [[g for g in LABELS if chart[g] == c] for c in range(3)]
        for nomination in range(1, 129):
            a = ANCHOR
            b = rng.choice([g for g in groups[0] if g != a])
            c, d = rng.choice(groups[1]), rng.choice(groups[2])
            edges = tuple(combinations((a, b, c, d), 2))
            options = {}
            for edge in edges:
                poison = edge == (a, b)
                absent = None if poison else ({0, 1, 2} - {chart[g] for g in edge}).pop()
                sites = removed if poison else [
                    (key, raw) for key, (raw, path) in available.items() if path[1] == absent]
                opts = []
                for key, raw in sites:
                    panel = int(key.split(":")[0])
                    glyphs = flat[panel]
                    for doubled, single in (edge, edge[::-1]):
                        if (raw == 0 or glyphs[raw - 1] != doubled) and (
                            raw + 3 == len(glyphs) or glyphs[raw + 3] != doubled
                        ):
                            opts.append((panel, key, raw, doubled, single))
                options[edge] = opts
            assigned = assign_distinct_panels(options)
            if assigned is None:
                continue
            modified = [row.copy() for row in flat]
            history = {key: path.copy() for key, (_, path) in available.items()}
            for edge, (panel, key, raw, doubled, single) in assigned.items():
                modified[panel][raw:raw+3] = doubled, single, doubled
                if edge != (a, b):
                    history[key][0] = chart[doubled]
            if {g for panel in modified for g in panel} != set(LABELS):
                continue
            assert all(all(x != y for x, y in pairwise(panel)) for panel in modified)
            result = []
            for panel, widths in zip(modified, layout, strict=True):
                rows, origin = [], 0
                for width in widths:
                    rows.append(tuple(panel[origin:origin+width]))
                    origin += width
                assert origin == len(panel)
                result.append(tuple(rows))
            changed = tuple(result)
            assert all((raw, (doubled, single, doubled)) in direct(changed, phase, cutoff-1)[key]
                       for _, key, raw, doubled, single in assigned.values())
            assert not any(start == cutoff - 1 for row in direct(changed, phase, cutoff).values()
                           for start, _ in row)
            assert set(original) >= set(history)
            witness = {"chart": chart, "states": history}
            check_witness(changed, changed, phase, cutoff, witness)
            return changed, witness, assigned, attempt, nomination
    return None


def main():
    start = cpu()
    result = {"fixtures": []}
    target = RESULTS / "boundary.json"
    for i in range(6):
        seed = 392200 + i
        phase = i % 3
        cutoff = 59 + phase
        if TOTAL - (cpu() - start) < 3:
            break
        generated = place(seed, phase)
        row = {"seed": seed, "phase": phase, "cutoff": cutoff}
        if generated is None:
            row["status"] = "UNKNOWN generation"
        else:
            packet, witness, sites, attempt, nomination = generated
            upper = check_witness(packet, packet, phase, cutoff, witness)
            stem = f"boundary_{seed}"
            path = GEN / f"{stem}.json"
            save(path, {"packet": packet, "known_witness": witness, "clique": list(sites.items())})
            base = Guarded(direct(packet, phase, cutoff - 1), cutoff - 1, cutoff)
            other, top = independent(direct(packet, phase, cutoff - 1), cutoff - 1, cutoff)
            compare(base, other, top)
            row.update(packet_sha256=sha(path), attempt=attempt, nomination=nomination,
                       known_witness=upper, queries=[], clique=list(sites.items()))
            order = (cutoff, cutoff - 1) if i % 2 else (cutoff - 1, cutoff)
            with engine(base.clauses) as kernel:
                for c in order:
                    cap = min(12, TOTAL - (cpu() - start) - 1)
                    if cap < 1:
                        break
                    units = base.units(c)
                    trial = {"cutoff": c, "status": "UNKNOWN"}
                    answer = timed_solve(kernel, units, cap)
                    if answer is None:
                        trial["reason"] = "search CPU cap"
                    elif answer:
                        assert c == cutoff
                        model = kernel.get_model()
                        model_holds(other, units, model)
                        independent_witness = base.witness(model, direct(packet, phase, c))
                        trial.update(status="SAT", replay=check_witness(
                            packet, packet, phase, c, independent_witness))
                    else:
                        assert c == cutoff - 1
                        cap = min(12, TOTAL - (cpu() - start) - 1)
                        if cap >= 1:
                            proof, replay = certify_proof(kernel, other, top, units, stem, cap)
                            trial.update(status=replay["status"], proof=proof, replay=replay)
                    row["queries"].append(trial)
        result["fixtures"].append(row)
        result["cpu_seconds"] = cpu() - start
        save(target, result)
        print("boundary fixture", seed, phase, cutoff, row.get("status", row.get("queries")), flush=True)


if __name__ == "__main__":
    main()
