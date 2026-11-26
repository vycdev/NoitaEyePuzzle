"""Freeze, practice, and score the public Noita counting-field hypotheses once."""
import argparse
from collections import Counter
from itertools import combinations
import json
from os.path import commonprefix
from pathlib import Path
from random import Random
from secrets import token_hex
from shutil import disk_usage
from sys import version_info

import numpy as np

from cf1856_run import DRAWS, Passages, counter_plan
from cf1856_score import CEILING, MAX_MODELS, max_scores, menu, oracles, tally, unique_rules
from cf1856_setup import NAMES, PAIRS, normalized, prefix_lengths
from cf1859_setup import (LIMIT, OLD, OUT, ROOT, START_UTC, WORK, checkpoint, cpu, digest,
                          git, pin, read, receipt, save, tick)
from cf1859_sources import natural_pool

BOOK_DRAWS = 240
NATURAL_PER_LANGUAGE = 500
ALPHA_DENOMINATOR = 80
LANGUAGES = ("en", "fi")
STRUCTURED_REFERENCE = WORK / "cf1859_topology_reference.jsonl"
NATURAL_REFERENCE = WORK / "cf1859_natural_reference.jsonl"
PILOT_PACKETS = WORK / "cf1859_pilot_packets.jsonl"
FROZEN_RECEIPTS = ("stage0", "source_audit", "sources", "protocol", "reference")
SCRIPTS = ("cf1859_setup.py", "cf1859_sources.py", "cf1859_run.py", "cf1859_drop.py")
BORROWED = ("cf1856_setup.py", "cf1856_score.py", "cf1856_run.py")


def seed(protocol, label):
    return int(digest(f"cf1859/{protocol['source_seed_nonce']}/{label}".encode()), 16)


def load_menu():
    frozen = read(OLD / "MENU.json")
    assert json.loads(json.dumps(menu())) == frozen["templates"]
    distinct = frozen["distinct_templates"]
    assert json.loads(json.dumps(unique_rules(menu()))) == distinct
    return ({name: [row for row in distinct if row["id"].startswith(name + "/")]
             for name in MAX_MODELS}, {row["id"]: row for row in frozen["templates"]})


def historical_hashes():
    pins = {row["path"]: row for row in receipt("stage0")["old_generated"]}
    paths = [OLD / "generated" / name for name in
             ("cf1856_reference.jsonl", "cf1856_pilot_packets.jsonl",
              "cf1856_superseded_source_preflight/cf1856_reference.jsonl")]
    hashes = set()
    for i, path in enumerate(paths):
        assert pin(path) == pins[str(path.relative_to(ROOT))]
        for line in path.read_text().splitlines():
            hashes.update(sha for _, sha in json.loads(line)["source_draws"])
        if i == 1:
            assert len(hashes) == 4160
    return hashes


class TopologyPassages(Passages):
    """Use the unchanged 1856 passage and plant law on different editions and draws."""

    def __init__(self, protocol, sources, forks, older):
        self.protocol = protocol
        self.forks = forks
        self.used = set(older)
        self.books = {}
        for language, roles in sources.items():
            self.books[language] = []
            for book in roles["topology"]:
                path = ROOT / book["raw"]["path"]
                assert pin(path) == book["raw"]
                text = normalized(path.read_bytes())
                assert digest(text.encode()) == book["normalized_sha256"]
                low, high = len(text) // 4, 3 * len(text) // 4
                starts = [i for i in range(low, high - 160) if text[i - 1] == " "]
                self.books[language].append((book["id"], text, starts))


def selectors(protocol):
    rng = np.random.Generator(np.random.PCG64(seed(protocol, "permutation-indices")))
    row = np.broadcast_to(np.arange(9, dtype=np.int8), (DRAWS, 9))
    arrays = (rng.permuted(row, axis=1), rng.permuted(row, axis=1))
    assert all(np.array_equal(np.sort(array, axis=1), row) for array in arrays)
    return arrays


