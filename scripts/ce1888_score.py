"""Measure flank matches from a window's glyph chart alone."""

from collections import defaultdict
from fractions import Fraction

from es1884_load import LENGTHS
from es1884_rebuild import WINDOW_FIELDS, windows_by_id
from fs1883_geometry import trim


BANDS = {"primary": 12, "variant": 6}


def trimmed_windows(bundle):
    raw = [tuple(w[key] for key in WINDOW_FIELDS) for w in bundle["windows"]]
    windows = windows_by_id(trim(raw))
    assert [w["id"] for w in windows] == [w["id"] for w in bundle["windows"]]
    return windows


def release_cells(bundle):
    return {tuple(cell) for cell in bundle["header"]["chart_release"]["released_record"]["cells"]}


def agrees(chart, first, second):
    return chart.get(first) == second


def chart_for(rows, window, released):
    i, s, j, t, n = (window[k] for k in WINDOW_FIELDS)
    forward, inverse = {}, {}
    for p, q in zip(range(s, s + n), range(t, t + n), strict=True):
        if (i, p) in released or (j, q) in released:
            continue
        a, b = rows[i][p], rows[j][q]
        if forward.get(a, b) != b or inverse.get(b, a) != a:
            return None
        forward[a], inverse[b] = b, a
    return forward


def charts_for(rows, windows, released):
    charts = [chart_for(rows, w, released) for w in windows]
    return charts if all(chart for chart in charts) else None


def probe_side(rows, w, chart, direction, released):
    """Locate the first collision by expanding a temporary partial bijection."""
    i, s, j, t, n = (w[k] for k in WINDOW_FIELDS)
    p = s - 1 if direction == -1 else s + n
    shift = t - s
    forward = chart.copy()
    inverse = {b: a for a, b in forward.items()}
    while 0 <= p < len(rows[i]) and 0 <= p + shift < len(rows[j]):
        q = p + shift
        if (i, p) not in released and (j, q) not in released:
            a, b = rows[i][p], rows[j][q]
            if forward.get(a, b) != b or inverse.get(b, a) != a:
                return p
            forward[a], inverse[b] = b, a
        p += direction
    return None


def observations(rows, windows, released, charts):
    covered = defaultdict(set)
    for w in windows:
        for side, start in (("i", "s"), ("j", "t")):
            covered[w[side]].update(range(w[start], w[start] + w["n"]))
    results = []
    for w, chart in zip(windows, charts, strict=True):
        i, s, j, t, n = (w[k] for k in WINDOW_FIELDS)
        pair = {i, j}
        wrong = [c for other, c in zip(windows, charts, strict=True)
                 if pair.isdisjoint((other["i"], other["j"]))]
        assert wrong
        for direction in (-1, 1):
            anchor = probe_side(rows, w, chart, direction, released)
            tests = []
            if anchor is not None:
                for offset in range(1, BANDS["primary"] + 1):
                    p = anchor + direction * offset
                    q = p + t - s
                    if (not (0 <= p < LENGTHS[i] and 0 <= q < LENGTHS[j])
                            or p in covered[i] or q in covered[j]
                            or (i, p) in released or (j, q) in released):
                        continue
                    a, b = rows[i][p], rows[j][q]
                    tests.append(dict(offset=offset, cells=((i, p), (j, q)), mapped=agrees(chart, a, b),
                                      mismatches=sum(agrees(c, a, b) for c in wrong),
                                      mismatch_charts=len(wrong)))
            raw_edge = s - 10 if direction == -1 else s + n + 9
            results.append(dict(window=w["id"], direction=direction, anchor=anchor,
                                exterior_from_raw=None if anchor is None else direction * (anchor - raw_edge),
                                tests=tests))
    return results


def tally(sides, band, text=None):
    """Pool positions within sides and give each nonempty side equal weight."""
    means = []
    precision = [[0, 0] for _ in range(band)]
    mapped = total = 0
    chance = Fraction()
    for side in sides:
        probes = [t for t in side["tests"] if t["offset"] <= band]
        if not probes:
            continue
        observed = sum(t["mapped"] for t in probes)
        expected = sum((Fraction(t["mismatches"], t["mismatch_charts"]) for t in probes), Fraction())
        means.append((observed - expected) / len(probes))
        mapped += observed
        total += len(probes)
        chance += expected
        if text is not None:
            for t in probes:
                if t["mapped"]:
                    (i, p), (j, q) = t["cells"]
                    count = precision[t["offset"] - 1]
                    count[0] += text[i][p] == text[j][q]
                    count[1] += 1
    return dict(score=float(sum(means) / len(means)) if means else 0.,
                sides=len(means), positions=total, mapped=mapped,
                chance_matches=float(chance), precision=precision)
