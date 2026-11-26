"""Support of copy-chart changes in the Noita Eye puzzle. Run from repository root."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from hashlib import sha256
from io import StringIO
from itertools import combinations, permutations, product
import json
from math import comb
from pathlib import Path
from random import Random
import re
import subprocess
import time
import unicodedata

OUT = Path("results/gapsupport_1861_20261126")
WORK = OUT / "generated"
ADV = Path("results/advcycle_1854_20261126")
S3 = Path("results/overlap_1251_20261110")
CSV = Path("data/derived/trigrams.csv")
PARENT = Path("results/editneigh2_1842_20261126/PROTOCOL.json")
SCRIPT = Path(__file__)
N = 83
ALLOWANCE = 3
KEYS = 2000
PRACTICE = 10
LAWS = {"L1249": 4, "W4": 4, "W6": 6, "W8": 8, "free": 83}
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
OPENING_RUNS = ((0, 24), (28, 32), (36, 49))


def payload(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def digest(value):
    return sha256(payload(value)).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def read(path):
    return json.loads(path.read_bytes())


def write(name, value):
    path = OUT / f"gs1861_{name}.json"
    temporary = WORK / f"gs1861_{name}.tmp"
    with temporary.open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True) + "\n")
    if path.exists():
        raise FileExistsError(path)
    temporary.rename(path)


def tick():
    now = time.clock_gettime(time.CLOCK_UPTIME_RAW)
    if now >= DEADLINE:
        raise TimeoutError("Step 1861 awake limit")
    return now


def checkpoint(event):
    now = tick()
    row = {"event": event, "utc": datetime.now(timezone.utc).isoformat(),
           "awake_since_resume_seconds": now - START["resume_awake"],
           "remaining_seconds": DEADLINE - now, "process_cpu_seconds": time.process_time()}
    with (OUT / "gs1861_clock.jsonl").open("ab") as stream:
        stream.write(payload(row) + b"\n")
    print(row, flush=True)


def rng_for(label):
    return Random(int.from_bytes(sha256(f"GAPSUPPORT1861/v1/{label}".encode()).digest()[:8], "big"))


def chain_edges(chains):
    adjacent = []
    extra = set()
    for chain in chains:
        adjacent.extend(zip(chain, chain[1:]))
        for index in range(1, len(chain) - 1):
            extra.add((chain[index - 1], chain[index + 1]))
    return adjacent, sorted(extra)


def row_maps(packet, window):
    i, s, j, t, n = (window[k] for k in "isjtn")
    paired = set(zip(packet[i][s:s+n], packet[j][t:t+n], strict=True))
    forward = dict(paired)
    assert len(forward) == len(paired) == len(set(forward.values()))
    return forward


def compare(first, second):
    shared = sorted(first.keys() & second.keys())
    wrong = [[g, first[g], second[g]] for g in shared if first[g] != second[g]]
    back1 = {y: x for x, y in first.items()}
    back2 = {y: x for x, y in second.items()}
    inverse_wrong = [[g, back1[g], back2[g]] for g in sorted(back1.keys() & back2.keys())
                     if back1[g] != back2[g]]
    return {"shared": len(shared), "D": len(wrong), "D_after_allowance": max(0, len(wrong) - ALLOWANCE),
            "disagreeing_arrows": wrong, "inverse_disagreeing_arrows": inverse_wrong}


def stage0():
    previous = read(ADV / "STAGE0.json")
    frame = previous["geometry"]
    raw = CSV.read_bytes()
    raw_record = {"path": str(CSV), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}
    assert raw_record in previous["inputs"]
    by_message = defaultdict(dict)
    for row in csv.DictReader(StringIO(raw.decode())):
        value = int(row["value"])
        assert int(row["digits_base5"], 5) == value
        index = int(row["index"])
        assert index not in by_message[row["message"]]
        by_message[row["message"]][index] = value
    complete = [[by_message[name][i] for i in range(length + 1)]
                for name, length in zip(frame["names"], frame["lengths"], strict=True)]
    assert sum(map(len, by_message.values())) == sum(map(len, complete)) == 1036
    packet = [row[1:] for row in complete]
    assert [row[0] for row in complete] == frame["headers"]
    assert sum(map(len, packet)) == 1027 and digest(packet) == frame["body_sha256"]
    pin_file = WORK / "gs1861_pinned_bodies.json"
    with pin_file.open("xb") as stream:
        stream.write(payload(packet))
    windows = frame["windows"]
    atlas = read(S3 / "WINDOWS.json")
    bare = [{k: row[k] for k in ("id", "i", "s", "j", "t", "n")} for row in windows]
    assert bare == [atlas["windows"][i] for i in atlas["selections"]["S3"]]
    assert [[w[k] for k in "isjtn"] for w in windows] == read(PARENT)["pilot"]["frame"]["planted_windows"]
    grouped = defaultdict(list)
    for w in windows:
        assert w["delta"] == w["t"] - w["s"]
        grouped[w["i"], w["j"], w["delta"]].append(w["id"])
    chains = [sorted(ids, key=lambda i: windows[i]["s"])
              for ids in grouped.values() if len(ids) > 1]
    adjacent, extra = chain_edges(chains)
    domains = [row_maps(packet, w).keys() for w in windows]
    rows = []
    for a, b in adjacent + extra:
        first, second = windows[a], windows[b]
        signed = second["s"] - (first["s"] + first["n"])
        assert signed == second["t"] - (first["t"] + first["n"])
        rows.append({"ids": [a, b], "signed_spacing": signed, "gap_k": signed if signed >= 0 else None,
                     "overlap": max(0, -signed),
                     "shared": len(domains[a] & domains[b]), "adjacent": (a, b) in adjacent})
    write("stage0", {"body": {"cells": 1027, "sha256": digest(packet), "lengths": frame["lengths"]},
                     "pins": [raw_record] + [pin(path) for path in
                         (ADV / "STAGE0.json", PARENT, S3 / "WINDOWS.json", S3 / "REBUILT_CONTRACT.json")],
                     "windows": windows, "windows_sha256": digest(windows), "chains": chains,
                     "pairs": rows, "offset0_opening_pairs": frame["opening_pairs"],
                     "ledger": {
                         "duplicate": False,
                         "facts_20_25": "Global reachability and within-message returns, respectively.",
                         "facts_67_68_71": "Whole-map group restrictions, shared naming and commutation.",
                         "fact_113_and_1842": "Same windows; mixed cycles and repair-neighbor targets.",
                         "fact_9_step_770": "Same three overlapping components; geometry and restart incidence.",
                         "step_1251_fact_32": "Literal-copy incompatibilities and guarded repair domains.",
                         "step_1257": "Costs of attaining commutation, not support of an intervening word.",
                         "step_1263": "Return-event deduplication rather than inter-chart disagreements.",
                         "form_templates": "Rule-specific offset-zero fork equations.",
                         "marathon_5_R3": "Aggregate same-offset disagreement screen (14), no pairwise gap floors.",
                         "step_1286_fact_49": "Same relative support algebra and counts on separately repaired, separated spans.",
                         "step_190_redteam": "Synthetic same-offset conflicts and strict positive-gap distinction."}})


def compose(p, q):
    return tuple(p[j] for j in q)


def inverse(p):
    out = [0] * len(p)
    for j, old in enumerate(p):
        out[old] = j
    return tuple(out)


def support(p):
    return sum(j != q for j, q in enumerate(p))


def word_product(word, actions, identity):
    result = identity
    for letter in word:
        result = compose(result, actions[letter])
    return result


def interval_check(left, right, first_word, gap_left, gap_right, actions, moves, identity):
    copy = word_product(first_word, actions, identity)
    left_end, right_end = compose(left, copy), compose(right, copy)
    chart1 = compose(right, inverse(left))
    assert chart1 == compose(right_end, inverse(left_end))
    u = word_product(gap_left, actions, identity)
    v = word_product(gap_right, actions, identity)
    chart2 = compose(compose(right_end, v), inverse(compose(left_end, u)))
    delta = compose(chart2, inverse(chart1))
    site_delta = compose(v, inverse(u))
    assert delta == compose(right_end, compose(site_delta, inverse(right_end)))
    moved = support(delta)
    assert moved == support(compose(inverse(v), u))
    assert moved == sum(x != y for x, y in zip(chart1, chart2, strict=True))
    budget = sum(support(moves[a]) for a in (*gap_left, *gap_right))
    assert moved <= budget
    return moved, budget


def quantiles(values):
    values = sorted(values)
    if not values:
        return None
    indices = [round((len(values) - 1) * q) for q in (0, 0.05, 0.5, 0.95, 1)]
    return [round(values[i], 6) for i in indices]


def stats(pairs):
    return {"checks": len(pairs), "violations": sum(a > b for a, b in pairs),
            "tight_nonzero_budget": sum(a == b and b > 0 for a, b in pairs),
            "positive_budgets": sum(b > 0 for _, b in pairs),
            "D": quantiles(a for a, _ in pairs),
            "fraction_of_support": quantiles(a / b for a, b in pairs if b)}


def draw_move(law, letter, rng, n=N):
    ident = list(range(n))
    if law == "free":
        rng.shuffle(ident)
        return tuple(ident)
    if letter == 0:
        return tuple(ident)
    if law == "L1249":
        kind = rng.randrange(1 + 2 * comb(n, 3) + 3 * comb(n, 4))
        if kind == 0:
            return tuple(ident)
        if kind <= 2 * comb(n, 3):
            a, b, c = rng.sample(range(n), 3)
            ident[a], ident[b], ident[c] = b, c, a
        else:
            a, b, c, d = rng.sample(range(n), 4)
            ident[a], ident[b], ident[c], ident[d] = b, a, d, c
        return tuple(ident)
    width = int(law[1:])
    if width < 2:
        return tuple(ident)
    chosen = rng.sample(range(n), width)
    images = chosen.copy()
    while any(x == y for x, y in zip(chosen, images, strict=True)):
        rng.shuffle(images)
    for site, old in zip(chosen, images, strict=True):
        ident[site] = old
    return tuple(ident)


def stage1(geometry):
    identity = tuple(range(7))
    advance = identity[1:] + identity[:1]
    left = (5, 1, 0, 2, 6, 4, 3)
    right = tuple(reversed(identity))
    small = {}
    for width in (1, 2, 3):
        tick()
        available = [p for p in permutations(identity) if support(p) <= width]
        checks = []
        for moves in product(available, repeat=2):
            actions = [compose(advance, m) for m in moves]
            for k in range(4):
                for u, v in product(product(range(2), repeat=k), repeat=2):
                    checks.append(interval_check(left, right, (0, 1, 0), u, v, actions, moves, identity))
        small[f"W{width}"] = {"available_moves": len(available), **stats(checks)}
    identity = tuple(range(N))
    full = {}
    for law, width in ({"W1": 1, "W2": 2, "W3": 3} | LAWS).items():
        tick()
        rng = rng_for(f"algebra/{law}")
        checks = []
        for index in range(KEYS):
            # Half cyclic advances, half arbitrary common permutations.
            if index % 2:
                shift = rng.randrange(1, N)
                advance = tuple((i + shift) % N for i in identity)
            else:
                advance = tuple(rng.sample(identity, N))
            left = tuple(rng.sample(identity, N))
            right = tuple(rng.sample(identity, N))
            moves = [draw_move(law, letter, rng) for letter in range(27)]
            assert max(map(support, moves)) <= width
            actions = [compose(advance, m) for m in moves]
            k = 1 + index % 6
            u = tuple(rng.choices(range(27), k=k))
            v = tuple(rng.choices(range(27), k=k))
            checks.append(interval_check(left, right, (0, 1, 26), u, v, actions, moves, identity))
        full[law] = stats(checks)
    partial = compare({2: 2, 3: 3, 4: 4}, {2: 2, 3: 3, 4: 4})
    unseen_swap = (1, 0, 2, 3, 4, 5, 6)
    assert partial["D"] == 0 and support(unseen_swap) == 2
    write("stage1", {"small": small, "random": full,
                     "zero_D_counterexample": {"observed": [2, 3, 4], "unseen_relative_swap": [0, 1]}})
    books = read(ADV / "SOURCES.json")
    chosen_books = {lang: [books["books"][str(i)] for i in ids]
                    for lang, ids in books["selected_ids"].items()}
    for editions in chosen_books.values():
        for edition in editions:
            assert pin(Path(edition["raw"]["path"])) == edition["raw"]
    write("freeze", {
        "version": "gs1861-v1", "code": pin(SCRIPT), "geometry": pin(OUT / "gs1861_stage0.json"),
        "algebra_checks": pin(OUT / "gs1861_stage1.json"), "windows_sha256": geometry["windows_sha256"],
        "books": chosen_books, "practice_decks_per_law_and_language": PRACTICE, "law_widths": LAWS,
        "seed_namespace": "GAPSUPPORT1861/v1/{purpose}",
        "stats": "Nearest-rank-index (round Python) 0%, 5%, 50%, 95%, 100%. D/(2k) defined only if k>0.",
        "allowance": "Drop up to 3 shared-source glyph arrows per comparison, worst-case D=max(0,D-3).",
        "copy_rule": "Score fixed spans. For two literal copies that overlap or touch, the chart is constant.",
        "practice_rule": "Plant literal overlap unions jointly, with no intervening words. Separately plant "
                         "the two offset-zero length-four gaps and six shifted synthetic k=4 counterparts "
                         "with the published offsets and window lengths. Use fresh natural replacements. "
                         "Each cell must have zero chart/support or roundtrip failures before Eye measurement.",
        "controls": "Permute right images of the later chart. Also substitute an unrelated natural right "
                    "window, keeping only arrows unambiguous in both directions across the raw pairing.",
        "eye_rule": "Single fixed-span count. For k>0, exclude w iff max(0,D-3)>2kw and all practice "
                    "for w passes. For overlap k is undefined and no width is excluded. A forward "
                    "disagreement after three drops rejects the pair of literal-copy flags independently "
                    "of width. Raw inverse-only conflicts are recorded separately. Leave out each "
                    "chain window and bridge its immediate neighbors. Offset zero is descriptive.",
        "test_cutoff": "Original measured-awake time limit in gs1861_start.json. Serial."
    })


def require_freeze(revision, geometry):
    freeze_path = OUT / "gs1861_freeze.json"
    recorded = subprocess.check_output(["git", "show", f"{revision}:{freeze_path}"], timeout=10)
    assert recorded == freeze_path.read_bytes()
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "origin/main"], check=True, timeout=10)
    freeze = read(freeze_path)
    assert freeze["code"] == pin(SCRIPT)
    assert freeze["geometry"] == pin(OUT / "gs1861_stage0.json")
    assert freeze["algebra_checks"] == pin(OUT / "gs1861_stage1.json")
    assert freeze["windows_sha256"] == digest(geometry["windows"])
    return freeze


def separated_bank(rng):
    # A uniformly marked cyclic subset with one empty site between readers.
    start = rng.randrange(N)
    bars = sorted(rng.sample(range(N - 27 - 1), 26))
    readers = [start] + [(start + bar + index + 2) % N for index, bar in enumerate(bars)]
    assert len(set(readers)) == 27 and all((r + 1) % N not in readers for r in readers)
    rng.shuffle(readers)
    return readers


def practice_key(law, rng):
    reset = tuple(rng.sample(range(N), N))
    readers = separated_bank(rng)
    advance = tuple(range(1, N)) + (0,)
    moves = []
    for letter, reader in enumerate(readers):
        while True:
            tick()
            m = draw_move(law, letter, rng)
            if all(advance[m[b]] != reader for b in readers):
                assert support(m) <= LAWS[law]
                moves.append(m)
                break
    return reset, readers, moves, [compose(advance, m) for m in moves]


def replay(texts, reset, readers, actions):
    ciphertext = []
    states = []
    push = [inverse(action) for action in actions]
    for text in texts:
        deck = reset
        saved = [deck]
        encoded = []
        for letter in text:
            encoded.append(deck[readers[letter]])
            deck = compose(deck, actions[letter])
            saved.append(deck)
        assert all(x != y for x, y in zip(encoded, encoded[1:]))
        check = list(reset)
        decoded = []
        for glyph in encoded:
            visible = {check[site]: i for i, site in enumerate(readers)}
            letter = visible[glyph]
            decoded.append(letter)
            deck = [0] * N
            for old, new in enumerate(push[letter]):
                deck[new] = check[old]
            check = deck
        assert decoded == text and tuple(check) == saved[-1]
        states.append(saved)
        ciphertext.append(encoded)
    return ciphertext, states


def natural_tokens(raw):
    text = raw.decode("utf-8-sig", errors="replace")
    marker = r"^\*\*\*[ \t]*(?:START|END) OF [^\n]+\*\*\*[ \t]*\r?$"
    _, body, _ = re.split(marker, text, maxsplit=2, flags=re.M)
    folded = unicodedata.normalize("NFKD", body.casefold()).encode("ascii", "ignore").decode()
    spaced = " ".join(re.findall("[a-z]+", folded))
    return bytes(0 if c == " " else ord(c) - 96 for c in spaced)


def copy_union(text, windows):
    parent = {}

    def root(cell):
        while cell in parent:
            cell = parent[cell]
        return cell

    for w in windows:
        for index in range(w["n"]):
            a = root((w["i"], w["s"] + index))
            b = root((w["j"], w["t"] + index))
            if a != b:
                parent[max(a, b)] = min(a, b)
    for i, s in parent:
        j, t = root((i, s))
        text[i][s] = text[j][t]


def offset_zero_windows():
    return [{"i": 0, "j": 1, "s": s, "t": s, "n": e - s} for s, e in OPENING_RUNS]


def gap_blocks(first, second):
    starts = first["s"] + first["n"], first["t"] + first["n"]
    return ((starts[0], second["s"]), (starts[1], second["t"]))


def distinct_natural_gaps(text, first, second, fragment):
    (a, b), (c, d) = gap_blocks(first, second)
    assert b - a == d - c and b > a
    i, j = first["i"], first["j"]
    text[j][c:d] = fragment(d - c)
    while text[j][c:d] == text[i][a:b]:
        tick()
        text[j][c:d] = fragment(d - c)
    return text


def actual_noncopy(left, right):
    images = defaultdict(set)
    preimages = defaultdict(set)
    for g, h in zip(left, right, strict=True):
        images[g].add(h)
        preimages[h].add(g)
    return {g: next(iter(hs)) for g, hs in images.items()
            if len(hs) == 1 and len(preimages[next(iter(hs))]) == 1}


def unrelated_body(text, later_windows, fragment):
    length = max(map(len, text))
    while True:
        tick()
        candidate = fragment(length)
        if all(candidate[w["t"]:w["t"]+w["n"]] != text[w["i"]][w["s"]:w["s"]+w["n"]]
               for w in later_windows):
            return candidate


def measure_control(cipher, unrelated, first, second, rng):
    base = row_maps(cipher, first)
    later = row_maps(cipher, second)
    observed = compare(base, later)
    images = list(later.values())
    rng.shuffle(images)
    shuffled = compare(base, dict(zip(later, images, strict=True)))
    start = second["s"]
    n = second["n"]
    noncopy = compare(base, actual_noncopy(cipher[second["i"]][start:start+n], unrelated))
    return [observed[k] for k in ("shared", "D", "D_after_allowance")] + [
        shuffled["shared"], shuffled["D"], noncopy["shared"], noncopy["D"]]


def practice_gap(text, state, first, second, actions, moves, row):
    (a, b), (c, d) = gap_blocks(first, second)
    assert b - a == d - c and b > a
    i, j = first["i"], first["j"]
    copy = text[i][first["s"]:a]
    assert copy == text[j][first["t"]:c]
    assert text[i][a:b] != text[j][c:d]
    full, budget = interval_check(state[i][first["s"]], state[j][first["t"]], copy,
                                  text[i][a:b], text[j][c:d], actions, moves, tuple(range(N)))
    assert row[1] <= full <= budget
    return [*row, b - a, full, budget]


def stage2(geometry, revision, freeze):
    windows = geometry["windows"]
    edges, _ = chain_edges(geometry["chains"])
    overlap_windows = [windows[i] for chain in geometry["chains"] for i in chain]
    zero = offset_zero_windows()
    loaded_books = {}
    sources = set()
    records = []
    for lang, editions in freeze["books"].items():
        for law in LAWS:
            for index in range(PRACTICE):
                tick()
                case = f"practice/{lang}/{law}/{index}"
                edition = editions[index % len(editions)]
                path = Path(edition["raw"]["path"])
                assert pin(path) == edition["raw"]
                tokens = loaded_books.setdefault(path, None)
                if tokens is None:
                    tokens = loaded_books[path] = natural_tokens(path.read_bytes())
                assert len(tokens) > 10_000
                rng = rng_for(f"{case}/source")
                draws = []

                def fragment(length):
                    while True:
                        start = rng.randrange(len(tokens) // 4, 3 * len(tokens) // 4 - length)
                        key = (edition["id"], start, length)
                        if key not in sources:
                            sources.add(key)
                            draws.append([start, length])
                            return list(tokens[start:start+length])

                reset, readers, moves, actions = practice_key(law, rng_for(f"{case}/key"))
                ctrl_rng = rng_for(f"{case}/control")
                text = [fragment(length) for length in geometry["body"]["lengths"]]
                copy_union(text, overlap_windows + zero)
                for a, b in zip(zero, zero[1:]):
                    distinct_natural_gaps(text, a, b, fragment)
                # The unrelated control uses one natural body of the same scale and known key.
                text.append(unrelated_body(text, [windows[b] for _, b in edges] + zero[1:], fragment))
                cipher, state = replay(text, reset, readers, actions)
                cells = sum(map(len, text))
                record = {"case": case, "law": law, "language": lang, "book": edition["id"],
                          "overlap": [], "offset0": [], "synthetic_gap": []}
                for a, b in edges:
                    first, second = windows[a], windows[b]
                    q, n = second["t"], second["n"]
                    row = measure_control(cipher, cipher[-1][q:q+n], first, second, ctrl_rng)
                    assert row[1] == 0
                    assert not compare(row_maps(cipher, first), row_maps(cipher, second))["inverse_disagreeing_arrows"]
                    record["overlap"].append(row)
                for a, b in zip(zero, zero[1:]):
                    q, n = b["t"], b["n"]
                    row = measure_control(cipher, cipher[-1][q:q+n], a, b, ctrl_rng)
                    record["offset0"].append(practice_gap(text, state, a, b, actions, moves, row))
                for a, b in edges:
                    first = dict(windows[a], i=0, j=1)
                    s = first["s"] + first["n"] + 4
                    second = dict(windows[b], i=0, j=1, s=s, t=s + first["delta"])
                    length = max(second["s"], second["t"]) + second["n"]
                    synthetic = [fragment(length) for _ in range(2)]
                    copy_union(synthetic, (first, second))
                    distinct_natural_gaps(synthetic, first, second, fragment)
                    synthetic.append(unrelated_body(synthetic, [second], fragment))
                    g_cipher, g_state = replay(synthetic, reset, readers, actions)
                    cells += sum(map(len, synthetic))
                    q, n = second["t"], second["n"]
                    row = measure_control(g_cipher, g_cipher[-1][q:q+n], first, second, ctrl_rng)
                    record["synthetic_gap"].append(practice_gap(synthetic, g_state, first, second, actions, moves, row))
                records.append(dict(record, roundtrip_cells=cells, source_offsets=draws,
                                    key_sha256=digest([reset, readers, moves]),
                                    base_cipher_sha256=digest(cipher)))
    by_law = {}
    for law in LAWS:
        subset = [row for row in records if row["law"] == law]
        assert len(subset) == 2 * PRACTICE
        by_law[law] = {"decks": len(subset)}
        for label in ("overlap", "offset0", "synthetic_gap"):
            split = list(zip(*(row[label] for row in subset), strict=True))
            by_law[law][label] = [{"checks": len(rows),
                                   "violations": sum(row[1] != 0 if len(row) == 7 else
                                                     row[1] > row[8] or row[8] > row[9] for row in rows),
                                   "shared": quantiles(row[0] for row in rows),
                                   "D": quantiles(row[1] for row in rows),
                                   "D_after_allowance": quantiles(row[2] for row in rows),
                                   "shuffled_D": quantiles(row[4] for row in rows),
                                   "noncopy_shared": quantiles(row[5] for row in rows),
                                   "noncopy_D": quantiles(row[6] for row in rows),
                                   "D_per_2k": quantiles(row[1] / (2 * row[7]) for row in rows if len(row) > 7)}
                                  for rows in split]
    assert not any(row["violations"] for law in by_law.values() for label in
                   ("overlap", "offset0", "synthetic_gap") for row in law[label])
    write("practice", {"freeze_revision": revision, "complete": True, "decks": len(records),
                       "distinct_fragments": len(sources), "edge_order": edges,
                       "roundtrip_cells": sum(row["roundtrip_cells"] for row in records),
                       "columns": ["shared", "D", "D_after_allowance", "shuffled_shared", "shuffled_D",
                                   "noncopy_shared", "noncopy_D", "k", "full_chart_support", "move_budget"],
                       "record_count_by_law": by_law, "records": records})


def equality_runs(a, b):
    runs = []
    p = 0
    while p < min(len(a), len(b)):
        equal = a[p] == b[p]
        end = p + 1
        while end < min(len(a), len(b)) and (a[end] == b[end]) == equal:
            end += 1
        runs.append((p, end, equal))
        p = end
    return runs


def stage3(geometry, revision):
    eye_path = OUT / "gs1861_eye.json"
    practice = read(OUT / "gs1861_practice.json")
    assert practice["freeze_revision"] == revision and practice["complete"]
    assert practice["decks"] == 100
    for law in LAWS:
        table = practice["record_count_by_law"][law]
        assert table["decks"] == 20
        assert not any(r["violations"] for label in ("overlap", "offset0", "synthetic_gap") for r in table[label])
    if eye_path.exists():
        raise FileExistsError("Single Eye count is already complete")
    marker = WORK / "gs1861_eye_opened"
    with marker.open("x") as stream:
        stream.write(revision + "\n")
    packet = read(WORK / "gs1861_pinned_bodies.json")
    assert geometry["body"]["sha256"] == digest(packet)
    windows = geometry["windows"]
    maps = [row_maps(packet, w) for w in windows]
    prior = read(S3 / "REBUILT_CONTRACT.json")["selections"]["S3"]
    prior_pairs = {tuple(sorted(row["not_all"])) for row in prior["copy_flag_clauses"]
                   if len(row["not_all"]) == 2}
    comparisons = []
    for geom in geometry["pairs"]:
        a, b = geom["ids"]
        counts = compare(maps[a], maps[b])
        assert counts["shared"] == geom["shared"]
        k = geom["gap_k"]
        comparable = k is not None and k > 0
        comparisons.append({**geom, **counts,
                            "prior_1251_pair_conflict": (a, b) in prior_pairs,
                            "observed_support_floor_raw": counts["D"] if comparable else None,
                            "observed_support_floor_after_allowance": counts["D_after_allowance"] if comparable else None,
                            "excluded_laws": [law for law, width in LAWS.items()
                                              if comparable and counts["D_after_allowance"] > 2*k*width],
                            "raw_copy_conflict": not comparable and bool(counts["D"] or counts["inverse_disagreeing_arrows"]),
                            "conflict_after_allowance": not comparable and counts["D_after_allowance"] > 0})
    indexed = {tuple(row["ids"]): row for row in comparisons}
    leave_one = []
    for chain in geometry["chains"]:
        for removed in chain:
            remaining = [a for a in chain if a != removed]
            kept = list(zip(remaining, remaining[1:]))
            leave_one.append({"chain": chain, "omitted": removed, "kept_edges": kept,
                              "raw_conflicts": sum(indexed[edge]["raw_copy_conflict"] for edge in kept),
                              "robust_conflicts": sum(indexed[edge]["conflict_after_allowance"] for edge in kept),
                              "positive_gaps": sum(indexed[edge]["gap_k"] is not None and
                                                   indexed[edge]["gap_k"] > 0 for edge in kept)})
    offset0 = []
    for i, j, prefix in geometry["offset0_opening_pairs"]:
        runs = equality_runs(packet[i], packet[j])
        assert runs[0] == (0, prefix, True)
        later = [[s, e] for s, e, equal in runs[1:] if equal and e - s >= 3]
        if later:
            offset0.append({"pair": [SHORT_NAMES[i], SHORT_NAMES[j]], "first_fork": prefix,
                            "runs_ge3": later})
    assert equality_runs(packet[0], packet[1])[:5] == [
        (0, 24, True), (24, 28, False), (28, 32, True), (32, 36, False), (36, 49, True)]
    zero = offset_zero_windows()
    identity_maps = [row_maps(packet, row) for row in zero]
    zero_gaps = []
    for index, (a, b) in enumerate(zip(zero, zero[1:])):
        counts = compare(identity_maps[index], identity_maps[index + 1])
        assert counts["D"] == 0
        (start, end), _ = gap_blocks(a, b)
        zero_gaps.append({**counts, "k": end - start, "span": [start, end],
                          "later_glyphs": sorted(identity_maps[index + 1]),
                          "shared_glyphs": sorted(identity_maps[index].keys() & identity_maps[index + 1].keys()),
                          "raw_support_floor": 0, "support_floor_after_allowance": 0, "excluded_laws": []})
    write("eye", {"freeze_revision": revision, "practice_sha256": pin(OUT / "gs1861_practice.json")["sha256"],
                  "comparisons": comparisons, "leave_one_window_out": leave_one,
                  "E1_W1_offset0_gaps": zero_gaps, "all_offset0_reagreement_ge3": offset0,
                  "puzzle_passes": 1, "eye_key_fit": False})
    write("constraints", {
        "schema": "gs1861-v1", "coordinate_system": "zero-based body, header stripped, half-open",
        "move_model": "A fixed letter applies the same right action at any clock. Pre-move emission uses its fixed reader.",
        "eligible_for_unconditional_solver_use": False,
        "width_exclusions": [], "equal_net_move_relations": [],
        "guarded_copy_flag_conflicts": [
            {"not_all": row["ids"], "even_after_three_shared_source_drops": row["conflict_after_allowance"],
             "already_in_1251_not_all": row["prior_1251_pair_conflict"],
             "forward_witnesses": row["disagreeing_arrows"], "inverse_witnesses": row["inverse_disagreeing_arrows"]}
            for row in comparisons if row["raw_copy_conflict"]],
        "guarded_offset0_fixed_points": [
            {"pair": ["E1", "W1"], "gap": zero_gaps[0]["span"], "later_observed_glyphs": zero_gaps[0]["later_glyphs"],
             "requires": "Common reset and a literal later run [28,32). The shared prefix fixes the incoming chart.",
             "consequence": "The relative chart after the gap fixes these glyphs."},
            {"pair": ["E1", "W1"], "gap": zero_gaps[1]["span"], "shared_glyphs": zero_gaps[1]["shared_glyphs"],
             "requires": "Literal copies on both flanking runs.",
             "consequence": "The change in chart fixes the shared observed glyphs."}],
        "ids_and_source_contract": str(S3 / "REBUILT_CONTRACT.json"),
        "allowance": "Three drops of shared-source arrows, not three hidden-letter edits."
    })


if __name__ == "__main__":
    cli = argparse.ArgumentParser(__doc__)
    cli.add_argument("stage", choices=("stage0", "stage1", "stage2", "stage3", "closeout"))
    cli.add_argument("--freeze")
    args = cli.parse_args()
    START = read(OUT / "gs1861_start.json")
    DEADLINE = START["deadline_awake"]
    checkpoint(f"before_{args.stage}")
    if args.stage == "stage0":
        stage0()
    elif args.stage != "closeout":
        geometry = read(OUT / "gs1861_stage0.json")
        if args.stage == "stage1":
            stage1(geometry)
        else:
            assert args.freeze, "Supply the pushed freeze revision"
            freeze = require_freeze(args.freeze, geometry)
            if args.stage == "stage2":
                stage2(geometry, args.freeze, freeze)
            else:
                stage3(geometry, args.freeze)
    checkpoint(f"after_{args.stage}")
