"""Run the paired copy-tie trial with the original W4 proposal and exact search."""

from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
from shutil import copy2
import subprocess
import sys
from time import process_time
from unittest.mock import patch

import ctw1873_practice as prior
from ft1578_runtime import ROOT, awake, environment, pin, read, task_info, utc, verify, write
from se1731_panel import checked, confirm_pushed, git

WORK = ROOT / "generated/copypilot_1876"
OUT = ROOT / "results/copypilot_1876_20261126"
INPUT = ROOT / "generated/copytiew4_1873"
PREVIOUS = ROOT / "results/copytiew4_1873_20261126"
FREEZE = ROOT / "results/w4repair_1784_20261125/FREEZE.json"
TAGS = prior.PILOT
PILOT_ARMS = tuple(f"{tag}-{arm}" for tag in TAGS for arm in ("untied", "tied"))
READER_CAP = 2400
CPU_LIMIT = 18000
CPU_RESERVE = 30
AWAKE_RESERVE = 360
CPU_START = process_time()
CHILD_CPU = 0.0
RUNNER = RUNTIME = None


def receipt(label):
    return OUT / f"cp1876_{label}.json"


def local(group, name):
    return WORK / group / f"cp1876_{name}"


def remaining():
    start = read(receipt("START"))
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def cpu_spent():
    return CHILD_CPU + process_time() - CPU_START


def checkpoint(label, **data):
    record = dict(utc=utc(), awake_seconds=round(14400 - remaining(), 3),
                  remaining_awake_seconds=round(remaining(), 3), **data)
    write(receipt(label), record)
    print(label, data.get("status"), record["awake_seconds"], flush=True)
    return record


def begin(stage, **data):
    if remaining() <= AWAKE_RESERVE:
        raise TimeoutError("Awake time reserved for closeout")
    checkpoint(f"{stage}_START", status="RUNNING", **data)


def input_pin(tag, kind):
    path = INPUT / "inputs" / f"ctw1873_{tag}.{kind}.json"
    manifest = read(PREVIOUS / "ctw1873_CLOSEOUT.json")["retained_files"]
    return verify(next(spec for spec in manifest if ROOT / spec["path"] == path), path)


def cuts(crib):
    return [row.index(None) if None in row else len(row) for row in crib]


def clean_prefix(packet):
    crib = [row[:cut] + [None] * (len(row) - cut)
            for row, cut in zip(packet["crib"], cuts(packet["crib"]), strict=True)]
    return packet | {"crib": crib}


def repair_prefixes(case):
    """Give only reset-anchored prefixes to the original repair heuristic."""
    return [(text[:k], glyphs[:k])
            for text, glyphs, k in zip(case.crib, case.ciphertext, cuts(case.crib), strict=True)]


def book_body(book):
    from cz1759_sources import normalize
    import re

    text = checked(book["raw"]).read_text(encoding="utf-8-sig")
    _, body, _ = re.split(r"^\*\*\* (?:START|END) OF [^\n]+\*\*\*\s*$", text, maxsplit=2, flags=re.M)
    prose = normalize(body)
    assert sha256(prose.encode()).hexdigest() == book["normalized_sha256"]
    return prose


