"""Draw fresh copy-preserving practice packets through the 1759 builder."""

from collections import defaultdict
from hashlib import sha256
import random
from unittest.mock import patch

from cr1413_common import definitions
from cz1759_model import physical_windows, prefix_lengths
import cz1759_packets as previous
from fm1577_common import LENGTHS, encrypt
from ls1748_data import readers
from cz1760_rule import frozen_trim
from cz1760_runtime import DEV, ROOT, WORK, invoke, packet_file, pin, read, write

REFERENCE = "9-en0"


def seed(label):
    return int.from_bytes(sha256(f"COPYTRIM1760/{label}".encode()).digest()[:8], "big")


def framing():
    public = read(packet_file(REFERENCE, "packet", DEV))
    copies = read(packet_file(REFERENCE, "windows", DEV))["planted"]
    cipher = public["ciphertext"]
    pairs = prefix_lengths(cipher)
    tree = []
    for depth in sorted({d for _, _, d in pairs}):
        shared = defaultdict(lambda: defaultdict(list))
        for i, body in enumerate(cipher):
            shared[tuple(body[:depth])][body[depth]].append(i)
        splits = [sorted(map(tuple, children.values()))
                  for children in shared.values() if len(children) > 1]
        assert len(splits) == 1
        tree.append((depth, splits[0]))
    assert tuple(map(len, cipher)) == LENGTHS and len(copies) == 18 and len(tree) == 5
    return list(map(tuple, copies)), pairs, tree


def practice_recipe(pairs, tree):
    def lcp(a, b):
        return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))

    scope = dict(L=LENGTHS, PAIRS=pairs, NODES=tree, lcp=lcp, random=random)
    definitions(ROOT / "scripts/eg1279_generator.py", {"tree_source"}, scope)
    return scope


def build_detector():
    target = WORK / "bin" / "detect.dylib"
    if not target.exists():
        invoke(["clang++", "-O3", "-std=c++17", "-dynamiclib", "scripts/eg1279_detect.cpp",
                "-o", target])


def case83(label, book, windows, pairs, kind, inherited):
    n = 83
    sites = readers(n)
    key_seed = seed(label + "/key")
    if kind == "plant":
        text, offsets = previous.source(n, label, book, windows)
        namespace = dict(random=random, readers=lambda n, a: sites)
        definitions(ROOT / "scripts/tq1283_common.py", {"defect", "keygen", "legal"}, namespace)
        key, tries = namespace["keygen"](key_seed, n)
        key["plaintext"] = text
        draw = dict(book=book["id"], source_seed=seed(label + "/text"), offsets=offsets,
                    rejected_rows=sum(tries) - len(tries))
    else:
        text = inherited["plaintext"]
        rng = random.Random(key_seed)
        reset = rng.sample(range(n), n)
        namespace = {}
        definitions(ROOT / "scripts/c83_1754_packets.py", {"cycle_sizes", "draw_rows"}, namespace)
        rows, rejected = namespace["draw_rows"](rng, n, sites, kind)
        key = dict(q=reset, T=rows, plaintext=text)
        draw = dict(rejected_rows=rejected)
    cipher = encrypt(text, key["q"], key["T"], sites)
    assert prefix_lengths(cipher) == pairs
    assert all(g != h for body in cipher for g, h in zip(body, body[1:]))
    packet = dict(n=n, sites=sites, ciphertext=cipher)
    replay = previous.replay(packet, key, kind)
    assert not physical_windows(packet, key, windows)
    detected = previous.detector(cipher)
    files = {}
    for name, content in (("packet", packet), ("key", key), ("detected", detected),
                          ("windows", dict(detected=detected, planted=windows))):
        path = packet_file(label, name)
        write(path, content)
        files[name] = pin(path)
    return dict(label=label, cards=n, language=book["language"], kind=kind, **files,
                key_seed=key_seed, **draw, replay=replay,
                window_audit=previous.window_counts(windows, detected),
                detector_key_conflicts=physical_windows(packet, key, detected))


def cohort(n, books):
    """Use 1759's synthetic copy positions and opening splits as the source recipe."""
    windows, pairs, tree = framing()
    layout = WORK / "packets" / "practice-framing.json"
    write(layout, dict(opening_pairs=pairs, opening_tree=tree, lengths=LENGTHS,
                       reference=pin(packet_file(REFERENCE, "windows", DEV))))
    build_detector()
    results = []
    with patch.multiple(previous, WORK=WORK, GEOMETRY=layout, seed=seed,
                        recipe=lambda: practice_recipe(pairs, tree)):
        for name, book in sorted(books.items()):
            label = f"{n}-{name}"
            if n == 9:
                plant = previous.make_case(n, label, book, windows)
            else:
                plant = case83(label, book, windows, pairs, "plant", None)
            results.append(plant)
            inherited = read(packet_file(label, "key"))
            if n == 83 and name.endswith("1"):
                continue
            kind = ("near" if name.endswith("0") else "far") if n == 9 else "far"
            if n == 9:
                control = previous.make_case(n, f"{label}-{kind}", book, windows, kind, inherited)
            else:
                control = case83(f"{label}-{kind}", book, windows, pairs, kind, inherited)
            control["paired_with"] = label
            assert read(packet_file(label, "packet")) != read(packet_file(control["label"], "packet"))
            results.append(control)
    for result in results:
        label = result["label"]
        packet, key, detected = (read(packet_file(label, part)) for part in ("packet", "key", "detected"))
        trimmed = frozen_trim(detected)
        path = packet_file(label, "trimmed")
        write(path, trimmed)
        result["trimmed"] = pin(path)
        result["maximal_glyphs"] = sum(w[-1] for w in detected)
        result["trimmed_glyphs"] = sum(w[-1] for w in trimmed)
        result["trimmed_key_conflicts"] = physical_windows(packet, key, trimmed)
    return results
