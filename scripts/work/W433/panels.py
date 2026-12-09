"""Find shortest local-exclusion prefixes when panels have independent keys."""

from collections import defaultdict
import json
from time import perf_counter, process_time

import model
import replay
from run import CARRIERS, PANELS, P, RESULTS, WIDTHS, carrier_rows, corpus, save, utc


PALETTES = {width: model.interval_masks(P, width) for width in WIDTHS}


def first_failure(body, trim, stride, width):
    domains = {}
    allowed = PALETTES[width]
    for i, (s, t) in enumerate(zip(body[trim:], body[trim + 1:]), trim + 1):
        d = (stride * (t - s)) % P
        u = domains.get(d, model.universe(P)) & allowed[(stride * s) % P]
        if not u:
            return i, d
        domains[d] = u
    return None


def independent_failure(body, trim, stride, width):
    relabelled = [(stride * glyph) % P for glyph in body]
    used = defaultdict(dict)
    for i in range(trim + 1, len(relabelled)):
        s, t = relabelled[i - 1], relabelled[i]
        used[(t + P - s) % P].setdefault(s, i)
    earliest = None
    for d, events in used.items():
        last_required = 0
        for inverse in range(P):
            ruled_at = next((i for s, i in events.items() if (s + inverse) % P >= width), None)
            if ruled_at is None:
                break
            last_required = max(last_required, ruled_at)
        else:
            minimal = (last_required, d)
            earliest = min(earliest, minimal) if earliest is not None else minimal
    return earliest


def close_proof(panel, body, physical, trim, stride, width, event):
    clock, d = event
    observed = {}
    for i in range(trim + 1, clock + 1):
        s, t = body[i - 1:i + 1]
        if stride * (t - s) % P == d and s not in observed:
            observed[s] = replay.physical_edge(physical, (panel, i - 1, s, t), PANELS)
    before = [(stride * s) % P for s in list(observed)[:-1]]
    after = [(stride * s) % P for s in observed]
    assert any(all((u + s) % P < width for s in before) for u in range(P))
    assert not any(all((u + s) % P < width for s in after) for u in range(P))
    return list(observed.values())


def preflight():
    records = json.loads((RESULTS / "plants.json").read_text())["positive_cases"]
    checks = 0
    for case in records:
        for body in case["packet"]:
            for trim in range(2):
                k = case["width"]
                assert first_failure(body, trim, 1, k) is None
                assert independent_failure(body, trim, 1, k) is None
                checks += 1
    return checks


def main():
    start, wall, cpu = utc(), perf_counter(), process_time()
    checks = preflight()
    csv_rows = carrier_rows()
    messages = json.loads(CARRIERS[0].read_text())["messages"]
    physical = replay.read_eyes(messages, corpus.NAMES, csv_rows)
    packet = [[tri["value"] for tri in panel[1:]] for panel in physical]
    results = []
    for panel, body in enumerate(packet):
        for trim in range(2):
            for width in WIDTHS:
                scores = {}
                for stride in range(1, P):
                    event = first_failure(body, trim, stride, width)
                    assert event == independent_failure(body, trim, stride, width)
                    scores[stride] = event
                for a, first in scores.items():
                    other = scores[P - a]
                    assert first is None and other is None or (
                        first is not None and other == (first[0], (-first[1]) % P))
                compatible = [a for a, event in scores.items() if event is None]
                slow = None
                proof = None
                if not compatible:
                    slow = max(scores, key=lambda a: scores[a][0])
                    proof = close_proof(panel, body, physical, trim, slow, width, scores[slow])
                results.append({"panel": PANELS[panel], "trim": trim, "width": width,
                                "chart_failures": scores, "compatible_charts": compatible,
                                "last_failing_chart": slow,
                                "prefix_cells_taken": scores[slow][0] + 1 - trim if slow else None,
                                "last_failing_proof": proof})
    save("panels.json", {"controls": checks, "scoped": results, "start": start, "end": utc(),
                         "seconds": perf_counter() - wall, "cpu_seconds": process_time() - cpu})
    for trim in range(2):
        for width in WIDTHS:
            rows = [r for r in results if r["trim"] == trim and r["width"] == width]
            print(trim, width, [(row["panel"], row["prefix_cells_taken"],
                                 len(row["compatible_charts"])) for row in rows])


if __name__ == "__main__":
    main()
