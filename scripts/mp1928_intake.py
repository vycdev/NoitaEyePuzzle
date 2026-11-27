"""Audit pinned, opened synthetic W4 inputs for step 1928."""
from collections import Counter
from pathlib import Path
from shutil import copy2
import subprocess
import sys

from cd1917_intake import audit, support
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

WORK = ROOT / "generated/menupos_1928"
OUT = ROOT / "results/menupos_1928_20261127"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
SEALED = LANE2 / "results/sealjm_1902_20261127"
JOINT = LANE2 / "results/jointmenu_1896_20261127"
DECK = ROOT / "results/deckwithheld_1923_20261127"
LEARN = ROOT / "results/learnfree_1925_20261127"
CASES = ("S1", "S2", "S3", "S4")
CONTROLS = ("FA-480", "FB-480")


def receipt(label):
    return OUT / f"mp1928_{label}.json"


def checkpoint(label, **fields):
    row = dict(utc=utc(), awake_seconds=round(awake() - read(receipt("START"))["awake_origin"], 3),
               **fields)
    write(receipt(label), row)
    print(label, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(stage, seconds):
    now = awake()
    start = read(receipt("START"))["awake_origin"]
    deadline = min((start if stage == 0 else now) + seconds, start + 10_800 - 120)
    if now >= deadline:
        raise TimeoutError(f"Stage {stage} awake limit")
    checkpoint(f"STAGE{stage}_START", status="RUNNING", awake_deadline=deadline)
    return deadline


def external(spec, clone=LANE2):
    path = clone / spec["path"]
    verify(spec, path)
    return path


def localize(spec, subdir, filename=None):
    source = external(spec)
    path = WORK / subdir / (filename or source.name)
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        copy2(source, path)
    return verify(spec, path)


def read_spec(spec):
    return read(ROOT / verify(spec)["path"])


def pools(case, menu_spec, truth=None, exact_move_misses=()):
    menu = read_spec(menu_spec)
    identity = list(range(len(menu[0][0])))
    sets, proven_misses = [], []
    for x, options in enumerate(menu):
        counts = Counter()
        assert len(set(map(tuple, options))) == len(options)
        for move in options:
            assert sorted(move) == identity
            moved = tuple(support(move))
            assert len(moved) in (0, 2, 3, 4) and (x or not moved)
            counts[moved] += 1
        sets.append(sorted(counts.keys() | {()}, key=lambda item: (len(item), item)))
        if x in exact_move_misses and all(count == 9 for moved, count in counts.items() if len(moved) == 4):
            # The plant uses exactly four moved positions on every mutable row.
            # A set with all nine derangements in the union cannot conceal a
            # missed four-position move. This also covers pools with no such sets.
            proven_misses.append(x)
    path = WORK / "inputs" / f"{case}.sets.json"
    write(path, sets)
    result = dict(pool=pin(path), pool_sizes=list(map(len, sets[1:])),
                  four_position_pool_sizes=[sum(len(item) == 4 for item in row) for row in sets[1:]],
                  certified_uncovered_without_vault=proven_misses)
    if truth is not None:
        result["missing_move_rows"] = [x for x in range(1, len(menu)) if truth["T"][x] not in menu[x]]
        result["uncovered_rows"] = [x for x in range(1, len(menu))
                                    if tuple(support(truth["T"][x])) not in sets[x]]
    return result


def native_replay(freeze, deadline):
    item = freeze["cases"]["FA-480_all"]
    folder = WORK / "replay"
    folder.mkdir(exist_ok=True)
    binary = ROOT / verify(freeze["binary"])["path"]
    wire = ROOT / verify(item["wire"])["path"]
    keys, stats, pilot = [folder / name for name in ("keys.jsonl", "stats.json", "pilot.json")]
    subprocess.run([str(binary), "first", str(wire), str(keys), str(stats), "120", "0", str(deadline),
                    str(pilot)], check=True, timeout=max(1, deadline - awake()))
    original = read(DECK / "dw1923_FA-480_all_DECISION.json")
    verify(original["witnesses"], keys)
    key = read(keys)
    packet = read_spec(freeze["local_input_materials"]["FA-480"]["packet"])
    truth = read_spec(freeze["local_input_materials"]["FA-480"]["truth"])
    return dict(native=read(stats), correct=sum(x == y for a, b in zip(key["plaintext"], truth["plaintext"])
                                                for x, y in zip(a, b)),
                starting_cards=sum(x == y for x, y in zip(key["q"], truth["q"])),
                replays=audit(packet, key)["messages"], keys=pin(keys))


def inputs():
    freeze_dw = read(DECK / "dw1923_FREEZE.json")
    freeze_ls = read(LEARN / "ls1925_FREEZE.json")
    for freeze, names in ((freeze_dw, ("source", "binary", "driver", "patch", "intake", "checks")),
                          (freeze_ls, ("source", "binary", "controller", "patch"))):
        for name in names:
            verify(freeze[name])
        for item in freeze.get("inherited_sources", []):
            verify(item)
    for spec in freeze_ls["frozen_cases"].values():
        verify(spec["wire"])
    for spec in freeze_dw["cases"].values():
        verify(spec["wire"])
    proto = read(SEALED / "PROTOCOL.json")
    for spec in proto["method_pins"]:
        verify(spec)
    for tag, record in read(SEALED / "STAGE1.json")["decisions"].items():
        if tag.removesuffix("-shuffle") in CASES:
            verify(record, SEALED / f"DECISION_{tag}.json")
    lifted = read(SEALED / "LIFT_FINNISH.json")
    assert proto["vaults"]["finnish"] == lifted["vault"]
    vault = LANE2 / lifted["vault"]["path"]
    vault_stat = vault.stat()
    assert vault_stat.st_size == lifted["vault"]["bytes"]
    try:
        verify(lifted["vault"], vault)
        answers = read(vault)
        vault_result = {"status": "VERIFIED", "spec": lifted["vault"]}
    except PermissionError:
        answers = None
        vault_result = dict(status="PERMISSION_DENIED", spec=lifted["vault"],
                            mode=oct(vault_stat.st_mode & 0o777))
    entries = {}
    opened = read(SEALED / "STAGE2.json")
    for case in CASES:
        calib, shuffle = (proto["packets"][tag] for tag in (case, case + "-shuffle"))
        pair = {}
        for tag, spec in ((case, calib), (case + "-shuffle", shuffle)):
            menu_receipt = SEALED / f"MENU_{tag}.json"
            decision = SEALED / f"DECISION_{tag}.json"
            assert pin(decision)["sha256"] == lifted["decision_digests"][tag]
            verify(read(decision)["menu"], menu_receipt)
            menu_record = read(menu_receipt)
            pair[tag] = {k: localize(spec[k], "inputs") for k in ("packet", "mask")}
            pair[tag]["supply"] = spec["supply"]["effective"]
            pair[tag]["menu"] = menu_record["choices"]["arms"]["B"]["input"]
        assert pair[case]["menu"]["sha256"] == pair[case + "-shuffle"]["menu"]["sha256"]
        old = opened["decks"][case]["diagnostic"]["planted_rows_missing_from_union"]
        pair[case]["exact_move_missing_from_verified_opened_receipt"] = old
        entries.update(pair)
        if answers:
            path = WORK / "inputs" / f"{case}.truth.json"
            write(path, answers[case]["key"])
            entries[case]["truth"] = pin(path)
    for case in CONTROLS:
        tag = "FA" if case == "FA-480" else case
        archived = read(JOINT / f"jm1896_{tag}_MENUS.json")
        deck = read(JOINT / "jm1896_INTAKE.json")["decks"][case[:2]]
        entries[case] = {k: localize(deck["frozen"]["480"][k], "inputs") for k in ("packet", "mask")}
        entries[case]["truth"] = localize(deck["truth"], "inputs")
        entries[case]["supply"] = sum(x is not None for line in read_spec(entries[case]["packet"])["crib"]
                                      for x in line)
        menu = external(archived["domains"]["arms"]["B"]["input"])
        entries[case]["menu"] = pin(menu)
        entries[case].update(pools(case, entries[case]["menu"], read_spec(entries[case]["truth"])))
    return entries, vault_result, freeze_dw


def regenerate(cases, entries, deadline):
    """Replay only the pinned proposer. Archive byte equality is required."""
    import jm1896_run as joint
    import sj1902_run as blind
    from sj1902_watchdog import sampled_cpu

    proto = read(SEALED / "PROTOCOL.json")
    for spec in proto["code"]:
        verify(spec)
    for name, spec in proto["assets"].items():
        target = WORK / "assets" / name
        target.parent.mkdir(exist_ok=True)
        if not target.exists():
            copy2(external(read(JOINT / "jm1896_FREEZE.json")["assets"][name]), target)
        verify(spec, target)
    blind.WORK, blind.OUT, blind.SCRIPT = WORK, OUT, Path(__file__).resolve()
    blind.RESERVE = 0
    blind.intake.remaining = lambda: deadline - awake()
    blind.configure()
    joint.prior.runtime.stock.RESERVE = 0
    joint.prior.paired.task_info = sampled_cpu
    sources = {}
    for case in cases:
        tag = blind.start_id(case)
        source = joint.prior.prepare(tag, entries[case])
        for field in ("domains", "prefix", "evidence"):
            verify(read(SEALED / f"ROOT_{case}.json")["entry"][field], ROOT / source[field]["path"])
        sources[tag] = source
    label = "mp1928-" + "-".join(cases)
    saved = WORK / "solve" / f"fl1887_{label}.json"
    if not saved.exists():
        earlier = read(WORK / "solve" / "fl1887_mp1928-replay.json") or {}
        write(saved, {tag: earlier.get(tag, {}) for tag in sources})
    rebuilt = joint.prior.paired.proposals(sources, label)
    for case in cases:
        menu = rebuilt[blind.start_id(case)]
        if menu["status"] != "COMPLETE":
            checkpoint(f"MENU_{case}", status=menu["status"], starts=menu["completed"],
                       proposal_cpu_seconds=menu["cpu_seconds"])
            continue
        packet, mask = (read_spec(entries[case][k]) for k in ("packet", "mask"))
        choices = joint.domains(blind.start_id(case), packet, mask["mask"], menu)
        for arm in ("A", "B"):
            old = read(SEALED / f"MENU_{case}.json")["choices"]["arms"][arm]["input"]
            verify(old, ROOT / choices["arms"][arm]["input"]["path"])
        menu_pin = choices["arms"]["B"]["input"]
        truth = read_spec(entries[case]["truth"]) if "truth" in entries[case] else None
        archived_misses = entries[case]["exact_move_missing_from_verified_opened_receipt"]
        checkpoint(f"MENU_{case}", status="DIGEST_MATCH", starts=menu["completed"],
                   proposal_cpu_seconds=sum(row["timing"]["cpu_seconds"] for row in menu["rows"]),
                   menu=menu_pin, **pools(case, menu_pin, truth, archived_misses))


def stage_zero():
    deadline = begin(0, 1500)
    entries, vault, old = inputs()
    baseline = native_replay(old, deadline)
    upper = {case: len(entries[case]["exact_move_missing_from_verified_opened_receipt"]) for case in CASES}
    # A move in the union necessarily contributes its exact set to the pool.
    status = "PASS_BY_ARCHIVED_UPPER_BOUNDS" if sum(n <= 8 for n in upper.values()) >= 3 else "UNRESOLVED"
    checkpoint("INTAKE", status=status, entries=entries, vault=vault, baseline=baseline,
               gate_A_upper_bounds=upper,
               lane2_resetfirst_present=(LANE2 / "generated/resetfirst_1913").is_dir(),
               lane2_clampdfs_present=(LANE2 / "generated/clampdfs_1917").is_dir())


def finish_intake():
    current = read(receipt("INTAKE"))
    menus = {case: read(receipt(f"MENU_{case}")) for case in CASES}
    upper = current["gate_A_upper_bounds"].copy()
    lower = dict.fromkeys(CASES, 0)
    exact = {case: info["uncovered_rows"] for case, info in menus.items()
             if info and "uncovered_rows" in info}
    for case, info in menus.items():
        if not info or info["status"] != "DIGEST_MATCH":
            continue
        if "certified_uncovered_without_vault" not in info:
            info.update(pools(case, info["menu"], exact_move_misses=
                              current["entries"][case]["exact_move_missing_from_verified_opened_receipt"]))
            write(receipt(f"MENU_{case}"), info)
        source = read(receipt(f"SOURCE_AUDIT_{case}"))
        proven = {int(x) for x, item in source["further_row_tests"].items()
                  if item["certified_uncovered"]} if source else set()
        missed = sorted(set(info["certified_uncovered_without_vault"]) | proven)
        lower[case] = len(missed)
        if len(missed) == upper[case]:
            exact.setdefault(case, missed)
    for case, missed in exact.items():
        lower[case] = upper[case] = len(missed)
    ranked = {case: -i for i, case in enumerate(CASES)}
    selected = next((case for case in reversed(CASES)
                     if all((upper[case], ranked[case]) <= (lower[rival], ranked[rival])
                            for rival in CASES if rival != case)), None)
    gate = sum(length <= 8 for length in upper.values()) >= 3
    reason = ("The synthetic answer vault is mode 000 and cannot be read from the read-only "
              "lane 2 clone. Exact planted moved sets and the original random seeds are in that vault."
              if current["vault"]["status"] == "PERMISSION_DENIED" else
              "One or more menu replays did not complete inside the intake allowance.")
    label = "STAGE0" if not receipt("STAGE0").exists() else "COVERAGE"
    checkpoint(label, status="GATE_A_PASS" if gate else "GATE_A_UNRESOLVED",
               exact_audits=exact, certified_lower_bounds=lower, certified_upper_bounds=upper,
               archive_missing_set_upper_bounds=current["gate_A_upper_bounds"],
               menus=menus, lowest_uncovered_case=selected,
               case_selection_blocker=None if selected else reason,
               exact_set_audit_blocker=None if len(exact) == len(CASES) else reason,
               width_four_generator=pin(ROOT / "scripts/el1774_model.py"))


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "worker":
        from cp1876_pilot import worker
        import cp1876_pilot
        cp1876_pilot.WORK = WORK
        worker(*sys.argv[2:])
    else:
        environment(WORK / "tmp")
        if action == "intake":
            stage_zero()
        elif action == "menus":
            stage, *cases = sys.argv[2:]
            deadline = read(receipt(f"STAGE{stage}_START"))["awake_deadline"]
            regenerate(cases, read(receipt("INTAKE"))["entries"], deadline)
        elif action == "finish-intake":
            finish_intake()
        else:
            raise ValueError(action)
