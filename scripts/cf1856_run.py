"""Freeze and run the counting-field screen on synthetic Noita-style passages."""
import argparse
from collections import Counter
import json
from random import Random
import re
from secrets import token_hex
from shutil import disk_usage
from subprocess import run
from time import process_time

import numpy as np

from cf1856_setup import (
    CANDIDATES, LIMIT, OUT, OWN_SCRIPTS, PAIRS, REL, ROOT, START_AWAKE, START_UTC, WORK,
    checkpoint, digest, git, normalized, pin, prefix_lengths, read, save, tick,
)
from cf1856_score import CEILING, MAX_MODELS, ORDERS, leaf_depths, max_scores, menu, oracles, tally, unique_rules

DRAWS = 99_999
BOOK_DRAWS = 240
PILOT_NEGATIVES = 20
SUPPORTED_ALPHABET = "abcdefghijklmnopqrstuvwxyzäöå "
MODULUS_PILOT = (2, 3, 4, 5, 6, 7, 8, 9, 12, 13)
FREEZE_FILES = ("PROTOCOL.json", "MENU.json", "STAGE0.json", "STAGE1.json",
                "SOURCES.json", "SOURCE_AUDIT.json")


def sources():
    checkpoint("stage1_sources_start")
    audit = read(REL / "SOURCE_AUDIT.json")
    assert audit["excluded_lane_paths"] > 0
    sources = {}
    failures = {}
    for language, candidates in CANDIDATES.items():
        sources[language] = []
        for number, title in candidates:
            if len(sources[language]) == 2:
                break
            if audit["hits"][str(number)] or str(number) in audit["prior_source_rejections"]:
                continue
            tick()
            source = WORK / f"cf1856_pg{number}.txt"
            digits = "/".join(str(number)[:-1])
            base = f"https://mirrors.xmission.com/gutenberg/{digits}/{number}/{number}"
            for extension in ("-0.txt", ".txt"):
                url = base + extension
                result = run(["curl", "-q", "--fail", "--silent", "--show-error", "--location",
                              "--max-time", "30", "--output", str(source), url],
                             cwd=ROOT, timeout=35)
                if result.returncode == 0:
                    break
            else:
                failures[number] = f"download exit {result.returncode}"
                continue
            try:
                raw = source.read_bytes()
                body = normalized(raw)
                assert len(body) >= 90_000
                header = raw[:4096].decode("utf-8-sig", errors="replace")
                found = re.search(r"(?im)^Language:\s*(\w+)", header)
                assert not found or found[1].lower() == {"en": "english", "fi": "finnish"}[language]
            except (AssertionError, UnicodeDecodeError):
                failures[number] = "UTF-8 body markers or minimum size failed"
                continue
            sources[language].append(dict(id=number, title=title, url=url, raw=pin(source),
                                          normalized_chars=len(body),
                                          normalized_sha256=digest(body.encode())))
        assert len(sources[language]) == 2, (language, failures, audit["hits"])
    assert len({book["normalized_sha256"] for group in sources.values() for book in group}) == 4
    assert len({book["title"] for group in sources.values() for book in group}) == 4
    save("SOURCES.json", dict(books=sources, failed_candidates=failures))
    checkpoint("stage1_sources_complete", books={k: [row["id"] for row in v] for k, v in sources.items()})