def replay_1873(tag):
    """Derive the evaluator answer without changing or opening its locked file."""
    from el1774_model import Practice
    import lw1780_data
    from nj1775_model import bank

    book = read(PREVIOUS / "ctw1873_SOURCES.json")["books"][tag]
    original = read(checked(input_pin(tag, "untied")))
    model = Practice(read(prior.FRAME)["framing"], {book["id"]: book_body(book)})
    with patch.object(lw1780_data, "bank", lambda _, s: bank("floor", s)):
        packet, key, _ = lw1780_data.draw(model, book, prior.seed(tag, "deck"), cuts(original["crib"]))
    assert packet == original
    answer = read(PREVIOUS / "ctw1873_STAGE1.json")["cases"][tag]["files"]["key"]
    answer_path = ROOT / answer["path"]
    assert answer_path.stat().st_mode & 0o777 == 0
    payload = (json.dumps(key, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    assert len(payload) == answer["bytes"] and sha256(payload).hexdigest() == answer["sha256"]
    return packet, key


def known_control():
    from lw1780_layout import physical

    packet, key = replay_1873("en0")
    tied = read(checked(input_pin("en0", "tied")))
    result = physical(packet, key, frozen_law=False)
    assert result == physical(tied, key, frozen_law=False)
    assert all(result[field] for field in ("forward", "reverse", "decoded"))
    write(local("inputs", "roundtrip.json"), dict(tag="en0", answer_digest_matched=True, **result))


def stage0():
    global CHILD_CPU
    begin("STAGE0")
    old = read(PREVIOUS / "ctw1873_STAGE0.json")
    verify(old["prior_receipt"])
    inherited = read(ROOT / old["prior_receipt"]["path"])
    assert inherited["reader_commit"] == old["reader_commit"] == prior.READER
    assert len(inherited["code_pins"]) == old["code_files"] == 119
    for spec in [inherited["reader_freeze"], *inherited["code_pins"]]:
        prior.pinned_version(spec, prior.READER)
    for revision, specs in old["additional_pins"].items():
        for spec in specs:
            prior.pinned_version(spec, revision)
    for field in ("framing", "trim", "detector"):
        verify(old[field])
    assert len(old["native_assets"]) == 18
    assets = {}
    for name, spec in old["native_assets"].items():
        target = WORK / "assets" / name
        copy2(checked(spec), target)
        assets[name] = verify(spec, target)

    packets = {tag: {kind: input_pin(tag, kind) for kind in ("untied", "tied", "windows")} for tag in TAGS}
    arm_checks = {}
    for tag, files in packets.items():
        original, tied, windows = (read(checked(files[k])) for k in ("untied", "tied", "windows"))
        assert original | {"crib": tied["crib"]} == tied
        assert original == clean_prefix(original) and sum(cuts(original["crib"])) == 600
        copied, added, contested, conflict = prior.copy_letters(original["crib"], windows["trimmed"])
        assert [list(cell) for cell in added] == windows["added"] and copied == tied["crib"]
        assert len(added) == {"en0": 60, "en1": 68, "fi0": 47}[tag] and not contested and not conflict
        arm_checks[tag] = dict(added=len(added), contiguous_tied=sum(cuts(tied["crib"])),
                               same_ciphertext=True, differences_only_recorded_copies=True)

    before = os.times()
    subprocess.run([sys.executable, "-B", __file__, "known"], cwd=ROOT, check=True, timeout=120)
    after = os.times()
    CHILD_CPU += (after.children_user + after.children_system
                  - before.children_user - before.children_system)
    ledger = [ROOT / filename for filename in (
        "notes/IDEAS.md", "data/research-map.json", "notes/COPYTIEW4_20261126.md",
        "notes/SEALW4NA2_20261125.md", "notes/LETTEREM_20261126.md", "notes/RELEASE720_20261126.md")]
    for path in ledger[:2]:
        assert "COPYPILOT" not in path.read_text(), path
    return checkpoint("STAGE0", status="PASS", code_files=119, reader_commit=prior.READER,
                      preceding_stage0=pin(PREVIOUS / "ctw1873_STAGE0.json"),
                      intake_manifest=pin(PREVIOUS / "ctw1873_CLOSEOUT.json"),
                      native_assets=assets, packets=packets, arms=arm_checks, ledger=list(map(pin, ledger)),
                      known_key=read(local("inputs", "roundtrip.json")),
                      locked_answer_files_opened=0, cpu_seconds=round(cpu_spent(), 6))


def push(title, paths):
    assert not git("diff", "--cached", "--name-only").stdout
    git("add", "--", *paths)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], cwd=ROOT, check=True)
    git("commit", "-m", title)
    for _ in range(12):
        git("pull", "--rebase", "origin", "main")
        result = git("push", "origin", "main", check=False)
        if result.returncode == 0:
            return confirm_pushed(paths[0])
        print(result.stderr.decode().strip(), flush=True)
    raise RuntimeError("Origin rejected 12 pull/rebase/push attempts")


