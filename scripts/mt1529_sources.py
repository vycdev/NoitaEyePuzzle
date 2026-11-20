"""Reserve unused public works for the remedy's development panel."""
from collections import Counter, defaultdict
import json
from pathlib import Path
from random import Random
import re
import secrets
import subprocess

from mt1529_common import OUT, ROOT, WORK, PREFIX, git, pin, read, remaining, setup, verify, write, checkpoint

BOOKS = ("dev-en0", "dev-en1", "dev-en2", "dev-fi0", "prior-en0", "prior-en1", "prior-fi0")
HISTORY = "63821ee04"
METADATA = ("SOURCE_RESERVATION.json", "BOOK_RESERVATION.json", "SOURCES.json", "FRESH_SOURCES.json",
            "FRESH_CHOICE.json", "USED_WORKS.json", "FRESH_PLAN.json", "PANEL_PLAN.json",
            "SOURCE_AUDIT.json", "CALIBRATION_SOURCES.json", "FRESH_RESERVATION.json",
            "FRESH_SOURCE_SELECTION.json", "RESERVATIONS.json", "LONGJOB_RESERVATIONS.json")


def reserve():
    import ro1475_sources as public
    from k391_1525_fresh import edition_metadata
    from fg1389_sources import descriptors, evidence_record, norm
    from fg1412_sources import source_inventory
    from pf1474_panel import aliases
    import kn25_1493_fresh as sampler
    from hy3025_fresh import TABLES

    setup()
    assert read(OUT / "STAGE1.json")["selection"]
    prior, excluded, _ = source_inventory()
    previous_tables = [read(path) for path in TABLES]
    excluded.update(v for row in previous_tables[0]["models"] for v in [*row["training"], row["heldout"]])
    excluded.update(row["id"] for row in previous_tables[1]["training"])
    paths = [path for path in git("ls-tree", "-r", "--name-only", HISTORY, "--", "results").decode().splitlines()
             if Path(path).name in METADATA and not re.search(r"known391f_1528|/generated/|/longjob", path)
             and not ("/known391_1525_" in path and Path(path).name.startswith("FRESH_"))]
    for path in paths:
        prior.extend(evidence_record(item) for item in descriptors(json.loads(git("show", f"{HISTORY}:{path}"))))

    catalog_pin = read(ROOT / "results/pinsolve25rw_1521_20261120/FRESH_SOURCES.json")["catalog"]
    public.CATALOG = Path(verify(catalog_pin)["path"])
    public.WORK = WORK
    public.PATHS = ("notes", "scripts", "data/reference_texts/README.md", *paths,
                    ":(exclude,glob)**/known391f_1528*")
    def references(names, hashes=()):
        patterns = [*names["author"], *names["title"], *hashes]
        patterns.extend(f"{prefix}{gid}" for gid in names["ids"]
                        for prefix in ("PG:", "/ebooks/", "/epub/"))
        if not patterns:
            return []
        command = ["git", "grep", "--threads=1", "-I", "-i", "-l", "-F"]
        command.extend(argument for term in dict.fromkeys(patterns) for argument in ("-e", term))
        result = subprocess.run([*command, HISTORY, "--", *public.PATHS],
                                cwd=ROOT, capture_output=True, text=True, timeout=20)
        if result.returncode not in (0, 1):
            raise RuntimeError(result.stderr)
        return result.stdout.splitlines()

    catalog = public.catalog()
    grouped = defaultdict(set)
    for gid, row in catalog.items():
        grouped[norm(row["title"])].add(gid)
    rng = Random(1529290)
    needed = list(BOOKS[:4] if remaining() >= 90 * 60 else BOOKS[:3])
    if read(OUT / "STAGE1.json")["selection"] in ("B", "C"):
        needed.extend(BOOKS[4:] if "dev-fi0" in needed else BOOKS[4:6])
    used = set(excluded)
    used.update(work for row in prior for work in row["ids"])
    rejected, books = {}, {}
    (WORK / "sources").mkdir(exist_ok=True)

    for label in needed:
        short = label.split("-")[1][:2]
        language = {"en": "english", "fi": "finnish"}[short]
        candidates = [row for gid, row in catalog.items() if gid >= 3000 and row["language"] == language
                      and not public.NO_TITLE.search(norm(row["title"])) and len(row["author"].split()) >= 2
                      and not re.search(r"\d|;|näytelmä|runoelma|komedia", row["title"], re.I)
                      and not re.search(r" and | ja | et al\.", row["author"], re.I)]
        rng.shuffle(candidates)
        candidates.sort(key=lambda row: row["id"] < 65000)
        for row in candidates:
            gid = row["id"]
            work_id = f"PG:{gid}"
            if work_id in used or work_id in rejected:
                continue
            names = public.aliases(row, grouped)

            def identity(extra):
                return evidence_record(dict(extra, id=work_id, title=row["title"], author=row["author"],
                                            PG_aliases=names["ids"], author_aliases=names["author"],
                                            title_aliases=names["title"]))

            def overlaps(record):
                return bool(record["ids"] & used or any(aliases(record, previous) for previous in prior))

            if overlaps(identity({})) or references(names):
                continue
            try:
                rdf, rdf_url, rights = edition_metadata(public, row, names, short)
                if overlaps(identity({})) or references(names):
                    raise ValueError("Catalog alias already used")
                book = public.content(row, label)
                descriptor = identity(book)
                if overlaps(descriptor) or references(dict(ids=[], author=[], title=[]), descriptor["hashes"]):
                    raise ValueError("Body already used")
                rdf_path = WORK / "sources" / str(gid) / "catalog.rdf"
                rdf_path.write_bytes(rdf)
                books[label] = dict(book, language=short, rights=rights, rights_url=rdf_url,
                                    rights_record=pin(rdf_path), PG_aliases=names["ids"],
                                    author_aliases=names["author"], title_aliases=names["title"])
            except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
                rejected[work_id] = str(exc)
                continue
            used.update(descriptor["ids"])
            prior.append(descriptor)
            print(label, work_id, row["title"], flush=True)
            break
        else:
            raise RuntimeError(f"Exhausted public source candidates for {label}")

    seeds = {name: dict(source_seed=secrets.randbits(80), key_seed=secrets.randbits(80))
             for name in books if name.startswith("dev-")}
    # The sampler also emits a shuffle for its null parent. The experiment
    # itself uses the existing, matched step 1525 shuffle.
    seeds[sampler.NULL] = secrets.randbits(80)
    write(OUT / "DEV_PLAN.json", dict(inventory_commit=HISTORY, checked_records=len(prior) - len(books),
                                     metadata_paths=len(paths), seeds=seeds, seed_sha256=sampler.digest(seeds),
                                     books=books, rejected=rejected, prefixes=PREFIX,
                                     generator=pin(sampler.SAMPLER), catalog=catalog_pin))


