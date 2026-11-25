"""Freeze and run the opened whole-text unknown-layout practice panel."""

import hashlib
from importlib.metadata import version
import re
import subprocess
import sys
from time import process_time
from urllib.request import urlopen
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, free_disk, pin, read, verify, write
from jl1778_data import ARCHIVE, OUT, PILOT, WORK, document_hash, input_files, packet_for, setup, used_counts
from jl1778_legal import build, finite_checks, legal
import jl1778_outer as outer
import jl1778_pilot as pilot
from jl1778_signal import HORIZON, SURVIVAL, Residual
import lr1776_data as archived_draw
from nj1775_run import book_identity, mirror, parse_body
import w83_1758_runtime as runtime

BOOKS = {
    "fi": (78782, "Minun Marttani : Kertomus", "Arvid Järnefelt", "Finnish"),
    "en": (1342, "Pride and Prejudice", "Jane Austen", "English"),
}
FRESH = {"fresh-fi-l1249": ("fi", "L1249"), "fresh-en-w4": ("en", "W4")}
NULL = "fresh-en-w4-letter-shuffle"
OPTIONAL = "en-l1249"
CASE_CPU = 1500
CASE_AWAKE = 1950
LAYOUT_CPU = 35
CAPS = dict(root=24, proposal=185, exact=175, ranked=95)
BRIDGE_START = 11
BRIDGE_ITERATIONS = 104


def git(*args):
    free_disk()
    return subprocess.check_output(["git", *args], cwd=ROOT).decode().strip()


def seed(label):
    return int.from_bytes(hashlib.sha256(f"JOINTLAYOUT_1778/{label}".encode()).digest()[:8], "big")


def book_records(value):
    if "title" in value:
        yield value
    else:
        for child in value.values():
            yield from book_records(child)


def sources():
    pins = [*archived_draw.PREVIOUS, ARCHIVE / "PROTOCOL.json"]
    excluded = []
    for path in pins:
        prior = read(path)
        excluded.extend(book_records(prior.get("books", prior.get("public_sources"))))

    books = {}
    for lang, (number, title, author, language) in BOOKS.items():
        path = WORK / "sources" / f"pg{number}.txt"
        urls = [mirror(number), f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
                f"https://www.gutenberg.org/ebooks/{number}.txt.utf-8"]
        failures = []
        for url in urls:
            try:
                with urlopen(url, timeout=25) as stream:
                    payload = stream.read(4_000_001)
                assert 1_000 < len(payload) <= 4_000_000
                raw = payload.decode("utf-8-sig")
                header, body = parse_body(raw)
                language_line = re.search(r"^Language:\s*(\w+)", header, re.I | re.M)
                assert language_line[1].lower() == language.lower() if language_line else (
                    f"EBOOK {number} ***" in raw[:1024])
                assert len(body) >= 25_000
                path.write_bytes(payload)
                break
            except (AssertionError, OSError, UnicodeError, ValueError) as error:
                failures.append(f"{url}: {error}")
        else:
            raise OSError("; ".join(failures))
        book = dict(id=number, title=title, author=author, language=lang, fetch_url=url,
                    catalog=f"https://www.gutenberg.org/ebooks/{number}", raw=pin(path),
                    normalized_sha256=hashlib.sha256(body.encode()).hexdigest(), normalized_chars=len(body))
        for old in excluded:
            assert all(x != y for x, y in zip(book_identity(book), book_identity(old), strict=True)), (book, old)
        books[lang] = book
        excluded.append(book)
    return books, list(map(pin, pins))


def child(law, label, args, cap, deadline):
    original = subprocess.Popen

    def launch(command, **kwargs):
        assert command[5] == str(ROOT / "scripts/w83_1758_worker.py")
        command[5] = str(ROOT / "scripts/jl1778_joint_worker.py")
        command.insert(7, law)
        return original(command, **kwargs)

    with patch.object(runtime, "ASSETS", WORK / "assets" / law), patch.object(runtime.subprocess, "Popen", launch):
        worker = runtime.Worker(label, args, cap, awake_cap=min(deadline-awake(), 2*cap+5))
    result = worker.wait()
    if result["status"] == "ERROR":
        log = ROOT / result["log"]["path"]
        raise RuntimeError(f"{label}: {log.read_text()[-5000:]}")
    return result