def freeze():
    assert read(receipt("STAGE0"))["status"] == "PASS"
    settings = checkpoint(
        "PROTOCOL", status="FROZEN_BEFORE_PROPOSALS", stage0=pin(receipt("STAGE0")), arms=PILOT_ARMS,
        code=pin(Path(__file__).resolve()), solver="1791 W4 / wr1784@5abe84da8",
        starts=read(FREEZE)["start_order"], selection="Frozen hits, loss, start ID over contiguous known prefixes",
        sparse_wiring="Unchanged joint and continuation stages consume maximal contiguous prefixes. "
        "The frozen observed adjacent-pair filter takes the whole tied crib in ranking and root export. "
        "Exact reading consumes the entire tied crib. The native root propagates only reset-anchored paths.",
        shuffle=dict(source="en0-tied", seed=prior.seed("en0", "cp1876/shuffle"),
                     rule="Freeze all supplied cells and all maximal detected window cells plus their nearest neighbors. "
                     "Per-message shuffle the remaining glyphs under the frozen no-adjacent-repeat shuffler. "
                     "Take the first of at most 256 consecutive seeds with exactly the same detected maximal "
                     "and trimmed windows. Reuse the paired proposal menus only on equal prefix, evidence and root pins."),
        reader=dict(tied_and_shuffle_cap=2400, optional_untied_trigger=4000, optional_untied_cap=2400,
                    optional_untied_rule="Only after primary readers. Equal floor of remaining CPU less 30 divided by "
                    "three, capped at 2400 per deck. Skip if the full remaining CPU allowance cannot fit the awake clock.",
                    total_cpu=CPU_LIMIT, workers=2, awake_closeout_reserve=AWAKE_RESERVE),
        exact_key_rule="A physically legal key that re-encrypts all nine messages exactly. "
        "Planted key identity and exact named text are counted separately.",
        stage1_bar=dict(tied_exact_keys_at_least=2, fewer_wrong_rows_at_least=2, shuffle_keyless=True),
        wrong_rows="Compare all selected rows with the planted rows after all primary decisions are pushed. "
        "Count nonterminal occurrences of each wrong row's letter in original, copied and hidden positions.",
        stage3=dict(tags=prior.FOLLOWUP, supplied=480, min_awake_seconds=6000, min_cpu_seconds=9000,
                    reader_cap=3000, exact_keys_at_least=3, shuffle_keyless=True))
    assert push("Freeze the step 1876 W4 copy-tie pilot",
                [receipt("PROTOCOL"), receipt("START"), receipt("STAGE0_START"), receipt("STAGE0"),
                 Path(__file__).resolve()])
    return settings


def configure():
    import wr1784_rule as rule
    import wr1784_run as runner
    import wr1784_runtime as runtime

    global RUNNER, RUNTIME
    RUNNER, RUNTIME = runner, runtime
    for module in (runner, runtime, rule):
        module.WORK, module.OUT = WORK, OUT
    runtime.ASSETS = rule.ASSETS = WORK / "assets"
    runtime.SOUND_ROOT = rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    runtime.remaining = runner.remaining = remaining
    runtime.RESERVE = runner.RESERVE = AWAKE_RESERVE
    runtime.setup()
    environment(local("cp1876_tmp", "runtime"))
    command = runtime.stock.frozen.command

    def enter_worker(phase, cap, *args):
        argv = command(phase, cap, *args)
        entry = argv.index(str(ROOT / "scripts/wr1784_worker.py"))
        argv[entry:entry + 1] = [str(Path(__file__).resolve()), "worker"]
        if cap is not None and cap > 2400:
            argv[0] = str(WORK / "assets/footprint-3000")
        return argv

    runtime.stock.frozen.command = enter_worker


def worker(*args):
    import wr1784_rule as rule
    import wr1784_worker as frozen

    rule.WORK = WORK
    rule.ASSETS = WORK / "assets"
    rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    if args[1] in {"reader", "oracle"}:
        import rr1702_solver

        with patch.object(rr1702_solver, "prefixes", repair_prefixes):
            return frozen.main(*args)
    if args[1] != "proposal":
        return frozen.main(*args)
    prefix = Path(args[2])
    evidence = read(prefix.with_suffix(".evidence.json"))
    original_rank = rule.ranking
    with patch.object(rule, "ranking", lambda data: original_rank(evidence)):
        return frozen.main(*args)


