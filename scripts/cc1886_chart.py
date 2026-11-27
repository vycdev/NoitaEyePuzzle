"""Puzzle chart witnesses, true-tie controls and blind release candidates."""

from collections import defaultdict
from itertools import combinations
from unittest.mock import patch
import json
import subprocess

from cr1768_geometry import opening_edges
import es1884_chart
import es1884_rebuild
from es1884_load import INDEX, ROOT, pin, read
from es1884_rebuild import Detectors, WINDOW_FIELDS, array, window_records, windows_by_id
from fs1883_geometry import forks, trim

OUT = ROOT / "results/chartcheck_1886_20261127"
BASE = ROOT / "results/eyesupply_1884_20261127"
WORK = OUT / "generated"
COMMIT = "74cd63b10101875e7253cf2b3843ff7e5e29c5fe"


def write(name, value, *, compact=False):
    path = OUT / name
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, sort_keys=True, indent=None if compact else 2,
                               separators=(",", ":") if compact else None,
                               allow_nan=False) + "\n")
    temp.replace(path)


def detectors():
    WORK.mkdir(parents=True, exist_ok=True)
    with patch.object(es1884_rebuild, "WORK", WORK):
        return Detectors()


def replay_parent():
    paths = [p["path"] for p in read(BASE / "FREEZE.json")["pins"]]
    paths += ["scripts/es1884_chart.py", "data/derived/trigrams.csv"]
    paths += [str((BASE / n).relative_to(ROOT)) for n in
              ("EYE_SUPPLY.json", "RECIPE.json", "TRIMMED_CHART.json", "FREEZE.json",
               "STAGE2.json", "PRACTICE_CASES.json")]
    for path in paths:
        assert (ROOT / path).read_bytes() == subprocess.check_output(["git", "show", f"{COMMIT}:{path}"]), path

    saved = {}

    def capture(name, value, **_):
        saved[name] = json.loads(json.dumps(value))

    def captured_pin(path, data=None):
        if path == BASE / "TRIMMED_CHART.json":
            data = (json.dumps(saved[path.name], sort_keys=True, indent=2) + "\n").encode()
        return pin(path, data)

    with (patch.object(es1884_chart, "Detectors", detectors),
          patch.object(es1884_chart, "write", capture),
          patch.object(es1884_chart, "pin", captured_pin),
          patch.object(es1884_chart, "event")):
        es1884_chart.audit()

    chart = saved["TRIMMED_CHART.json"]
    assert chart == read(BASE / "TRIMMED_CHART.json")
    bundle = read(BASE / "EYE_SUPPLY.json")
    assert saved["EYE_SUPPLY.json"] == bundle
    raw = [bundle["windows"][i] for i in (10, 13)]
    overlap = min(w["s"] + w["n"] for w in raw) - max(w["s"] for w in raw)
    assert overlap == 18
    return dict(parent_commit=COMMIT, git_blob_checks=len(paths), bundle_replayed_exactly=True,
                chart_replayed_exactly=True, raw_windows=raw, untrimmed_overlap=overlap,
                trimmed=chart)


def edge_of(record):
    return tuple(map(tuple, record["cells"]))


class Chart:
    """The unmodified 1884 check with cached glyphs and true reset-prefix supply."""

    def __init__(self, rows, native, pairs=None):
        self.rows = rows
        self.native = native
        self.glyphs = array([g for row in rows for g in row])
        self.pairs = forks(rows) if pairs is None else pairs
        links = opening_edges(self.pairs)
        self.background = array([INDEX[c] for edge in links for c in edge])
        self.link_count = len(links)

    def passes(self, edges):
        spans = array([v for (i, s), (j, t) in edges for v in (i, s, j, t, 1)])
        return bool(self.native.survives(self.glyphs, spans, len(edges), self.background,
                                         self.link_count, None, 0))

    def cores(self, windows, edges):
        cores, calls = self.native.minimal_clauses(self.rows, windows, self.pairs)
        if cores:
            return sorted(cores, key=lambda core: (len(core), core)), calls, True

        # Preserve a certified inclusion-minimal core even above the archive's arity limit.
        ids = [w["id"] for w in windows]
        supports = {edge: set(window_ids) for edge, window_ids in edges.items()}
        active = set(ids)
        for wid in ids:
            trial = active - {wid}
            if not self.passes([edge for edge, window_ids in supports.items() if trial & window_ids]):
                active = trial
            calls += 1
        assert len(active) > 4
        return [tuple(sorted(active))], calls, False