def grade(packet, key, law):
    details = archived_draw.physical(packet, key, law)
    assert key["plaintext"] == packet["crib"]
    assert all(legal(row, x, 83, law) for x, row in enumerate(key["T"]))
    return dict(exact_reencryption=True, legal_key=True, physical=details)


def controls():
    checked = {}
    for tag in PILOT:
        law = "L1249" if tag.endswith("l1249") else "W4"
        known = WORK / "inputs" / f"{tag}.truth.json"
        truth = read(known)
        files = input_files(f"joint-control-{tag}")
        packet = packet_for(tag, truth["sites"])
        write(files[0], packet)
        deadline = awake() + 170
        root = child(law, f"joint-control-{tag}-root", ("root", 4, *files), 35, deadline)
        assert root["status"] == "FINISHED" and read(files[1])["root_consistent"]
        output = WORK / "solve" / f"joint-control-{tag}.json"
        key = child(law, f"joint-control-{tag}-known", ("known", 4, *files, known, output), 85, deadline)
        assert key["status"] == "FINISHED" and read(output)["status"] == "PASS"
        checked[tag] = dict(root=root, known=key, internal=read(output), independent=grade(packet, truth, law))
    return checked


def prepare():
    assert read(OUT / "STAGE1.json")["status"] == "POWER_PASS"
    runtime.begin("STAGE2")
    books, disjoint = sources()
    assets = build()
    oracles = finite_checks()
    known = controls()
    schedule = read(pilot.SCHEDULE)
    schedule["starts"][pilot.START_INDEX] = dict(schedule["starts"][BRIDGE_START], iterations=BRIDGE_ITERATIONS)
    short = WORK / "assets/joint_schedule.json"
    write(short, schedule)
    code = [pin(ROOT / "scripts" / f"jl1778_{name}.py") for name in
            ("audit", "data", "joint", "joint_worker", "legal", "outer", "pilot", "signal", "worker")]
    dependencies = [pilot.SCHEDULE, pilot.REPAIR, archived_draw.FRAME, ARCHIVE / "PROTOCOL.json",
                    ROOT / "scripts/w83_1758_rank.cpp", ROOT / "scripts/w83_1758_sat.py",
                    ROOT / "scripts/w83_1758_worker.py", ROOT / "scripts/w83_1758_common.py",
                    ROOT / "scripts/w83_1758_runtime.py", ROOT / "scripts/ft1578_runtime.py"]
    freeze = dict(clock=read(OUT / "START.json"), pilot=pin(OUT / "STAGE1.json"), code=code,
                  dependencies=[pin(path) for path in dependencies], books=books, disjoint_from=disjoint,
                  draw={tag: dict(language=lang, law=law, prose_seed=seed(tag + "/prose"),
                                  reader_seeds=[seed(f"{tag}/{i}/reader") for i in range(64)],
                                  key_seeds=[seed(f"{tag}/{i}/key") for i in range(64)])
                        for tag, (lang, law) in FRESH.items()},
                  draw_rule="First natural zero-double result of at most 64 paired layout/key draws per fixed prose.",
                  null=dict(tag=NULL, parent="fresh-en-w4", law="W4", seed=seed(NULL + "/shuffle"),
                            rule="Shuffle letters within each message, keep the nine ciphertexts unchanged."),
                  optional=dict(tag=OPTIONAL, rule="Run from ciphertext plus whole text if 2,050 awake seconds remain."),
                  layout=dict(horizon=HORIZON, survival=SURVIVAL, anchor="most frequent used reader, ties by label",
                              beam=outer.BEAM_WIDTH, orders=outer.ORDERS, refine=outer.REFINE,
                              candidates=outer.CANDIDATES, seed=outer.SEED, exact_reset_precheck=True),
                  oracle=dict(caps=CAPS, proposal_index=BRIDGE_START, proposal_iterations=BRIDGE_ITERATIONS,
                              schedule=pin(short), library_products=assets["products"],
                              rule="Three layouts in residual order. Stop at first independently replayed legal key."),
                  limits=dict(cpu_seconds=CASE_CPU, awake_seconds=CASE_AWAKE, layout_cpu_seconds=LAYOUT_CPU,
                              footprint_bytes=runtime.LIMIT, disk_floor_bytes=6 << 30, workers=1),
                  grade="Nine-message exact replay with exact plant-law rows and cyclic non-adjacency. "
                        "A single rotation must align all used sites and the set of unused sites. "
                        "Report used-reader errors independently. An exhausted cap is unresolved.",
                  versions={name: version(name) for name in ("numpy", "scipy", "python-sat")})
    write(OUT / "FREEZE.json", freeze)
    runtime.checkpoint("STAGE2", status="READY_TO_PUSH", freeze=pin(OUT / "FREEZE.json"),
                       assets=assets, finite_checks=oracles, supplied_key_controls=known)


