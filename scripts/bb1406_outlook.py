"""Compare frozen and bridge row retention on two new quarter-known practice puzzles."""
import collections
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import random
import re
import subprocess
import sys
import unicodedata
from urllib.request import Request, urlopen

from bb1406_run import (G, R, ROOT, RB, BP, GUARD, port, read, write, pin, check_pin,
                        checkpoint, verify_design, verify_key, key_context, rebuild_case, grade_banks)

POOL_CAPS = (1200, 1200, 1200, 600, 600, 600)
GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
BUILDER = ROOT / "results/bankrebuild_1388_20261117/FROZEN_BUILDER_PINS.json"
CHOICES = (
    ("Q25_EN", 75969, "en", "Scissors", "Cecil Roberts", "1923", ["Scissors: A novel of youth"]),
    ("Q25_FI", 76313, "fi", "Voimatonta väkeä", "Aino Malmberg", "1927", []),
)
ROSTERS = (
    GUARD / "CALIBRATION_SOURCES.json",
    GUARD / "FRESH_SOURCES.json",
    ROOT / "results/freshgate716_1389_20261117/USED_WORKS.json",
    ROOT / "results/freshgate716_1389_20261117/FRESH_CHOICE.json",
    ROOT / "results/freshgate716b_1398_20261118/FRESH_CHOICE.json",
    ROOT / "results/confsel_1356_20261117/FRESH_SOURCES.json",
    ROOT / "results/bank2_1358_20261117/FRESH_SOURCE_SELECTION.json",
    ROOT / "results/rowgate_1351_20261117/SOURCES.json",
    ROOT / "results/tctime_1298_20261111/PROTOCOL.json",
    ROOT / "results/rung716_1346_20261117/PROTOCOL.json",
    ROOT / "results/tcladder_1283_20261110/SOURCES.json",
    ROOT / "results/lmbest_1370_20261117/S_FREEZE.json",
)
RUNTIME_SOURCES = (
    "bb1406_outlook.py", "bp1400_build.py", "bp1400_run.py", "tt1298_child.py",
    "tq1283_child.py", "tq1283_common.py", "tq1283_model.py", "rx1254_soft.py", "nh1266_soft.py",
)
MINIMUM_AWAKE_AT_LAUNCH = 6000