def shuffle(packet, windows, seed):
    from cr1413_prepare import matched_null

    protected = {(m, i) for m0, p0, m1, p1, width in windows["maximal"]
                 for m, p in ((m0, p0), (m1, p1))
                 for i in range(max(0, p - 1), min(len(packet["crib"][m]), p + width + 1))}
    effective = [[-1 if x is None else x for x in row] for row in packet["crib"]]
    expected = tuple([tuple(window) for window in windows[field]] for field in ("maximal", "trimmed"))
    for attempt in range(256):
        glyphs, evidence = matched_null(packet["ciphertext"], effective, protected, seed + attempt)
        assert all(Counter(a) == Counter(b) for a, b in zip(packet["ciphertext"], glyphs, strict=True))
        if prior.detect(glyphs) == expected:
            return packet | {"ciphertext": glyphs}, dict(seed=seed + attempt, attempt=attempt,
                windows_preserved=True, protected_positions=len(protected), by_message=evidence,
                changed=sum(row["changed"] for row in evidence))
    raise RuntimeError("No window-preserving glyph shuffle in the frozen 256-seed menu")


def prepare(name, packet):
    from s83_1739_work import proposal_inputs

    global CHILD_CPU
    tag = f"cp1876_{name}"
    path = local("inputs", f"{name}.packet.json")
    write(path, packet)
    root, timing = RUNTIME.export_root(tag, path)
    CHILD_CPU += timing["cpu_seconds"]
    wire = local("inputs", f"{name}.contiguous.json")
    write(wire, clean_prefix(packet))
    prefix, _ = proposal_inputs((wire, root), local("inputs", f"{name}.prefix.json"))
    evidence, _ = proposal_inputs((path, root), prefix.with_suffix(".evidence.json"))
    return dict(packet=pin(path), domains=pin(root), prefix=pin(prefix), evidence=pin(evidence),
                root_cpu_seconds=timing["cpu_seconds"], root_consistent=read(root)["root_consistent"],
                known=sum(x is not None for row in packet["crib"] for x in row),
                proposer_known=sum(cuts(packet["crib"])), root_log=timing["log"])


def has_equal_menus(a, b):
    return all(a[field]["sha256"] == b[field]["sha256"] for field in ("domains", "prefix", "evidence"))


def propose(entries, names, state, *, total_cpu=CPU_LIMIT):
    """Account for reaped work while leaving each proposal's iteration schedule intact."""
    global CHILD_CPU
    active = set()
    original = RUNNER.worker

    def observe(*args, **kwargs):
        if cpu_spent() >= total_cpu - CPU_RESERVE:
            raise TimeoutError("Total proposal CPU allowance exhausted")
        job = original(*args, **kwargs)
        active.add(job)
        poll = job.poll

        def sample(stop=False):
            global CHILD_CPU
            live = sum(task_info(child.child.pid)[1] or 0 for child in active)
            result = poll(stop or cpu_spent() + live >= total_cpu - CPU_RESERVE)
            if result is not None and job in active:
                active.remove(job)
                CHILD_CPU += result["cpu_seconds"]
            return result

        job.poll = sample
        return job

    with patch.object(RUNNER, "worker", observe):
        return RUNNER.proposals(entries, tags=names, state_name=f"cp1876_{state}")


def seal_proposals(entries, rows, name, source=None):
    source = source or name
    starts = rows[source]
    assert len(starts) == len(RUNNER.STARTS) == 19
    selection = RUNNER.choose(starts.values())
    return dict(case=name, proposal_source=source, selection=selection, input=entries[name],
                proposal_cpu_seconds=round(sum(row["timing"]["cpu_seconds"] for row in starts.values()), 6)
                if source == name else 0,
                starts=[{k: starts[str(i)][k] for k in ("index", "hits", "loss", "proposal", "soft")}
                        for i in RUNNER.STARTS])


