"""Count distance-qualified Euler support with free panel heads."""

from collections import Counter
from itertools import product
from math import log10, prod
import signal
import sys
from time import process_time

from gate import twins
import audit
from common import OUT, ROOT, Starts, checked_books, model, plant, replay
import factor
from stress import inspect_null

sys.path.insert(0, str(ROOT / "scripts/work/W372"))
import euler_support as support
import euler_union as union

CELL_CAP = 150


def count_prefix_legal(wire, prefix):
    clipped = [body[:prefix + 1] for body in wire]
    by_base = factor.rectangle_rows(clipped, model.RADIX, len(model.ALPHABET), model.BASE_KEYS)
    independent = list(audit.rectangles(clipped, model.RADIX, len(model.ALPHABET), model.BASE_KEYS,
                                        model.HEAD, reemit=True))
    assert by_base == independent
    return by_base


def lower_support(parent, witness, prefix, threshold):
    debt = threshold
    cuts = []
    for old, new in zip(parent, witness):
        cut = prefix
        while debt > 0 and cut < len(old) - 1:
            cut += 1
            debt -= old[cut] != new[cut]
        cuts.append(cut)
    assert debt == 0
    return prod(support.trail_count(body[cut:]) for body, cut in zip(witness, cuts)), cuts


def threshold_count(parent, prefix, seed, progress):
    threshold = (sum(len(body) - prefix - 2 for body in parent) + 3) // 4
    signal.signal(signal.SIGPROF, support.expire)
    signal.setitimer(signal.ITIMER_PROF, CELL_CAP)
    try:
        witness, = twins(parent, seed, prefix, count=1)
        if witness["wire"] is None:
            return {"status": "missing", "reason": witness["error"]}
        distance = inspect_null(parent, witness["wire"], prefix)
        lower, cuts = lower_support(parent, witness["wire"], prefix, threshold)
        charts = replay.charts_for(model.RADIX)
        suffixes = [body[prefix:] for body in parent]
        candidate_bases = count_prefix_legal(parent, prefix)
        covers = []
        nodes = Counter()
        for base, panels in candidate_bases:
            body_trails = []
            for old, suffix, options in zip(parent, suffixes, panels):
                paths = set()
                for text in options:
                    args = suffix, old[prefix - 1], text[-1], (*base, text[0])
                    args += charts, model.RADIX, len(model.ALPHABET)
                    reference, visits = support.forward_paths(*args)
                    secondary, (left, right) = union.split_paths(*args, seam=(3, 4))
                    assert reference == secondary
                    for trail in secondary:
                        assert trail[0] == suffix[0] and trail[-1] == suffix[-1]
                        assert Counter(zip(trail, trail[1:])) == Counter(zip(suffix, suffix[1:]))
                        complete = old[:prefix] + list(trail)
                        plain = model.decode(model.decode_terms(complete), (*base, text[0]))
                        assert plain is not None
                        assert replay.emit(plain, (*base, text[0]), charts=charts) == complete
                    paths.update(secondary)
                    nodes.update(head_states=1, forward=visits, split_left=left, split_right=right)
                if not paths:
                    break
                body_trails.append(paths)
            else:
                covers.append(body_trails)
            progress["processed_bases"] += 1
        assert covers   # The generating base always permits the parent.
        first, masks = union.union_via_keys(union.group_body_trails(covers, suffixes),
                                          len(covers), threshold)
        second, inclusion = union.union_via_rectangles(covers, suffixes, threshold)
        assert first == second
        upper = min(0.0, log10(first) - log10(lower - 1)) if first and lower > 1 else None
        return {"status": "complete", "exact_packets": first, "distance_threshold": threshold,
                "legal_suffix_bases": len(covers), "legal_prefix_bases": len(candidate_bases),
                "accepted_draw_lower_bound": lower, "cuts": cuts, "checked_witness_distance": distance,
                "log10_second_offer_probability_upper": upper,
                "mask_highwater": masks, "inclusion_highwater": inclusion,
                "nodes": dict(nodes)}
    except (support.Capped, support.FamilyCap) as error:
        return {"status": "cap", "reason": str(error)}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)


def miniature_heads():
    # Compare panel-local unions over two heads before the shared-base join.
    values = (bytes([0, 0]), bytes([0, 1]), bytes([1, 0]))
    options = [{value for i, value in enumerate(values) if (1 << i) & mask}
               for mask in range(1, 1 << len(values))]
    checked = 0
    parent = [values[0], values[1]]
    for x, y, z, t in product(options, repeat=4):
        grid = ((x, y), (z, t))
        covers = [[head1 | head2 for head1, head2 in grid],
                  [head2 | head1 for head1, head2 in reversed(grid)]]
        expanded = set()
        for pair in (grid, tuple(reversed(grid))):
            for head1, head2 in product(range(2), repeat=2):
                expanded.update(product(pair[0][head1], pair[1][head2]))
        for threshold in (1, 2, 3):
            exact = sum(model.hamming(parent, row) >= threshold for row in expanded)
            number, _ = union.union_via_rectangles(covers, parent, threshold)
            assert number == exact
            checked += 1
    return checked


def main():
    before = process_time()
    books, _ = checked_books()
    tiny = {}
    signal.signal(signal.SIGPROF, support.expire)
    signal.setitimer(signal.ITIMER_PROF, 120)
    try:
        tiny.update(support.tiny_control())
        tiny["split_three_quarters"] = union.miniature_seams((3, 4))
        tiny["two_head_rectangle_joins"] = miniature_heads()
    except support.FamilyCap:
        tiny["capped"] = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    rows = []
    for language, runos in books.items():
        for number, band in enumerate(model.DEVELOPMENT, 1):
            row = plant(Starts(runos, band), ("development", language, number))
            for prefix in (24, 48):
                tick = process_time()
                progress = {"processed_bases": 0}
                result = threshold_count(row["wire"], prefix, ("Euler-exact", language, number), progress)
                rows.append({"language": language, "band": number, "prefix": prefix, **result,
                             **progress, "cpu_seconds": process_time() - tick, "utc": model.utc()})
                print(language, number, prefix, result["status"], flush=True)
    model.write(OUT / "euler_exact.json", {"utc": model.utc(), "tiny": tiny, "rows": rows,
                                          "cpu_seconds": process_time() - before})


if __name__ == "__main__":
    main()
