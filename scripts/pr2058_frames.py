"""Reconstruct the 2055 practice framing from the authorized synthetic sheets."""

from collections import defaultdict
from hashlib import sha256
from itertools import combinations, groupby, pairwise

from cz1759_model import prefix_lengths
from dr2012_model import LENGTHS, N, SPACE, corpus, draw, make_key, replay
from pl1988_model import Sheets, seed as source_seed


def infer(samples, books, root):
    """Recover the copy components and independently replay their projection."""
    plains = [row["plain"] for row in samples]
    forks = prefix_lengths(plains[0])
    assert all(prefix_lengths(plain) == forks and list(map(len, plain)) == LENGTHS for plain in plains)
    tree = []
    for depth in sorted({d for _, _, d in forks}):
        prefixes = defaultdict(lambda: defaultdict(list))
        for b, body in enumerate(plains[0]):
            prefixes[tuple(body[:depth])][body[depth]].append(b)
        children, = [sorted(groups.values()) for groups in prefixes.values() if len(groups) > 1]
        tree.append([depth, children])
    cut = [max(d for a, b, d in forks if i in (a, b)) for i in range(len(LENGTHS))]
    components = defaultdict(list)
    for b, length in enumerate(LENGTHS):
        for t in range(cut[b] + 1, length):
            components[tuple(plain[b][t] for plain in plains)].append((b, t))
    tied = sorted(group for group in components.values() if len(group) > 1)
    by_offset = defaultdict(list)
    for group in tied:
        for (a, s), (b, t) in combinations(group, 2):
            by_offset[a, b, t - s].append(s)
    windows = []
    for (a, b, delta), starts in sorted(by_offset.items()):
        for _, packed in groupby(enumerate(sorted(starts)), key=lambda item: item[1] - item[0]):
            span = [t for _, t in packed]
            windows.append([a, span[0], b, span[0] + delta, len(span)])
    frame = dict(lengths=LENGTHS, opening_pairs=forks, opening_tree=tree, planted_windows=windows)
    assert sum(map(len, tied)) == 363
    factory = Sheets(frame, ())
    assert dict(factory.copies) == {cell: group[0] for group in tied for cell in group}
    attempted = set()
    unprojected = []
    for sample in samples:
        meta = sample["source"]
        spec = books[meta["book"]]
        middle = corpus(root / spec["raw"]["path"], spec["normalized_sha256"])
        label = meta["label"]
        prior_attempts = meta["word_rule_rejections"]
        assert label.endswith(f"/{prior_attempts}")
        # Keep fragments from rejected word-rule draws too, matching the original generator.
        for attempt in range(prior_attempts + 1):
            attempted_label = f"{label.rsplit('/', 1)[0]}/{attempt}"
            for retry in range((meta["source_rejections"] if attempt == prior_attempts else 0) + 1):
                raw, offsets = factory.tree_source(middle, source_seed(f"{attempted_label}/source/{retry}"), "P")
                attempted.update(sha256(bytes(middle[o:o + max(LENGTHS)])).hexdigest() for o in offsets)
        assert offsets == meta["offsets"]
        unprojected.append(raw)
        out = list(map(list, raw))
        for (b, t), (a, s) in factory.copies:
            out[b][t] = raw[a][s]
        assert out == sample["plain"]
    # Every tied component shows a genuine copy in at least one retained draw.
    assert all(any(len({raw[b][t] for b, t in group}) > 1 for raw in unprojected) for group in tied)
    return frame, attempted, dict(copied_cells=363, components=len(tied),
                                  equivalent_windows=len(windows), regenerated=len(samples))


def word_legal(plain):
    return all(not any(a == b == SPACE for a, b in pairwise(body)) and
               all(is_space or sum(1 for _ in run) <= 20
                   for is_space, run in groupby(body, key=lambda a: a == SPACE))
               for body in plain)


def generate(factory, spec, root, label, size, check):
    path = root / spec["raw"]["path"]
    for attempt in range(128):
        check()
        case = draw(factory, spec, path, f"{label}/word-legal/{attempt}", size, check)
        if word_legal(case["plain"]):
            break
    else:
        raise RuntimeError(f"Word-legal source limit reached for {label}")
    raw = case["key"]
    reset = [raw["physical"][p * raw["advance"] % N] for p in range(N)]
    case["key"] = make_key(reset, 1, raw["sites"], raw["row"])
    case["source"]["word_rule_rejections"] = attempt
    replay(case["key"], case["plain"], case["glyphs"])
    return case