def freeze():
    assert not (OUT / "PROTOCOL.json").exists()
    start = process_time()
    checkpoint("stage1_freeze_start", free_bytes=disk_usage(ROOT).free)
    rules = menu()
    distinct = unique_rules(rules)
    validation = oracles(distinct)
    save("MENU.json", dict(templates=rules, distinct_templates=distinct, validation=validation))
    save("PROTOCOL.json", dict(
        step=1856, start_utc=START_UTC, start_awake=START_AWAKE, hard_awake_seconds=LIMIT, workers=1,
        source_seed_nonce=token_hex(32),
        seed_derivation="SHA-256 of cf1856/<nonce>/<label>, interpreted as unsigned big-endian integer.",
        pins=[pin(path) for path in (*OWN_SCRIPTS, *(REL / name for name in
              ("MENU.json", "STAGE0.json", "SOURCES.json", "SOURCE_AUDIT.json")))],
        menu_counts=dict(nominal=Counter(row["id"][0] for row in rules),
                         distinct=Counter(row["id"][0] for row in distinct)),
        statistic={
            "max": "One integer maximum T of all distinct rule scores, on the 0–36 scale. "
                   "Stable menu order breaks ties for the best and runner-up, with all ties retained.",
            "A": "Fit integer intercept and step by minimizing maximum absolute residual e. "
                 "E/W separate means two independent lines, with the larger e scored. "
                 "Goodness is floor(36 / max(1,e)). Zero residual is exact.",
            "B": "Fit one integer intercept for length minus the last shared-body depth "
                 "(the largest pair LCP involving that leaf), or for length minus the raw first glyph. "
                 "Goodness is floor(36 / (1+e)) for maximum residual e. "
                 "Ordinal header counts duplicate A with unit step.",
            "C": "Number of the 36 pairwise LCPs that agree at the best single nonnegative shared prefix. "
                 "Digit blocks have distinct first letters, represented as repeats of a distinct "
                 "abstract letter per digit. Minimal fixed width and external shared prefix absorb "
                 "longer leading-zero padding. Literal word spelling uses the listed alphabet.",
            "D": "Four times the number of exact congruences in nine bodies, m=2..13. "
                 "Indices start at zero or one and use all three natural layouts. "
                 "Frame target means the raw frame glyph reduced modulo m.",
        },
        permutation=dict(draws=DRAWS, seed_label="permutation-indices",
                         law="Independently assign the observed length vector and frame vector "
                         "to the nine messages without replacement, keeping all 36 pair LCPs fixed. "
                         "Use the same independently generated selector matrices across packets. "
                         "Refit the whole menu on each assignment. In practice use each packet's own marginals.",
                         invariant="C depends only on the fixed tree. A C plant with T=36 must have "
                         "T=36 on all permutations and permutation tail 1."),
        book_null=dict(draws=BOOK_DRAWS, languages=["en", "fi"], books_per_language=2,
                       schedule="Alternate language; rotate the two books within each language. "
                       "Use label book/{i} and no pilot packets in this bank.",
                       law="Keep the labeled Eye splits. Draw shared root depth uniformly 1..4 and "
                       "each internal edge length independently uniformly 1..14. Copy a parent's "
                       "opening through its fork depth; refresh each child with a new excerpt and "
                       "enforce a distinct next character, as in the 1842/1845 source builder. "
                       "Cut each final normalized passage uniformly at a word boundary from 85 to "
                       "150 characters. Sample nine distinct frame labels uniformly from 0..82.",
                       scope="Conditional on labeled branching topology and prose sources. "
                       "The fork depths are free under the book null so the counter statistic "
                       "does not simply repeat the actual Eye depths during calibration."),
        pilot=dict(n_each=10, unplanted=PILOT_NEGATIVES,
                   schedule="Language alternates by within-class index. Book flips every other "
                            "occurrence of that language. Labels A/0 ... D/9 and clean/0 ... clean/19.",
                   A="Rotate all three order layouts; integer step +/-2..5, centered at 110..124. "
                     "First three exact and the next seven add independent uniform -1/0/+1 residuals.",
                   B="Alternate raw-frame and leaf-fork counts by pairs; add one baseline "
                     "and clip prose to the exact total.",
                   C="Cover each language's cardinals and ordinals plus both digit orders, two "
                     "starts and widths 1/2/3. Use a shared book opening of 1..12 characters and "
                     "the canonical number at the front of each fresh body.",
                   C_schedule=counter_plan(),
                   D="Vary modulus over 2–9, 12 and 13. Alternate raw-frame and index targets "
                     "by pairs. Clip initially natural lengths to the nearest in-range congruence, "
                     "breaking ties toward a shorter body.",
                   D_moduli=MODULUS_PILOT,
                   unplanted_law="Book-null generator with independent seeds and distinct source draws."),
        tail=dict(formula="(1 + number of reference maxima >= T) / (1 + draws) for each null.",
                  both_at_most="1/20", planted_witness="Exact ceiling for the planted rule by construction.",
                  gate="At least 8/10 flags per surviving class and at most 1/20 fresh unplanted flags. "
                       "A flag requires both family-wise tails <= .05. Any gate miss closes the one Eye score."),
        limits="No fitting of a puzzle key and no inference from body glyph values. "
               "The nine lengths and frame labels and the full opening tree were already exposed.",
    ))
    checkpoint("stage1_freeze_local", validation=validation, nominal=len(rules), distinct=len(distinct),
               cpu_seconds=round(process_time() - start, 3))


def counter_plan():
    return [
        "C/en-cardinal/interleaved/1", "C/fi-cardinal/east-first/0",
        "C/en-ordinal/east-first/0", "C/fi-ordinal/interleaved/1",
        "C/digits/interleaved/2/0/1", "C/digits/east-first/3/1/2",
        "C/en-cardinal/east-first/0", "C/fi-ordinal/east-first/0",
        "C/digits/east-first/5/0/3", "C/digits/interleaved/8/1/3",
    ]