def generate(plan):
    import kn25_1493_fresh as sampler
    from dataclasses import replace
    from lb1394_common import READERS
    from sc1409_replay_io import Case, native_input
    from mt1529_common import batch, job
    from fg1389_run import model_source
    from ds1484_packets import replay

    setup()
    assert git("show", f"origin/main:{(OUT / 'DEV_PLAN.json').relative_to(ROOT)}") == (
        OUT / "DEV_PLAN.json").read_bytes()
    seeds = plan["seeds"]
    sampler.SECRETS = WORK / "answers/dev-seeds.json"
    write(sampler.SECRETS, seeds)
    sampler.reframe = lambda text: [
        row[:n] + [None] * (len(row) - n) for n, row in zip(PREFIX, text, strict=True)
    ]
    framing = dict(read(sampler.SAMPLER)["framing"], known_prefixes=PREFIX, known_characters=sum(PREFIX))
    packets, answers, offsets, _ = sampler.generate(
        dict(framing=framing, readers=list(READERS), seeds_sha256=plan["seed_sha256"],
             cases={label: book for label, book in plan["books"].items() if label in seeds},
             null_parent="dev-en0")
    )
    specs, tasks = {}, []
    for label, key in answers.items():
        packet = packets[label]
        lang = packet["language"]
        case = Case(29, 27, {}, {0: list(range(29))}, packet["ciphertext"], packet["crib"],
                    str(WORK / "assets" / f"lm_{lang}.bin"), str(WORK / "assets" / f"S_{lang}.bin"))
        assert len(replay(case.packet(), key)) == 1027
        path = WORK / "inputs" / f"{label}.txt"
        brief = WORK / "inputs" / f"{label}.root.txt"
        root = WORK / "inputs" / f"{label}.root.json"
        target = WORK / "answers" / f"{label}.json"
        native_input(case, path, 1200)
        native_input(replace(case,
                             crib=[row[:n] for n, row in zip(PREFIX, case.crib, strict=True)],
                             ciphertext=[row[:n] for n, row in zip(PREFIX, case.ciphertext, strict=True)]),
                     brief, 90)
        write(target, key)
        tasks.append(job(f"make-{label}", 45, lambda _, b=brief, r=root: [WORK / "root_export", b, r, "root"]))
        specs[label] = dict(packet=pin(path), root_path=str(root), answer=pin(target), language=lang)
    results = batch(tasks)
    assert all(row["reaped"] and not row["watchdog"] for row in results.values()), results
    for spec in specs.values():
        spec["root"] = pin(spec.pop("root_path"))

    corpus = defaultdict(lambda: (Counter(), Counter()))
    normalize = model_source(framing)["normalize"]
    for label, book in plan["books"].items():
        if not label.startswith("prior-"):
            continue
        text = normalize(Path(verify(book["body"])["path"]).read_text())
        ids = {symbol: i for i, symbol in enumerate("abcdefghijklmnopqrstuvwxyz ")}
        indices = [ids[x] for x in text]
        unigram, bigram = corpus[book["language"]]
        unigram.update(indices)
        bigram.update(zip(indices, indices[1:]))
    prior = {
        lang: dict(unigrams=[unigram[x] for x in range(27)],
                   bigrams=[[bigram[x, y] for y in range(27)] for x in range(27)])
        for lang, (unigram, bigram) in corpus.items()
    }
    write(WORK / "prior.json", prior)
    write(WORK / "dev_roots.json", specs)
    checkpoint("DEV_INPUTS", status="READY", packets=specs, source_offsets=offsets,
               prior=pin(WORK / "prior.json"))


if __name__ == "__main__":
    import sys
    setup()
    if sys.argv[1] == "reserve":
        reserve()
    else:
        assert sys.argv[1] == "generate"
        generate(read(OUT / "DEV_PLAN.json"))