def natural_packet(language, block, label, rule=None):
    book, units = block
    indices, native = zip(*units, strict=True)
    assert list(indices) == list(range(indices[0], indices[0] + 9))
    prefix = commonprefix(native)
    if rule is None:
        passages = native
    else:
        tokens = rule["words"]
        if rule["id"].startswith("C/digits/"):
            digits = str.maketrans("abcdefghij", "0123456789")
            tokens = [token.translate(digits) for token in tokens]
        passages = tuple(prefix + token + " " + row[len(prefix):]
                         for token, row in zip(tokens, native, strict=True))
    tree = prefix_lengths(passages)
    assert tree == tuple(len(commonprefix((passages[i], passages[j]))) for i, j in PAIRS)
    if rule is not None:
        assert tree == tuple(len(prefix) + depth for depth in rule["pair_lcp"])
    return dict(label=label, language=language, book=book, paragraph_blocks=indices,
                source_openings=[digest(row.encode()) for row in native],
                body_hashes=[digest(row.encode()) for row in passages],
                lengths=list(map(len, passages)), frames=[0] * 9, pair_lcp=tree,
                planted_rule=rule["id"] if rule else None,
                inserted_at=len(prefix) if rule else None)


def tree_shape(tree):
    """Represent a labeled rooted tree by its proper, nonsingleton clusters."""
    pair_depth = {(i, j): depth for (i, j), depth in zip(PAIRS, tree, strict=True)}
    clusters = set()
    for depth in set(tree):
        for i in range(9):
            group = tuple(j for j in range(9)
                          if i == j or pair_depth[min(i, j), max(i, j)] >= depth)
            if 1 < len(group) < 9:
                clusters.add(group)
    return tuple(sorted(clusters))


def best(rules, packet):
    return tally(rules, packet["lengths"], packet["frames"], packet["pair_lcp"])[0]


def line(record):
    return json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"


def build_reference(protocol, rules, options, frame, sources, previous, *, bounded=True):
    builder = TopologyPassages(protocol, sources, frame["forks"], previous)
    for i in range(BOOK_DRAWS):
        if bounded:
            tick()
        packet = builder.packet("book", i, options)
        yield "topology", dict(packet, scores={kind: best(rules[kind], packet)["score"] for kind in "ABD"})
    pools = natural_pool(sources, lambda name: seed(protocol, name), previous)
    for language in LANGUAGES:
        assert len(pools[language]) >= NATURAL_PER_LANGUAGE + 15, (language, len(pools[language]))
        for i, block in enumerate(pools[language][:NATURAL_PER_LANGUAGE]):
            if bounded:
                tick()
            packet = natural_packet(language, block, f"natural/{language}/{i}")
            yield "natural", dict(packet, scores={"C": best(rules["C"], packet)["score"]})


def class_checks(rules, options):
    result = oracles(unique_rules(menu()))
    topology = prefix_lengths(["q" * (1 + i) + "x" for i in range(9)])
    frame = [13, 18, 21, 35, 27, 32, 47, 40, 53]
    base = dict(lengths=[80 + n for n in frame], frames=frame, pair_lcp=topology)
    for kind, rule_id, packet in (
        ("A", "A/interleaved", dict(base, lengths=[93 + 4 * i for i in range(9)])),
        ("B", "B/frame", base),
        ("B", "B/fork", dict(base, lengths=[102 + n for n in range(1, 9)] + [110])),
        ("D", "D/frame/13", dict(base, lengths=[91 + n % 13 for n in frame])),
        ("D", "D/index/7/interleaved/0", dict(base, lengths=[98 + n % 7 for n in range(9)])),
    ):
        row = next(r for r in tally(rules[kind], packet["lengths"], frame, topology)
                   if rule_id in (r["id"], *r["aliases"]))
        assert row["score"] == 36 and best(rules[kind], packet)["score"] == 36, row
    # Also check literal digit placement on an independent block of natural starts.
    block = (0, tuple((i, f"same {chr(97 + i)} longer") for i in range(9)))
    rule = options["C/digits/east-first/3/1/2"]
    digit = natural_packet("en", block, "toy", rule)
    assert digit["inserted_at"] == 5 and best(rules["C"], digit)["score"] == 36
    from cf1859_drop import reduced_rules
    lengths = np.arange(90, 117, 3, dtype=np.int32)[None, :]
    frames = np.array(frame, dtype=np.int32)[None, :]
    for drop in range(9):
        assert reduced_rules("A", rules["A"], lengths, frames, topology, drop)["A/interleaved"][0] == 36
        assert reduced_rules("C", rules["C"], None, None, digit["pair_lcp"], drop)[rule["id"]] == 28
    return dict(result, manual_padding=2, manual_modulo=2, literal_digit_tree=1, reduced_score_checks=18)


