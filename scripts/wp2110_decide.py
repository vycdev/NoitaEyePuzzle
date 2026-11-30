"""Apply the preregistered P37 rule and price the two-worker crib screen."""

from hashlib import sha256
from itertools import pairwise
from math import ceil
from pathlib import Path
from random import Random
from secrets import token_hex
import subprocess
import sys
from unittest.mock import patch
from urllib.request import urlopen

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, verify, write
from jl1966_cases import pattern
from wp2110_base import LANE1, OUT, P31, SIZES, WORK, begin, checkpoint, load_input, remaining
from wp2110_engine import solve
from wp2110_run import archived_answers

GEOMETRY = ROOT / "results/windowmove_2068_20261129/GEOMETRY.json"


def price(proof_cap, *, frozen):
    older = LANE1 / P31 / "EYE_PLAN_COST.json"
    prior = read(older)
    tier1, tier2 = prior["first_tier"], prior["second_tier"]
    patterns = prior["bank_order"]["patterns"]
    panels, workers = 3, 2
    reader_cap = tier2["per_pattern_cap"]
    shortlist_mean, shortlist_p90 = tier2["expected_survivors"], tier2["p90_survivors"]
    mean = panels * (tier1["eye_expected_cpu_s"] + shortlist_mean * (reader_cap + proof_cap))
    p90 = panels * (tier1["eye_empirical_p90_rate_scenario_cpu_s"] + shortlist_p90 * (reader_cap + proof_cap))
    maximum = panels * patterns * (tier1["per_pattern_cap"] + reader_cap + proof_cap)
    return dict(status="FROZEN_PROJECTION" if frozen else "CEILING_SCENARIO_ONLY",
                older_price=pin(older), bank_order=prior["bank_order"], workers=workers,
                panels=panels, patterns_per_panel=patterns, reader_cap_cpu_s=reader_cap,
                proof_cap_cpu_s=proof_cap, combined_tier2_cap_cpu_s=reader_cap + proof_cap,
                ideal_mean_hours=mean / (workers * 3600),
                ideal_p90_scenario_hours=p90 / (workers * 3600),
                absolute_cap_ideal_hours=maximum / (workers * 3600),
                assumptions="Transfer the archived 40 synthetic range timings and the old shortlist "
                "census. Charge each survivor both tier-2 caps. Use ideal two-worker throughput. "
                "No Eye glyphs or opening-bank arrays are loaded here.")


def longer_cribs(width):
    from cd1917_intake import encode
    from el1774_model import universal_no_double

    begin("LONGER_CRIBS")
    end = min(awake() + 1800, awake() + remaining() - 240)
    archived = archived_answers()
    parent = archived["answers"]["EN1"]
    rows = archived["w4"]["rows"]
    key = parent["key"]
    text = parent["plaintext"]
    assert all(universal_no_double(row, letter, key["sites"]) for letter, row in enumerate(rows))
    glyphs = encode(key["sites"], key["physical"], rows, text)
    packet = load_input("W4")
    assert packet["ciphertext"] == glyphs
    assert packet["pattern"] == pattern([body[:30] for body in text], 26)[0]
    outcomes = []
    for index, count in enumerate((40, 50)):
        crib = pattern([body[:count] for body in text], 26)[0]
        cap = max(0, min(3000, (end - awake()) / (2 - index)))
        if cap:
            row = solve(dict(packet, width=width, pattern=crib), WORK / "longer" / str(count), cap, end)
        else:
            row = dict(width=width, status="OPEN", reason="LONGER_CRIB_AWAKE_CAP", cpu_s=0)
        outcomes.append(dict(cells=count, **row))
    geometry = read(GEOMETRY)
    coverage = {str(c): [names for depth, names in geometry["opening_tree"] if depth >= c]
                for c in (40, 50)}
    checkpoint("LONGER_CRIBS", status="COMPLETE", width=width, results=outcomes,
               shared_tree_pin=pin(GEOMETRY), shared_openings_by_length=coverage,
               longest_shared_opening=max(depth for depth, _ in geometry["opening_tree"]),
               eye_glyphs_accessed=False)
    return outcomes


def prior_book_ids(numbers):
    # Tracked, text-only corpus references. The private scratch tree is outside these paths.
    number = '(' + '|'.join(map(str, numbers)) + ')'
    expression = rf'("id"[[:space:]]*:[[:space:]]*{number}\b|pg{number}\b|ebooks/{number}\b|\b{number}, "(EN|FI)")'
    globs = ("*.md", "*.py", "*BOOK*.json", "*SOURCE*.json", "*FREEZE*.json",
             "*PREREG*.json", "*PLAN*.json", "*FRESH*.json", "RETAINED.json",
             "!**/generated/**", "!notes/pending/**",
             "!results/*_2108_*/**", "!results/*_2109_*/**")
    args = ["rg", "--threads", "1", "--files-with-matches", "--max-filesize", "2M"]
    for glob in globs:
        args.extend(("--glob", glob))
    checked = subprocess.run([*args, "-e", expression, "notes", "results",
                              "scripts", "data/reference_texts"],
                             stdout=subprocess.PIPE, check=False, timeout=120)
    if checked.returncode not in (0, 1):
        raise RuntimeError("Unable to check prior corpus references")
    return checked.stdout.decode().splitlines()


