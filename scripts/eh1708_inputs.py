"""Export the practice packets and keep the evaluator separate."""
import collections
from contextlib import ExitStack
import json
from pathlib import Path
import random
import re
import shutil
import signal
import sys
import unicodedata
from urllib.error import URLError
from urllib.request import Request, urlopen

from ch1704_inputs import audit_domains, hits, rank as archived_rank
from ch1704_solver import Puzzle, diagnose
from cl1466_engine import LayoutCase
from ds1484_packets import encrypt
from ft1578_runtime import ROOT, awake, pin, read, utc, verify, write
from nm1399_run import physical
from rr1702_inputs import GEOMETRY, generate_key, specifications
from rr1702_solver import timed_out, used_rows
import wt1694_solver as smoother
import ch1704_inputs
import ch1704_native

WORK = ROOT / "generated/exacthit57_1708"
OUT = ROOT / "results/exacthit57_1708_20261123"
OLD = ROOT / "generated/corehit57_1704"
LONG = ROOT / "generated/wholetextlong_1700/inputs"
HIST = ROOT / "results/fulltextlong_1578_20261122/generated/inputs/evaluator"
OLD_OUT = ROOT / "results/corehit57_1704_20261123"
BOOK = WORK / "eh1708_pg13140.txt"
BOOK_URLS = ("https://www.gutenberg.org/cache/epub/13140/pg13140.txt",
             "https://www.gutenberg.org/files/13140/13140-0.txt",
             "https://raw.githubusercontent.com/GITenberg/Hanna_13140/master/13140-8.txt")
BOOK_CATALOGUE = "https://www.gutenberg.org/ebooks/13140"
SEEDS = dict(text=1708057, key=1708058, geometry_retry_text=[1708059, 1708061])
STARTS = (("fresh-k4", 4, 170811), ("fresh-k5", 5, 170812),
          ("fresh-k6a", 6, 170813), ("fresh-k6b", 6, 170814))
DEV = ("pilot-k4", "pilot-k5", "pilot-k6a", "pilot-k6b")
MAIN = ("57-fi-full", "57-fi-null", "57-en-full")
REG = "43-en-prior-pilot-k2"
PLANTS = ("43-en-full", "57-fi-full", "57-en-full", "83-fi-full", "57-fi-pilot")
FRESH = "fresh-57-fi"
NATIVE = WORK / "eh1708_root.dylib"
RANKER = WORK / "eh1708_rank.dylib"


def file(label, suffix):
    return WORK / f"eh1708_{label}.{suffix}"


def inputs(label):
    packet_label = ("57-fi-pilot" if label in DEV else FRESH if label.startswith("fresh-k")
                    else "43-en-full" if label == REG else label)
    return file(packet_label, "packet.json"), file(packet_label, "root.json"), file(label, "first.json")


def native(scratch):
    ch1704_native.NATIVE_LIBRARY = NATIVE
    return ch1704_native.NativeRoot(scratch)


def fit_first(label):
    packet, _, first = inputs(label)
    case = smoother.stock.load_case(packet)
    soft = file(label, "soft.npz")
    metadata = smoother.smooth(case, soft)
    ch1704_inputs.RANKER = RANKER
    proposal, ranks = archived_rank(case, soft)
    write(first, dict(proposal, replay=hits(case, proposal["guess"]), smoothing=metadata))
    return proposal, ranks


