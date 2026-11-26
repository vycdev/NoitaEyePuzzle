"""Register and test fresh found-site practice decks after the pilot passes."""
import argparse
from hashlib import sha256
import re
import secrets
import stat
from unittest.mock import patch
from urllib.request import Request, urlopen

from fs1795_checks import blind_packet, seed
from fs1795_replay import OUT, RULE, WORK, checkpoint, configure
from fs1795_run import inspect_grade, solve_case
from fs1795_sites import grade, select
from ft1578_runtime import ROOT, free_disk, pin, read, verify, write
from se1731_panel import confirm_pushed, git, publish

FREEZE = OUT / "fs1795_freeze.json"
OPEN = ("open-en0", "open-fi0", "open-en1", "open-fi1")
OPEN_NULL = {"open-en0-shuffle": "open-en0"}
PROBE = dict(after_start=18, cpu_seconds=125, minimum_hits=820)
SEALED = ("sealed-en0", "sealed-fi0", "sealed-en1", "sealed-fi1")
SEALED_NULLS = {"sealed-en-shuffle": "sealed-en0", "sealed-fi-shuffle": "sealed-fi0"}
BOOKS = {
    "en0": (2305, "A Set of Six", "Joseph Conrad", "English"),
    "en1": (394, "Cranford", "Elizabeth Cleghorn Gaskell", "English"),
    "fi0": (18115, "Veljekset", "Arvid Järnefelt", "Finnish"),
    "fi1": (79167, "Yösalo", "Jalmari Hahl", "Finnish"),
}
STEP = r"177[4-9]|178[0-9]|179[0-3]"
MANIFESTS = ("PROTOCOL.json", "FREEZE.json", "BOOKS.json", "OPEN_BOOKS.json", "OPENED_PROTOCOL.json",
             "SEALED_PROTOCOL.json", "REPLAYS.json", "SEEDS.json", "POWER_FREEZE.json",
             "STAGE2.json", "STAGE2_INPUTS.json", "REPRODUCE.md")


def sources(h):
    from nj1775_run import mirror, parse_body

    h.require_time()
    git("fetch", "origin", "main")
    version = git("rev-parse", "origin/main").stdout.decode().strip()
    script_names = git("ls-tree", "--name-only", f"{version}:scripts").stdout.decode().splitlines()
    result_names = git("ls-tree", "--name-only", f"{version}:results").stdout.decode().splitlines()
    paths = [f"scripts/{name}" for name in script_names if re.search(rf"(?:{STEP})_", name)]
    for name in result_names:
        if re.search(rf"_(?:{STEP})_20\d{{6}}$", name):
            basis = f"{version}:results/{name}"
            available = set(git("ls-tree", "--name-only", basis).stdout.decode().splitlines())
            paths.extend(f"results/{name}/{file}" for file in MANIFESTS if file in available)
    paths.append("notes/IDEAS.md")
    # Only the shared ledger is consulted for step 1794. Its solver and output
    # paths are deliberately outside this manifest roster.
    prior = {path: git("show", f"{version}:{path}").stdout.decode() for path in paths}
    books = {}
    for tag, (number, title, author, language) in BOOKS.items():
        h.require_time()
        id_ref = re.compile(rf"(?:\bpg[:_-]?|ebooks/|epub/|book[-_ #:]|['\"]id['\"]\s*:\s*)"
                            rf"{number}\b", re.I)
        title_ref = re.compile(rf"(?<![\w]){re.escape(title)}(?![\w])", re.I)
        overlap = [path for path, data in prior.items() if id_ref.search(data) or title_ref.search(data)]
        assert not overlap, (number, title, overlap)
        destination = WORK / "sources" / f"pg{number}.txt"
        mirror_url = mirror(number)
        urls = ((mirror_url.replace("-0.txt", "-8.txt"),) if number == 18115 else ()) + (
            mirror_url, f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
            f"https://www.gutenberg.org/ebooks/{number}.txt.utf-8")
        failures = []
        for url in urls:
            try:
                h.require_time()
                with urlopen(Request(url, headers={"User-Agent": "Synthetic puzzle practice study"}),
                             timeout=16) as stream:
                    raw = stream.read(4_000_001)
                assert 25_000 <= len(raw) <= 4_000_000
                encoding = "iso-8859-1" if url.endswith("-8.txt") else "utf-8-sig"
                wire_sha = sha256(raw).hexdigest()
                public_text = raw.decode(encoding)
                _, body = parse_body(public_text)
                assert len(body) >= 25_000
                first = public_text[:5000]
                metadata = re.search(r"^Language:\s*(\w+)", first, re.M | re.I)
                assert title_ref.search(first)
                if metadata:
                    assert metadata[1].casefold() == language.casefold()
                else:
                    assert re.search(rf"START OF THE PROJECT GUTENBERG EBOOK {number}\b", first, re.I)
                    assert author.split()[-1].casefold() in first.casefold()
                raw = public_text.encode("utf-8")
                normalized = sha256(body.encode()).hexdigest()
                digest = sha256(raw).hexdigest()
                assert not any(digest in data or wire_sha in data or normalized in data for data in prior.values())
            except (OSError, ValueError, AssertionError) as error:
                failures.append(f"{url} {error!r}")
                continue
            destination.write_bytes(raw)
            books[tag] = dict(id=number, title=title, author=author, language=tag[:2],
                              fetch_url=url, wire_sha256=wire_sha, wire_encoding=encoding,
                              catalog=f"https://www.gutenberg.org/ebooks/{number}",
                              raw=pin(destination), normalized_sha256=normalized, normalized_chars=len(body))
            break
        else:
            raise OSError("Public source failed its identity checks. " + " | ".join(failures))
    return dict(books=books, audit_commit=version,
                reviewed=[dict(path=path, sha256=sha256(data.encode()).hexdigest()) for path, data in prior.items()])


