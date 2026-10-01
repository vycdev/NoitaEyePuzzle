"""Support-only measurement of exact frozen-rank failures; no learning."""
from __future__ import annotations

from collections import Counter
from itertools import permutations
from pathlib import Path
import argparse
import hashlib
import json
import random
import time

import adjacent_lazy_decoder as base
import adjacent_rotation_bv as registry

ROOT = Path(__file__).resolve().parents[1]


def verify_certificate(certificate):
    n = certificate["size"]
    allowed = set(certificate["frozen_allowed_ranks"])
    literals = dict(certificate["support_literals"])
    anchor = certificate["fixed_common_first_anchor"]
    if anchor is not None:
        assert anchor not in literals
        literals[anchor] = 0
    assert len(set(literals.values())) == len(literals)
    assert all(0 <= c < n and 0 <= token < n for c, token in literals.items())
    prefix = certificate["ciphertext_prefix"]
    assert set(prefix) <= set(literals)
    tokens = tuple(range(n))
    start = 0
    if anchor is not None:
        assert prefix[0] == anchor
        tokens = base.rotate_swap(tokens, 0)
        start = 1
    ranks = []
    for event in range(start, len(prefix)):
        rank = tokens.index(literals[prefix[event]])
        if event == len(prefix)-1:
            assert rank == certificate["failed_rank"] and rank not in allowed
        else:
            assert rank in allowed
        ranks.append(rank)
        tokens = base.rotate_swap(tokens, rank)
    assert ranks and ranks[-1] == certificate["failed_rank"]
    return True