def bridges(windows, left=6, right=8, offset=1):
    """Find ordered raw isomorphs with distinct, adjoining/overlapping trimmed cores."""
    selected = [w for w in windows if (w["i"], w["j"], w["t"] - w["s"]) ==
                (left, right, offset)]
    result = []
    for a, b in combinations(sorted(selected, key=lambda w: w["s"]), 2):
        s, e = a["s"], a["s"] + a["n"]
        t, f = b["s"], b["s"] + b["n"]
        if not s < t <= e < f:
            continue
        result.append((a["id"], b["id"]))
    return result


def contradictory_arrows(rows, a, b):
    """Return positions of every mismatching forward/inverse arrow in one shared chart."""
    maps = []
    for w in (a, b):
        paired = defaultdict(list)
        for p in range(w["s"], w["s"] + w["n"]):
            glyph = rows[w["i"]][p]
            partner = rows[w["j"]][p + w["t"] - w["s"]]
            paired[glyph, partner].append(p)
        maps.append(paired)
    return sorted({p for (a0, a1), aa in maps[0].items()
                   for (b0, b1), bb in maps[1].items()
                   if (a0 == b0) != (a1 == b1) for p in (*aa, *bb)})


def candidate_features(rows, windows, records, cores, candidates):
    by_id = {w["id"]: w for w in windows}
    arrows = defaultdict(set)
    paired = {tuple(core) for core in cores if len(core) == 2}
    for i, j in paired:
        a, b = by_id[i], by_id[j]
        if (a["i"], a["j"], a["t"] - a["s"]) != (b["i"], b["j"], b["t"] - b["s"]):
            continue
        if max(a["s"], b["s"]) > min(a["s"] + a["n"], b["s"] + b["n"]):
            continue
        for wid in (i, j):
            arrows[wid].update(contradictory_arrows(rows, a, b))
    profiles = []
    for edge in candidates:
        s = edge[0][1]
        ids = records[edge]
        distance = min(min(s - by_id[w]["s"], by_id[w]["s"] + by_id[w]["n"] - 1 - s) for w in ids)
        arrow_distance = min((abs(s - p) for wid in ids for p in arrows[wid]), default=None)
        profiles.append(dict(edge=edge, edge_distance=distance, arrow_distance=arrow_distance))
    return profiles


def blind(rows, native, hits=None):
    """Analyze independently of source text, edit location, law and control class."""
    raw = native.scan(rows) if hits is None else hits
    windows = windows_by_id(trim(raw))
    records = {edge_of(r): r["window_ids"] for r in window_records(windows_by_id(raw))}
    checker = Chart(rows, native)
    result = dict(raw=raw, windows=windows, edges=list(records), bridges=bridges(windows),
                  conflict=not checker.passes(list(records)), cores=[], releases=[], core_calls=0)
    if result["conflict"]:
        cores, calls, complete = checker.cores(windows, records)
        result.update(cores=cores, core_calls=calls, complete_through_four=complete)
        # Every successful single deletion must affect each contradictory core.
        candidates = [edge for edge, ids in records.items()
                      if all(set(ids).intersection(core) for core in cores)]
        survivors = [edge for edge in candidates if checker.passes([e for e in records if e != edge])]
        result["releases"] = candidate_features(rows, windows, records, cores, survivors)
    return result
