"""Select short return bundles using only ciphertext and selected S3 premises."""
from collections import defaultdict
from functools import cache
from pathlib import Path
import json

from ct1616_proof import require
from rp1644_windows import PrefixReplay, bits, covers, returns
from sr1646_projection import Projection
from tr1611_packets import CUTOFF, GEOMETRY

MAX_BUNDLES = 2
MAX_EDGES = 14
MAX_GLYPHS = 12
SEED_RADIUS = 1
SEED_MENU = 16


@cache
def contract():
    geometry = json.loads(Path(GEOMETRY).read_bytes())
    require(geometry["selected_branch"] == "S3", "Unexpected selected branch")
    b = geometry["S3"]
    holes = {tuple(p) for p in b["edit_cells"]}
    premises, protected = {}, set()
    all_copy = set()
    for w in b["windows"]:
        label = f"S3-window-{w['id']}"
        positions = [((w["i"], w["s"] + k), (w["j"], w["t"] + k)) for k in range(w["n"])]
        pairs = tuple((a, b) for a, b in positions if a not in holes and b not in holes)
        protected.update(p for pair in positions for p in pair)
        all_copy.update(pairs)
        premises[label] = dict(kind="copy window", window=w, edits=sorted(holes), pairs=pairs)
    expected = {(tuple(a), tuple(b)) for a, b in b["retained_copy_equalities"]}
    require(all_copy == expected and len(b["windows"]) == 18 and len(holes) == 2,
            "Retained S3 cell equalities disagree with repaired windows")
    for i, pair in enumerate(b["fixed_background"]):
        equal = tuple(map(tuple, pair))
        protected.update(equal)
        premises[f"S3-background-{i}"] = dict(kind="fixed background", pairs=(equal,))
    return premises, frozenset(protected), tuple(geometry["body_order"])