def freeze(h, fit, roster):
    pilot = read(OUT / "fs1795_stage1.json")
    assert pilot["status"] == "PASS"
    assert not FREEZE.exists()
    assert set(roster["books"]) == {"en0", "en1", "fi0", "fi1"}
    for source in roster["books"].values():
        verify(source["raw"])
    h.require_time()
    sources = sorted((ROOT / "scripts").glob("fs1795_*.py"))
    row = checkpoint("freeze", status="FROZEN_BEFORE_DRAW", sources=list(map(pin, sources)),
                     rule=read(RULE), rule_file=pin(RULE), roster=roster, cuts=h.CUTS,
                     native_fitter_rule=fit.RULE, native_fitter=pin(fit.LIB),
                     frozen_v4w=pin(h.adapter.FREEZE), proposal_schedule=pin(h.reader.SCHEDULE),
                     opened_order=[OPEN[0], *OPEN_NULL, *OPEN[1:]], matched=OPEN_NULL,
                     early_reader_probe=PROBE,
                     seeds={tag: seed(tag + "/opened") for tag in (*OPEN, *OPEN_NULL)},
                     shuffled="Preserve prefix, protected cells, glyph histogram and zero doubles.",
                     exact_plants_required=3, total_plant_letters=1027, physical_replays_required=9,
                     shuffle_keyless="No legal key in its full reader allowance or exact proof.",
                     gate_credit=False, worker_limit=1, disk_floor_bytes=6 << 30,
                     footprint_bytes=5 << 30,
                     sealed_rule=dict(plants=SEALED, matches=SEALED_NULLS, minimum=3,
                                      letters=1007, replays=9, residuals="certified equivalence",
                                      controls="No readable output in a full-budget shuffle read."))
    files = sorted(OUT.glob("fs1795_*.json"))
    publish("Freeze the free-site reader and register four opened practice decks", [*sources, *files])
    confirm_pushed(FREEZE)
    return row


def lock(path, data):
    assert not path.exists()
    write(path, data)
    commitment = pin(path)
    path.chmod(0)
    assert stat.S_IMODE(path.stat().st_mode) == 0
    return commitment


def unlock(commitment):
    path = ROOT / commitment["path"]
    assert stat.S_IMODE(path.stat().st_mode) == 0
    path.chmod(stat.S_IRUSR)
    try:
        verify(commitment)
        return read(path)
    finally:
        path.chmod(0)


