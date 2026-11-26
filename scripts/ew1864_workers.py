"""Single-threaded W4 proposal adapter and minimum-erasure worker."""
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from ft1578_runtime import awake, read, write


def noisy_proposal(pinned, limit, *args):
    """Retain distinct conflicting raw sightings in the pinned soft starts."""
    import ji1728_continue
    import ji1728_joint
    import ji1728_transport
    from ji1728_joint import Node
    import numpy as np
    import wt1694_solver

    packet = read(args[0])
    sites = packet["sites"]
    n, a = packet["n"], packet["a"]
    domains = read(args[1])["root_domains"][a*n:(a+1)*n]
    original_tree = ji1728_joint.prefix_tree

    class Sightings(set):
        def items(self):
            return sorted(self)

    def prefix_tree(data, readers, horizon):
        try:
            return original_tree(data, readers, horizon)
        except AssertionError:
            # Distinct raw labels can now be reported at the same trie site.
            pass
        nodes = [Node(Sightings(), {})]
        for body, cipher in zip(data["crib"], data["ciphertext"], strict=True):
            length = min(len(body), horizon) if horizon is not None else len(body)
            index = 0
            for i, (letter, glyph) in enumerate(zip(body[:length], cipher[:length], strict=True)):
                node = nodes[index]
                node.reads.add((readers[letter], glyph))
                if i + 1 < length:
                    if letter not in node.children:
                        node.children[letter] = len(nodes)
                        nodes.append(Node(Sightings(), {}))
                    index = node.children[letter]
        return nodes

    def anchors(data):
        mask = np.ones((data["n"], data["n"]))
        pins = {glyphs[0]: sites[letters[0]] for letters, glyphs in zip(
            data["crib"], data["ciphertext"], strict=True)}
        for glyph, slot in pins.items():
            mask[glyph, :] = 0
            mask[:, slot] = 0
            mask[glyph, slot] = 1
        return mask, pins, []

    previous = wt1694_solver.archived_functions

    def archive(file, names, scope):
        previous(file, names, scope)
        if file == "nh1266_soft.py" and "anchors" in names:
            raw_anchors = scope["anchors"]

            def guarded_anchors(data):
                mask, pins, conflicts = raw_anchors(data)
                if not conflicts and all(domains[slot] & (1 << glyph) for glyph, slot in pins.items()):
                    return mask, pins, conflicts
                return anchors(data)

            scope["anchors"] = guarded_anchors

    with ExitStack() as stack:
        for module in (ji1728_joint, ji1728_continue, ji1728_transport):
            stack.enter_context(patch.object(module, "prefix_tree", prefix_tree))
        stack.enter_context(patch.object(wt1694_solver, "archived_functions", archive))
        return pinned.worker(limit, "proposal", *args)


def prepare_root(packet, output, assets):
    from ew1864_reader import MAX_ERRORS, constraints, eligible, hitting_sets, masked_root, open_root

    cores = constraints(packet)
    library = assets / "ew1864_root.dylib"
    tries = []
    for count in range(MAX_ERRORS + 1):
        hits = hitting_sets(cores, count)
        if not hits:
            continue
        root = masked_root(packet, output.with_suffix(f".try{count}"), library, eligible(hits, count), 12)
        tries.append(dict(erasures=count, consistent=root and root["root_consistent"]))
        if root and root["root_consistent"]:
            break
    else:
        # A heuristic proposer still has a frame-only domain if native
        # propagation could not export usable support.
        root = open_root(packet)
    write(output, {k: root[k] for k in ("status", "root_complete", "root_consistent", "root_domains")})
    write(output.with_suffix(".tries.json"), tries)


def main(pinned, limit, phase, *args):
    if phase == "noisy-proposal":
        return noisy_proposal(pinned, limit, *args)
    from fm1577_worker import limit_reads
    from sh1723_guarded_worker import check_limit
    import ew1864_reader
    import sh1723_run
    import wr1784_worker
    import wr1784_rule

    assets = pinned.WORK / "assets"
    wr1784_rule.WORK = pinned.WORK
    wr1784_rule.ASSETS = assets
    wr1784_worker.prepare_assets()
    sh1723_run.ASSETS = assets
    check_limit(int(limit))
    packet, output, *rest = map(Path, args)
    scratch = []
    for mark in ("root", "try"):
        for count in range(4):
            base = output.with_suffix(f".{mark}{count}")
            # NativeRoot replaces this suffix with .prefix or .root.json.
            request = base.with_suffix(".prefix")
            reply = base.with_suffix(".root.json")
            scratch.extend([request, reply, Path(str(reply) + ".tmp"),
                            *(Path(str(reply) + tail) for tail in (
                                ".expansions.jsonl", ".observation.json", ".root.json", ".texts.jsonl"))])
    allowed = [packet, output, output.with_suffix(output.suffix+".tmp"), *scratch,
               assets / "ew1864_root.dylib", assets / "deadline.dylib"]
    if phase == "soft-root":
        allowed.extend([output.with_suffix(".tries.json"), output.with_suffix(".tries.json.tmp")])
        limit_reads(allowed)
        return prepare_root(read(packet), output, assets)
    if phase == "tolerant":
        hints, budget, end = rest
        limit_reads([*allowed, hints])
        return ew1864_reader.search(read(packet), read(hints), output, assets,
                                    float(str(budget)), float(str(end)))
    raise ValueError(phase)