def fetch_books(directory, candidates):
    from nj1775_run import parse_body

    directory.mkdir(parents=True, exist_ok=True)
    books = {}
    for label, (number, language) in candidates.items():
        book = directory / f"pg{number}.txt"
        cache = book.with_suffix(".download.json")
        record = read(cache)
        if record is None:
            catalog = f"https://www.gutenberg.org/ebooks/{number}"
            digits = "/".join(str(number)[:-1])
            mirror = f"https://mirrors.xmission.com/gutenberg/{digits}/{number}/{number}"
            editions = [(f"{mirror}-0.txt", "utf-8-sig"),
                        (f"{mirror}-8.txt", "iso-8859-1"),
                        (f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt", "utf-8-sig")]
            failures = []
            for url, encoding in editions:
                free_disk()
                if remaining() <= 240:
                    raise TimeoutError("Awake time reserved for closeout")
                try:
                    with urlopen(url, timeout=25) as response:
                        payload = response.read(2_000_001)
                    if not 30_000 <= len(payload) <= 2_000_000:
                        raise ValueError("Unexpected edition size")
                    text = payload.decode(encoding)
                    _, prose = parse_body(text)
                    if len(prose) < 20_000:
                        raise ValueError("Missing full book body")
                except (OSError, ValueError) as error:
                    failures.append(f"{url}: {error}")
                    continue
                book.write_bytes(text.encode("utf-8"))
                record = dict(file=pin(book), url=url, catalog=catalog, encoding="utf-8",
                              download_encoding=encoding, download_bytes=len(payload),
                              download_sha256=sha256(payload).hexdigest())
                write(cache, record)
                break
            if record is None:
                raise RuntimeError("; ".join(failures))
        verify(record["file"], book)
        books[label] = dict(record, id=number, language=language, lex_limit=12 if language == "EN" else 16)
    return books


def seal(selection, fallback, proof_cap, costs):
    import cd2089_run as generator
    import cg2100_gate as old_gate
    import sf2097_cases as practice
    from pn2020_sheets import source_closure

    begin("P37")
    assert set(selection) == {"EN1", "FI1", "EN2", "FI2"}
    assert set(fallback) <= set(selection)
    extra = {label + "-alternate": value for label, value in fallback.items()}
    candidates = selection | extra
    assert len({value[0] for value in candidates.values()}) == len(candidates)
    for label, (number, language) in candidates.items():
        assert label.startswith(language), (label, number)
    assert not (prior_used := prior_book_ids([value[0] for value in candidates.values()])), prior_used
    p37 = WORK / "p37"
    vault = p37 / "evaluator"
    vault.mkdir(parents=True, exist_ok=True, mode=0o700)
    assert not (OUT / "P37_PACKETS.json").exists()
    protocol_path = OUT / "P37_FREEZE.json"
    seed_path = vault / "generation-seed.json"
    books = fetch_books(p37 / "books", candidates)
    gate = read(OUT / "PREREG.json")["gate"]
    original = read(LANE1 / P31 / "P31_FREEZE.json")
    for record in [*original["build"], original["backend"]]:
        remote = LANE1 / record["path"] if not Path(record["path"]).is_absolute() else Path(record["path"])
        verify(record, remote)
    protocol = read(protocol_path)
    if protocol:
        assert protocol["books"] == books and protocol["book_order"] == list(selection)
        assert protocol["generation_fallbacks"] == {label: label + "-alternate" for label in fallback}
        assert protocol["proof"]["cap_cpu_s"] == proof_cap
        for item in protocol["sources"]:
            verify(item)
    else:
        protocol = checkpoint("P37_FREEZE", status="FROZEN_BEFORE_DRAW", panel="P37", books=books,
                              book_order=list(selection),
                              source_admission="Candidate book IDs were checked against the repository's "
                              "notes, source and book manifests, plans, and generator code.",
                              generation_fallbacks={label: label + "-alternate" for label in fallback},
                              generation_rule="Freeze books and optional same-language alternates before "
                              "drawing. Use the archived bounded lexical retries and preserve the declared "
                              "size and key stream if a corpus needs its alternate.",
                              prereg=pin(OUT / "PREREG.json"), calibration=pin(OUT / "STAGE1.json"),
                              sources=[pin(path) for path in source_closure(
                                  ("wp2110_decide", "wp2110_pipeline", "wp2110_engine", "cg2100_gate",
                                   "sb2005_worker", "sf2097_worker"))],
                              geometry=pin(GEOMETRY), portable_reader_builds=original["build"],
                              recovery_rule=dict(plants=4, minimum_passed=3, characters=1027,
                                                 minimum_correct=1007, exact_reencrypted_bodies=9,
                                                 controls=3, required_keyless_sizes=list(SIZES),
                                                 remainder="Any differences must have equivalent legal "
                                                 "re-encryption. Unique plaintexts require exact recovery.",
                                                 seal="Seal all seven solver outputs before opening answers."),
                              reader=dict(cap_cpu_s=2400, method="Frozen 2097 portfolio per P31",
                                          plan=gate["portfolio_plan"], select="First legal whole-sheet replay"),
                              combined_cap_cpu_s=2400 + proof_cap,
                              entry="wp2110_pipeline.solve_packet",
                              grading="Credit reads selected by the frozen reader. The proof phase "
                              "must certify every control size, and any legal witness fails that control.",
                              proof=dict(cap_cpu_s=proof_cap, sizes=list(SIZES),
                                         order="8 to 16, skipping sizes with a legal portfolio witness.",
                                         schedule="Allocate proportionally to W4 per-size calibration. "
                                         "Pool unused budget and redistribute proportionally; returned OPEN "
                                         "fails a control even if some other sizes were proved.",
                                         observed_cpu_s_by_size={str(r["width"]): r["cpu_s"]
                                             for r in read(OUT / "STAGE1.json")["outcomes"]["W4"]}),
                              job_price=costs, rule=gate)
    assert protocol["status"] == "FROZEN_BEFORE_DRAW"
    if not seed_path.exists():
        write(seed_path, dict(value=token_hex(32)))
        seed_path.chmod(0o600)
    root = read(seed_path)["value"]
    with patch.object(practice, "time_left", remaining):
        sizes = old_gate.draw_sizes(root, list(selection))
        answers = {}
        for label in selection:
            alternates = [books[label + "-alternate"]] if label in fallback else []
            answers[label] = practice.draw(root, label, books[label], sizes[label], alternates)
    geometry = read(GEOMETRY)
    with patch.object(old_gate, "check", practice.check), patch.object(practice, "time_left", remaining), patch.object(
            generator, "check", practice.check):
        controls, w4 = old_gate.draw_controls(answers, root, geometry)
    inputs = {name: (answer["glyphs"], name) for name, answer in answers.items()} | controls
    order = list(inputs)
    Random(generator.seed(root, "opaque-order")).shuffle(order)
    packets, names = {}, {}
    for name in order:
        glyphs, parent = inputs[name]
        crib = pattern([line[:30] for line in answers[parent]["plaintext"]], 26)[0]
        assert len(glyphs) == 9 and all(a != b for line in glyphs for a, b in pairwise(line))
        opaque = sha256(f"{root}/{name}".encode()).hexdigest()[:20]
        packets[opaque] = practice.packet_at(p37 / "solver" / "inputs" / f"{opaque}.json", glyphs, crib)
        names[opaque] = name
    assert len(packets) == 7
    evaluator = vault / "answers.json"
    write(evaluator, dict(seed=root, identities=names, answers=answers, w4=w4))
    evaluator.chmod(0o600)
    checkpoint("P37_PACKETS", status="SEALED_UNRUN", panel="P37", packets=packets,
               protocol=pin(OUT / "P37_FREEZE.json"), evaluator=pin(evaluator), opaque_order=list(packets),
               plants=4, controls=3, solver_calls=0)


def decide(selection, fallback):
    begin("STAGE2")
    stage1 = read(OUT / "STAGE1.json")
    gate = read(OUT / "PREREG.json")["gate"]
    witness_sizes = sorted(row["width"] for row in stage1["outcomes"]["W4"] if row["status"] == "WITNESS")
    budget = stage1["w4_proof_budget_with_margin_cpu_s"]
    sealable = (not witness_sizes and all(stage1["all_successor_keyless"].values()) and
                budget <= gate["proof_cap_ceiling_cpu_s"])
    costs = price(budget if sealable else gate["proof_cap_ceiling_cpu_s"], frozen=sealable)
    write(OUT / "EYE_PRICE.json", costs)
    if witness_sizes:
        longer_cribs(witness_sizes[0])
        status = "WITNESS_P37_NOT_SEALED"
    elif sealable:
        if not selection:
            checkpoint("STAGE2_DECISION", status="QUALIFIED", proof_cap_cpu_s=budget, costs=costs)
            return
        seal(selection, fallback, budget, costs)
        status = "P37_SEALED_UNRUN"
    else:
        status = "OPEN_P37_NOT_SEALED" if budget is None else "BUDGET_OR_TREE_P37_NOT_SEALED"
    checkpoint("STAGE2", status=status, witness_sizes=witness_sizes, frozen_proof_cap_cpu_s=budget if sealable else None,
               p37_sealed=status == "P37_SEALED_UNRUN", price=pin(OUT / "EYE_PRICE.json"), eye_glyphs_accessed=False)


if __name__ == "__main__":
    environment(WORK / "tmp")
    labels = ("EN1", "FI1", "EN2", "FI2")
    ids = [int(i) for i in sys.argv[1:]]
    assert len(ids) in (0, 4, 6)
    selection = {name: (number, name[:2]) for name, number in zip(labels, ids)}
    fallback = {name: (number, "FI") for name, number in zip(("FI1", "FI2"), ids[4:])}
    decide(selection, fallback)