class BundleIndex:
    def __init__(self, cipher, n, readers, check):
        self.cipher = cipher
        self.tree = PrefixReplay(cipher, n, readers, CUTOFF)
        self.incoming, self.paths = returns(cipher, n, readers, CUTOFF)
        require(self.tree.raw_count == sum(p.incompatible for p in self.paths),
                "Independent incompatible-return count differs")
        self.guard_pairs = {}
        premises, _, _ = contract()
        for label, item in premises.items():
            pair_rows = []
            for a, b in item["pairs"]:
                e, f = (self.tree.ids[tuple(cipher[i][:t+1])] for i, t in (a, b))
                if e != f:
                    pair_rows.append((e, f, a, b))
            self.guard_pairs[label] = tuple(pair_rows)
        self.eligible = [p for p in self.paths if p.mask and p.mask.bit_count() <= MAX_EDGES]
        check()

    def used(self, mask):
        return {label: [row for row in rows if all(mask & (1 << e) for e in row[:2])]
                for label, rows in self.guard_pairs.items()}

    def tied_glyphs(self, used):
        return {self.incoming[e][1] for rows in used.values() for row in rows for e in row[:2]}

    def grow(self, mask, check):
        chosen = self.used(mask)
        tracks = self.tied_glyphs(chosen)
        while True:
            check()
            growth = []
            touched = 0
            for p in self.eligible:
                if covers(p, mask, tracks):
                    touched |= p.mask
            for p in self.eligible:
                if not p.mask & mask or covers(p, mask, tracks):
                    continue
                union = mask | p.mask
                new_count = (union ^ mask).bit_count()
                if union.bit_count() > MAX_EDGES or len(tracks | {p.glyph}) > MAX_GLYPHS:
                    continue
                priority = (not p.incompatible, -((p.mask & mask) & ~touched).bit_count(),
                            new_count, -((p.mask & mask).bit_count()), p.encounter)
                growth.append((priority, p, union))
            for _, path, union in sorted(growth, key=lambda row: row[0]):
                next_used = self.used(union)
                new_tracks = tracks | self.tied_glyphs(next_used) | {path.glyph}
                if len(new_tracks) <= MAX_GLYPHS:
                    mask, tracks, chosen = union, new_tracks, next_used
                    break
            else:
                break

        present = tuple(p for p in self.eligible if covers(p, mask, tracks))
        covered = 0
        for p in present:
            covered |= p.mask
        pairs = {(min(e, f), max(e, f)) for rows in chosen.values() for e, f, *_ in rows}
        double_covered = sum(bool(covered & (1 << e) and covered & (1 << f)) for e, f in pairs)
        if not double_covered:
            return None
        return dict(edges=list(bits(mask)), glyphs=sorted(tracks), returns=len(present),
                    incompatible=sum(p.incompatible for p in present), tied_pairs=len(pairs),
                    return_crossed_tied_pairs=double_covered), frozenset(present)

    def select(self, check):
        # Rank local paired blocks by geometric pressure before expanding them.
        # Identical masks reached through overlapping copy windows are merged.
        by_edge = defaultdict(set)
        all_by_edge = defaultdict(set)
        for path in self.eligible:
            for edge in bits(path.mask):
                all_by_edge[edge].add(path.glyph)
                if path.incompatible:
                    by_edge[edge].add(path.glyph)

        ranked = {}
        for rows in self.guard_pairs.values():
            check()
            for i in range(len(rows)):
                e, f, left, right = rows[i]
                block = [
                    (x, y) for x, y, a, b in rows[max(0, i-SEED_RADIUS):i+SEED_RADIUS+1]
                    if a[0] == left[0] and b[0] == right[0]
                    and a[1] - left[1] == b[1] - right[1]
                    and abs(a[1] - left[1]) <= SEED_RADIUS
                ]
                mask = sum(1 << q for q in {q for pair in block for q in pair})
                score = (sum(min(len(by_edge[x]), len(by_edge[y])) for x, y in block),
                         sum(min(len(all_by_edge[x]), len(all_by_edge[y])) for x, y in block),
                         sum(len(by_edge[x] | by_edge[y]) for x, y in block), -e, -f)
                ranked[mask] = max(ranked.get(mask, score), score)
        candidates = {}
        for mask in sorted(ranked, key=ranked.get, reverse=True)[:SEED_MENU]:
            candidate = self.grow(mask, check)
            if candidate is not None:
                b, paths = candidate
                candidates[tuple(b["edges"]), tuple(b["glyphs"])] = b, paths

        selected, covered = [], set()
        while candidates and len(selected) < MAX_BUNDLES:
            key = max(candidates, key=lambda k: (
                candidates[k][0]["return_crossed_tied_pairs"],
                sum(p.incompatible and p not in covered for p in candidates[k][1]),
                len(candidates[k][1] - covered), candidates[k][0]["tied_pairs"],
                -len(k[0]), tuple(-e for e in k[0]), tuple(-g for g in k[1])))
            bundle, paths = candidates.pop(key)
            if paths <= covered:
                continue
            selected.append(bundle)
            covered.update(paths)
        return selected, dict(returns=len(self.paths), incompatible=sum(p.incompatible for p in self.paths),
                              candidate_masks=len(ranked), eligible_bundles=len(selected),
                              covered_returns=len(covered),
                              covered_incompatible=sum(p.incompatible for p in covered))

    def projection(self, bundle):
        edge_ids, glyphs = bundle["edges"], tuple(bundle["glyphs"])
        require(0 < len(edge_ids) <= MAX_EDGES and 0 < len(glyphs) <= MAX_GLYPHS,
                "Bundle geometry limit exceeded")
        ids = sorted({v for e in edge_ids for v in (e, self.incoming[e][0])})
        local = {node: i for i, node in enumerate(ids)}
        edges = tuple((local[self.incoming[e][0]], local[e], self.incoming[e][1]) for e in edge_ids)
        prefixes = [self.tree.prefixes[node] for node in ids]
        depths = tuple(map(len, prefixes))
        for p, c, g in edges:
            require(prefixes[c] == (*prefixes[p], g), "Independent edge reconstruction disagrees")
        observations = frozenset((i, g) for i, prefix in enumerate(prefixes) for g in glyphs
                                 if g in self.tree.sightings[prefix])
        used = self.used(sum(1 << edge for edge in edge_ids))
        guards = tuple((label, tuple((local[e], local[f]) for e, f, *_ in rows))
                       for label, rows in used.items() if rows)
        for label, rows in used.items():
            for e, f, a, b in rows:
                for edge, (body, t) in ((e, a), (f, b)):
                    parent, glyph = self.incoming[edge]
                    require((local[parent], glyph) in observations
                            and self.tree.prefixes[edge] == tuple(self.cipher[body][:t+1]),
                            f"Missing guarded read or invalid {label} coordinate")
        require(guards, "No nontrivial guard in a selected bundle")
        return Projection(self.tree.n, self.tree.readers, depths, edges, glyphs, observations, guards), prefixes

    def addresses(self, bundle, active):
        premises, _, names = contract()
        used = self.used(sum(1 << edge for edge in bundle["edges"]))
        coordinates = []
        for label in sorted(active):
            rows = used[label]
            record = {k: v for k, v in premises[label].items() if k != "pairs"}
            record["guard"] = label
            record["edge_pairs"] = [
                [dict(edge=e, body=names[i], clock=t, glyph=self.cipher[i][t],
                      prefix=self.tree.prefixes[e])
                 for e, (i, t) in ((edge, a), (other, b))]
                for edge, other, a, b in rows
            ]
            coordinates.append(record)
        return coordinates
