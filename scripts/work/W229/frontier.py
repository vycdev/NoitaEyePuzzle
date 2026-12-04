"""Find the exact six-body score-and-margin feasibility frontier."""
from math import inf
from time import perf_counter

import experiment as e


def point(top, gap):
    return top + e.TOLERANCE, gap + e.TOLERANCE


def counts(pairs, controls, raw, margin):
    retained = sum(top >= raw and gap >= margin for top, gap in pairs)
    alarms = tuple(sum(top >= raw and gap >= margin for top, gap in arm) for arm in controls)
    return retained, alarms


def closest(points, pairs, controls):
    best = None
    profiles = []
    for margin in points:
        top_scores = sorted((top for top, gap in pairs if gap >= margin), reverse=True)
        if len(top_scores) < 18:
            continue
        raw = top_scores[17]
        retained, alarms = counts(pairs, controls, raw, margin)
        cost = (max(alarms), sum(alarms), -raw, -margin)
        profiles.append(dict(raw=raw, margin=margin if margin != -inf else None, paired=retained, nulls=alarms))
        if best is None or cost < best[0]:
            best = cost, raw, margin, retained, alarms
    assert best is not None
    return best, profiles


def exhaustive(pairs, controls):
    # Every discrete threshold can be increased to an observed coordinate
    # without changing the accepted points. Cross all observed coordinates.
    points = pairs + [point for arm in controls for point in arm]
    raws = {-inf, *(top for top, _ in points)}
    margins = {-inf, *(gap for _, gap in points)}
    best = None
    for raw in raws:
        for margin in margins:
            retained, alarms = counts(pairs, controls, raw, margin)
            if retained < 18:
                continue
            cost = (max(alarms), sum(alarms), -raw, -margin)
            if best is None or cost < best[0]:
                best = cost, raw, margin, retained, alarms
    return best, len(raws) * len(margins)


def raw_scores():
    cases = e.load(e.RESULTS / "six.json")["cases"]
    seal = e.load(e.RESULTS / "six_seal.json")["seal"]
    data = {}
    for language in e.BOOKS:
        case_labels = {row["id"]: label for label, row in cases[language].items()}
        assert len(case_labels) == 96
        path = e.BULK / f"six_{language}.scores"
        assert e.digest(path) == seal[language]["scores"]
        panels = {}
        with path.open() as handle:
            for name in seal[language]["ids"]:
                label = case_labels[name]
                record = cases[language][label]
                hypotheses = record["hypotheses"]
                values = [float(handle.readline().split()[1]) for _ in range(hypotheses)]
                values = values[:hypotheses - 64 * len(e.DRIFTS)]
                best, runner = sorted(values, reverse=True)[:2]
                gap = best - runner
                sealed = record["scores"]["swaps"]
                assert abs(gap - sealed["gap"]) <= e.TOLERANCE
                assert (gap > e.TOLERANCE) == (sealed["tied"] == 1)
                panels[label] = (best, gap, sealed["exact"], sealed["tied"] == 1)
            assert handle.readline() == ""
        data[language] = panels
    return data


def run():
    start = perf_counter()
    results = {}
    for language, panels in raw_scores().items():
        pairs = []
        for i in range(24):
            natural, changed = (panels[f"{kind}_{i:02}"] for kind in ("natural", "rebased"))
            if natural[2] and changed[2]:
                pairs.append(point(min(natural[0], changed[0]), min(natural[1], changed[1])))
        controls = [
            [point(row[0], row[1]) for label, row in panels.items() if label.startswith(kind) and row[3]]
            for kind in ("euler2", "euler3")
        ]
        margin_breakpoints = {-inf, *(gap for _, gap in pairs)}
        best, profiles = closest(margin_breakpoints, pairs, controls)
        brute, menu = exhaustive(pairs, controls)
        assert brute == best
        cost, raw, margin, retained, alarms = best
        baseline = next(profile for profile in profiles if profile["margin"] is None)
        pure_gap = sorted((gap for _, gap in pairs), reverse=True)[17]
        gap_retained, gap_alarms = counts(pairs, controls, -inf, pure_gap)
        results[language] = dict(
            feasible=cost[0] <= 2, raw=raw, margin=margin if margin != -inf else None,
            retained=retained, null_calls=alarms, raw_only=baseline,
            margin_only=dict(cutoff=pure_gap, retained=gap_retained, nulls=gap_alarms),
            examined_breakpoints=menu, pairs=len(pairs), profile=profiles,
        )
    e.save(e.RESULTS / "frontier.json", dict(
        utc=e.utc(), elapsed=perf_counter() - start, results=results, arms=("euler2", "euler3"),
        score_source=e.digest(e.RESULTS / "six_seal.json"), script_sha256=e.digest(e.CODE / "frontier.py"),
    ))
    print({lang: {key: value for key, value in row.items() if key != "profile"} for lang, row in results.items()})


if __name__ == "__main__":
    run()
