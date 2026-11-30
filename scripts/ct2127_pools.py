"""Draw fresh practice sheets and screen reproducible fork-preserving edits."""

from collections import Counter
from itertools import combinations, pairwise
import json
from random import Random
import re
import select
import subprocess
from unittest.mock import patch
from urllib.request import urlopen

import cd2089_run as generator
from cd2089_banks import GEOMETRY, tree_ok
from ct2127_common import (LANE1, OUT, ROOT, SEED, SIZES, WORK, archived_crib, canonical,
                           awake, check, checkpoint, opened_dev, packet, pin, pinned, read, setup, stage, write)
from ct2127_range import CAPPED, PARENT, REFUTED, WarmWorker
from dr2012_model import LENGTHS, legal, replay, support
from wc2048_sheets import Lexicon, draw_source
from wl2011_cases import source_parts

BOOKS = {"EN-A": (74103, "EN"), "EN-B": (71615, "EN"), "FI-A": (77285, "FI"), "FI-B": (76237, "FI")}
QUOTAS = {"break": 22, "merge": 22, "split": 22, "recolour": 28, "two": 54, "bank": 2}
SPACE = 26
PATTERN_ALPHABET = "abcdefghijklmnopqrstuvwxyz "


def search_history():
    paths = ["scripts/*.py", "notes/*.md", "data/reference_texts/*", "results/*/*BOOK*.json",
             "results/*/PILOT_PLAN.json", "results/*/*PROTOCOL.json", "results/*/P[0-9][0-9]_FREEZE.json",
             ":!notes/pending/*", ":!scripts/ct2127_*", ":!results/*_2123_*/*",
             ":!results/*_2126_*/*", ":!results/*_2127_*/*"]
    numbers = "|".join(str(book) for book, _ in BOOKS.values())
    expression = rf'pg({numbers})([^0-9]|$)|"(id|number)": ({numbers})([^0-9]|$)|/ebooks/({numbers})([^0-9]|$)'
    git = subprocess.run(["git", "grep", "-l", "-E", expression, "HEAD", "--", *paths], cwd=ROOT,
                         capture_output=True, text=True)
    assert git.returncode in (0, 1)
    assert not git.stdout, git.stdout
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    return dict(revision=revision, paths=paths, matches=[])


def book_download(book, lang, deadline):
    target = WORK / "books" / f"pg{book}.txt"
    target.parent.mkdir(parents=True, exist_ok=True)
    mirror = "/".join(str(book)[:-1])
    urls = [f"https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt",
            f"https://mirrors.xmission.com/gutenberg/{mirror}/{book}/{book}-0.txt",
            f"https://gutenberg.pglaf.org/{mirror}/{book}/{book}-0.txt"]
    errors = []
    for url in urls:
        check(deadline)
        try:
            with urlopen(url, timeout=12) as response:
                data = response.read(2_000_001)
            text = data.decode("utf-8-sig")
            if not 30_000 <= len(data) <= 2_000_000 or not re.search(
                    r"\*\*\* START OF (THE|THIS) PROJECT GUTENBERG EBOOK", text):
                raise ValueError("unexpected public-book format")
        except (OSError, ValueError) as error:
            errors.append(f"{url} ({error})")
            continue
        target.write_text(text, encoding="utf-8")
        return dict(id=book, language=lang, lex_limit=12 if lang == "EN" else 16, url=url,
                    catalog=f"https://www.gutenberg.org/ebooks/{book}", file=pin(target))
    raise RuntimeError("; ".join(errors))


