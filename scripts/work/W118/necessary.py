"""Fit-free W118 row-support and literal-source necessary conditions."""

import itertools
import json
import signal
from time import perf_counter

import oracle
import source_windows
import trial

UPPER = frozenset(symbol for symbol in trial.ALPHABET if symbol.upper() == symbol)
RANK = source_windows.BY_RANK
POSITIONS = ((0, 83), (83, 0), (35, 53), (83, 83))


def insert_stop(chart, stop, width):
    symbols = [symbol for row in chart for symbol in row if symbol is not None]
    symbols.insert(stop, None)
    return [symbols[i:i + width] for i in range(0, len(symbols), width)]


def closed_bound(width):
    return ((len(UPPER) + width) // width) * width


def all_charts_check(layouts):
    charts = 0
    smallest_closed_bound = {}
    for layout in layouts:
        if not layout.name.endswith("-KH"):
            continue
        width = layout.width
        bound = closed_bound(width)
        largest_in_touched_row = -1
        for chart in (layout.oracle_left, layout.oracle_right):
            for stop in range(84):
                placed = insert_stop(chart, stop, width)
                touched_rows = [row for row in placed if UPPER.intersection(row)]
                within_bound = [RANK[symbol] for row in touched_rows for symbol in row
                                if symbol is not None]
                largest_in_touched_row = max(largest_in_touched_row, max(within_bound))
                assert max(within_bound) < bound
                charts += 1
        assert largest_in_touched_row == bound - 1
        smallest_closed_bound[width] = largest_in_touched_row + 1
    assert charts == 336
    return charts, smallest_closed_bound


def moved_stop_controls(layouts, books):
    results = []
    for layout, (left_stop, right_stop) in itertools.product(layouts, POSITIONS):
        bound = closed_bound(layout.width)
        left = insert_stop(layout.oracle_left, left_stop, layout.width)
        right = insert_stop(layout.oracle_right, right_stop, layout.width)
        forward, inverse = oracle.tables(left, right)
        upper_pairs = 0
        for pair, emitted in forward.items():
            upper_pairs += all(symbol in UPPER for symbol in pair)
            for raw, plain in zip(emitted, pair):
                if raw is not None and RANK[raw] >= bound:
                    assert plain not in UPPER
        assert upper_pairs == len(UPPER)**2
        for language, (_, heldout) in books.items():
            for phase in (0, 1):
                stops = 0
                for i, length in enumerate(trial.LENGTHS):
                    start = len(heldout) * (i + 1) // 10
                    body = "".join(trial.ALPHABET[rank] for rank in heldout[start:start + length])
                    assert UPPER.issuperset(body)
                    ciphertext = oracle.apply(body, forward, phase)
                    assert all(raw is None or RANK[raw] < bound for raw in ciphertext)
                    assert oracle.apply(ciphertext, inverse, phase) == list(body)
                    stops += ciphertext.count(None)
                results.append({
                    "layout": layout.name, "sentinels": [left_stop, right_stop],
                    "language": language, "phase": phase, "ciphertext_sentinels": stops,
                })
    return results


def high_stops(eyes, glyphs, physical, width):
    cutoff = closed_bound(width)
    bound_symbols = set(trial.ALPHABET[cutoff:])
    direct_rank = {value: i for i, value in enumerate(glyphs)}
    by_body = {}
    for name, body, panel in zip(trial.NAMES, eyes, physical):
        rows, slots, header = panel
        reread = oracle.read_physical(rows, slots)
        assert header == reread[0]
        based_on_rows = [i for i, raw in enumerate(reread[1:]) if direct_rank[raw] >= cutoff]
        assert based_on_rows == [i for i, symbol in enumerate(body) if symbol in bound_symbols]
        by_body[name] = [
            {"body_clock": i, "raw_value": reread[i + 1],
             "coords": slots[i + 1][2]} for i in based_on_rows
        ]
    return {"minimum_rank": cutoff, "counts": by_body}


def main():
    signal.alarm(300)
    start = perf_counter()
    timestamp = trial.now()
    base = json.loads((trial.RESULT / "trial.json").read_text(encoding="utf-8"))
    assert base["pins"] == trial.pinned_inputs()
    eyes, glyphs, physical = trial.load_eyes()
    assert base["eye_inputs"] == {str(path.relative_to(trial.ROOT)): trial.sha256(path)
                                  for path in (trial.MESSAGES, trial.TRIGRAMS)}
    assert trial.ALPHABET[:len(UPPER)] == "".join(s for s in trial.ALPHABET if s in UPPER)
    assert all(UPPER.issuperset(head) for head in trial.HEADS.values())
    books = {language: trial.w060_gate.halves(language) for language in ("EN", "FI")}
    layouts = trial.layouts()
    row_chart_count, exact_bounds = all_charts_check(layouts)
    moved = moved_stop_controls(layouts, books)
    row_results = {width: high_stops(eyes, glyphs, physical, width) for width in (12, 7)}
    row_path = trial.RESULT / "row_support.json"
    trial.write_json(row_path, {
        "upper_symbols": len(UPPER), "row_chart_count": row_chart_count,
        "exact_bounds": exact_bounds, "row_results": row_results, "controls": moved,
    })
    toy_controls = source_windows.small_exact_controls()
    queries = source_windows.real_queries(eyes)
    results = {}
    for mode, source in source_windows.modes(books):
        results[mode] = source_windows.matches_for_source(
            source, queries, lambda message: print(mode, message, flush=True)
        )
        print(mode, "Eye hits", [row["matches"] for row in results[mode]["queries"]["Eye"]],
              "cumulative seconds", round(perf_counter() - start, 3), flush=True)
        trial.write_json(trial.BULK / "source_window_progress.json", results)
    receipt = {
        "start": timestamp, "end": trial.now(), "wall_seconds": perf_counter() - start,
        "scripts": {path.name: trial.sha256(path) for path in
                    (trial.HERE / "necessary.py", trial.HERE / "source_windows.py")},
        "row_support_sha256": trial.sha256(row_path),
        "toy_controls": toy_controls, "modes": results,
    }
    trial.write_json(trial.RESULT / "necessary.json", receipt)
    signal.alarm(0)
    print("Forced non-uppercase counts", {width: [len(pos) for pos in row["counts"].values()]
                                            for width, row in row_results.items()})
    print("Necessary-condition follow-up completed", f'{receipt["wall_seconds"]:.3f}s')


if __name__ == "__main__":
    main()
