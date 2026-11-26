"""Audit retained W6 groups using sparse physical paths and finite counts."""

from functools import cache
import gzip
from hashlib import sha256
from itertools import permutations
import json
from math import comb
from time import process_time

from pr1857_runtime import OUT, ROOT, TAGS, begin, checkpoint, read, verify


@cache
def allowed_permutations(size, forbidden_diagonals):
    return sum(all(mapping[i] != i for i in range(forbidden_diagonals))
               for mapping in permutations(range(size)))


def independent_count(arcs, n):
    destinations = set(arcs.values())
    if len(destinations) != len(arcs):
        return 0
    support = {site for src, dst in arcs.items() if src != dst for site in (src, dst)}
    if len(support) > 6 or any(arcs.get(site) == site for site in support):
        return 0
    missing_sources = support - arcs.keys()
    missing_destinations = support - destinations
    unseen = n - len(support | arcs.keys())
    return sum(comb(unseen, k) * allowed_permutations(len(missing_sources) + k,
               len(missing_sources & missing_destinations) + k)
               for k in range(min(unseen, 6 - len(support)) + 1))


class Disjointness:
    def __init__(self, n):
        self.n = n
        self.source = [0] * n
        self.dest = [0] * n
        self.edge = {}
        self.previous = []

    def add(self, arcs):
        compatible = (1 << len(self.previous)) - 1
        for src, dst in arcs.items():
            same = self.edge.get((src, dst), 0)
            compatible &= ~((self.source[src] | self.dest[dst]) ^ same)
            if not compatible:
                break
        while compatible:
            bit = compatible & -compatible
            other = self.previous[bit.bit_length() - 1]
            assert not independent_count(arcs | other, self.n), "Overlapping groups"
            compatible ^= bit
        bit = 1 << len(self.previous)
        self.previous.append(arcs)
        for src, dst in arcs.items():
            self.source[src] |= bit
            self.dest[dst] |= bit
            self.edge[src, dst] = self.edge.get((src, dst), 0) | bit


def inverse(row):
    return {src: dst for dst, src in enumerate(row)}


def unpack(arcs, n):
    arcs = dict(arcs)
    moved = {site for src, dst in arcs.items() if src != dst for site in (src, dst)}
    if len(moved) == 6:
        arcs |= {i: i for i in range(n) if i not in moved}
    return arcs


def sightings(packet, reset, cuts):
    """Each seen glyph must move from its reset or last read to its next site."""
    n, sites = packet["n"], packet["sites"]
    held = {x: inverse(pull) for x, pull in packet["moves"]}
    reset_sites = inverse(reset)
    for text, glyphs, cut in zip(packet["crib"], packet["ciphertext"], cuts, strict=True):
        prior = {}
        for clock, (row, glyph) in enumerate(zip(text[:cut], glyphs[:cut], strict=True)):
            src, start = prior.get(glyph, (reset_sites[glyph], 0))
            for event in range(start, clock):
                x = text[event]
                src = (src - 1) % n
                if x not in held:
                    break
                src = held[x][src]
            else:
                event = clock
            dst = sites[row]
            prior[glyph] = dst, clock
            if event == clock:
                assert src == dst
            else:
                yield src, text[event:clock], dst


def verify_one(state):
    if state["status"] != "EXACT_MENU":
        return dict(status="UNRESOLVED")
    if state.get("count_method") == "PATH_CERTIFICATE":
        return dict(status="PATH_CERTIFICATE", count=state["count"], groups=0)
    req, log = (next(item for item in state["files"] if item["path"].endswith(ext))
                for ext in (".request.json", ".jsonl"))
    verify(req)
    request = read(ROOT / req["path"])
    packet = request["packet"]
    n, window = packet["n"], state["window"]
    before = process_time()
    routes = list(sightings(packet, request["q"], state["cuts"]))
    held = {x: inverse(pull) for x, pull in packet["moves"]}
    # The first-row compiler splits on disjoint values of a selected arc.
    # Index all members of other covers and the first 8,192 of these streams.
    indexed_limit = 8192 if "pr1857_projection-" in log["path"] else state["groups"]
    disjoint = Disjointness(n)
    count, groups = 0, 0
    log_path = ROOT / log["path"]
    stream = log_path.open("rb") if log_path.exists() else gzip.open(log_path.with_suffix(".jsonl.gz"), "rb")
    digest = sha256()
    length = 0
    with stream as evidence:
        for line in evidence:
            digest.update(line)
            length += len(line)
            record = json.loads(line)
            first = unpack(record["arcs"], n)
            later = [unpack(group, n) for group in record["joint_witness"]]
            size = independent_count(first, n)
            assert size and size == record["count"]
            assert all(independent_count(group, n) for group in later)
            if groups < indexed_limit:
                disjoint.add(first)
            pushes = held | dict(zip(window, [first, *later], strict=True))
            for src, timeline, required in routes:
                for index, x in enumerate(timeline):
                    src = pushes[x][src if index == 0 else (src - 1) % n]
                assert src == required
            groups += 1
            count += size
    assert digest.hexdigest() == log["sha256"] and length == log["bytes"]
    complete = groups == state["groups"]
    assert groups == state["groups_saved"] and (not complete or count == state["count"])
    return dict(status="COMPLETE" if complete else "RETAINED_PREFIX", groups=groups, count=count,
                independently_indexed_groups=min(groups, indexed_limit), physical_paths=len(routes),
                cpu_seconds=round(process_time() - before, 6))


def main():
    begin("audit")
    pilot = (read(OUT / "pr1857_projection.json") or read(OUT / "pr1857_resume.json")
             or read(OUT / "pr1857_stage2_pilot.json"))
    audits = {size: {tag: verify_one(pilot["trials"][size][tag]) for tag in TAGS}
              for size in ("2", "3")}
    for tag in TAGS:
        two, three = (audits[size][tag] for size in ("2", "3"))
        if two["status"] == three["status"] == "COMPLETE":
            assert three["count"] <= two["count"]
    checkpoint("audit", status="PASS", windows=audits)


if __name__ == "__main__":
    main()