class SupportSearch(base.LazySearch):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert self.allowed is not None, "Only fixed-rank-set failures give these certificates"
        self.frames = []
        self.path_cards, self.path_cipher, self.locations = {}, {}, {}
        for at in range(1, len(self.nodes)):
            parent = self.nodes[at]["parent"]
            self.path_cipher[at] = self.path_cipher.get(parent, ())+tuple([self.nodes[at]["card"]])
            self.path_cards[at] = sorted(set(self.path_cipher[at])-{self.anchor})
        for name, path in self.paths.items():
            for event, at in enumerate(path):
                self.locations.setdefault(at, [name, event])
        self.support_sizes, self.off_path_counts = Counter(), Counter()
        self.failure_depths, self.latest_support_levels = Counter(), Counter()
        self.failed_nodes, self.card_sets = Counter(), Counter()
        self.failure_count, self.latest_in_support = 0, 0
        self.clauses = {}
        self.repeated, self.changed_off_path, self.different_path = 0, 0, 0
        self.certificates = []
        self.best_projection, self.maximum_off_path = None, -1

    def recurse(self, assigned, inverse, frontier, domains, used):
        if self.frames:
            old, order = self.frames[-1]
            added = [c for c, token in enumerate(assigned) if token >= 0 and old[c] < 0]
            assert len(added) == 1
            order = order+added
        else:
            order = []
        self.frames.append((assigned, order))
        try:
            return super().recurse(assigned, inverse, frontier, domains, used)
        finally:
            self.frames.pop()

    def record_failure(self, at, rank, assigned):
        _, order = self.frames[-1]
        support = self.path_cards[at]
        assert all(assigned[c] >= 0 for c in support)
        support_set = set(support)
        off_path = [c for c in order if c not in support_set]
        self.failure_count += 1
        self.failed_nodes[at] += 1
        self.card_sets[tuple(support)] += 1
        self.support_sizes[len(support)] += 1
        self.off_path_counts[len(off_path)] += 1
        self.failure_depths[len(order)] += 1
        latest = order[-1]
        if latest in support_set:
            self.latest_in_support += 1
        latest_level = max((i+1 for i, c in enumerate(order) if c in support_set), default=0)
        self.latest_support_levels[len(order)-latest_level] += 1
        # A stable byte representation of the exact conjunction, with no event
        # identity: either saved witness is enough to prohibit this key pattern.
        signature = bytes(value for c in support for value in (c, assigned[c]))
        outside = bytes(value for c in sorted(off_path) for value in (c, assigned[c]))
        duplicate = signature in self.clauses
        changed = False
        if duplicate:
            self.repeated += 1
            first = self.clauses[signature]
            first["count"] += 1
            changed = outside != first["first_outside"]
            if changed:
                self.changed_off_path += 1
            if at != first["first_node"]:
                self.different_path += 1
        else:
            self.clauses[signature] = {"count": 1, "first_outside": outside, "first_node": at}
        if len(self.certificates) < 3 or (changed and not any(c["repeated_with_changed_off_path"] for c in self.certificates)) or len(off_path) > self.maximum_off_path:
            certificate = {"size": self.n, "frozen_allowed_ranks": list(self.allowed),
                           "fixed_common_first_anchor": self.anchor,
                           "failed_location": self.locations[at],
                           "ciphertext_prefix": list(self.path_cipher[at]),
                           "failed_rank": rank,
                           "support_literals": [[c, assigned[c]] for c in support],
                           "outside_path_literals": [[c, assigned[c]] for c in sorted(off_path)],
                           "current_decision_card": latest,
                           "current_decision_is_in_support": latest in support_set,
                           "repeated_with_changed_off_path": changed,
                           "support_is_sufficient_not_proven_minimal": True}
            verify_certificate(certificate)
            if len(self.certificates) < 3 or changed:
                self.certificates.append(certificate)
            if len(off_path) > self.maximum_off_path:
                self.best_projection = certificate
                self.maximum_off_path = len(off_path)

    def settle(self, assigned, inverse, frontier, domains, used):
        while True:
            ready = next((at for at in sorted(frontier) if assigned[self.nodes[at]["card"]] >= 0), None)
            if ready is None:
                return used
            tokens = frontier.pop(ready)
            rank = tokens.index(assigned[self.nodes[ready]["card"]])
            updated = self.set_rank(domains, self.classes[ready], rank, used)
            if updated is None:
                if rank not in self.allowed:
                    self.record_failure(ready, rank, assigned)
                return None
            used = updated
            tokens = base.rotate_swap(tokens, rank)
            for child in self.nodes[ready]["children"].values():
                assert child not in frontier
                frontier[child] = tokens
            self.stats["processed_trie_edges"] += 1

    def run(self):
        inference = super().run()
        distribution = Counter(row["count"] for row in self.clauses.values())
        n = self.failure_count
        summary = {"frozen_rank_failures": n, "unique_projected_clauses": len(self.clauses),
                   "distinct_support_card_sets": len(self.card_sets),
                   "distinct_failed_path_nodes": len(self.failed_nodes),
                   "repeated_projected_clauses": self.repeated,
                   "repeats_with_changed_off_path_context": self.changed_off_path,
                   "repeats_with_different_failed_path_node": self.different_path,
                   "current_decision_in_support": self.latest_in_support,
                   "current_decision_outside_support": n-self.latest_in_support,
                   "mean_path_support_literals": sum(k*v for k, v in self.support_sizes.items())/n if n else None,
                   "mean_off_path_decisions_omitted": sum(k*v for k, v in self.off_path_counts.items())/n if n else None,
                   "maximum_off_path_decisions_omitted": self.maximum_off_path,
                   "support_size_histogram": {str(k): v for k, v in sorted(self.support_sizes.items())},
                   "off_path_omission_histogram": {str(k): v for k, v in sorted(self.off_path_counts.items())},
                   "failure_decision_depth_histogram": {str(k): v for k, v in sorted(self.failure_depths.items())},
                   "immediate_backjump_distance_histogram": {str(k): v for k, v in sorted(self.latest_support_levels.items())},
                   "clause_occurrence_count_histogram": {str(k): v for k, v in sorted(distribution.items())},
                   "failure_path_groups": [{"failed_location": self.locations[at],
                                            "failures": count, "support_cards": self.path_cards[at],
                                            "support_literals": len(self.path_cards[at])}
                                           for at, count in sorted(self.failed_nodes.items(), key=lambda row: (-row[1], row[0]))],
                   "minimal_supports_proved": False,
                   "clause_learning_or_backjumping_used": False,
                   "scope": "Sufficient direct path-dependency supports only; no pruning or traversal change."}
        return {"inference": inference, "support_measurement": summary,
                "example_certificates": self.certificates,
                "largest_projection_certificate": self.best_projection}