def draw(h, frozen, plants, matches, seeds):
    from nj1606_common import protected_positions, shuffle

    practice, books = h.practice(frozen["roster"]["books"])
    vault = WORK / "evaluator"
    vault.mkdir(mode=0o700, exist_ok=True)
    packets, answers, shuffles = {}, {}, {}
    for tag in plants:
        h.require_time()
        book = books[tag.split("-")[1]]
        with patch.object(h.plants, "seed", lambda label: seed(f"{seeds[tag]}/{label}")):
            packet, key, info = h.plants.draw(practice, book, "L1249", "no-adjacent", tag)
        answers[tag] = lock(vault / f"{tag}.answer.json", dict(packet=packet, key=key, draw=info))
        masked = blind_packet(packet, h.CUTS)
        path = WORK / "inputs" / f"{tag}.blind.json"
        write(path, masked)
        packets[tag] = pin(path)
    for tag, parent in matches.items():
        h.require_time()
        donor = read(ROOT / packets[parent]["path"])
        masked, evidence = shuffle(donor, h.CUTS, protected_positions(), seeds[tag])
        assert masked["ciphertext"] != donor["ciphertext"]
        assert all(a[:cut] == b[:cut] for a, b, cut in zip(
            masked["ciphertext"], donor["ciphertext"], h.CUTS, strict=True))
        path = WORK / "inputs" / f"{tag}.blind.json"
        write(path, masked)
        packets[tag], shuffles[tag] = pin(path), evidence
    return dict(packets=packets, answers=answers, shuffles=shuffles, matches=matches)


def opened(h, fit, roster):
    h.require_time()
    frozen = freeze(h, fit, roster)
    opened_inputs = draw(h, frozen, OPEN, OPEN_NULL, frozen["seeds"])
    checkpoint("opened_inputs", status="ANSWERS_LOCKED", **opened_inputs)
    rule_path = WORK / "inputs/open-fit-rule.json"
    write(rule_path, frozen["native_fitter_rule"])
    decisions, rankings, selections = {}, {}, {}
    deadline = h.ACTIVE
    h.ACTIVE -= 120  # Reserve publication and grading time before closeout.
    try:
        for tag in frozen["opened_order"]:
            try:
                h.require_time()
                packet = read(ROOT / verify(opened_inputs["packets"][tag])["path"])
                supplied = fit.prefix(packet, h.CUTS)
                parent = OPEN_NULL.get(tag)
                if parent:
                    fit_report = rankings.get(parent)
                    if fit_report is None:
                        decisions[tag] = dict(status="MISSING_MATCHED_PROPOSAL")
                        continue
                    ranked, selection = fit_report["ranked"], selections[parent]
                else:
                    bank_fit = fit.caps(tag, supplied, rule_path)
                    ranked = fit.result(bank_fit)
                    if ranked["status"] != "RANKED":
                        decisions[tag] = dict(status=ranked["status"], fit=bank_fit)
                        continue
                    selection = select(supplied, ranked, frozen["rule"], fit.LIB)
                    fit_report = dict(timing=bank_fit["timing"], output=bank_fit["output"], ranked=ranked)
                rankings[tag], selections[tag] = fit_report, selection
                donor = decisions.get(parent)
                if donor is not None and "source" not in donor:
                    donor = None
                trial = solve_case(h, tag, packet, supplied, selection, ranked, frozen["rule"],
                                   donor=donor, probe=None if parent else frozen["early_reader_probe"])
                decisions[tag] = trial | dict(fit={k: v for k, v in fit_report.items() if k != "ranked"},
                                              r_size=len(selection["r"]))
            except TimeoutError:
                decisions[tag] = dict(status="AWAKE_LIMIT")
            checkpoint("opened_progress", status="RUNNING", cases=decisions)
    finally:
        h.ACTIVE = deadline
    path = OUT / "fs1795_opened_decisions.json"
    assert set(decisions) == set(frozen["opened_order"])
    checkpoint("opened_decisions", status="SEALED_BEFORE_GRADING", cases=decisions,
               answers=opened_inputs["answers"], freeze=pin(FREEZE))
    publish("Seal the five free-site practice decisions before grading", [
        path, OUT / "fs1795_opened_inputs.json", OUT / "fs1795_opened_progress.json"])
    revision = confirm_pushed(path)
    rows = {}
    for tag in OPEN:
        h.require_time()
        truth = unlock(opened_inputs["answers"][tag])
        packet = read(ROOT / opened_inputs["packets"][tag]["path"])
        decision = decisions[tag]
        score = inspect_grade(packet, truth["key"], decision)
        coverage = grade(selections[tag], rankings[tag]["ranked"], truth["packet"]) if tag in rankings else None
        rows[tag] = decision | dict(grade=score, coverage=coverage, miss=None if score["exact"] else (
            "awake limit" if decision["status"] in {"AWAKE_LIMIT", "SESSION_LIMIT"} else
            "wrong key found" if decision["status"] == "LEGAL_KEY" else
            "coverage miss" if coverage is not None and not coverage["covered"] else "search cap"))
    shuffle, = OPEN_NULL
    null = decisions[shuffle]
    keyless = null["status"] in {"CPU_CAP", "SEARCH_CAP", "PROVED_KEYLESS"} and not null.get("witness")
    score = sum(row["grade"]["exact"] for row in rows.values())
    incomplete = any(row["status"] in {"AWAKE_LIMIT", "SESSION_LIMIT"} for row in decisions.values())
    status = "AWAKE_LIMIT" if incomplete else "PASS" if score >= 3 and keyless else "FRESH_STOP"
    return checkpoint("stage2", status=status, cases=rows | {shuffle: null}, exact=score,
                      shuffle_keyless=keyless, decisions_commit=revision, gate_credit=False)