def read_arms(entries, decisions, names, cap, label):
    def launch(name):
        item = entries[name]
        selection = decisions[name]["selection"]
        paths = [checked(row["proposal"]) for row in decisions[name]["starts"]]
        job, output = RUNNER.reader_job(f"cp1876_{name}", checked(item["packet"]),
                                        checked(item["domains"]), selection, paths, cap)
        return job, output, checked(item["packet"])

    def collect(name, job, args, timing):
        global CHILD_CPU
        CHILD_CPU += timing["cpu_seconds"]
        output, packet = args
        data = RUNNER.result(job, output, timing, packet)
        checkpoint(f"{label}_DECISION_{name}", cap_cpu_seconds=cap, **data)
        decisions[name]["reader"] = dict(receipt=pin(receipt(f"{label}_DECISION_{name}")),
                                          status=data["status"], witness=data["witness"],
                                          cpu_seconds=timing["cpu_seconds"], cap=cap,
                                          keyless_at_cap=not data["witness"] and
                                          (data["full_allowance"] or data["status"] == "PROVED_KEYLESS"))
    RUNNER.collect_parallel(names, launch, collect)


def grade(arm, answer, original_crib, added):
    from lw1780_layout import physical

    selected = read(checked(arm["selection"]["proposal"]))
    wrong = [x for x, (a, b) in enumerate(zip(selected["T"], answer["T"], strict=True)) if a != b]
    exposure = {x: Counter() for x in wrong}
    for m, letters in enumerate(answer["plaintext"]):
        for i, x in enumerate(letters[:-1]):
            if x in exposure:
                kind = ("original" if original_crib[m][i] is not None else
                        "copied" if (m, i) in added else "other_hidden")
                exposure[x][kind] += 1
    touches = {str(x): {k: values[k] for k in ("original", "copied", "other_hidden")}
               for x, values in exposure.items()}
    witness = arm.get("reader", {}).get("witness")
    certificate = None
    if witness:
        recovered = read(checked(witness))
        replay = physical(read(checked(arm["input"]["packet"])), recovered, frozen_law=False)
        correct = sum(a == b for row, target in zip(recovered["plaintext"], answer["plaintext"], strict=True)
                      for a, b in zip(row, target, strict=True))
        certificate = dict(replay, correct=correct, exact_plant_key=all(
            recovered[field] == answer[field] for field in ("T", "q")), exact_plaintext=correct == 1027)
    return dict(wrong_rows=wrong, row_touches=touches, certificate=certificate, reader=arm.get("reader"),
                proposal_cpu_seconds=arm["proposal_cpu_seconds"], selected_start=arm["selection"]["index"],
                prefix_matches=arm["selection"]["hits"], root_cpu_seconds=arm["input"]["root_cpu_seconds"])


