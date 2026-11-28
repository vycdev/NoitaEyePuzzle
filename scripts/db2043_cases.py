"""Frozen corpus split, density measurements, and synthetic sheet controls."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, pairwise
from random import Random
import re

from cz1759_sources import normalize
from ft1578_runtime import ROOT, pin, read, verify
from sl2033_model import wrong_moves
from sl2033_run import sheet
from wb2008_model import encode

LEGACY = ROOT / "results/schedland_2033_20261128"
READ2012 = ROOT / "results/deckready_2012_20261128"
RECOVERY = ROOT / "results/near_class_recovery_gate_20261025/generated/sources"
HOLDOUT = {"en": [(1342, RECOVERY / "pg1342.txt")],
           "fi": [(13691, RECOVERY / "pg13691.txt"), (13920, RECOVERY / "pg13920.txt")]}
FRESH_BOOK = {"en": (84, READ2012 / "generated/text84.txt"),
              "fi": (36190, RECOVERY / "pg36190.txt")}
PILOT_PLANTS = ("price-en1", "price-en2", "price-fi1", "price-fi2")
FRESH_PLANTS = ("fresh-en1", "fresh-en2", "fresh-fi1", "fresh-fi2")
PILOT_CONTROLS = {"shuffle": "price-en1", "wrong12": "price-en1"}
FRESH_CONTROLS = {"W4": "fresh-fi2", "shuffle": "fresh-en2", "wrong12": "fresh-en1"}


def seed(label):
    return int.from_bytes(sha256(f"noita/synthetic/sl2043-v1/20261128/{label}".encode())
                          .digest()[:8], "big")


def corpus(spec):
    path = ROOT / spec["file"]["path"]
    verify(spec["file"])
    text = path.read_text(encoding="utf-8-sig")
    if spec["pg"] != 84:
        _, text, _ = re.split(r"^\*\*\*[ \t]*(?:START|END) OF [^\n]+\*\*\*[ \t]*$",
                              text, maxsplit=2, flags=re.M)
    text = normalize(text)
    assert sha256(text.encode()).hexdigest() == spec["normalized_sha256"]
    lo, hi = spec["span"]
    return text[lo:hi]


def book_spec(pg, path):
    text = path.read_text(encoding="utf-8-sig")
    if pg != 84:
        _, text, _ = re.split(r"^\*\*\*[ \t]*(?:START|END) OF [^\n]+\*\*\*[ \t]*$",
                              text, maxsplit=2, flags=re.M)
    text = normalize(text)
    lo, hi = len(text) // 10, 9 * len(text) // 10
    return dict(pg=pg, public_url=f"https://www.gutenberg.org/ebooks/{pg}", file=pin(path),
                span=[lo, hi], normalized_sha256=sha256(text.encode()).hexdigest())


def space_bands(sources, lengths):
    """Nearest-rank percentiles over all sliding L-letter windows in each split."""
    import numpy as np

    distribution = {}
    assignments = {}
    for language, specs in sources.items():
        positions = [np.flatnonzero(np.frombuffer(corpus(spec).encode(), dtype=np.uint8) != 32)
                     for spec in specs]
        by_letters = {}
        for body in lengths:
            for letters in range(body // 2, body + 1):
                if letters in by_letters:
                    continue
                hist = sum((Counter(dict(enumerate(np.bincount(
                    vec[letters - 1:] - vec[:len(vec) - letters + 1] - letters + 1
                ).tolist()))) for vec in positions), Counter())
                n = hist.total()
                cuts, accum = [], 0
                for spaces, count in sorted(hist.items()):
                    accum += count
                    while len(cuts) < 2 and 100 * accum >= (5, 95)[len(cuts)] * n:
                        cuts.append(spaces)
                by_letters[letters] = dict(quantiles=cuts, windows=n)
        bands = {}
        for body in lengths:
            values = [s for s in range((body + 1) // 2 + 1)
                      if by_letters[body - s]["quantiles"][0] <= s <=
                      by_letters[body - s]["quantiles"][1]]
            assert values and values == list(range(values[0], values[-1] + 1))
            bands[body] = [values[0], values[-1]]
        distribution[language] = by_letters
        assignments[language] = bands
    return distribution, assignments


def opening_pairs(rows):
    return [(a, b, next((t for t, (x, y) in enumerate(zip(rows[a], rows[b])) if x != y),
                        min(len(rows[a]), len(rows[b]))))
            for a, b in combinations(range(len(rows)), 2)]


def frame_from_legacy():
    source, _, _, _, _ = sheet("price-en1", include_truth=False)
    rows = source["ciphertext"]
    pairs = opening_pairs(rows)
    tree = []
    for depth in sorted({d for _, _, d in pairs}):
        clusters = defaultdict(lambda: defaultdict(list))
        for i, body in enumerate(rows):
            clusters[tuple(body[:depth])][body[depth]].append(i)
        splits = [sorted(children.values()) for children in clusters.values() if len(children) > 1]
        tree.extend([depth, split] for split in sorted(splits))
    return dict(lengths=list(map(len, rows)), opening_pairs=pairs, opening_tree=tree,
                planted_windows=source["planted"])


def wire(ciphertext, move, language):
    assert len(ciphertext) == 9 and sum(map(len, ciphertext)) == 1027
    assert len(move) == 83 and sorted(move) == list(range(83))
    assert sum(i != j for i, j in enumerate(move)) == 16
    assert all(a != b for row in ciphertext for a, b in pairwise(row))
    return dict(ciphertext=ciphertext, move=move, advance=1, language=language)


def pilot_cases():
    packets, answers = {}, {}
    for label in PILOT_PLANTS:
        source, move, _, answer, _ = sheet(label, include_truth=True)
        packets[label] = wire(source["ciphertext"], move, label[6:8])
        answers[label] = answer
    return packets, answers


def grammar(text):
    for body in text:
        age, previous = 0, None
        for token in body:
            if token == 26:
                if previous == 26:
                    return False
                age = 0
            elif (age := age + 1) > 20:
                return False
            previous = token
    return True


def fresh_cases(frozen, check):
    from el1774_model import universal_no_double
    from pl1988_model import Sheets
    from ws1993_cases import separator_key

    frame = frozen["fresh_frame"]
    factory = Sheets(frame, ())
    packets, answers = {}, {}
    for label, sub in frozen["fresh_seeds"].items():
        check()
        language = label[6:8]
        spec = frozen["fresh_sources"][language]
        text = [26 if ch == " " else ord(ch) - ord("a") for ch in corpus(spec)]
        for attempt in range(1000):
            plain, offsets, duplicate_rejections = factory.source(text, f"{sub['source']}/{attempt}", check)
            if grammar(plain):
                break
        else:
            raise RuntimeError(f"No grammar-legal fresh source for {label}")
        for iteration in range(1000):
            check()
            q, rows, sites = separator_key(sub["bank"], seed(f"{sub['move']}/{iteration}"), 16)
            if universal_no_double(rows[-1], 26, sites):
                break
        else:
            raise RuntimeError(f"No legal fresh move for {label}")
        glyphs = encode(plain, q, rows[-1], sites)
        assert opening_pairs(glyphs) == opening_pairs(plain) == list(map(tuple, frame["opening_pairs"]))
        packets[label] = wire(glyphs, rows[-1], language)
        answers[label] = dict(q=q, sites=sites, separator_row=rows[-1], plaintext=plain,
                              metadata=dict(pg=spec["pg"], offsets=offsets, source_attempt=attempt,
                                            duplicate_rejections=duplicate_rejections, move_attempt=iteration))
    return packets, answers


def controls(packets, answers, plan, seeds, check):
    from el1774_model import paired_moves
    from fm1577_common import decrypt, encrypt
    from ra1941_practice import shuffle_match

    audits = {}
    for label, parent in plan.items():
        check()
        packet = packets[parent]
        cipher, move, _, language = (packet[k] for k in ("ciphertext", "move", "advance", "language"))
        opening = opening_pairs(cipher)
        detail = dict(parent=parent, seed=seeds[label])
        if label == "wrong12":
            _, alternative = wrong_moves(move, seeds[label])
            assert sum(p != q and q == alternative[p] for p, q in enumerate(move)) == 12
            new_rows, new_move = cipher, alternative
            detail["shared_active_arrows"] = 12
        elif label == "shuffle":
            new_rows, attempts = shuffle_match(cipher, (), opening, seeds[label])
            assert all(Counter(a) == Counter(b) for a, b in zip(new_rows, cipher, strict=True))
            new_move = move
            detail.update(per_body_counts=True, shuffle_attempts=attempts)
        elif label == "W4":
            answer = answers[parent]
            plain, q, sites = (answer[k] for k in ("plaintext", "q", "sites"))
            _, _, rows, _, rejections = paired_moves("W4", sites, sites, seeds[label], check)
            new_rows = encrypt(plain, q, rows, sites)
            assert decrypt(new_rows, q, rows, sites) == plain
            new_move = move
            detail.update(shared_plaintext_deck_bank=True, rejected_rows=rejections)
        else:
            raise ValueError(label)
        assert opening_pairs(new_rows) == opening and (label == "wrong12" or new_rows != cipher)
        packets[label] = wire(new_rows, new_move, language)
        audits[label] = detail
    return audits