def seeded(protocol, label):
    return int(digest(f"cf1856/{protocol['source_seed_nonce']}/{label}".encode()), 16)


def load():
    protocol = read(REL / "PROTOCOL.json")
    assert all(pin(record["path"]) == record for record in protocol["pins"])
    rules = read(REL / "MENU.json")
    return protocol, rules["distinct_templates"], {row["id"]: row for row in rules["templates"]}


class Passages:
    def __init__(self, protocol, forks):
        self.protocol = protocol
        self.forks = forks
        self.used = set()
        self.books = {}
        for lang, group in read(REL / "SOURCES.json")["books"].items():
            self.books[lang] = []
            for book in group:
                raw_pin = book["raw"]
                assert raw_pin == pin(raw_pin["path"])
                text = normalized((ROOT / raw_pin["path"]).read_bytes())
                assert digest(text.encode()) == book["normalized_sha256"]
                start, end = len(text) // 4, 3 * len(text) // 4
                starts = [i for i in range(start, end - 160) if text[i - 1] == " "]
                self.books[lang].append((book["id"], text, starts))

    def packet(self, kind, index, options):
        label = f"{kind}/{index}"
        rng = Random(seeded(self.protocol, label))
        lang = ("en", "fi")[index % 2]
        book, source, starts = self.books[lang][index // 2 % 2]
        draws = []
        frame = rng.sample(range(83), 9)

        def fresh():
            for _ in range(400):
                offset = rng.choice(starts)
                fragment = source[offset:offset + 160]
                identity = digest(fragment.encode())
                if identity not in self.used:
                    self.used.add(identity)
                    draws.append([offset, identity])
                    return fragment
            raise RuntimeError(f"Unable to draw a fresh public fragment for {label}")

        predicted_rule = None
        if kind == "C":
            planned = self.protocol["pilot"]["C_schedule"][index]
            rule = options[planned]
            shared = fresh()[:rng.randint(1, 12)]
            rows = [shared + word + " " + fresh() for word in rule["words"]]
            assumed = tuple(len(shared) + d for d in rule["pair_lcp"])
            predicted_rule = planned
        else:
            rows = [fresh()] * 9
            assigned_depths = {}
            assumed = [None] * len(PAIRS)
            for _, children in self.forks:
                node = frozenset(i for child in children for i in child)
                ancestors = [previous for previous in assigned_depths if node < previous]
                depth = (assigned_depths[min(ancestors, key=len)] + rng.randint(1, 14)
                         if ancestors else rng.randint(1, 4))
                assigned_depths[node] = depth
                prefix = rows[children[0][0]][:depth]
                used_letters = set()
                child_id = {}
                for child_no, child in enumerate(children):
                    suffix = fresh()[depth:]
                    letter = suffix[0]
                    if letter in used_letters:
                        letter = rng.choice([x for x in SUPPORTED_ALPHABET if x not in used_letters])
                    used_letters.add(letter)
                    for i in child:
                        rows[i] = prefix + letter + suffix[1:]
                        child_id[i] = child_no
                for match, (i, j) in enumerate(PAIRS):
                    if i in node and j in node and child_id[i] != child_id[j]:
                        assert assumed[match] is None
                        assumed[match] = depth
            assert None not in assumed
            assumed = tuple(assumed)
        query = [rng.choice([n for n in range(85, 151) if row[n] == " "]) for row in rows]
        if kind == "A":
            order = tuple(ORDERS)[index % len(ORDERS)]
            predicted_rule = f"A/{order}"
            for group in ORDERS[order]:
                slope = rng.choice((-5, -4, -3, -2, 2, 3, 4, 5))
                intercept = rng.randint(110, 124) - (len(group) - 1) * slope // 2
                for i, j in enumerate(group):
                    query[j] = intercept + slope * i + (0 if index < 3 else rng.randint(-1, 1))
        elif kind == "B":
            if (index // 2) % 2:
                predicted_rule = "B/frame"
                frame = rng.sample(range(8, 54), 9)
                intercept = rng.randint(80, 96)
                count = frame
            else:
                predicted_rule = "B/fork"
                intercept = rng.randint(84, 104)
                count = leaf_depths(assumed).tolist()
            query = [intercept + x for x in count]
        elif kind == "D":
            mod = self.protocol["pilot"]["D_moduli"][index]
            if (index // 2) % 2:
                predicted_rule = f"D/frame/{mod}"
                targets = [value % mod for value in frame]
            else:
                order = tuple(ORDERS)[index % len(ORDERS)]
                predicted_rule = f"D/index/{mod}/{order}/{index % 2}"
                targets = options[predicted_rule]["residues"]
            query = [min(range(85 + (target - 85) % mod, 151, mod), key=lambda n: (abs(n - ask), n))
                     for ask, target in zip(query, targets, strict=True)]
        bodies = [row[:n] for row, n in zip(rows, query, strict=True)]
        lengths, tree = list(map(len, bodies)), prefix_lengths(bodies)
        assert lengths == query and all(85 <= n <= 150 for n in lengths) and tree == assumed
        # Independent pair-depth replay by direct equality of the exact prefix and first fork.
        assert all(bodies[i][:d] == bodies[j][:d] and bodies[i][d] != bodies[j][d]
                   for (i, j), d in zip(PAIRS, tree, strict=True))
        payload = dict(label=label, book=book, language=lang, source_draws=draws,
                       body_hashes=[digest(row.encode()) for row in bodies], lengths=lengths,
                       frames=frame, pair_lcp=tree, planted_rule=predicted_rule)
        return payload


def perm_indices(protocol):
    rng = np.random.Generator(np.random.PCG64(seeded(protocol, "permutation-indices")))
    row = np.broadcast_to(np.arange(9, dtype=np.int8), (DRAWS, 9))
    return rng.permuted(row, axis=1), rng.permuted(row, axis=1)


def snapshot(protocol, frame, rules, options):
    path = WORK / "cf1856_reference.jsonl"
    assert not path.exists()
    builder = Passages(protocol, frame["forks"])
    counts = [0] * (CEILING + 1)
    with path.open("x") as stream:
        for i in range(BOOK_DRAWS):
            tick()
            packet = builder.packet("book", i, options)
            top = tally(rules, packet["lengths"], packet["frames"], packet["pair_lcp"])[0]
            counts[top["score"]] += 1
            stream.write(json.dumps(dict(**packet, maximum=top["score"])) + "\n")
    return counts, pin(path), len(builder.used)


def bank():
    start = process_time()
    checkpoint("stage1_reference_start")
    assert not (OUT / "STAGE1.json").exists()
    protocol, rules, options = load()
    frame = read(REL / "STAGE0.json")
    counts, records, unique_fragments = snapshot(protocol, frame, rules, options)
    selectors = perm_indices(protocol)
    target = np.broadcast_to(np.arange(9, dtype=np.int8), (DRAWS, 9))
    assert all(np.array_equal(np.sort(index, axis=1), target) for index in selectors)
    save("STAGE1.json", dict(
        status="FROZEN_REFERENCES_BEFORE_PILOT", eye_score_opened=False,
        book_draws=sum(counts), book_max_histogram=counts, book_receipt=records,
        distinct_book_fragments=unique_fragments, permutation_draws=DRAWS,
        selector_sha256=[digest(index.tobytes()) for index in selectors],
        selector_note="Frozen index draws only. Applying them to the actual Eye data is gated.",
    ))
    checkpoint("stage1_complete", book_draws=sum(counts), permutation_draws=DRAWS,
               cpu_seconds=round(process_time() - start, 3))


def verify_remote(revision):
    git("merge-base", "--is-ancestor", revision, "refs/remotes/origin/main")
    for path in (*OWN_SCRIPTS, *(str(REL / name) for name in FREEZE_FILES)):
        assert git("show", f"{revision}:{path}") == (ROOT / path).read_bytes(), path


def book_builder(protocol):
    frame = read(REL / "STAGE0.json")
    reference = read(REL / "STAGE1.json")
    data = ROOT / reference["book_receipt"]["path"]
    assert pin(data) == reference["book_receipt"]
    builder = Passages(protocol, frame["forks"])
    with data.open() as stream:
        for line in stream:
            row = json.loads(line)
            builder.used.update(d for _, d in row["source_draws"])
    assert len(builder.used) == reference["distinct_book_fragments"]
    selectors = perm_indices(protocol)
    assert [digest(index.tobytes()) for index in selectors] == reference["selector_sha256"]
    return builder, selectors, reference["book_max_histogram"]


def evaluate(rules, selectors, histogram, packet, official=False):
    length, frames = (np.array(packet[name], dtype=np.int16) for name in ("lengths", "frames"))
    tree = packet["pair_lcp"]
    table = tally(rules, length, frames, tree)
    score = table[0]["score"]
    perfect = score == CEILING
    null = max_scores(rules, length[selectors[0]], frames[selectors[1]], tree, ceiling_only=perfect)
    hits = int(null.sum()) if perfect else int(np.count_nonzero(null >= score))
    books = sum(histogram[score:])
    # Integer cross multiplication preserves inclusive discrete tail equality at .05.
    perm_pass = 20 * (hits + 1) <= DRAWS + 1
    books_pass = 20 * (books + 1) <= BOOK_DRAWS + 1
    result = dict(label=packet["label"], language=packet.get("language"), maximum=score,
                  best=table[0], runner_up=table[1],
                  tests=dict(permutation=dict(at_least=hits, draws=DRAWS,
                                              p=(hits + 1) / (DRAWS + 1), flag=perm_pass),
                             books=dict(at_least=books, draws=BOOK_DRAWS,
                                        p=(books + 1) / (BOOK_DRAWS + 1), flag=books_pass)),
                  flag=perm_pass and books_pass)
    if packet["planted_rule"] is not None:
        plant = next(row for row in table if packet["planted_rule"] in (row["id"], *row["aliases"]))
        assert plant["score"] == score == CEILING
        result["planted_rule"] = packet["planted_rule"]
        result["planted_witness"] = plant["witness"]
    if official:
        result["all_rules"] = table
    return result


def pilot(revision):
    start = process_time()
    checkpoint("stage2_start", freeze=revision)
    verify_remote(revision)
    assert not (OUT / "PILOT.json").exists()
    protocol, rules, options = load()
    builder, selectors, histogram = book_builder(protocol)
    records, summaries = [], {}
    counts = [(kind, 10) for kind in MAX_MODELS] + [("clean", PILOT_NEGATIVES)]
    path = WORK / "cf1856_pilot_packets.jsonl"
    with path.open("x") as stream:
        for kind, total in counts:
            results = []
            for i in range(total):
                tick()
                packet = builder.packet(kind, i, options)
                stream.write(json.dumps(packet) + "\n")
                result = evaluate(rules, selectors, histogram, packet)
                records.append(result)
                results.append(result)
            flags = sum(row["flag"] for row in results)
            cutoff = flags <= 1 if kind == "clean" else flags >= 8
            summaries[kind] = dict(flags=flags, count=total, bar_pass=cutoff,
                                    permutation_flags=sum(row["tests"]["permutation"]["flag"] for row in results),
                                    book_flags=sum(row["tests"]["books"]["flag"] for row in results))
            print(kind, summaries[kind], flush=True)
    gate = all(row["bar_pass"] for row in summaries.values())
    save("PILOT.json", dict(status="PASS" if gate else "STOP_PILOT", freeze_commit=revision,
                            pilot_counts=summaries, records=records, eye_score_opened=False,
                            packet_receipt=pin(path), distinct_total_fragments=len(builder.used)))
    checkpoint("stage2_complete", gate=gate, cpu_seconds=round(process_time() - start, 3))


def eye(revision):
    start = process_time()
    checkpoint("stage3_gate_checked")
    result = read(REL / "PILOT.json")
    if result["status"] != "PASS":
        save("STAGE3.json", dict(status="CLOSED_BY_PILOT", eye_score_opened=False,
                                 pilot=pin(REL / "PILOT.json")))
        checkpoint("stage3_closed", reason="frozen pilot missed bar",
                   cpu_seconds=round(process_time() - start, 3))
        return
    verify_remote(revision)
    assert result["freeze_commit"] == revision
    with (WORK / "cf1856_eye_started").open("x") as marker:
        marker.write(revision + "\n")
    protocol, rules, _ = load()
    _, selectors, histogram = book_builder(protocol)
    frame = read(REL / "STAGE0.json")
    packet = dict(label="Eye", lengths=frame["lengths"], frames=frame["frames"],
                  pair_lcp=[d for _, _, d in frame["pair_lcp"]], planted_rule=None)
    score = evaluate(rules, selectors, histogram, packet, official=True)
    save("STAGE3.json", dict(status="SCORED_ONCE", eye_score_opened=True, result=score))
    checkpoint("stage3_complete", flag=score["flag"], cpu_seconds=round(process_time() - start, 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("sources", "freeze", "bank", "pilot", "eye"))
    parser.add_argument("--revision")
    args = parser.parse_args()
    if args.stage in ("pilot", "eye"):
        assert args.revision
        {"pilot": pilot, "eye": eye}[args.stage](args.revision)
    else:
        {"sources": sources, "freeze": freeze, "bank": bank}[args.stage]()