def seal(h, frozen, result):
    assert result["status"] == "PASS"
    h.require_time()
    checkpoint("sealed_start", status="RUNNING")
    vault = WORK / "sealed-seeds"
    vault.mkdir(mode=0o700, exist_ok=True)
    seeds = {tag: secrets.randbits(64) for tag in (*SEALED, *SEALED_NULLS)}
    commitment = lock(vault / "fs1795_private_seeds.json", seeds)
    seed_path = OUT / "fs1795_sealed_seeds.json"
    checkpoint("sealed_seeds", status="LOCKED_BEFORE_DRAW", seed_file=commitment)
    publish("Commit the locked free-site practice seeds", [seed_path, OUT / "fs1795_stage2.json"])
    intake = draw(h, frozen, SEALED, SEALED_NULLS, seeds)
    projection = sum(row["fit"]["timing"]["awake_seconds"] +
                     sum(r["timing"]["awake_seconds"] for r in row["root_trials"]) +
                     row["proposal_awake_seconds"] + row["reader_cpu_seconds"]
                     for tag, row in result["cases"].items() if tag in OPEN)
    path = OUT / "fs1795_sealed_panel.json"
    checkpoint("sealed_panel", status="SEALED_UNREAD", **intake, seed_file=commitment,
               order=[*SEALED, *SEALED_NULLS], freeze=pin(FREEZE),
               estimated_one_worker_seconds=round(projection + 2 * 900),
               projection_basis="Four opened plant costs plus two full-budget suffix-shuffle reads",
               searches=0, opened_answers=0,
               lift_rule="After all six decisions reach origin, chmod u+r on the named seed and "
                         "answer files only. Verify each SHA-256 and byte count against the pushed "
                         "commitments. A mismatch voids the panel. Grade only after all checks pass.")
    publish("Seal four found-site synthetic decks and two matched shuffles", [
        path, OUT / "fs1795_sealed_start.json"])
    confirm_pushed(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("roster", nargs="?", help="Audited public-source roster with two English and two Finnish books")
    args = parser.parse_args()
    h, fit = configure()
    assert read(OUT / "fs1795_stage1.json")["status"] == "PASS"
    checkpoint("stage2_start", status="RUNNING", free_bytes=free_disk())
    result = opened(h, fit, read(args.roster) if args.roster else sources(h))
    if result["status"] == "PASS":
        seal(h, read(FREEZE), result)