def freeze():
    start = cpu()
    free = disk_usage(ROOT).free
    checkpoint("stage1_freeze_start", free_bytes=free)
    assert free >= 6 * 2**30 and receipt("stage0")["status"] == "BLINDNESS_CONFIRMED"
    assert not STRUCTURED_REFERENCE.exists() and not NATURAL_REFERENCE.exists()
    assert not PILOT_PACKETS.exists()
    rules, options = load_menu()
    older = read(OLD / "PROTOCOL.json")
    protocol = dict(
        step=1859, start_utc=START_UTC, hard_awake_seconds=LIMIT, workers=1,
        runtime=dict(python=".".join(map(str, version_info[:3])), numpy=np.__version__),
        source_seed_nonce=token_hex(24),
        seed=("SHA-256 cf1859/<nonce>/<label> as unsigned integer for natural-book ordering and "
              "permutations; unchanged cf1856 seed namespace with the new nonce for imposed-tree packets."),
        inputs=[pin(path) for path in (
            OLD / "MENU.json", OLD / "PROTOCOL.json", OLD / "STAGE0.json",
            *(ROOT / "scripts" / name for name in (*SCRIPTS, *BORROWED)),
            *(OUT / f"cf1859_{name}.json" for name in ("stage0", "source_audit", "sources")),
        )],
        class_menu_counts={kind: len(group) for kind, group in rules.items()},
        statistic=older["statistic"] | {"max": "Unchanged deterministic maximum and best rule, within each class."},
        permutation=older["permutation"] | {"law": "Independently permute lengths and frames as in "
                                        "1856, keep this packet's tree fixed and maximize within its class.",
                                           "applies_to": list("ABD")},
        topology_reference=older["book_null"] | {"applies_to": list("ABD"),
                     "law_addendum": "Use fresh, audit-cleared editions and exclude all recorded step 1856 fragments, including the superseded preflight replay."},
        natural_reference=dict(applies_to=["C"], draws=2 * NATURAL_PER_LANGUAGE,
            law="Use consecutive nonoverlapping groups of nine blank-line paragraph openings within "
                "section runs from one audited Gutenberg work. Keep original ordering, topologies, "
                "and depths. Trim 3% of blocks at each end, split at recognized chapter/section "
                "headings and ornament-only blocks, lowercase and collapse normalized letter/digit "
                "runs to single spaces, then keep opening characters up to 160. Apply no tree or score filter.",
            schedule="Shuffle groups independently per book with frozen seeds and round-robin across books. "
                     "Take the first 500 per language. The following 15 are held for practice. "
                     "Use disjoint volumes for the imposed-tree arm.",
            scope="Empirical rank in this finite mix of books and editorial paragraph units. "
                  "Groups can share a book; they are not independent draws of books or authors."),
        pilot=older["pilot"] | dict(
            schedule="10 plants per class, alternating 5 English and 5 Finnish. Each class has "
                     "its own 20 unplanted packets, 10 per language. For A/B/D, use the 1856 plant "
                     "laws and clean packets with the imposed topology and fresh fragment draws.",
            C="Use the unchanged C schedule and digit widths. Add literal digit/word blocks just "
              "after the siblings' natural all-nine common prefix, including prefix depth zero. "
              "Preserve the source content in each passage. C controls are unedited natural siblings.",
            unplanted_law="A/B/D use the book-null generator with class-specific labels; C uses its "
                          "natural sibling pool. C plants use positions 500–504 per language and clean "
                          "uses positions 505–514, zero-based.",
        ),
        tail=dict(formula="(1 + count reference class maxima >= observed) / (1 + draws)",
            alpha=1 / ALPHA_DENOMINATOR, correction="Four-class Bonferroni at .05.",
            applies={"ABD": "Both permutation and imposed-tree book tail <= .0125",
                     "C": "Natural book tail alone <= .0125"},
            floors=dict(permutation=1 / (DRAWS + 1), topology=1 / (BOOK_DRAWS + 1),
                        natural=1 / (2 * NATURAL_PER_LANGUAGE + 1)),
            gate="Pass independently with at least 8/10 plant flags and at most 1/20 clean flags."),
        eye=("Score each passed class once using only the published step 1856 summary arrays. "
             "No ciphertext or reader inputs, key inference, or fitting to the Eye data. "
             "A frozen score evaluates its preset nuisance parameters by definition."),
        downstream=dict(revision=git("rev-parse", "5abe84da8^{commit}").decode().strip(),
                        use="Proposed positions for the frozen sites-supplied W4 puzzle reader."),
        flags=("For a flag, drop each message in turn, retaining original ordinals and frame "
               "labels. Recompute fork counts or pair scores on retained pairs. Rescore the "
               "winning rule with its usual within-rule parameter fitting, and compare with "
               "the whole same-class reference maximum under that deletion. Report literal "
               "crib spans only to the extent specified by the rule, with aliases and mismatches. "
               "A/D may only constrain lengths or residues; B counts do not determine glyph names."),
    )
    assert all(value < protocol["tail"]["alpha"] for value in protocol["tail"]["floors"].values())
    assert list(protocol["pilot"]["C_schedule"]) == counter_plan()
    save("protocol", protocol)
    controls = class_checks(rules, options)
    frame = read(OLD / "STAGE0.json")
    sources = receipt("sources")["books"]
    historical = historical_hashes()
    counts = {kind: [0] * (CEILING + 1) for kind in rules}
    shapes, depth_profiles, root_depths = set(), set(), Counter()
    natural_flat_trees = 0
    seen = set()
    with STRUCTURED_REFERENCE.open("x") as structured, NATURAL_REFERENCE.open("x") as natural:
        streams = {"topology": structured, "natural": natural}
        for role, row in build_reference(protocol, rules, options, frame, sources, historical):
            for kind, score in row["scores"].items():
                counts[kind][score] += 1
            if role == "natural":
                tree = row["pair_lcp"]
                shapes.add(tree_shape(tree))
                natural_flat_trees += len(set(tree)) == 1
                depth_profiles.add(tuple(tree))
                root_depths[min(tree)] += 1
                for block in row["paragraph_blocks"]:
                    location = (row["book"], block)
                    assert location not in seen
                    seen.add(location)
            streams[role].write(line(row))
    assert len(shapes) > 1 and len(depth_profiles) > 1 and len(seen) == 18 * NATURAL_PER_LANGUAGE
    assert all(sum(counts[kind]) == BOOK_DRAWS for kind in "ABD")
    assert sum(counts["C"]) == NATURAL_PER_LANGUAGE * 2
    save("reference", dict(
        status="FROZEN_BEFORE_PRACTICE", files=[pin(STRUCTURED_REFERENCE), pin(NATURAL_REFERENCE)],
        n={kind: sum(bins) for kind, bins in counts.items()}, score_histograms=counts,
        permutation_draws=DRAWS, selector_sha256=[digest(arr.tobytes()) for arr in selectors(protocol)],
        natural_labeled_split_signatures=len(shapes), natural_depth_vectors=len(depth_profiles),
        natural_root_depths=root_depths, natural_flat_trees=natural_flat_trees,
        hand_and_replay_controls=controls,
        old_fragments_excluded=len(historical), eye_scores=0, pilot_packets_generated=0,
        regeneration="Run scripts/cf1859_run.py replay with the frozen source files and protocol.",
    ))
    checkpoint("stage1_local_frozen", histograms={kind: sum(bins) for kind, bins in counts.items()},
               cpu_seconds=round(cpu() - start, 3))


