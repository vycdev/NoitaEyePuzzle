"""Freeze the fresh shared-move pilot and gate one public-opening check."""

from collections import Counter
from hashlib import sha256
from itertools import pairwise
from urllib.request import urlopen
from unittest.mock import patch

from sc2112_run import OLD, OUT, ROOT, WORK, awake, begin, check, checkpoint, pin, pinned_json, read, setup, verify, write
from sc2112_search import DEPTH, N, READERS, SIZES, WORD_CLASS, screen

FRESH_ROOT = "step2112/sc2112-v1/fresh"
SIZE_ORDER = (8, 9, 10, 11, 12, 13, 14, 15, 16, 16)
ROLES = ("separator", "shuffle", "two_mover")
STATUSES = ("CONSISTENT", "REFUTED", "CAPPED")
FORBIDDEN_BOOKS = {107, 883, 48958, 78081, 1400, 5186, 11940, 7000, 1260, 65928, 71242}


def seed(label, number):
    material = f"{FRESH_ROOT}/shuffle/{label}/{number}".encode()
    return int.from_bytes(sha256(material).digest()[:8], "little")


def fetch_books(specs, end):
    directory = WORK / "books"
    directory.mkdir(exist_ok=True)
    books = {}
    for item in specs:
        number, language = item.split(":")
        number = int(number)
        assert number > 0 and number not in FORBIDDEN_BOOKS and str(number) not in books
        assert language in ("EN", "FI")
        check(end)
        urls = (f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
                f"https://www.gutenberg.org/ebooks/{number}.txt.utf-8")
        errors = []
        for url in urls:
            try:
                with urlopen(url, timeout=min(25, end - awake())) as stream:
                    data = stream.read(5_000_001)
                text = data.decode("utf-8-sig")
                if not 30_000 < len(data) <= 5_000_000 or not (
                        "*** START OF" in text and "*** END OF" in text):
                    raise ValueError("Incomplete Project Gutenberg text")
            except (OSError, ValueError) as error:
                errors.append(str(error))
                continue
            path = directory / f"pg{number}.txt"
            path.write_bytes(data)
            break
        else:
            raise OSError(f"Project Gutenberg {number}: {errors}")
        books[str(number)] = dict(id=number, language=language, url=url,
                                  lex_limit=WORD_CLASS[0], file=pin(path))
    assert tuple(book["language"] for book in books.values()) == ("EN", "FI", "EN", "FI")
    return books


def freeze(specs, end):
    previous = read(OUT / "STAGE1.json")
    assert previous["status"] == "PASS"
    budget = previous["budget_chosen_cpu_s"]
    assert 0 < budget <= 300
    protocol = read(OLD / "PROTOCOL.json")
    source_books = fetch_books(specs, end)
    tags = list(source_books)
    plan = dict(id="sc2112-v1", root=FRESH_ROOT, status="FROZEN_BEFORE_SYNTHETIC_DRAW",
                cpu_seconds_per_sheet=budget, workers=1, n=N, readers=READERS,
                sizes=SIZES, clocks=DEPTH, word_class=protocol["word_class"], books=source_books,
                separator=[dict(label=f"F{i+1:02}", book=tags[i % 4], size=size)
                           for i, size in enumerate(SIZE_ORDER)],
                two_mover=[dict(label=f"T{i+1:02}", book=tag) for i, tag in enumerate(tags)],
                shuffle=dict(method="BF2107 independent per-clock permutations with no doubles",
                             pilot_index=1, eye_indices=list(range(1, 21))),
                outcome=dict(CONSISTENT="A complete word-class pattern physically replays",
                             REFUTED="Exhaustive contradiction in the word class",
                             CAPPED="CPU allowance ends before either terminal verdict"),
                required=dict(consistent_plants=9, refuted_shuffles=8, max_consistent_shuffles=1),
                prior=pin(OLD / "PROTOCOL.json"), stage1=pin(OUT / "STAGE1.json"),
                build=pin(OUT / "BUILD.json"),
                eye=dict(input_pin=protocol["eye"]["input_pin"], order=protocol["eye"]["order"],
                         framing="Strip the first published glyph and use the following 30",
                         previously_known="Published opening tree, order and framing. Pinned public file.",
                         prediction="The exact shared Separator word-class consistency label",
                         fitted_parameters=0))
    checkpoint("FREEZE", status="FROZEN_BEFORE_SYNTHETIC_DRAW", settings=plan)
    return plan