def archive(destination, deadline):
    manifest = read(OLD_OUT / "FREEZE.json")
    source_pins = {row["path"]: row for row in manifest["assets"]}
    for name, dest in (("root.dylib", NATIVE), ("rank.dylib", RANKER)):
        source = OLD / f"ch1704_{name}"
        verify(source_pins[str(source.relative_to(ROOT))], source)
        shutil.copyfile(source, dest)
    old_pilot = read(OLD_OUT / "PILOT_INPUTS.json")
    old_reg = read(OLD_OUT / "STAGE0_REGRESSION.json")["trial"]
    copy_specs = [*old_reg["inputs"], *old_pilot["real_first"]["inputs"]]
    for row in old_pilot["starts"]:
        copy_specs.extend(row["inputs"])
    for paths in manifest["inputs"].values():
        copy_specs.extend(paths)
    pins = {Path(spec["path"]).name: spec for spec in copy_specs}
    copied = {}
    needed = {path for label in (*PLANTS, *MAIN, *DEV, REG) for path in inputs(label)}
    needed.remove(inputs("83-fi-full")[2])  # Assemble this first choice only when authorized.
    for dest in sorted(needed):
        name = dest.name.replace("eh1708_", "ch1704_", 1)
        source = OLD / name
        if name in pins:
            verify(pins[name], source)
        shutil.copyfile(source, dest)
        copied[dest.name] = pin(dest)
    replay = {}
    for label in ("43-en-full", *MAIN):
        packet, _, first = inputs(label)
        replay[label] = hits(smoother.stock.load_case(packet), read(first)["guess"])
    assert [(row["same"], row["supplied"]) for row in replay.values()] == [
        (985, 1027), (488, 1027), (243, 899), (213, 1027)]

    packet, root, first = inputs(REG)
    case = smoother.stock.load_case(packet)
    proposal = read(first)
    trace, witness = [], []
    clock = awake()

    def save(entry, key):
        trace.append(entry)
        if key is not None:
            witness.append(key)

    with ExitStack() as stack:
        puzzle = Puzzle(stack, case, read(root), proposal["guess"], deadline, native(file("reg", "native")))
        status, bound, choices, pending = diagnose(puzzle, dict(enumerate(proposal["margins"])),
                                                   2, deadline, save)
    assert status == "CERTIFIED" and list(map(sorted, choices)) == [[21, 24]] and not pending
    certificate = file("regression", "witness.json")
    write(certificate, witness[0])
    write(destination, dict(utc=utc(), status="PASS", replay=replay, sources=copy_specs,
                            copied=copied, binaries=list(map(pin, (NATIVE, RANKER))),
                            regression=dict(seconds=awake()-clock, lower_bound=bound, releases=[21,24],
                                            journal=trace, witness=pin(certificate))))


def roundtrips(destination):
    source = read(ROOT / "results/wholetext57_1694_20261123/FREEZE.json")["inputs"]["units"]
    evaluator = {
        "57-fi-pilot": OLD / "ch1704_57-fi-pilot.evaluator.json",
        "83-fi-full": HIST / "83-fi-full.json",
    }
    results = {}
    for label in PLANTS:
        path = evaluator.get(label, LONG / "evaluator" / f"{label}.json")
        if label in source:
            verify(source[label]["answer"], path)
        packet, root, _ = inputs(label)
        case = smoother.stock.load_case(packet)
        key = read(path)
        physical(case.packet(), key, key["plaintext"], case.names, case.moves)
        masks = audit_domains(case, read(root), key)
        results[label] = dict(messages=len(case.crib), letters=sum(map(len, case.crib)),
                              masks=masks, forward=True, backward=True)
    write(destination, results)


def old_profile(destination):
    trials = {row["label"]: row for row in read(OLD_OUT / "STAGE2.json")["trials"]}
    rows = []
    for label in DEV:
        trial = trials[label]
        if "timing" not in trial:
            rows.append(dict(label=label, status="NOT_LAUNCHED"))
            continue
        path = OLD / f"ch1704_{label}.events.jsonl"
        verify(trial["journal"], path)
        history = [json.loads(line) for line in path.read_text().splitlines()]
        shutil.copyfile(path, file(label, "archived-cores.jsonl"))
        packet, root, first = inputs(label)
        proposal = read(first)
        repair = minimize = 0.0
        exact_minimization_replays = 0
        with ExitStack() as stack:
            case = smoother.stock.load_case(packet)
            puzzle = Puzzle(stack, case, read(root), proposal["guess"], awake() + 180,
                            native(file(label, "profile")))
            for event in history:
                start = awake()
                status, _, raw, method = puzzle.query(puzzle.all_rows - set(event["freed"]), 0)
                repair += awake() - start
                assert status == "UNSAT" and method == event["method"]
                start = awake()
                core, checks = puzzle.minimize(raw, dict(enumerate(proposal["margins"])), method)
                minimize += awake() - start
                exact_minimization_replays += (sorted(core) == event["core"]
                                               and checks == event["minimization_checks"])
        logged = sum(event["seconds"] for event in history)
        row = dict(label=label, historical_awake_seconds=trial["timing"]["awake_seconds"],
                   historical_cpu_seconds=trial["timing"]["cpu_seconds"], historical_branch_seconds=logged,
                   historical_unlogged_seconds=trial["timing"]["awake_seconds"]-logged,
                   repair_replay_seconds=repair, minimization_replay_seconds=minimize,
                   core_count=len(history), exact_minimization_replays=exact_minimization_replays,
                   core_checks=sum(e["minimization_checks"] for e in history))
        rows.append(row)
        write(destination, rows)


