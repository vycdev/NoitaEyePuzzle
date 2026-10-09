"""Exact source-window LCP compatibility; no cipher/key recovery or text scoring."""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
import hashlib
import itertools
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/source_prefix_tree_v1"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def lcp(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return min(len(a), len(b))


def matrix(words):
    return [[lcp(a, b) for b in words] for a in words]


@dataclass
class Node:
    ids: tuple[int, ...]
    depth: int
    terminals: tuple[int, ...]
    children: tuple[Node, ...]


def template(words, ids=None):
    ids = tuple(range(len(words))) if ids is None else ids
    depth = min(lcp(words[ids[0]], words[i]) for i in ids)
    terminals = tuple(i for i in ids if len(words[i]) == depth)
    branches = defaultdict(list)
    for i in ids:
        if len(words[i]) > depth:
            branches[words[i][depth]].append(i)
    children = tuple(template(words, tuple(group)) for group in branches.values())
    return Node(ids, depth, terminals, children)


class Capped(RuntimeError):
    pass


class SourceMatcher:
    def __init__(self, source, deadline=None, max_entries=None):
        self.source = source
        self.deadline = deadline
        self.max_entries = max_entries
        self.entries = 0
        self.receipts = []
        self.leaf_cache = {}

    def tick(self, amount=0):
        self.entries += amount
        if self.max_entries is not None and self.entries > self.max_entries:
            raise Capped("domain insertion cap")
        if self.deadline is not None and time.monotonic() > self.deadline:
            raise Capped("wall-clock cap")

    @staticmethod
    def matching(options):
        """One exact augmenting-path matching, with deterministic tie order."""
        owner = {}

        def augment(row, seen):
            for char in sorted(options[row]):
                if char in seen:
                    continue
                seen.add(char)
                if char not in owner or augment(owner[char], seen):
                    owner[char] = row
                    return True
            return False

        for row in sorted(range(len(options)), key=lambda j: (len(options[j]), j)):
            if not augment(row, set()):
                return None
        return {row: char for char, row in owner.items()}

    def domain(self, node, k):
        assert k <= node.depth
        self.tick()
        if not node.children:
            key = node.depth, k
            if key not in self.leaf_cache:
                offsets = {}
                for offset in range(len(self.source) - node.depth + 1):
                    prefix = self.source[offset:offset + k]
                    if prefix not in offsets:
                        offsets[prefix] = offset
                        self.tick(1)
                    if offset % 4096 == 0:
                        self.tick()
                self.leaf_cache[key] = offsets
            result = {prefix: {i: offset for i in node.terminals}
                      for prefix, offset in self.leaf_cache[key].items()}
            self.receipts.append({"messages": list(node.ids), "depth": node.depth,
                                  "requested_prefix": k, "domains": len(result)})
            return result

        child_domains = [self.domain(child, node.depth + 1) for child in node.children]
        grouped = defaultdict(dict)
        for j, domain in enumerate(child_domains):
            for prefix in domain:
                z, char = prefix[:-1], prefix[-1]
                grouped[z].setdefault(j, set()).add(char)
            self.tick()
        result = {}
        accepted = 0
        for index, z in enumerate(sorted(grouped)):
            options = grouped[z]
            if len(options) != len(node.children):
                continue
            assigned = self.matching([options[j] for j in range(len(node.children))])
            if assigned is None:
                continue
            accepted += 1
            projected = z[:k]
            if projected not in result:
                witness = {}
                for j, char in assigned.items():
                    witness.update(child_domains[j][z + char])
                offset = witness[min(witness)]
                witness.update({i: offset for i in node.terminals})
                result[projected] = witness
                self.tick(1)
            if index % 4096 == 0:
                self.tick()
        self.receipts.append({"messages": list(node.ids), "depth": node.depth,
                              "requested_prefix": k, "domains": len(result),
                              "candidate_branch_prefixes": len(grouped),
                              "matched_branch_prefixes": accepted})
        self.tick()
        return result

    def solve(self, words):
        if not words:
            return {}
        domains = self.domain(template(words), 0)
        return domains.get("")


def verify(source, words, witness):
    assert set(witness) == set(range(len(words)))
    windows = []
    for i, word in enumerate(words):
        at = witness[i]
        assert 0 <= at <= len(source) - len(word)
        windows.append(source[at:at + len(word)])
    assert matrix(windows) == matrix(words)


def brute(source, words):
    """Independent direct Cartesian oracle, without tries or matching."""
    domains = [range(len(source) - len(word) + 1) for word in words]
    expected = matrix(words)
    for offsets in itertools.product(*domains):
        windows = [source[at:at + len(word)] for at, word in zip(offsets, words)]
        if matrix(windows) == expected:
            return dict(enumerate(offsets))
    return None


def binary_words(length):
    return ["".join(w) for n in range(length + 1)
            for w in itertools.product("01", repeat=n)]