def projection_controls():
    rng = random.Random(8306301)
    records, certificates, completions = [], 0, 0
    for n in (4, 5):
        for serial in range(8):
            allowed = tuple(q for q in range(n) if q != (0 if serial % 3 == 0 else 1))
            later = [q for q in allowed if q != 1]
            key = list(range(n)); rng.shuffle(key)
            first = rng.choice(allowed)
            plain = {name: [first if serial % 2 else rng.choice(allowed)]+[rng.choice(later) for _ in range(14)] for name in ("a", "b", "c")}
            cipher = {name: registry.encode(values, key) for name, values in plain.items()}
            normalize = bool(serial % 2)
            search = SupportSearch(cipher, [], n, allowed=allowed, normalize_common_first=normalize,
                                   solution_limit=None, node_limit=1000000)
            result = search.run()
            exact = [list(order) for order in permutations(range(n)) if registry.satisfies(
                {name: registry.decode(seq, order) for name, seq in cipher.items()}, [], None, allowed)]
            found = []
            for solution in result["inference"]["solutions"]:
                cycle = solution["initial_token_order"]
                if normalize:
                    for p in allowed:
                        head = (-p) % n
                        found.append(cycle[head:]+cycle[:head])
                else:
                    found.append(cycle)
            assert result["inference"]["search_exhausted"] and sorted(exact) == sorted(found)
            for cert in result["example_certificates"]+[result["largest_projection_certificate"]]:
                if cert is None:
                    continue
                verify_certificate(cert)
                certificates += 1
                literals = dict(cert["support_literals"])
                anchor = cert["fixed_common_first_anchor"]
                for order in permutations(range(n)):
                    token_order = list(order)
                    if anchor is not None:
                        at = token_order.index(anchor)
                        token_order = token_order[at:]+token_order[:at]
                    if all(token_order.index(c) == token for c, token in literals.items()):
                        rank = registry.decode(cert["ciphertext_prefix"], list(order))[-1]
                        assert rank not in allowed
                        completions += 1
            records.append({"size": n, "fixture": serial, "normalized": normalize,
                            "all_literal_key_sets_match": True,
                            "literal_survivors": len(exact), "measured_rank_failures": result["support_measurement"]["frozen_rank_failures"]})
    return {"complete_key_cases": records, "path_certificates_checked": certificates,
            "matching_full_key_completions_all_violate_prior": completions,
            "every_literal_key_set_preserved": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("controls", "plant", "replay"), default="controls")
    parser.add_argument("--node-limit", type=int, default=100000)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT/"results"/"adjacent_nogood_support.json")
    args = parser.parse_args()
    started = time.perf_counter()
    if args.mode == "replay":
        assert args.input is not None
        data = json.loads(args.input.read_text(encoding="utf-8"))
        records = [a["record"] for a in data["attempts"]] if "attempts" in data else [data["result"] if "result" in data else data]
        checked = 0
        for result in records:
            assert not result["eye_attempted"]
            assert not result["support_measurement"]["clause_learning_or_backjumping_used"]
            assert result["inference"]["status"] == "unknown" and not result["inference"]["solutions"]
            for cert in result["example_certificates"]+[result["largest_projection_certificate"]]:
                if cert is not None:
                    verify_certificate(cert)
                    checked += 1
        print(json.dumps({"saved_certificates_replayed": checked, "archived_measurements": len(records),
                          "no_search_rerun": True}))
        return
    if args.mode == "controls":
        result = {"controls": projection_controls(), "eye_attempted": False,
                  "status": "Sound sufficient path-projection controls; no learned pruning."}
    else:
        plant = registry.load_case("plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
        cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
        search = SupportSearch(cipher, specs, 83, allowed=base.FROZEN_ASCII, normalize_common_first=True,
                               node_limit=args.node_limit, solution_limit=1)
        result = search.run()
        result.update({"case": "plant", "seed": plant["seed"], "eye_attempted": False,
                       "known_plaintext_or_true_key_supplied": False,
                       "validation": base.evaluate_plant(result["inference"], plant, cipher, specs, withheld)})
    result["source_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["base_source_sha256"] = hashlib.sha256(Path(base.__file__).read_bytes()).hexdigest()
    base.save_json(args.output, result)
    print(json.dumps({"mode": args.mode, "elapsed_seconds": round(time.perf_counter()-started, 3),
                      "support_measurement": result.get("support_measurement"), "output": str(args.output)}))


if __name__ == "__main__":
    main()