def freeze():
    checkpoint("STAGE3_BEGIN")
    design = verify_design()
    results = read(R / "STAGE2.json")
    assert results["selected"] is None and results["better"] == "bridge"
    reason = "Neither frozen candidate reaches 27/27 on EN_c. The Stage 2 rule closes decoding."
    checkpoint("STAGE3", status="NO_DECODE_ELIGIBLE_BUILDER", reason=reason)
    checkpoint("STAGE4_BEGIN")
    checkpoint("STAGE4", status="SKIPPED_RETENTION_PREREQUISITE", reason=reason,
               cases=[dict(case=tag, outcome="NOT_RUN") for tag in ("EN_c", "EN_a", "gate_null")])
    elapsed = port.clock("Stage 5 begin")
    remaining = port.HARD_CAP - elapsed
    checkpoint("STAGE5_BEGIN", remaining_awake_seconds=remaining)
    if remaining < MINIMUM_AWAKE_AT_LAUNCH:
        checkpoint("STAGE5", status="SKIPPED_TIME_LIMIT", remaining_awake_seconds=remaining,
                   minimum_required_seconds=MINIMUM_AWAKE_AT_LAUNCH,
                   reason="Six frozen restarts per case require 5,400 nominal awake seconds on two workers, plus expansion and closeout")
        return
    geo = read(GEOMETRY)
    cases = []
    for i, (tag, book, language, title, author, year, aliases) in enumerate(CHOICES):
        cases.append(dict(case=tag, book=book, language=language, title=title, author=author,
                          original_year=year, title_aliases=aliases,
                          text_seed_start=140625000 + 100*i, text_seed_candidates=16,
                          key_seed=140629000 + i, pool_seeds=[140650000 + 100*i + j for j in range(6)]))
    assert read(BUILDER)["pool_budgets"] == list(POOL_CAPS)
    checkpoint("OUTLOOK_FREEZE", status="FROZEN_BEFORE_25_PERCENT_GENERATION",
               variant=results["better"], use="Retention only. No decoder or fresh gate.",
               design=pin(R / "DESIGN_FREEZE.json"), stage2=pin(R / "STAGE2.json"),
               geometry=pin(GEOMETRY), rosters=[pin(path) for path in ROSTERS],
               frozen_1388=pin(BUILDER), cases=cases, n=29, a=27, law="L1249",
               lengths=geo["lengths"], known_prefixes=[length // 4 for length in geo["lengths"]],
               draw_rule="Use the initial text seed plus the first offset with valid geometry, without evaluating a bank.",
               pool_caps=POOL_CAPS, workers=2, threads_per_worker=1,
               sources=[pin(ROOT / "scripts" / name) for name in RUNTIME_SOURCES] + design["scripts"],
               runtime=[pin(RB / name) for name in ("search", "lm_en.bin", "lm_fi.bin")] +
                       [pin(BP / "banks_tool"), pin(G / "expand"), pin(G / "condition")],
               command="python -B scripts/bb1406_outlook.py run")


def assert_committed(path):
    prior = subprocess.check_output(["git", "show", f"HEAD:{path.relative_to(ROOT)}"],
                                    cwd=ROOT, timeout=30)
    assert prior == path.read_bytes()


def normalize(text):
    context = dict(re=re, unicodedata=unicodedata)
    port.extract("tq1283_common.py", {"normalize"}, context)
    return context["normalize"](text)


def audit_and_fetch(case, rosters):
    book, language, title = case["book"], case["language"], case["title"]
    author, year = case["author"], case["original_year"]
    titles = [normalize(value) for value in (title, *case["title_aliases"])]
    number = re.compile(rf"(?<![0-9a-f]){book}(?![0-9a-f])", re.I)
    for spec in rosters:
        text = check_pin(spec).read_text()
        normalized = f" {normalize(text)} "
        assert not number.search(text) and not any(f" {name} " in normalized for name in titles), spec
    query = "|".join([rf"\b{book}\b", *[r"\b" + "[[:punct:][:space:]]+".join(
        re.escape(part) for part in name.split()) + r"\b" for name in titles if len(name.split()) >= 2]])
    exclusions = ("1402", "1398", "1393", "1405", "1401", "1394", "1406")
    scopes = [":(exclude)notes/pending/*"]
    for step in exclusions:
        scopes.extend([f":(exclude)notes/*{step}*", f":(exclude)scripts/*{step}*"])
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, timeout=30).strip()
    found = subprocess.run(["git", "grep", "-il", "-E", query, commit, "--", "notes", "scripts",
                            "data/reference_texts/README.md", *scopes],
                           cwd=ROOT, text=True, capture_output=True, timeout=60)
    assert found.returncode == 1, (book, found.stdout, found.stderr)

    books = G / "books"
    books.mkdir(exist_ok=True)
    raw_path = books / f"pg{book}.txt"
    body_path = books / f"pg{book}_body.txt"
    routes = (f"https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt",
              f"https://www.gutenberg.org/ebooks/{book}.txt.utf-8",
              f"https://gutenberg.pglaf.org/{'/'.join(str(book)[:-1])}/{book}/{book}-0.txt")
    failures = []
    for url in routes:
        port.clock(f"Fetch PG:{book}", duration=60)
        try:
            with urlopen(Request(url, headers={"User-Agent": "Public prose puzzle research"}),
                         timeout=40) as response:
                raw = response.read(4_000_001)
            source = raw.decode("utf-8-sig")
            assert 10_000 < len(raw) <= 4_000_000
            break
        except (OSError, UnicodeError, AssertionError) as error:
            failures.append(f"{url} {error}")
    else:
        raise OSError(f"Public edition PG:{book} unavailable: {failures}")
    beginning, ending = [re.search(r"^\*\*\*\s*" + marker + r" OF .*?\*\*\*", source, re.M | re.I)
                         for marker in ("START", "END")]
    assert beginning and ending and beginning.end() < ending.start()
    metadata = source[:beginning.start()]
    for field, expected in (("Title", title), ("Author", author), ("Original publication", year),
                            ("Language", "English" if language == "en" else "Finnish")):
        found = re.search(rf"^{field}:\s*([^\r\n]+)", metadata, re.M | re.I)
        if found:
            assert normalize(expected) in normalize(found.group(1)), (book, field, found.group(1))
    assert str(book) in beginning.group() or titles[0] in normalize(beginning.group())
    body = source[beginning.end():ending.start()]
    normalized = normalize(body)
    assert len(normalized) > 25000
    raw_path.write_bytes(raw)
    body_path.write_text(body, encoding="utf-8")
    edition = pin(raw_path)
    body_spec = pin(body_path)
    normal_hash = hashlib.sha256(normalized.encode()).hexdigest()
    for spec in rosters:
        text = check_pin(spec).read_text()
        assert all(digest not in text for digest in (edition["sha256"], body_spec["sha256"], normal_hash)), spec
    return dict(book=book, title=title, author=author, language=language, original_year=year,
                known_aliases=case["title_aliases"], edition=edition, body=body_spec,
                normalized_sha256=normal_hash, normalized_characters=len(normalized),
                catalog=f"https://www.gutenberg.org/ebooks/{book}", download=url,
                failed_routes=failures, alias_scan_commit=commit)