def fresh_plant(destination):
    errors = []
    for url in BOOK_URLS:
        try:
            with urlopen(Request(url, headers={"User-Agent": "Noita practice research"}), timeout=16) as source:
                raw = source.read(2_000_000)
            if b"START OF THE PROJECT GUTENBERG" not in raw and b"START OF THIS PROJECT GUTENBERG" not in raw:
                raise ValueError("Source is missing the Gutenberg start marker")
            BOOK.write_bytes(raw)
            break
        except (OSError, URLError, ValueError) as error:
            errors.append(f"{url}: {error}")
    else:
        raise RuntimeError("Public book download failed: " + " | ".join(errors))
    try:
        body = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        body = raw.decode("iso-8859-1")
    start = re.search(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*", body, re.I)
    end = re.search(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*", body, re.I)
    assert start and end and start.end() < end.start()
    body = unicodedata.normalize("NFKD", body[start.end():end.start()].lower())
    body = re.sub("[^a-z]+", " ", "".join(c for c in body if not unicodedata.combining(c))).strip()
    assert len(body) > 5000

    sky = read(GEOMETRY)
    scope = dict(collections=collections, random=random, L=sky["lengths"], A=27,
                 NODES=sky["opening_tree"], PAIRS=sky["opening_pairs"], geometry=lambda: sky)
    specifications("eg1279_common.py", {"Union", "partition"}, scope)
    specifications("eg1279_priors.py", {"lcp"}, scope)
    specifications("eg1279_generator.py", {"source", "tree_source"}, scope)
    corpus = [26 if c == " " else ord(c)-97 for c in body]
    structural_rejections = []
    for text_seed in [SEEDS["text"], *SEEDS["geometry_retry_text"]]:
        try:
            text, _ = scope["source"](corpus, text_seed, "P")
            break
        except AssertionError:
            structural_rejections.append(text_seed)
    else:
        raise ValueError("Frozen seeds failed the source geometry checks")
    n, a = 57, 27
    readers = [n * x // a for x in range(a)]
    key = generate_key(n, readers, SEEDS["key"])
    key["plaintext"] = text
    cipher = encrypt(text, key["q"], key["T"], readers)
    case = LayoutCase(n, a, {}, {0: list(range(n))}, cipher, text, "-", "-", readers)
    physical(case.packet(), key, text, case.names, case.moves)
    assert all(scope["lcp"](cipher[i], cipher[j]) == d for i, j, d in scope["PAIRS"])
    packet, root, _ = inputs(FRESH)
    write(packet, dict(vars(case), names=[], moves=[[0, case.moves[0]]]))
    # No row from the key is pinned by the root exporter.
    result = native(file(FRESH, "native.base")).propagate(case, key["T"], ())
    assert result and result["status"] == "ROOT_COMPLETE"
    write(root, dict(status=result["status"], root_domains=result["root_domains"]))
    truth_path = file(FRESH, "evaluator.json")
    write(truth_path, key)
    truth_path.chmod(0o600)

    proposal, ranks = fit_first(FRESH)
    eligible = {}
    for x in used_rows(case):
        for rank_id, row in enumerate(ranks[x][2:], start=3):
            if row != key["T"][x]:
                changed = key["T"].copy()
                changed[x] = row
                if encrypt(text, key["q"], changed, readers) != cipher:
                    eligible[x] = rank_id, row
                    break
    evaluator, starts = {}, []
    for label, count, seed in STARTS:
        changed = sorted(random.Random(seed).sample(sorted(eligible), count))
        assert all(changed != prev["rows"] for prev in evaluator.values())
        damaged = key["T"].copy()
        for x in changed:
            damaged[x] = eligible[x][1]
        guess = dict(T=damaged, q=proposal["guess"]["q"])
        write(inputs(label)[2], dict(guess=guess, margins=proposal["margins"], replay=hits(case, guess)))
        evaluator[label] = dict(rows=changed, ranks=[eligible[x][0] for x in changed])
        starts.append(dict(label=label, corruptions=count, seed=seed, inputs=list(map(pin, inputs(label)))))
    grade_path = file("fresh-starts", "evaluator.json")
    write(grade_path, evaluator)
    grade_path.chmod(0o600)
    write(destination, dict(catalogue=BOOK_CATALOGUE, download=url, source=pin(BOOK), seeds=SEEDS,
                            chosen_text_seed=text_seed, structural_rejections=structural_rejections,
                            starts=starts, known_key_roundtrip=True, messages=len(text),
                            masks_allow_key=audit_domains(case, result, key),
                            evaluators=list(map(pin, (truth_path, grade_path))),
                            real_first=read(inputs(FRESH)[2])["replay"]))


def grade(destination, decisions_path):
    # Only run after the controller writes the complete sealed decision table.
    decisions = read(Path(decisions_path))
    assert decisions["status"] == "SEALED"
    fresh_truth = file(FRESH, "evaluator.json")
    selected = read(file("fresh-starts", "evaluator.json")) if "STAGE3" in decisions_path else {}
    historical = {
        **{name: LONG / "evaluator" / f"{name}.json" for name in ("57-fi-full", "57-en-full")},
        "83-fi-full": HIST / "83-fi-full.json",
    }
    graded = {}
    for row in decisions["trials"]:
        label, case_label = row["label"], row["case"]
        if case_label == "57-fi-null" or row.get("inputs") is None:
            continue
        packet, _, source = inputs(case_label)
        case = smoother.stock.load_case(packet)
        truth = read(fresh_truth if label in selected else historical[case_label])
        physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
        first = read(source)["guess"]
        usable = set(used_rows(case))

        def differences(key):
            changed = {x for x in range(case.a) if key["T"][x] != truth["T"][x]}
            return dict(used_wrong=sorted(changed & usable), total_wrong=len(changed),
                        reset_names_wrong=sum(a != b for a,b in zip(key["q"], truth["q"], strict=True)))

        original = differences(first)
        if label in selected:
            assert original["used_wrong"] == selected[label]["rows"]
        wrong = set(original["used_wrong"])
        assert row["lower_bound"] <= len(wrong)
        if row.get("journal") is not None:
            journal = ROOT / row["journal"]["path"]
            verify(row["journal"], journal)
            with journal.open() as stream:
                for line in stream:
                    if not line.endswith("\n"):
                        continue
                    event = json.loads(line)
                    if event["arm"] == "seed":
                        assert all(wrong.intersection(core) for core in event["cores"])
                    elif "core" in event:
                        assert wrong.intersection(event["core"])
        comparison = dict(first=original, used_rows=len(usable), all_recorded_cores_met=True)
        if label in selected:
            comparison["alternative_ranks"] = selected[label]["ranks"]
        if row["status"] == "CERTIFIED" and case_label != "83-fi-full":
            verify(row["result"])
            witness = read(ROOT / row["result"]["path"])["certificate"]
            physical(case.packet(), witness, witness["plaintext"], case.names, case.moves)
            assert witness["plaintext"] == truth["plaintext"]
            comparison["witness"] = dict(differences(witness), all_nine_exact=True)
        graded[label] = comparison
    write(destination, graded)


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, timed_out)
    action, destination, *args = sys.argv[1:]
    actions = dict(archive=archive, roundtrips=roundtrips, profile=old_profile, fresh=fresh_plant,
                   first83=lambda dest: write(dest, fit_first("83-fi-full")[0]["menu_sizes"]),
                   grade=grade)
    actions[action](Path(destination), *(map(float, args) if action == "archive" else args))