def verify_frozen(revision):
    git("merge-base", "--is-ancestor", revision, "refs/remotes/origin/main")
    for path in [*(ROOT / "scripts" / n for n in SCRIPTS),
                 *(OUT / f"cf1859_{n}.json" for n in FROZEN_RECEIPTS)]:
        assert git("show", f"{revision}:{path.relative_to(ROOT)}") == path.read_bytes(), path
    protocol = receipt("protocol")
    assert all(pin(ROOT / p["path"]) == p for p in protocol["inputs"])
    reference = receipt("reference")
    assert reference["files"] == [pin(STRUCTURED_REFERENCE), pin(NATURAL_REFERENCE)]
    draws = selectors(protocol)
    assert reference["selector_sha256"] == [digest(arr.tobytes()) for arr in draws]
    return protocol, reference["score_histograms"], draws


def published(revision):
    start = cpu()
    verify_frozen(revision)
    remote = git("rev-parse", "refs/remotes/origin/main").decode().strip()
    save("publication", dict(frozen_commit=revision, verified_origin_main=remote,
                             eye_scores=0, pilot_packets_generated=0))
    checkpoint("stage1_complete", published_freeze=revision, verified_origin_main=remote,
               cpu_seconds=round(cpu() - start, 3))


def replay_reference(protocol, rules, options, sources, earlier, *, bounded=True):
    histograms = {kind: [0] * (CEILING + 1) for kind in rules}
    frame = read(OLD / "STAGE0.json")
    counts = Counter()
    with STRUCTURED_REFERENCE.open() as structured, NATURAL_REFERENCE.open() as natural:
        streams = {"topology": structured, "natural": natural}
        for role, row in build_reference(protocol, rules, options, frame, sources, earlier,
                                         bounded=bounded):
            assert streams[role].readline() == line(row), (role, row["label"])
            counts[role] += 1
            for kind, score in row["scores"].items():
                histograms[kind][score] += 1
        assert all(not stream.readline() for stream in streams.values())
    assert histograms == receipt("reference")["score_histograms"]
    return dict(counts)