def make_packet(case, book, manifest):
    geometry = read(check_pin(manifest["geometry"]))
    source_context = dict(ROOT=ROOT, ABC="abcdefghijklmnopqrstuvwxyz ", L=manifest["lengths"],
                          NODES=geometry["opening_tree"], random=random, read=read,
                          normalize=normalize, collections=collections)
    port.extract("tq1283_model.py", {"Union", "source"}, source_context)
    body = check_pin(book["body"]).read_text()
    start = case["text_seed_start"]
    for seed in range(start, start + case["text_seed_candidates"]):
        try:
            plaintext, offsets = source_context["source"](body, seed)
            break
        except AssertionError:
            continue
    else:
        raise RuntimeError(f"All predeclared geometry draws rejected for {case['case']}")
    tag = case["case"]
    key, tries = key_context["keygen"](case["key_seed"], manifest["n"], manifest["a"])
    cipher = port.encrypt(plaintext, key, manifest["n"])
    known = manifest["known_prefixes"]
    crib = [line[:k] + [None] * (len(line) - k) for line, k in zip(plaintext, known, strict=True)]
    packet = dict(n=manifest["n"], a=manifest["a"], readers=port.readers(manifest["n"]),
                  language=case["language"], ciphertext=cipher, crib=crib)
    verify_key(packet, key, plaintext)
    assert all(x != y for line in cipher for x, y in zip(line, line[1:]))
    blind_path = G / "inputs" / f"{tag}.json"
    answers = G / "answers"
    answers.mkdir(exist_ok=True)
    answer_path = answers / f"{tag}.json"
    write(blind_path, packet)
    write(answer_path, dict(key=key, plaintext=plaintext))
    return dict(case=tag, packet=pin(blind_path), answer=pin(answer_path), text_seed=seed,
                geometry_retries=seed-start, source_offsets=offsets, key_rejection_attempts=tries,
                full_roundtrip_messages=9, known_characters=sum(known))