def trial():
    global CHILD_CPU
    control = "en0-shuffle"
    protocol = read(receipt("PROTOCOL"))
    commit = confirm_pushed(receipt("PROTOCOL"))
    if receipt("READER_WIRING").exists():
        assert confirm_pushed(receipt("READER_WIRING"))
        amended = read(receipt("READER_WIRING"))
        original = git("show", f"{commit}:{protocol['code']['path']}").stdout
        assert sha256(original).hexdigest() == protocol["code"]["sha256"]
        verify(amended["code"])
    else:
        verify(protocol["code"])
    assert list(RUNNER.STARTS) == protocol["starts"]
    for spec in read(receipt("STAGE0"))["native_assets"].values():
        verify(spec)
    CHILD_CPU = read(receipt("STAGE0"))["cpu_seconds"]
    begin("STAGE1", protocol_commit=commit, cpu_spent=cpu_spent())

    packets = {name: read(checked(input_pin(*name.split("-")))) for name in PILOT_ARMS}
    windows = {tag: read(checked(input_pin(tag, "windows"))) for tag in TAGS}
    packets[control], shuffle_details = shuffle(packets["en0-tied"], windows["en0"], protocol["shuffle"]["seed"])
    entries = {name: prepare(name, packet) for name, packet in packets.items()}
    reused = has_equal_menus(entries[control], entries["en0-tied"])
    checkpoint("STAGE1_INPUTS", status="VERIFIED", inputs=entries, shuffle=shuffle_details,
               shuffle_proposals_reused=reused)
    names = PILOT_ARMS if reused else (*PILOT_ARMS, control)
    # Use the unmodified 1791 scheduler with lane-specific names.
    scoped = {f"cp1876_{name}": value for name, value in entries.items()}
    rows = propose(scoped, tuple(f"cp1876_{name}" for name in names), "pilot-proposals", total_cpu=8400)
    rows = {name.removeprefix("cp1876_"): result for name, result in rows.items()}
    decisions = {name: seal_proposals(entries, rows, name, "en0-tied" if name == control and reused else None)
                 for name in (*PILOT_ARMS, control)}
    checkpoint("STAGE1_PROPOSALS", status="SEALED", proposal_state=pin(local("solve", "pilot-proposals.json")),
               cases={name: {k: item[k] for k in ("case", "proposal_source", "selection", "proposal_cpu_seconds")}
                      for name, item in decisions.items()},
               cpu_spent=round(cpu_spent(), 6))
    primary = tuple(f"{tag}-tied" for tag in TAGS) + (control,)
    assert CPU_LIMIT - cpu_spent() >= len(primary) * READER_CAP
    read_arms(entries, decisions, primary, READER_CAP, "STAGE1")
    budget = CPU_LIMIT - cpu_spent()
    optional_cap = min(READER_CAP, int((budget - CPU_RESERVE) // 3))
    optional_run = budget >= 4000 and remaining() > AWAKE_RESERVE + 4 * optional_cap
    checkpoint("STAGE1_PRIMARY", status="COMPLETE", remaining_cpu_seconds=round(budget, 6),
               optional_untied=optional_run, optional_untied_cap=optional_cap if optional_run else None)
    optional = tuple(f"{tag}-untied" for tag in TAGS) if optional_run else ()
    read_arms(entries, decisions, optional, optional_cap, "STAGE1")
    disk_decisions = {name: {k: v for k, v in item.items() if k != "starts"} for name, item in decisions.items()}
    checkpoint("STAGE1_SEALED", status="DECISIONS_COMPLETE", cases=disk_decisions, evaluator_replays=0)
    paths = [receipt(f"STAGE1_DECISION_{name}") for name in (*primary, *optional)]
    sealed = push("Seal the step 1876 W4 pilot decisions",
                  [receipt("STAGE1_SEALED"), receipt("STAGE1_PROPOSALS"), *paths])
    assert all(confirm_pushed(path) == sealed for path in paths)

    grades = {}
    for tag in TAGS:
        original, answer = replay_1873(tag)
        copied = {(m, i) for m, i, _ in windows[tag]["added"]}
        assert all(answer["plaintext"][m][i] == x for m, i, x in windows[tag]["added"])
        paired = {arm: grade(decisions[f"{tag}-{arm}"], answer, original["crib"], copied)
                  for arm in ("untied", "tied")}
        a, b = (set(paired[arm]["wrong_rows"]) for arm in ("untied", "tied"))
        grades[tag] = paired | dict(fewer_wrong_rows=len(b) < len(a), repaired=sorted(a-b),
                                   newly_wrong=sorted(b-a), copied_letters=len(copied),
                                   wrong_copies=0, tied_letters=600 + len(copied))
    legal = sum(bool(g["tied"]["certificate"]) for g in grades.values())
    fewer = sum(g["fewer_wrong_rows"] for g in grades.values())
    null = decisions[control]["reader"]
    passed = legal >= 2 and fewer >= 2 and null["keyless_at_cap"]
    checkpoint("STAGE1", status="PASS" if passed else "BAR_MISS", grades=grades, tied_legal_keys=legal,
               tied_exact_plant_keys=sum(bool(g["tied"]["certificate"] and
                   g["tied"]["certificate"]["exact_plant_key"]) for g in grades.values()),
               tied_fewer_wrong=fewer, shuffle=null, shuffle_changes=shuffle_details,
               optional_untied=optional_run, decision_commit=sealed, cpu_seconds=round(cpu_spent(), 6))


def main(action, *args):
    environment(local("cp1876_tmp", "runtime"))
    if action == "worker":
        return worker(*args)
    if action == "known":
        return known_control()
    if action == "freeze":
        if not receipt("STAGE0").exists():
            stage0()
        return freeze()
    if action == "trial":
        configure()
        return trial()
    raise ValueError(action)


if __name__ == "__main__":
    main(*sys.argv[1:])