def no_repeat_lexicon(book):
    """Keep the existing lexical solver and restrict its word choices."""
    lexical = Lexicon(pinned(book["file"]), book["lex_limit"])
    for length, words in lexical.words.items():
        kept = [word for word in words if all(a != b for a, b in pairwise(word))]
        lexical.words[length] = kept
        tables = [[bytearray((len(kept) + 7) // 8) for _ in range(SPACE)] for _ in range(length)]
        for index, word in enumerate(kept):
            for position, a in enumerate(word):
                tables[position][a][index // 8] |= 1 << (index % 8)
        lexical.indices[length] = [[int.from_bytes(bits, "little") for bits in row] for row in tables]
        lexical.word_ids[length] = {word: index for index, word in enumerate(kept)}
    return lexical


def adjacent(rows):
    return {(i, t) for i, row in enumerate(rows) for t, (a, b) in enumerate(pairwise(row)) if a == b}


def make_sheets(geometry, deadline):
    sources = search_history()
    books = {label: book_download(*spec, deadline) for label, spec in BOOKS.items()}
    # Keep the published lengths and opening forks. Body-copy windows are
    # outside this benchmark's conditioning.
    layout = dict(geometry, windows=[])
    parts = source_parts(layout)
    for label, book in books.items():
        check(deadline)
        size = Random(f"{SEED}/{label}/width").choice(SIZES)
        lex_limit = book["lex_limit"]
        lexical = no_repeat_lexicon(book)
        plain, provenance = draw_source(layout, lexical, parts, SEED, label, lex_limit, lambda: check(deadline))
        assert not adjacent(plain) and tree_ok(plain, geometry)
        with patch.object(generator, "check", lambda: check(deadline)):
            key, glyphs, draws = generator.draw_cipher(plain, SEED, label, size)
        control = generator.shuffle(glyphs, SEED, f"{label}/tree-shuffle", geometry)
        assert all(a[:30] == b[:30] and Counter(a) == Counter(b) for a, b in zip(glyphs, control, strict=True))
        assert not adjacent(glyphs) and not adjacent(control) and tree_ok(glyphs, geometry)
        assert legal(key) and support(key) == size and replay(key, plain, glyphs) == LENGTHS
        write(OUT / f"SHEET-{label}.json", dict(book=book, provenance=provenance, move_draws=draws,
                                               plaintext=plain, key=key, size=size, ciphertext=glyphs,
                                               shuffle=control))
    return sources, books


def edit_options(values, neighbors, edit):
    letters = sorted(set(values) - {SPACE})
    counts = Counter(values)
    if edit == "break":
        for a, b in neighbors:
            if (values[a] == SPACE) != (values[b] == SPACE):
                yield a, b
    elif edit == "merge":
        yield from combinations(letters, 2)
    elif edit == "split":
        fresh = next((a for a in range(SPACE) if a not in counts), None)
        if fresh is not None:
            for i, old in enumerate(values):
                if old != SPACE and counts[old] > 1:
                    yield i, fresh
    elif edit == "recolour":
        for i, old in enumerate(values):
            if old != SPACE:
                for new in letters:
                    if new != old:
                        yield i, new
    else:
        raise ValueError(edit)


def apply(values, edit, a, b):
    if edit == "break":
        changed = values.copy()
        changed[a], changed[b] = values[b], values[a]
        return changed
    if edit == "merge":
        return [a if value == b else value for value in values]
    changed = values.copy()
    changed[a] = b
    return changed


def encoded(rows):
    return ["".join(PATTERN_ALPHABET[a] for a in row) for row in rows]


def decoded(rows):
    return [[PATTERN_ALPHABET.index(a) for a in row] for row in rows]


def pool(label, truth, geometry, bank):
    rng = Random(f"{SEED}/{label}/near-misses")
    layout = dict(geometry, lengths=[30] * 9, windows=[])
    groups, flags, _ = source_parts(layout)
    paths = [[flags[i, t] - 1 for t in range(30)] for i in range(9)]
    neighbors = sorted({tuple(sorted((a, b))) for line in paths for a, b in pairwise(line)})
    values = [truth[g[0][0]][g[0][1]] for g in groups]
    assert all([values[g] for g in path] == row for path, row in zip(paths, truth, strict=True))
    seen = {tuple(encoded(canonical(truth)[0]))}
    inherited_doubles = adjacent(truth)
    rows = []
    singles = ("break", "merge", "split", "recolour")

    def record(edit, pattern, operations):
        if not tree_ok(pattern, geometry) or adjacent(pattern) - inherited_doubles:
            return False
        key = tuple(encoded(canonical(pattern)[0]))
        if key in seen:
            return False
        seen.add(key)
        rows.append(dict(id=f"{len(rows):03}", edit=edit, pattern=key, operations=operations))
        return True

    def edited(edit, changed, operations):
        return record(edit, [[changed[g] for g in path] for path in paths], operations)

    for edit in singles:
        options = list(edit_options(values, neighbors, edit))
        rng.shuffle(options)
        kept = 0
        for a, b in options:
            kept += edited(edit, apply(values, edit, a, b), [[edit, a, b]])
            if kept == QUOTAS[edit]:
                break
    kept = 0
    single_patterns = one_edit_patterns(values, neighbors, paths, singles)
    for _ in range(8_000):
        first, second = rng.choices(singles, k=2)
        options = list(edit_options(values, neighbors, first))
        if not options:
            continue
        a, b = rng.choice(options)
        one = apply(values, first, a, b)
        options = list(edit_options(one, neighbors, second))
        if not options:
            continue
        c, d = rng.choice(options)
        changed = apply(one, second, c, d)
        pattern = [[changed[g] for g in path] for path in paths]
        changed_key = tuple(encoded(canonical(pattern)[0]))
        if changed_key in single_patterns:
            continue
        kept += edited("two", changed, [[first, a, b], [second, c, d]])
        if kept == QUOTAS["two"]:
            break
    # Unmodified random bank cribs are a separate sanity arm. The recorded
    # bank allows plaintext doubles, so the edit constraint applies only above.
    for index in rng.sample(range(len(bank)), len(bank)):
        row = bank[index]
        key = tuple(encoded(row["pattern"]))
        if key in seen:
            continue
        rows.append(dict(id=f"{len(rows):03}", edit="bank", pattern=key,
                         operations=dict(bank_index=index, bank=row["bank"], bank_id=row["id"])))
        seen.add(key)
        if sum(row["edit"] == "bank" for row in rows) == QUOTAS["bank"]:
            break
    return rows


def one_edit_patterns(values, neighbors, paths, singles):
    result = set()
    for edit in singles:
        for a, b in edit_options(values, neighbors, edit):
            changed = apply(values, edit, a, b)
            rows = [[changed[g] for g in path] for path in paths]
            result.add(tuple(encoded(canonical(rows)[0])))
    return result


def bank_inputs():
    sampler = read(PARENT / "SAMPLER.json")
    path = pinned(sampler["archive_arrays"], LANE1)
    bank = read(path)
    assert len(bank) == sampler["pool"] == sampler["eligible"] == 8240
    return bank, pin(path)


def screen(jobs, deadline):
    from collections import deque

    pending = deque(jobs)
    with WarmWorker(deadline) as first, WarmWorker(deadline) as second:
        workers = (first, second)
        for worker in workers:
            worker.launch()
        active = {}
        while pending or active:
            for worker in workers:
                if worker not in active and pending:
                    info, case = pending.popleft()
                    if worker.child is None:
                        worker.launch()
                    worker.send(case)
                    active[worker] = info
            timeout = min(.25, max(0, deadline - awake()))
            ready, _, _ = select.select([worker.child.stdout for worker in active], [], [], timeout)
            check(deadline)
            for worker, info in list(active.items()):
                if worker.child.stdout in ready:
                    yield dict(info, **worker.finish(worker.child.stdout.readline()))
                    del active[worker]


def plan_jobs(by_sheet, pool_rows, completed, wave):
    """Use a balanced initial sample and only expand sheets short of survivors."""
    jobs = {}
    for label, (glyphs, truth) in by_sheet.items():
        seen = {row["id"] for row in completed[label]}
        surviving = sum(row["edit"] not in ("truth", "bank") and row["status"] != REFUTED
                        for row in completed[label])
        if wave and surviving >= (10 if label in ("EN3", "FI1") else 8):
            continue
        if "truth" not in seen:
            jobs[label, "truth"] = [(dict(sheet=label, id="truth", edit="truth"), packet(glyphs, truth))]
        for edit in QUOTAS:
            if edit == "bank" and wave:
                continue
            menu = [row for row in pool_rows[label] if row["edit"] == edit and row["id"] not in seen]
            rng = Random(f"{SEED}/balanced/{label}/{edit}")
            rng.shuffle(menu)
            already = sum(row["edit"] == edit for row in completed[label])
            limit = 1 if wave else max(0, (2 if edit == "bank" else 3) - already)
            jobs[label, edit] = [
                (dict(sheet=label, id=row["id"], edit=edit), packet(glyphs, decoded(row["pattern"])))
                for row in menu[:limit]]
    # Put truths and bank controls first, then rotate through all edit types
    # and all sheets in each pass so a hard clock cannot starve one cohort.
    return [items[i] for i in range(3)
            for edit in ("truth", "bank", "break", "merge", "split", "recolour", "two")
            for label in by_sheet if i < len(items := jobs.get((label, edit), []))]


def main():
    previous = read(OUT / "STAGE1_START.json")
    if previous:
        deadline = previous["deadline_awake"]
        checkpoint("STAGE1_BALANCED_START", status="RUNNING", deadline_awake=deadline, free_bytes=check(deadline),
                   base_per_edit=3, bank_per_sheet=2, extra_waves_at_most=4,
                   reason="Full-depth calls on initial draws reached roughly 30 CPU seconds. "
                          "Retain all finished calls and balance remaining work across sheets and edits.")
    else:
        deadline = stage("STAGE1", 2400)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    geometry = read(GEOMETRY)
    if all((OUT / f"SHEET-{label}.json").exists() for label in BOOKS):
        sources = search_history()
        books = {label: read(OUT / f"SHEET-{label}.json")["book"] for label in BOOKS}
        for book in books.values():
            pinned(book["file"])
    else:
        sources, books = make_sheets(geometry, deadline)
    bank, archive = bank_inputs()
    by_sheet = {label: (case["ciphertext"], archived_crib(witness))
                for label, case, witness, _, _ in opened_dev()}
    for label in BOOKS:
        row = read(OUT / f"SHEET-{label}.json")
        by_sheet[label] = row["ciphertext"], [body[:30] for body in row["plaintext"]]
    pool_rows = {}
    for label, (_, truth) in by_sheet.items():
        path = OUT / f"POOL-{label}.json"
        if not path.exists():
            write(path, pool(label, truth, geometry, bank))
        pool_rows[label] = read(path)
    all_rows = {name: [] for name in by_sheet}
    journal = WORK / "range-journal.jsonl"
    if journal.exists():
        for line in journal.read_text().splitlines():
            row = json.loads(line)
            all_rows[row["sheet"]].append(row)
    assert all(len({r["id"] for r in rows}) == len(rows) for rows in all_rows.values())
    status = "PASS"
    planned = 0
    try:
        with journal.open("a") as stream:
            for wave in range(5):
                jobs = plan_jobs(by_sheet, pool_rows, all_rows, wave)
                if not jobs:
                    break
                planned += len(jobs)
                for row in screen(jobs, deadline):
                    stream.write(json.dumps(row, separators=(",", ":")) + "\n")
                    stream.flush()
                    all_rows[row["sheet"]].append(row)
                    if row["edit"] == "truth":
                        assert row["status"] != REFUTED, row
    except TimeoutError:
        status = "AWAKE_LIMIT"
    finally:
        for label, results in all_rows.items():
            write(OUT / f"RANGE-{label}.json", sorted(results, key=lambda row: row["id"]))
    summary = {}
    for label, results in all_rows.items():
        counts = {}
        for edit in QUOTAS:
            arm = [r for r in results if r["edit"] == edit]
            counts[edit] = dict(generated=sum(r["edit"] == edit for r in pool_rows[label]),
                                tested=len(arm), survivors=sum(r["status"] != REFUTED for r in arm),
                                capped=sum(r["status"] == CAPPED for r in arm))
        survivors = sum(r["status"] != REFUTED and r["edit"] in QUOTAS and r["edit"] != "bank" for r in results)
        summary[label] = dict(per_edit=counts, near_miss_survivors=survivors, nearly_sufficient=survivors < 5,
                              truth=next((r for r in results if r["edit"] == "truth"), None),
                              total_cpu_s=sum(r["cpu_s"] for r in results))
    # The proof pilot can use all completed, balanced survivors even if the
    # clock interrupts an optional expansion wave.
    balanced = all(entry["truth"] and all(count["tested"] >= min(count["generated"], 2 if edit == "bank" else 3)
                   for edit, count in entry["per_edit"].items()) for entry in summary.values())
    checkpoint("STAGE1", status="PASS" if balanced else status, books=books, source_admission=sources,
               bank_archive=archive, fork_geometry=pin(GEOMETRY), quotas=QUOTAS, cohorts=summary,
               sampled_pools=True, range_stop=status, additionally_scheduled=planned)


if __name__ == "__main__":
    setup()
    try:
        main()
    except Exception as error:
        label = "STAGE1_RETRY_ERROR" if read(OUT / "STAGE1_ERROR.json") else "STAGE1_ERROR"
        checkpoint(label, status="STOPPED", reason=f"{type(error).__name__}: {error}")
        raise