def tail(hits, draws):
    return dict(at_least=int(hits), draws=draws, p=(int(hits) + 1) / (draws + 1),
                flag=ALPHA_DENOMINATOR * (hits + 1) <= draws + 1)


def evaluate(kind, group, packet, draws, histogram):
    table = tally(group, packet["lengths"], packet["frames"], packet["pair_lcp"])
    top = table[0]
    score = top["score"]
    tails = {"book": tail(sum(histogram[score:]), sum(histogram))}
    if kind != "C":
        lengths, frames = (np.array(packet[key], dtype=np.int16) for key in ("lengths", "frames"))
        perfect = score == CEILING
        null = max_scores(group, lengths[draws[0]], frames[draws[1]], packet["pair_lcp"],
                          ceiling_only=perfect)
        exceedances = int(null.sum()) if perfect else int(np.count_nonzero(null >= score))
        tails["permutation"] = tail(exceedances, DRAWS)
    result = dict(label=packet["label"], language=packet.get("language"), raw_score=score, best=top,
                  tied_rules=[row for row in table if row["score"] == score], tails=tails,
                  flag=all(cell["flag"] for cell in tails.values()))
    if packet["planted_rule"]:
        plant = next(r for r in table if packet["planted_rule"] in (r["id"], *r["aliases"]))
        assert plant["score"] == score == CEILING
        result.update(planted_rule=packet["planted_rule"], planted_witness=plant["witness"])
    return result