def controls(protocol):
    deadline = time.monotonic() + protocol["control_seconds"]
    sample = "A! " + chr(197) + chr(196) + chr(214) + " " + chr(223)
    assert normalize(sample.encode("utf-8")) == "A" + chr(197) + chr(196) + chr(214) + "SS"
    cases = compatible = 0
    sources = binary_words(5)
    for count, longest in ((2, 3), (3, 2)):
        for words in itertools.product(binary_words(longest), repeat=count):
            for source in sources:
                selected = SourceMatcher(source).solve(words)
                oracle = brute(source, words)
                assert (selected is None) == (oracle is None), (source, words)
                if selected is not None:
                    verify(source, words, selected)
                    compatible += 1
                cases += 1
            if time.monotonic() > deadline:
                raise Capped("source controls wall-clock cap")

    words = [tuple(map(int, word)) for word in binary_words(3)]
    expected = matrix(words)
    machine_pairs = 0
    for outputs in itertools.product(((0, 1), (1, 0)), repeat=2):
        for flat in itertools.product(range(2), repeat=4):
            steps = (flat[:2], flat[2:])
            for reset in range(2):
                encrypted = []
                for word in words:
                    state, row = reset, []
                    for a in word:
                        row.append(outputs[state][a])
                        state = steps[state][a]
                    encrypted.append(row)
                assert matrix(encrypted) == expected
                machine_pairs += len(words) ** 2
    assert cases == 35784 and machine_pairs == 28800
    assert time.monotonic() <= deadline
    return {"status": "PASS_EXACT_SOURCE_AND_PREFIX_CONTROLS",
            "source_template_cases": cases, "compatible_cases": compatible,
            "machine_word_pairs": machine_pairs,
            "normalization_control": "PASS_ORIGINAL_FINNISH_LETTERS_POLICY",
            "machines": 64, "resets_per_machine": 2,
            "source_inputs_read": False, "eye_inputs_read": False}


def normalize(raw):
    allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") | {chr(197), chr(196), chr(214)}
    return "".join(c for c in raw.decode("utf-8").upper() if c in allowed)


def screen(protocol):
    receipt = json.loads((OUT / "CONTROLS.json").read_text(encoding="utf-8"))
    assert receipt["status"] == "PASS_EXACT_SOURCE_AND_PREFIX_CONTROLS"
    assert receipt["protocol_sha256"] == digest((OUT / "PROTOCOL.json").read_bytes())
    started = time.monotonic()
    packet_raw = (ROOT / protocol["packet_path"]).read_bytes()
    source_raw = (ROOT / protocol["source_path"]).read_bytes()
    assert digest(packet_raw) == protocol["packet_sha256"]
    assert digest(source_raw) == protocol["source_sha256"]
    rows = json.loads(packet_raw)["body_rows"]
    assert len(rows) == 8
    names, words = zip(*rows)
    assert list(map(len, words)) == protocol["body_lengths"]
    assert all(type(c) is int and 0 <= c < 83 for word in words for c in word)
    source = normalize(source_raw)
    matcher = SourceMatcher(source, started + protocol["screen_seconds"],
                            protocol["max_domain_insertions"])
    selected = matcher.solve(words)
    result = {"status": "SOURCE_PREFIX_COMPATIBLE" if selected is not None else "SOURCE_PREFIX_EXCLUDED",
              "names": names, "lengths": list(map(len, words)),
              "cipher_lcp_matrix": matrix(words), "source_units": len(source),
              "source_normalized_sha256": digest(source.encode("utf-8")),
              "domain_insertions": matcher.entries, "node_domains": matcher.receipts,
              "witness": None,
              "scope": "Only the frozen archive, letters-only units, arbitrary contiguous windows and common-reset deterministic prefix-separating encoders. No isomorph premise, cipher/key recovery, source identification or language exclusion."}
    if selected is not None:
        verify(source, words, selected)
        result["witness"] = [{"name": names[i], "offset": selected[i], "length": len(word),
                              "sha256": digest(source[selected[i]:selected[i] + len(word)].encode("utf-8"))}
                             for i, word in enumerate(words)]
    matcher.tick()
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["controls", "screen"])
    args = parser.parse_args()
    target = OUT / ("CONTROLS.json" if args.mode == "controls" else "RESULT.json")
    if target.exists():
        raise SystemExit(f"Refusing to overwrite {target}")
    protocol_raw = (OUT / "PROTOCOL.json").read_bytes()
    protocol = json.loads(protocol_raw)
    assert digest(Path(__file__).read_bytes()) == protocol["script_sha256"]
    try:
        result = controls(protocol) if args.mode == "controls" else screen(protocol)
    except Capped as error:
        result = {"status": "UNKNOWN_CAP", "reason": str(error), "exclusion": False}
    result["protocol_sha256"] = digest(protocol_raw)
    target.write_text(json.dumps(result, indent=2, ensure_ascii=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in result.items() if k not in {"node_domains", "witness", "cipher_lcp_matrix"}}))


if __name__ == "__main__":
    main()
