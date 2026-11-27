"""Replay, freeze and grade the step 1948 Noita return-tie practice panels."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from time import process_time
from urllib.request import urlopen
from unittest.mock import patch

from cz1759_model import physical_windows, prefix_lengths
from el1774_model import Practice
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, write
from ls1748_data import encode
from nj1775_run import parse_body
from rx1946_panels import BOOK_IDS, LAWS, Panels, QS, digest, git, practice_key, roundtrip, seed
from se1944_practice import framing
from se1944_runtime import seed as seed1944

from rt1948_cells import BINS, FIELDS, RULES, banded, cells, lower_wilson, matches, window_clocks
from rt1948_cells import tests as cell_tests


OUT = ROOT / "results/returnties_1948_20261127"
WORK = OUT / "generated"
OLD = "results/recoveratlas_1946_20261127"
OLD_SOURCE = "results/sepeye_1944_20261127"
FREEZE = f"{OLD}/FREEZE.json"
REVISIONS = ("0a453f670", "c69d8766a")
N_PER_RECIPE_HALF = 48
REPLACED = 1
RECIPES = ("1944-P", "1946-T")
KINDS = ("related", "unrelated", "same_opening_replacement")
BOOK_TAGS = ("EN1", "EN2", "FI1", "FI2")


def checkpoint(label, **fields):
    start = read(OUT / "rt1948_START.json")
    elapsed = awake() - start["start_awake"]
    if not 0 <= elapsed < start["hard_awake_seconds"]:
        raise TimeoutError(f"Step 1948 awake limit reached at {elapsed:.3f}s")
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               process_cpu_seconds=round(process_time(), 3), **fields)
    write(OUT / f"rt1948_{label}.json", row)
    print(label, fields.get("status", ""), row["awake_seconds"], flush=True)
    return row


def check_time():
    start = read(OUT / "rt1948_START.json")
    if awake() >= start["start_awake"] + start["hard_awake_seconds"]:
        raise TimeoutError("Step 1948 awake limit reached")


def assert_pin(spec, data):
    assert (len(data), sha256(data).hexdigest()) == (spec["bytes"], spec["sha256"]), spec["path"]


def replay_atlas():
    sessions = []
    for rev in REVISIONS:
        frozen = git("show", f"{rev}:{FREEZE}")
        registry = json.loads(frozen)
        assert registry["version"] == "rx1946-v1"
        for spec in registry["inherited_input_pins"]:
            assert_pin(spec, (ROOT / spec["path"]).read_bytes())
        modules = {}
        for spec in registry["code"]:
            check_time()
            blob = git("show", f'{rev}:{spec["path"]}')
            assert_pin(spec, blob)
            path = WORK / f"rt1948_{rev}_{Path(spec['path']).name}"
            path.write_bytes(blob)
            modules[Path(spec["path"]).stem] = compile(blob, str(path), "exec")
            if rev == REVISIONS[-1]:
                assert_pin(spec, (ROOT / spec["path"]).read_bytes())
        report = {}
        for name in ("detector", "score"):
            namespace = {"__name__": f"rt1948_{name}_replay"}
            exec(modules[f"rx1946_{name}"], namespace)
            report[name] = namespace["tests"]()
        sessions.append(dict(revision=rev, registry_sha256=sha256(frozen).hexdigest(),
                             inherited_files=len(registry["inherited_input_pins"]),
                             code_files=len(registry["code"]), **report))
    expected = read(ROOT / OLD / "TOYS.json")
    assert sessions[-1]["detector"]["controls"] == expected["controls"]
    assert sessions[-1]["score"] == expected["score_tests"]
    return sessions


def verified_book(spec):
    raw_pin = spec["raw"]
    path = ROOT / raw_pin["path"]
    if not path.is_file():
        path = WORK / f'rt1948_pg{spec["id"]}.txt'
        if not path.is_file():
            with urlopen(spec["fetch_url"], timeout=30) as response:
                raw = response.read(raw_pin["bytes"] + 1)
            assert_pin(raw_pin, raw)
            path.write_bytes(raw)
    raw = path.read_bytes()
    assert_pin(raw_pin, raw)
    normalized = parse_body(raw.decode("utf-8-sig"))[1]
    assert len(normalized) == spec["normalized_chars"]
    assert sha256(normalized.encode()).hexdigest() == spec["normalized_sha256"]
    return normalized


class Sources:
    def __init__(self):
        registry = read(ROOT / FREEZE)
        self.frame, self.windows, geometry = framing()
        assert list(LAWS) == registry["laws"]
        assert self.frame["opening_pairs"] == registry["forks"]
        assert self.frame["planted_windows"] == registry["copy_windows"]
        assert geometry == registry["geometry"]
        books = read(ROOT / OLD_SOURCE / "SOURCES.json")["selected"]
        self.p_books = {tag: books[tag] for tag in BOOK_TAGS}
        self.t_books = {row["id"]: row for row in registry["books"]}
        normalized = {str(row["id"]): verified_book(row)
                      for row in (*self.p_books.values(), *self.t_books.values())}
        self.p = Practice(self.frame, normalized)
        with patch("rx1946_panels.books", lambda specs:
                   {str(row["id"]): normalized[str(row["id"])] for row in specs}):
            self.t = Panels()
        assert self.t.inputs == registry["books"]
        self.pairs = self.t.pairs
        self.related = {(i, j) for i, j, fork in self.pairs if fork >= 20}
        self.related.update((i, j) for i, s, j, t, width in self.windows)
        self.replacement_pairs = {pair for pair in self.related if REPLACED in pair}
        assert len(self.related) == 9 and len(self.replacement_pairs) == 2
        self.corpora = {book: self.middle(text) for book, text in normalized.items()}
        self.deepest = max(fork for i, j, fork in self.pairs if REPLACED in (i, j))

    @staticmethod
    def middle(text):
        tokens = encode(text, 27)
        return tokens[len(tokens) // 4:3 * len(tokens) // 4]

    def draw(self, spec):
        if spec["recipe"] == "1944-P":
            text, _ = self.p.source({"id": spec["book"]}, spec["source_seed"])
        else:
            text = self.t.source(int(spec["book"]), spec["q_eighths"], spec["source_seed"])
        assert prefix_lengths(text) == self.pairs
        return text

    def replacement(self, spec, text):
        corpus = self.corpora[spec["book"]]
        rng = Random(spec["replacement_seed"])
        original = text[REPLACED]
        # Preserve the common opening and the observed tree. The unrelated
        # book span supplies the fork letter as well as the remaining suffix.
        siblings = [j if i == REPLACED else i for i, j, fork in self.pairs
                    if REPLACED in (i, j) and fork == self.deepest]
        blocked = {text[sibling][self.deepest] for sibling in siblings}
        for attempt in range(256):
            start = rng.randrange(len(corpus) - len(original) + 1)
            new = original[:self.deepest] + list(corpus[start + self.deepest:start + len(original)])
            if new[self.deepest] not in blocked and new != original:
                changed = text.copy()
                changed[REPLACED] = new
                assert prefix_lengths(changed) == self.pairs
                return changed
        raise ValueError("Replacement source did not preserve the fork tree")

    def specs(self, half, count, recipes=RECIPES):
        for recipe in recipes:
            for index in range(count):
                label = f"rt1948/{half}/{recipe}/{index:03d}"
                book_index = index % 4
                spec = dict(recipe=recipe, index=index, label=label,
                            language="EN" if book_index < 2 else "FI",
                            source_seed=seed1944(f"text/{label}"),
                            bank_seed=seed1944(f"bank/{label}"),
                            replacement_seed=seed1944(f"replacement/{label}"),
                            move_seeds={law: seed1944(f"moves/{label}/{law}") for law in LAWS})
                if recipe == "1944-P":
                    spec.update(book=str(self.p_books[BOOK_TAGS[book_index]]["id"]), q_eighths=None)
                else:
                    spec.update(book=str(BOOK_IDS[book_index]),
                                q_eighths=QS[(index // 4 + book_index) % len(QS)])
                yield spec


def audit_native(audits):
    path = WORK / "rt1948_sim"
    subprocess.run(["clang++", "-std=c++20", "-O3", "scripts/ra1941_sim.cpp", "-o", str(path)],
                   check=True, cwd=ROOT, timeout=90)
    wire = [str(sum(len(text) for _, text, _, _ in audits))]
    expected = []
    for name, text, cipher, (reset, rows, readers) in audits:
        wire.extend(" ".join(map(str, row)) for plain in text
                    for row in (readers, reset, *rows, [len(plain)], plain))
        expected.extend(cipher)
    result = subprocess.run([str(path), "audit"], input="\n".join(wire) + "\n", text=True,
                            capture_output=True, check=True, cwd=ROOT, timeout=60)
    assert [list(map(int, row.split())) for row in result.stdout.splitlines()] == expected
    return len(expected)


def stage0():
    atlas_replays = replay_atlas()
    sources = Sources()
    fresh = list(sources.specs("intake", 1))
    fresh[1].update(book=str(BOOK_IDS[2]), language="FI")
    checkpoint("INTAKE_SEEDS", status="RECORDED_BEFORE_DRAW", specs=fresh)
    audits, archived_hashes = [], {}
    expected = read(ROOT / OLD / "STAGE0.json")["known_key_controls"]
    recipes = read(ROOT / OLD_SOURCE / "STAGE0.json")["deck_seeds"]
    for law in LAWS:
        if law.startswith("Shared2"):
            text = sources.t.source(BOOK_IDS[0], 2, seed("intake/source"))
            key = practice_key(law, seed("intake/bank"), seed(f"intake/{law}"))
        else:
            spec = next(row for row in recipes if row["label"] == f"{law}-00")
            book_id = sources.p_books["EN1"]["id"]
            text, _ = sources.p.source({"id": book_id}, spec["source_seed"])
            key = practice_key(law, spec["bank_seed"], spec["move_seed"])
        cipher = roundtrip(text, key)
        assert prefix_lengths(cipher) == sources.pairs
        assert digest(cipher) == expected[law]["cipher_sha256"]
        archived_hashes[law] = digest(cipher)
        audits.append((f"archived/{law}", text, cipher, key))
    fresh_hashes = defaultdict(list)
    for spec in fresh:
        text = sources.draw(spec)
        for law in LAWS:
            check_time()
            key = practice_key(law, spec["bank_seed"], spec["move_seeds"][law])
            cipher = roundtrip(text, key)
            assert prefix_lengths(cipher) == sources.pairs
            assert not physical_windows(dict(n=83, ciphertext=cipher),
                                        dict(q=key[0], T=key[1], plaintext=text), sources.windows)
            fresh_hashes[law].append(digest(cipher))
            audits.append((f'{spec["recipe"]}/{law}', text, cipher, key))
    native = audit_native(audits)
    checkpoint("STAGE0", status="PASS", exact_duplicate=False, eye_glyph_reads=0,
               ledger_checked=["notes/IDEAS.md", "data/research-map.json", "notes/EYE_FACTS.md"],
               facts_checked=[44, 109, 110, 111, 123, 124, 125, 126, 129, 130, 131, 132, 144, 146],
               earlier_return_work=[750, 758, 761, 1274, 1627, 1630, 1874, 1946],
               atlas_replays=atlas_replays, archived_cipher_hashes=archived_hashes,
               fresh_cipher_hashes=dict(fresh_hashes), full_roundtrips=len(audits),
               independent_native_message_checks=native, context_tests=cell_tests())


def protocol(sources):
    return dict(
        coordinate_system="Zero-based body clocks after removing the leading frame glyph.",
        practice_sources={"1944-P": sources.p_books, "1946-T": sources.t_books},
        template_rates_eighths=QS, recipes=RECIPES, configs=LAWS,
        shared2="Both pinned variants must pass separately. No averaging across dominance settings.",
        source_allocation="48 decks per recipe and configuration per half. Within each recipe "
                          "12 decks per book. At each index share text and the reader-bank draw across laws.",
        seeds="1944 SHA256 seed recipe with a new rt1948 namespace, disjoint halves and intake.",
        filters="No score, glyph-double, window-count or other deck filtering.",
        relation="Pairs sharing a depth-20/24 fork or directly linked by a planted 1944 copy window.",
        related_pairs=sorted(sources.related), unrelated_pairs=36 - len(sources.related),
        replaced_body=REPLACED, replacement_pairs=sorted(sources.replacement_pairs),
        replacement="Draw unrelated same-book prose independently, paste the 24-cell shared opening "
                    "back and require the original fork depths. Leave the other eight bodies and key alone. "
                    "For the replacement control, score the two originally related pairs it touches.",
        windows="1933-protocol detected windows, trim four at each end. Both same-clock cells must "
                "lie in the two trimmed arms of the same detected window for that pair.",
        fields=FIELDS, inclusive_bin_upper_edges=BINS, rules=RULES,
        run_lengths="Left and right count contiguous equal neighbors of the focal cell. "
                    "Gap is the whole different run just before its equal run. Prior equal is "
                    "the equal block before that gap, including the opening if it borders the gap.",
        precision=.99, wilson95_lower=.97, related_min_coverage=.05, control_max_acceptance=.01,
        denominator="Each rate uses all post-fork equal pair-cells of its own group. "
                    "Precision uses accepted cells; Wilson is the ordinary per-cell two-sided 95% lower end.",
        selection="Pick the passing development rule with fewest conditions, then largest worst "
                  "related coverage, then menu order. If none passes, freeze the closest by the "
                  "maximin normalized ratio to the five thresholds (two control arms), breaking "
                  "ties by fewest conditions, then best worst coverage, then menu order.",
        holdout="Generate and score only after rule and its digest are visible on origin/main. "
                "Score only the frozen rule. Descriptive context tables still record all cells.",
        raw_eye_reads_before_pass=0,
    )


def groups_for(sources, text, cipher, replacement=False):
    windows = window_clocks(cipher)
    for cell in cells(cipher, sources.pairs, windows):
        if replacement:
            if cell.pair not in sources.replacement_pairs:
                continue
            kind = KINDS[2]
        else:
            kind = KINDS[0] if cell.pair in sources.related else KINDS[1]
        i, j = cell.pair
        yield kind, cell, text[i][cell.clock] == text[j][cell.clock]


def sample(sources, specs, frozen_rule=None):
    tables, deck_checks = defaultdict(Counter), Counter()
    summaries = defaultdict(Counter)
    draw_hash = sha256()
    for spec in specs:
        check_time()
        text = sources.draw(spec)
        replacement = sources.replacement(spec, text)
        for law in LAWS:
            recipe = spec["recipe"]
            key = practice_key(law, spec["bank_seed"], spec["move_seeds"][law])
            draw_hash.update(digest([spec["label"], law, text, replacement, key]).encode())
            deck_checks[recipe, law] += 1
            for control, plain in enumerate((text, replacement)):
                cipher = roundtrip(plain, key)
                assert prefix_lengths(cipher) == sources.pairs
                by_deck = Counter()
                for kind, cell, agrees in groups_for(sources, plain, cipher, control):
                    context = banded(cell.context)
                    tables[recipe, law, kind][context, agrees] += 1
                    if frozen_rule is not None and matches(cell.context, frozen_rule):
                        by_deck[kind, agrees] += 1
                if frozen_rule is not None:
                    for kind in (KINDS[2:] if control else KINDS[:2]):
                        group = summaries[recipe, law, kind]
                        yes, no = by_deck[kind, True], by_deck[kind, False]
                        group.update(dict(accepted_decks=int(yes + no > 0), false_decks=int(no > 0),
                                          accepted_true=yes, accepted_false=no, decks=1))
    return tables, deck_checks, summaries, draw_hash.hexdigest()


def representative(bands):
    return tuple(0 if band == 0 else bounds[band - 1] + 1
                 for bounds, band in zip(BINS, bands, strict=True))


def rule_results(tables, rule, recipes=RECIPES):
    scores = {}
    accept = {bands: matches(representative(bands), rule)
              for group in tables.values() for bands, _ in group}
    for law in LAWS:
        scores[law] = {}
        for kind in KINDS:
            total = accepted = true = all_true = 0
            for recipe in recipes:
                for (bands, agrees), count in tables[recipe, law, kind].items():
                    total += count
                    all_true += count * agrees
                    if accept[bands]:
                        accepted += count
                        true += count * agrees
            scores[law][kind] = dict(equal_cells=total, all_true=all_true, accepted=accepted,
                                     accepted_true=true, precision=true / accepted if accepted else None,
                                     wilson95_lower=lower_wilson(true, accepted),
                                     acceptance=accepted / total if total else None)
    return scores


def gate(scores):
    failures = {}
    for law, arms in scores.items():
        positives = arms["related"]
        failed = [key for key, limit in (("precision", .99), ("wilson95_lower", .97),
                                        ("acceptance", .05))
                  if (positives[key] or 0) < limit]
        failed += [kind for kind in KINDS[1:] if arms[kind]["acceptance"] is None
                   or arms[kind]["acceptance"] > .01]
        if failed:
            failures[law] = failed
    return failures


def score_rule(stats):
    ratios = []
    for arms in stats.values():
        ratios.extend((arms["related"][key] or 0) / limit for key, limit in
                      (("precision", .99), ("wilson95_lower", .97), ("acceptance", .05)))
        for kind in KINDS[1:]:
            value = arms[kind]["acceptance"]
            ratios.append(0 if value is None else .01 / max(.01, value))
    return min(ratios)


def class_receipt(tables):
    return {"/".join(group): [[*bands, counts[bands, False], counts[bands, True]]
                              for bands in sorted({bands for bands, _ in counts})]
            for group, counts in sorted(tables.items())}


def train():
    assert read(OUT / "rt1948_STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    sources = Sources()
    seeds_path = OUT / "rt1948_SEEDS.json"
    seed_rows = {half: list(sources.specs(half, N_PER_RECIPE_HALF))
                 for half in ("development", "holdout")}
    for field in ("label", "source_seed", "bank_seed", "replacement_seed"):
        assert len({row[field] for rows in seed_rows.values() for row in rows}) == 4 * N_PER_RECIPE_HALF
    write(seeds_path, seed_rows)
    protocol_path = OUT / "rt1948_PROTOCOL.json"
    write(protocol_path, protocol(sources))
    tables, decks, _, stream = sample(sources, seed_rows["development"])
    trials = [rule_results(tables, rule) for rule in RULES]
    passing = [index for index, report in enumerate(trials) if not gate(report)]

    def coverage(index):
        return min(row["related"]["acceptance"] or 0 for row in trials[index].values())

    if passing:
        index = min(passing, key=lambda k: (len(RULES[k]), -coverage(k), k))
    else:
        index = min(range(len(RULES)), key=lambda k:
                    (-score_rule(trials[k]), len(RULES[k]), -coverage(k), k))

    checkpoint("DEVELOPMENT", status="RULE_SELECTED", development_passes=len(passing),
               decks={"/".join(group): n for group, n in sorted(decks.items())},
               opened_draw_stream_sha256=stream, selected_index=index, selected=trials[index],
               candidate_diagnostics=[dict(index=k, failures=gate(row),
                                          normalized_gate_score=score_rule(row))
                                      for k, row in enumerate(trials)],
               classes=class_receipt(tables))
    freeze = checkpoint("RULE", status="FROZEN_BEFORE_HOLDOUT", rule=RULES[index],
                        selection_index=index, training_gate_failures=gate(trials[index]),
                        seeds=pin(seeds_path), protocol=pin(protocol_path),
                        development=pin(OUT / "rt1948_DEVELOPMENT.json"),
                        scripts=[pin(ROOT / "scripts" / name)
                                 for name in ("rt1948_cells.py", "rt1948_run.py")])
    path = OUT / "rt1948_RULE.json"
    write(OUT / "rt1948_RULE_SHA256.json", pin(path))
    return freeze


def pushed_rule():
    rule_path = OUT / "rt1948_RULE.json"
    freeze = read(rule_path)
    pins = [read(OUT / "rt1948_RULE_SHA256.json"), freeze["seeds"], freeze["protocol"],
            freeze["development"], *freeze["scripts"]]
    for spec in pins:
        data = (ROOT / spec["path"]).read_bytes()
        assert_pin(spec, data)
        assert git("show", f'origin/main:{spec["path"]}') == data
    digest_path = OUT / "rt1948_RULE_SHA256.json"
    assert git("show", f"origin/main:{digest_path.relative_to(ROOT)}") == digest_path.read_bytes()
    revision = git("log", "-1", "--format=%H", "origin/main", "--",
                   rule_path.relative_to(ROOT)).decode().strip()
    assert revision
    return freeze, revision


def holdout():
    freeze, revision = pushed_rule()
    checkpoint("HOLDOUT_START", status="RUNNING", pushed_rule_revision=revision,
               rule_sha256=read(OUT / "rt1948_RULE_SHA256.json")["sha256"])
    sources = Sources()
    seeds = read(ROOT / freeze["seeds"]["path"])["holdout"]
    assert seeds == list(sources.specs("holdout", N_PER_RECIPE_HALF))
    rule = freeze["rule"]
    tables, decks, by_deck, stream = sample(sources, seeds, rule)
    scores = rule_results(tables, rule)
    split = {recipe: rule_results(tables, rule, (recipe,)) for recipe in RECIPES}
    for (recipe, law, kind), group in by_deck.items():
        row = split[recipe][law][kind]
        assert row["accepted_true"] == group["accepted_true"]
        assert row["accepted"] == group["accepted_true"] + group["accepted_false"]
    failures = gate(scores)
    checkpoint("HOLDOUT_CLASSES", status="MEASURED", classes=class_receipt(tables))
    checkpoint("STAGE1", status="GATE_FAILED" if failures else "PASS",
               rule=rule, rule_revision=revision, opened_draw_stream_sha256=stream,
               deck_counts={"/".join(group): n for group, n in sorted(decks.items())},
               scores=scores, by_recipe=split,
               by_deck={"/".join(group): dict(row) for group, row in sorted(by_deck.items())},
               gate_failures=failures, eye_glyph_reads=0)


if __name__ == "__main__":
    environment(WORK)
    {"intake": stage0, "train": train, "holdout": holdout}[sys.argv[1]]()