def pilot(revision):
    start = cpu()
    checkpoint("stage2_start", published_freeze=revision)
    assert receipt("publication")["frozen_commit"] == revision
    protocol, histograms, draws = verify_frozen(revision)
    assert not PILOT_PACKETS.exists() and not (OUT / "cf1859_pilot.json").exists()
    rules, options = load_menu()
    sources = receipt("sources")["books"]
    earlier = historical_hashes()
    replays = replay_reference(protocol, rules, options, sources, earlier)
    frame = read(OLD / "STAGE0.json")
    builder = TopologyPassages(protocol, sources, frame["forks"], earlier)
    for row in STRUCTURED_REFERENCE.read_text().splitlines():
        builder.used.update(sha for _, sha in json.loads(row)["source_draws"])
    structured_before = len(builder.used)
    pools = natural_pool(sources, lambda name: seed(protocol, name), earlier)
    counts, decisions = {}, {}
    with PILOT_PACKETS.open("x") as stream:
        for kind in MAX_MODELS:
            rows = []
            for n, count in ((10, "plant"), (20, "clean")):
                for i in range(n):
                    tick()
                    if kind == "C":
                        language = LANGUAGES[i % 2]
                        offset = NATURAL_PER_LANGUAGE + i // 2 + (0 if count == "plant" else 5)
                        rule = options[protocol["pilot"]["C_schedule"][i]] if count == "plant" else None
                        packet = natural_packet(language, pools[language][offset], f"C/{count}/{i}", rule)
                    else:
                        packet = builder.packet(kind if count == "plant" else f"clean-{kind}", i, options)
                    stream.write(line(dict(packet, class_id=kind, cohort=count)))
                    scored = evaluate(kind, rules[kind], packet, draws, histograms[kind])
                    # The separate replay file keeps source locations and exact packet arrays.
                    rows.append(dict(scored, cohort=count))
            plant = sum(r["flag"] for r in rows if r["cohort"] == "plant")
            clean = sum(r["flag"] for r in rows if r["cohort"] == "clean")
            counts[kind] = dict(plant_flags=plant, plants=10, clean_flags=clean, negatives=20,
                                pass_gate=plant >= 8 and clean <= 1)
            decisions[kind] = rows
            print(kind, counts[kind], flush=True)
    passed = [kind for kind, row in counts.items() if row["pass_gate"]]
    save("pilot", dict(freeze_commit=revision, counts=counts, passed_classes=passed, decisions=decisions,
                       packets=pin(PILOT_PACKETS), reference_replays=replays,
                       structural_pilot_source_fragments=len(builder.used) - structured_before,
                       eye_scores=0))
    checkpoint("stage2_complete", results=counts, passed_classes=passed,
               cpu_seconds=round(cpu() - start, 3))


def eye(revision):
    start = cpu()
    checkpoint("stage3_start", published_freeze=revision)
    pilot_result = receipt("pilot")
    assert pilot_result["freeze_commit"] == revision
    assert pin(PILOT_PACKETS) == pilot_result["packets"]
    assert not (OUT / "cf1859_stage3.json").exists()
    passed = pilot_result["passed_classes"]
    if not passed:
        save("stage3", dict(status="NO_POWERED_CLASSES", eye_evaluations=0, eye_scores=0,
                            rows={}, flags={}, readable_eye_text=False))
        checkpoint("stage3_complete", scored=[], flags=[], cpu_seconds=round(cpu() - start, 3))
        return
    _, histograms, draws = verify_frozen(revision)
    rules, options = load_menu()
    with (WORK / "cf1859_eye_started").open("x") as lock:
        lock.write(revision + "\n")
    public = read(OLD / "STAGE0.json")
    assert tuple(public["names"]) == NAMES
    assert tuple((i, j) for i, j, _ in public["pair_lcp"]) == tuple(combinations(range(9), 2))
    packet = dict(label="Eye", lengths=public["lengths"], frames=public["frames"],
                  pair_lcp=[depth for _, _, depth in public["pair_lcp"]], planted_rule=None)
    rows, flags = {}, {}
    for kind in passed:
        tick()
        rows[kind] = evaluate(kind, rules[kind], packet, draws, histograms[kind])
        if rows[kind]["flag"]:
            from cf1859_drop import flag_details
            path = NATURAL_REFERENCE if kind == "C" else STRUCTURED_REFERENCE
            reference = [json.loads(row) for row in path.read_text().splitlines()]
            flags[kind] = flag_details(kind, rules[kind], options, packet, rows[kind], draws, reference)
    save("stage3", dict(status="SCORED_ONCE", eye_evaluations=1, eye_scores=len(rows), rows=rows, flags=flags,
                        readable_eye_text=False, unpowered=[k for k in MAX_MODELS if k not in passed],
                        pilot=pin(OUT / "cf1859_pilot.json")))
    checkpoint("stage3_complete", scored=passed, flags=list(flags), cpu_seconds=round(cpu() - start, 3))