def draw_panel(freeze):
    books = freeze["books"]
    prose = archived_draw.source_practice(books)
    marks = {}
    source_packets = {}
    with patch.object(archived_draw, "seed", seed):
        for tag, (lang, law) in FRESH.items():
            packet, key, info = archived_draw.draw(prose, books[lang], law, "no-adjacent", tag)
            saved = freeze["draw"][tag]
            i = info["attempts"] - 1
            assert (info["seed"], info["reader_seed"], info["key_seed"]) == (
                saved["prose_seed"], saved["reader_seeds"][i], saved["key_seeds"][i])
            source = {k: packet[k] for k in ("ciphertext", "crib")}
            source_packets[tag] = source
            path = WORK / "inputs" / f"{tag}.infer.json"
            answer = WORK / "inputs" / f"{tag}.truth.json"
            write(path, source)
            write(answer, dict(key, sites=packet["sites"]))
            marks[tag] = dict(info, packet=pin(path), answer=pin(answer),
                              ciphertext_sha256=document_hash(source["ciphertext"]))
        parent = source_packets[freeze["null"]["parent"]]
        shuffled = archived_draw.shuffled(parent, NULL)
        path = WORK / "inputs" / f"{NULL}.infer.json"
        write(path, shuffled)
        marks[NULL] = dict(packet=pin(path), ciphertext_sha256=document_hash(shuffled["ciphertext"]),
                           changed_per_message=[sum(x != y for x, y in zip(a, b, strict=True))
                                                for a, b in zip(parent["crib"], shuffled["crib"], strict=True)])
    return marks


def layout_grade(packet, proposed, planted):
    used = set(used_counts(packet))
    unused = set(range(27)) - used
    result = []
    for rotation in range(83):
        shifted = [(site + rotation) % 83 for site in proposed]
        wrong = [x for x in sorted(used) if shifted[x] != planted[x]]
        extras = len({shifted[x] for x in unused} - {planted[x] for x in unused})
        result.append((len(wrong), extras, rotation, wrong))
    errors, extras, rotation, wrong = min(result)
    return dict(used_site_errors=errors, used_sites=len(used), unused_set_errors=extras, rotation=rotation,
                used_error_letters=wrong, equivalent_layout=errors == extras == 0)