def restart(case, index):
    label = case["case"]
    cap, seed = POOL_CAPS[index], case["pool_seeds"][index]
    receipt = R / f"POOL_{label}_{index}.json"
    if not receipt.exists():
        port.timed([sys.executable, "-B", ROOT / "scripts/bb1406_pool.py", label, index, seed], f"Q25_restart_{label}_{index}", cap + 15)
    row = read(receipt)
    assert (row["seed"], row["cap"]) == (seed, cap)
    check_pin(row["output"])
    return row


def run():
    freeze_path = R / "OUTLOOK_FREEZE.json"
    assert_committed(freeze_path)
    manifest = read(freeze_path)
    fix_path = R / "OUTLOOK_RUNTIME_FIX.json"
    assert_committed(fix_path)
    fix = read(fix_path)
    source = Path(__file__).relative_to(ROOT).as_posix()
    assert fix["original_runner"] == next(row for row in manifest["sources"] if row["path"] == source)
    for spec in [*manifest["sources"], *manifest["runtime"], *manifest["rosters"],
                 *[manifest[name] for name in ("design", "stage2", "frozen_1388", "geometry")]]:
        if spec["path"] != source:
            check_pin(spec)
    for spec in fix["replacement_sources"]:
        check_pin(spec)
    port.clock("Stage 5 public source reservation", duration=MINIMUM_AWAKE_AT_LAUNCH)
    cases = manifest["cases"]
    inputs_path = R / "OUTLOOK_INPUTS.json"
    if not inputs_path.exists():
        sources = [audit_and_fetch(case, manifest["rosters"]) for case in cases]
        checkpoint("OUTLOOK_SOURCES", sources=sources)
        tasks = [make_packet(case, book, manifest) for case, book in zip(cases, sources, strict=True)]
        checkpoint("OUTLOOK_INPUTS", cases=tasks, freeze=pin(freeze_path))
    sealed = read(inputs_path)
    all_restarts = {case["case"]: [] for case in cases}
    began = port.clock("Stage 5 restarts")
    with ThreadPoolExecutor(max_workers=2) as workers:
        for index, cap in enumerate(POOL_CAPS):
            port.clock(f"Stage 5 restart wave {index + 1}", duration=sum(POOL_CAPS[index:]) + 240)
            futures = [workers.submit(restart, case, index) for case in cases]
            for case, future in zip(cases, futures, strict=True):
                all_restarts[case["case"]].append(future.result())
            checkpoint("OUTLOOK_RESTART_PROGRESS", completed_waves=index+1, final_wave_seconds=cap,
                       worker_seconds=sum(row["seconds"] for rows in all_restarts.values() for row in rows),
                       slots=2)
    pool_wall_seconds = port.clock("Stage 5 expansion") - began
    built = []
    for task in sealed["cases"]:
        tag = task["case"]
        pools = all_restarts[tag]
        values = [6] + [value for row in pools for move in read(check_pin(row["output"]))["key"]["T"]
                        for value in move]
        path = G / "inputs" / f"{tag}.pool"
        path.write_text(" ".join(map(str, values)) + "\n")
        packet = read(check_pin(task["packet"]))
        result = rebuild_case(tag, packet, path, variants=(manifest["variant"],))
        checkpoint("BUILD_" + tag, **result, pool=pin(path), restarts=pools)
        built.append((result, packet, task["answer"]))
    checkpoint("OUTLOOK_BANKS_SEALED", builds=[pin(R / f"BUILD_{row['case']}.json")
                                             for row, _, _ in built])
    grades = [grade_banks(row, packet, (read(check_pin(spec)), spec)) for row, packet, spec in built]
    checkpoint("STAGE5", status="COMPLETE", cases=grades, known_characters=sum(manifest["known_prefixes"]),
               pool_wall_seconds=pool_wall_seconds,
               pool_worker_seconds=sum(row["seconds"] for rows in all_restarts.values() for row in rows),
               freeze=pin(freeze_path), no_decode=True, no_gate_credit=True)


if __name__ == "__main__":
    globals()[sys.argv[1]]()