def closeout(revision):
    start = cpu()
    checkpoint("closeout_start")
    protocol, _, _ = verify_frozen(revision)
    pilot_result = receipt("pilot")
    assert pin(PILOT_PACKETS) == pilot_result["packets"]
    scored = receipt("stage3")
    assert set(scored["rows"]) == set(pilot_result["passed_classes"])
    assert scored["eye_scores"] == len(scored["rows"])
    assert scored["eye_evaluations"] == bool(scored["rows"])
    with PILOT_PACKETS.open() as stream:
        packet_count = sum(1 for _ in stream)
    assert packet_count == 120
    fitted = 0
    for group in [*pilot_result["decisions"].values(), list(scored["rows"].values())]:
        for row in group:
            assert all(cell == tail(cell["at_least"], cell["draws"])
                       for cell in row["tails"].values())
            assert row["flag"] == all(cell["flag"] for cell in row["tails"].values())
            fitted += 1
    for kind, rows in pilot_result["decisions"].items():
        plant = sum(r["flag"] for r in rows if r["cohort"] == "plant")
        clean = sum(r["flag"] for r in rows if r["cohort"] == "clean")
        assert pilot_result["counts"][kind] == dict(plant_flags=plant, plants=10, clean_flags=clean,
                                                  negatives=20, pass_gate=plant >= 8 and clean <= 1)
    assert all(pin(ROOT / old["path"]) == old for old in receipt("stage0")["old_receipts"])
    assert all(pin(ROOT / old["path"]) == old for old in receipt("stage0")["old_generated"])
    generated = [pin(path) for path in sorted(WORK.glob("cf1859_*")) if path.is_file()]
    size = sum(row["bytes"] for row in generated)
    assert size < 2**30
    checkpoint("closeout_verified", completed_awake_seconds=round(tick(), 3),
               cpu_seconds=round(cpu() - start, 3))
    log = [json.loads(row) for row in (OUT / "cf1859_clock.jsonl").read_text().splitlines()]
    save("closeout", dict(freeze_commit=revision, start_utc=protocol["start_utc"],
                          hard_awake_seconds=LIMIT, measured_awake_seconds=log[-1]["awake_seconds"],
                          cpu_seconds=round(sum(row.get("cpu_seconds", 0) for row in log), 3),
                          cpu_scope="Instrumented Python and waited children, including all metadata "
                                    "audits. Excludes interactive tools and Git publication commands.",
                          tail_arithmetic_replayed=fitted, pilot_packets=packet_count,
                          owned_bulk_bytes=size, owned_bulk_files=generated,
                          retention="Small, ignored source editions and provenance/passage replays, "
                                    "retained for exact reconstruction.",
                          stage3=scored["status"], scored_classes=list(scored["rows"]),
                          flagged_classes=list(scored["flags"]),
                          readable_eye_text=scored["readable_eye_text"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("freeze", "published", "pilot", "eye", "replay", "closeout"))
    parser.add_argument("--revision")
    args = parser.parse_args()
    if args.stage == "freeze":
        freeze()
    elif args.stage in ("published", "pilot", "eye", "closeout"):
        if not args.revision:
            parser.error("--revision must identify the published freeze")
        {"published": published, "pilot": pilot, "eye": eye, "closeout": closeout}[args.stage](args.revision)
    else:
        print(replay_reference(receipt("protocol"), *load_menu(), receipt("sources")["books"],
                               historical_hashes(), bounded=False))