def solve_case(tag, law, *, is_null=False):
    start_cpu = process_time()
    deadline = min(awake() + CASE_AWAKE, awake() + runtime.remaining() - runtime.RESERVE)
    packet = read(WORK / "inputs" / f"{tag}.infer.json")
    layout_in, layout_out = [WORK / "solve" / f"joint-{tag}.{kind}.json" for kind in ("layout-in", "layout-out")]
    write(layout_in, dict(packet, a=27))
    timing = child(law, f"joint-{tag}-layout", ("layout", layout_in, layout_out), LAYOUT_CPU, deadline)
    layout = read(layout_out) if timing["status"] == "FINISHED" else None
    branch_cpu = timing["cpu_seconds"]
    attempts = []
    result = dict(law=law, legal_key=False, exact_reencryption=False, layout_worker=timing, layout=layout,
                  selected=None, status="UNRESOLVED")

    if layout and layout["status"] == "PROVED_KEYLESS":
        result["status"] = "PROVED_KEYLESS"
        assert outer.reset_contradiction(packet) == layout["witness"]
    elif layout:
        def run_child(label, args, cap, end):
            nonlocal branch_cpu
            available = CASE_CPU - branch_cpu - (process_time() - start_cpu) - 1
            assert available > 1, "Per-case CPU budget exhausted"
            timing = child(law, label, args, min(cap, available), end)
            branch_cpu += timing["cpu_seconds"]
            return timing

        for row in layout["candidates"]:
            if awake() >= deadline or branch_cpu >= CASE_CPU - 1:
                break
            label = f"joint-{tag}-layout{row['rank']}"
            with patch.multiple(pilot, checked_timing=run_child, grade_certificate=grade):
                attempt = pilot.solve(label, packet_for(tag, row["sites"]), law, deadline,
                                      caps=CAPS, schedule=WORK / "assets/joint_schedule.json")
            attempts.append(dict(row, solver=attempt))
            if attempt["legal_key"]:
                result.update(status="CERTIFIED", legal_key=True, exact_reencryption=True,
                              selected=row["rank"], layout_method="reader beam with conditional site refits")
                break

    if not is_null:
        truth = read(WORK / "inputs" / f"{tag}.truth.json")
        grade(packet_for(tag, truth["sites"]), truth, law)
        residual = Residual(dict(packet, a=27))
        result["planted_residual"] = residual.score(truth["sites"])
        for row in attempts:
            row["grade"] = layout_grade(packet, row["sites"], truth["sites"])
        measured = next((row for row in attempts if row["rank"] == result["selected"]), None)
        measured = measured or next(iter(attempts), None)
        result["layout_grade"] = measured["grade"] if measured else None
        result["pass"] = bool(result["legal_key"] and result["layout_grade"]["equivalent_layout"])
    result["attempts"] = attempts
    result["cpu_seconds"] = branch_cpu + process_time() - start_cpu
    assert result["cpu_seconds"] <= CASE_CPU
    return result


def run_panel(commit):
    assert read(OUT / "STAGE1.json")["status"] == "POWER_PASS"
    freeze_path = OUT / "FREEZE.json"
    freeze = read(freeze_path)
    assert git("show", f"{commit}:{freeze_path.relative_to(ROOT)}").encode() == freeze_path.read_bytes().rstrip(b"\n")
    git("merge-base", "--is-ancestor", commit, "origin/main")
    for spec in (*freeze["code"], *freeze["dependencies"], *freeze["disjoint_from"],
                 freeze["oracle"]["schedule"], *freeze["oracle"]["library_products"]):
        verify(spec)
    runtime.checkpoint("FREEZE_PUSH", status="PUSHED_BEFORE_DRAW", commit=commit,
                       origin_main=git("rev-parse", "origin/main"), freeze=pin(freeze_path))
    runtime.begin("STAGE3")
    runtime.checkpoint("DRAWS", status="OPENED_PRACTICE", cases=draw_panel(freeze))
    cases = {}
    for tag, (_, law) in (*FRESH.items(), (NULL, ("en", "W4")), (OPTIONAL, ("en", "L1249"))):
        if tag == OPTIONAL and runtime.remaining() < 2050:
            cases[tag] = dict(status="OPTIONAL_AWAKE_RESERVE")
            continue
        runtime.begin(f"CASE_{tag}")
        cases[tag] = solve_case(tag, law, is_null=(tag == NULL))
        runtime.checkpoint(f"CASE_{tag}", **cases[tag])
    runtime.checkpoint("STAGE3", status="COMPLETE", cases={tag: dict(status=case["status"],
                       result=pin(OUT / f"CASE_{tag}.json") if "cpu_seconds" in case else None,
                       cpu_seconds=case.get("cpu_seconds")) for tag, case in cases.items()},
                       fresh_passes=sum(cases[tag]["pass"] for tag in FRESH),
                       null_key_found=cases[NULL]["legal_key"])


if __name__ == "__main__":
    setup()
    runtime.WORK, runtime.OUT, runtime.ASSETS = WORK, OUT, WORK / "assets"
    if sys.argv[1:] == ["prepare"]:
        prepare()
    else:
        action, commit = sys.argv[1:]
        assert action == "run"
        run_panel(commit)