def draw(plan, bf, geometry, tree, end):
    import cd2089_run as separator
    import tm2073_sheets as twomover
    from bf2107_pilot import shuffle
    from pg2109_consistency import word_like
    from wc2048_sheets import Lexicon
    from wl2011_cases import source_parts

    parts = source_parts(geometry)
    books = plan["books"]
    lexicons = {tag: Lexicon(ROOT / verify(book["file"])["path"], WORD_CLASS[0])
                for tag, book in books.items()}
    directory = WORK / "fresh"
    directory.mkdir(exist_ok=False)
    inputs, seen = {}, set()

    def keep(label, role, packet):
        path = directory / f"{label}.json"
        write(path, packet)
        inputs[label] = dict(role=role, file=pin(path))
        if "plain" in packet:
            fingerprint = sha256(b"".join(map(bytes, packet["plain"]))).hexdigest()
            assert fingerprint not in seen
            seen.add(fingerprint)
            pattern = bf.canonical(tree.gather(packet["plain"]), bf.SPACE)
            inputs[label]["truth_in_class"] = word_like(tree.bodies(pattern), bf.SPACE)

    guard = lambda: check(end)
    for item in plan["separator"]:
        label, book, size = (item[k] for k in ("label", "book", "size"))
        with patch.object(separator, "check", guard):
            plain, source = separator.draw_plain(books[book], FRESH_ROOT, label, geometry, parts)
            key, glyphs, draws = separator.draw_cipher(plain, FRESH_ROOT, label, size, align_glyph=False)
        keep(label, "separator", dict(plain=plain, glyphs=glyphs, key=key, source=source,
                                      book=book, move_size=size, draws=draws))
        randomizer = seed(label, plan["shuffle"]["pilot_index"])
        keep(f"{label}-shuffle", "shuffle", dict(glyphs=shuffle(glyphs, randomizer, geometry),
                                                 paired_with=label, seed=randomizer))
    with patch.multiple(twomover, source_assets=lambda: (geometry, parts, books),
                        book_assets=lambda tag: (books[tag], lexicons[tag])):
        for item in plan["two_mover"]:
            guard()
            label, book = item["label"], item["book"]
            keep(label, "two_mover", twomover.draw(FRESH_ROOT, label, book, guard))
    checkpoint("FRESH_INPUTS", status="SEALED", inputs=inputs, order=list(inputs))
    return inputs


def pilot(specs):
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    assert not (OUT / "FREEZE.json").exists()
    end = begin("STAGE2")
    prior, _, bf, tree, geometry = setup()
    plan = freeze(specs, end)
    cases = draw(plan, bf, geometry, tree, end)
    lexicon = bf.Lexicon()
    reports = {}
    for label, item in cases.items():
        if awake() >= end:
            break
        glyphs = pinned_json(item["file"])["glyphs"]
        row = screen(prior, bf, lexicon, tree, glyphs, plan["cpu_seconds_per_sheet"], end, awake)
        reports[label] = row | dict(role=item["role"], file=item["file"])
        write(WORK / "fresh-progress.json", reports)
        print(label, row["status"], row["replayed_clock"], row["cpu_s"], flush=True)
        if row["reason"] == "AWAKE":
            break
    counts = {role: dict.fromkeys(STATUSES, 0) for role in ROLES}
    for row in reports.values():
        if row["reason"] != "AWAKE":
            counts[row["role"]][row["status"]] += 1
    done = [sum(counts[role].values()) for role in ROLES] == [10, 10, 4]
    required = plan["required"]
    passed = (done and counts["separator"]["CONSISTENT"] >= required["consistent_plants"]
              and counts["shuffle"]["REFUTED"] >= required["refuted_shuffles"]
              and counts["shuffle"]["CONSISTENT"] <= required["max_consistent_shuffles"])
    checkpoint("STAGE2", status="PASS" if passed else "FAIL" if done else "AWAKE_LIMIT",
               counts=counts, rows=reports, budget_cpu_s=plan["cpu_seconds_per_sheet"],
               metered_sheet_cpu_s=round(sum(row["cpu_s"] for row in reports.values()), 6),
               frozen=pin(OUT / "FREEZE.json"), inputs=pin(OUT / "FRESH_INPUTS.json"),
               drawn=len(cases), eye_authorized=passed)
    if not passed:
        checkpoint("STAGE3", status="SKIPPED", reason="Stage 2 did not pass", eye_reads=0)


def eye():
    pilot_result = read(OUT / "STAGE2.json")
    assert pilot_result["status"] == "PASS" and pilot_result["eye_authorized"]
    assert not (OUT / "EYE_ACCESS.json").exists()
    end = begin("STAGE3")
    prior, _, bf, tree, geometry = setup()
    from bf2107_pilot import shuffle
    from cd2089_banks import tree_ok

    plan = pinned_json(pilot_result["frozen"])["settings"]
    verify(plan["build"])
    lexicon = bf.Lexicon()
    check(end)
    checkpoint("EYE_ACCESS", status="AUTHORIZED_SINGLE_READ", input=plan["eye"]["input_pin"])
    openings = [row[1:] for row in prior.eye_openings(plan)]
    assert len(openings) == 9 and all(len(row) == DEPTH for row in openings)
    assert tree_ok(openings, geometry)
    assert all(a != b for row in openings for a, b in pairwise(row))
    budget = plan["cpu_seconds_per_sheet"]
    observed = screen(prior, bf, lexicon, tree, openings, budget, end, awake)
    matches = []
    for i in plan["shuffle"]["eye_indices"]:
        if awake() >= end:
            break
        randomizer = seed("Eye", i)
        row = screen(prior, bf, lexicon, tree, shuffle(openings, randomizer, geometry),
                     budget, end, awake)
        matches.append(dict(index=i, seed=randomizer, **row))
        write(WORK / "eye-progress.json", dict(eye=observed, matches=matches))
        if row["reason"] == "AWAKE":
            break
    done = len(matches) == 20 and observed["reason"] != "AWAKE" and all(
        row["reason"] != "AWAKE" for row in matches)
    counts = Counter(row["status"] for row in matches if row["reason"] != "AWAKE")
    checkpoint("STAGE3", status="COMPLETE" if done else "AWAKE_LIMIT", eye_reads=1,
               eye=observed, controls=matches, counts={s: counts[s] for s in STATUSES},
               budget_cpu_s=budget, fitted_parameters=0, letter_naming_runs=0,
               metered_sheet_cpu_s=round(observed["cpu_s"] + sum(r["cpu_s"] for r in matches), 6),
               input=plan["eye"]["input_pin"])
