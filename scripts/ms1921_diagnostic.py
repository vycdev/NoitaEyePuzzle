"""Replay frozen W4 controls and measure the support-oracle threshold at 360."""

from collections import Counter
from datetime import datetime, timezone
import os
from pathlib import Path
import subprocess
import sys

from cd1917_intake import audit, awake, pin, read, support, write
from pi1920_run import inner_command, policy_free, wire, witnesses

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/menuseed_1921"
OUT = ROOT / "results/menuseed_1921_20261127"
REPRODUCE = os.environ.get("MS1921_REPRODUCE") == "1"
if REPRODUCE:
    WORK = OUT / "generated/reproduction"
    OUT = WORK / "receipts"
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
RF = ROOT / "results/resetfirst_1913_20261127/rf1913_STAGE0.json"
WD = LANE3 / "results/wide360_1909_20261127/wd1909_STAGE0.json"
PLANTS = ("FA-360", "FB-360")
STAGE_LIMIT = 1200
TOTAL = 10800

os.environ.update(TMPDIR=str(WORK / "tmp"), PYTHONPYCACHEPREFIX=str(WORK / "tmp"),
                  OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
                  MKL_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")


def receipt(name):
    return OUT / f"ms1921_{name}.json"


def initialize_reproduction():
    if not REPRODUCE:
        raise ValueError("Use MS1921_REPRODUCE=1 to write separate rehearsal receipts.")
    (WORK / "tmp").mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    path = receipt("START")
    if path.exists():
        raise FileExistsError(path)
    start = awake()
    write(path, dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                     awake_origin=start, awake_cap_seconds=TOTAL, clock="CLOCK_UPTIME_RAW",
                     stage0_awake_cap_seconds=STAGE_LIMIT, stage1_awake_cap_seconds=STAGE_LIMIT,
                     solver_workers=1))


def origin():
    return read(receipt("START"))["awake_origin"]


def record(name, **fields):
    path = receipt(name)
    if path.exists():
        raise FileExistsError(path)
    value = dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                 awake_seconds=round(awake() - origin(), 3), **fields)
    write(path, value)
    print(name, value.get("status"), value["awake_seconds"], flush=True)
    return value


def begin(stage, cap):
    now = awake()
    end = min(now + cap, origin() + TOTAL - 30)
    if stage == "STAGE0":
        end = min(end, origin() + STAGE_LIMIT)
    if end <= now:
        raise TimeoutError(stage)
    record(stage + "_START", status="RUNNING", awake_end=end)
    return end


def pinned(base, spec):
    path = base / spec["path"]
    observed = pin(path)
    assert (observed["bytes"], observed["sha256"]) == (spec["bytes"], spec["sha256"]), path
    return path


def load_case(tag):
    specs = read(RF)["inputs"][tag]
    paths = {field: pinned(ROOT, specs[field]) for field in ("packet", "truth")}
    return read(paths["packet"]), read(paths["truth"])


def menu_source(tag):
    if tag == "FA-480":
        receipt_path = ROOT / "results/jointmenu_1896_20261127/jm1896_FA_MENUS.json"
        return pinned(ROOT, read(receipt_path)["domains"]["arms"]["B"]["input"])
    return pinned(LANE3, read(WD)["decks"][tag]["menus"]["B"])


def menu_positions(packet, options):
    """Retain first-listed order when several permutations move the same slots."""
    assert len(options) == packet["a"]
    fixed = dict(packet["moves"])
    identity = list(range(packet["n"]))
    converted = []
    for row, moves in enumerate(options):
        supports = {}
        for rank, move in enumerate(moves, 1):
            assert sorted(move) == identity
            if row in fixed:
                assert move == fixed[row]
            sites = tuple(support(move))
            assert len(sites) in (0, 2, 3, 4)
            supports.setdefault(sites, rank)
        converted.append(supports)
    return converted


def equivalent_ranks(packet, truth, options):
    """Replay each single-row change along the complete planted message."""
    import numpy as np

    n = packet["n"]
    reset = np.asarray(truth["q"], dtype=np.int16)
    advance = (np.asarray(truth["T"], dtype=np.int16) + 1) % n
    for row, moves in enumerate(options):
        live = np.arange(len(moves))
        alternate = (np.asarray(moves, dtype=np.int16) + 1) % n
        for plain, cipher in zip(truth["plaintext"], packet["ciphertext"], strict=True):
            if not live.size:
                break
            decks = np.tile(reset, (len(live), 1))
            for letter, glyph in zip(plain, cipher, strict=True):
                keep = decks[:, packet["sites"][letter]] == glyph
                if not keep.all():
                    live, decks = live[keep], decks[keep]
                if not live.size:
                    break
                if letter == row:
                    decks = np.take_along_axis(decks, alternate[live], axis=1)
                else:
                    decks = decks[:, advance[letter]]
        yield (live + 1).tolist()


def run_oracle(label, packet, truth, supplied, cap, end):
    folder = WORK / label
    folder.mkdir()
    files = tuple(folder / name for name in ("puzzle.txt", "keys.jsonl", "search.json"))
    policy = policy_free(packet)
    for row, sites in supplied.items():
        policy[row] = 0, sites
    wire(files[0], packet, truth["q"], policy)
    command = inner_command(files, cap, end)
    with (folder / "native.log").open("x") as log:
        subprocess.run(command, stdout=log, stderr=log, check=True,
                       timeout=max(1, end - awake() + 5))
    engine = read(files[2])
    status = engine["status"]
    record(label + "_DECISION", status=status, engine=engine,
           supplied_rows=sorted(supplied), input=pin(files[0]), witness=pin(files[1]))
    keys = witnesses(files[1])
    assert len(keys) == engine["keys"] and (status == "KEY") == bool(keys)
    result = dict(case=label, status=status, supplied_rows=sorted(supplied),
                  cpu_seconds=engine["solver_cpu_seconds"], nodes=engine["nodes"],
                  anchors=engine["max_static_routes_matched"], reads=engine["max_reads"])
    if keys:
        key, = keys
        assert key["q"] == truth["q"] and all(support(key["T"][r]) == sites for r, sites in supplied.items())
        result["replay"] = audit(packet, key)
        result["correct_letters"] = sum(x == y for left, right in
                                        zip(key["plaintext"], truth["plaintext"], strict=True)
                                        for x, y in zip(left, right, strict=True))
    print(label, status, result["cpu_seconds"], result.get("correct_letters"), flush=True)
    return result


def intake():
    end = begin("STAGE0", STAGE_LIMIT)
    cd = ROOT / "results/clampdfs_1917_20261127/cd1917_FREEZE.json"
    pi = ROOT / "results/posinfer_1920_20261127/pi1920_FREEZE.json"
    frozen_cd, frozen_pi = read(cd), read(pi)
    assert frozen_cd["engine_version"] == "cd1917-v1"
    assert frozen_pi["version"] == "pi1920-v1"
    pins = [*frozen_cd["sources"], frozen_cd["binary"], *frozen_pi["source"],
            frozen_pi["binary"], frozen_pi["inner_source"], frozen_pi["instrumented_inner"],
            frozen_pi["diagnostic"]]
    for spec in pins:
        pinned(ROOT, spec)
    packet, truth = load_case("FA-480")
    supplied = {row: support(move) for row, move in enumerate(truth["T"])}
    replay = run_oracle("arm-P-FA-480", packet, truth, supplied, 120, end)
    assert replay["correct_letters"] == 1027 and replay["replay"]["messages"] == 9
    cases = {}
    for tag, expected in zip(PLANTS, (12, 14), strict=True):
        packet, truth = load_case(tag)
        physical = audit(packet, truth)
        assert physical["letters"] == 1027 and physical["messages"] == 9
        source = menu_source(tag)
        options = read(source)
        converted = menu_positions(packet, options)
        equiv = list(equivalent_ranks(packet, truth, options))
        rows = []
        historical = read(WD.parent / f"wd1909_RECALL_{tag}.json")
        for row, (moves, positions, ranks) in enumerate(zip(options, converted, equiv, strict=True)):
            planted = tuple(support(truth["T"][row]))
            equiv_sets = {tuple(support(moves[rank - 1])) for rank in ranks}
            assert all(value in positions for value in equiv_sets)
            first = ranks[0] if ranks else None
            assert first == historical["rows"][row]["first_equivalent_rank"]
            chosen = (planted if planted in positions else
                      min(equiv_sets, key=positions.__getitem__) if equiv_sets else None)
            rows.append(dict(row=row, listed_moves=len(moves), distinct_sets=len(positions),
                             planted_set_present=planted in positions,
                             equivalent_move_set_count=len(equiv_sets),
                             replay_equivalent_true_set_present=chosen is not None,
                             first_equivalent_move_rank=first,
                             oracle_set_menu_rank=None if chosen is None else positions[chosen]))
        count = sum(row["replay_equivalent_true_set_present"] for row in rows)
        cases[tag] = dict(menu=pin(source), planted_replay=physical, rows=rows, true_set_rows=count,
                          exact_planted_set_rows=sum(row["planted_set_present"] for row in rows),
                          equivalent_move_rows=sum(bool(ranks) for ranks in equiv),
                          expected=expected, passes=abs(count - expected) <= 1)
    passed = all(case["passes"] for case in cases.values())
    assert awake() < end
    record("STAGE0", status="PASS" if passed else "CONVERSION_MISMATCH",
           freeze_receipts=[pin(cd), pin(pi)], verified=pins, arm_p=replay, cases=cases)


def diagnostic():
    intake = read(receipt("STAGE0"))
    assert intake["status"] == "PASS"
    end = begin("STAGE1", STAGE_LIMIT)
    outcomes = {}
    for tag in PLANTS:
        packet, truth = load_case(tag)
        freq = Counter(x for line in packet["crib"] for x in line if x is not None)
        rank = sorted(range(1, packet["a"]), key=lambda row: (-freq[row], row))
        converted = menu_positions(packet, read(menu_source(tag)))
        menu_oracle = {}
        for item in intake["cases"][tag]["rows"]:
            menu_rank = item["oracle_set_menu_rank"]
            if menu_rank is not None:
                row = item["row"]
                menu_oracle[row] = list(next(positions for positions, rank in converted[row].items()
                                             if rank == menu_rank))
        cases = {label: {row: support(truth["T"][row]) for row in rows}
                 for label, rows in (("all", range(packet["a"])), ("20", rank[:20]), ("13", rank[:13]))}
        cases["recalled"] = menu_oracle
        outcomes[tag] = {}
        for label, supplied in cases.items():
            if awake() >= end:
                break
            outcomes[tag][label] = run_oracle(f"{tag}-{label}", packet, truth, supplied, 120, end)
    finished = all(len(cases) == 4 for cases in outcomes.values())
    admitted = [tag for tag, cases in outcomes.items() if cases.get("recalled", {}).get("status") == "KEY"]
    record("STAGE1", status=("ADMIT" if admitted else "HOLD") if finished else "TIME_LIMIT",
           admitted=admitted, solver_cpu_cap_seconds=120,
           counts="20 and 13 are additional to fixed row 0. All and recalled include row 0 when present.",
           cases=outcomes)


if __name__ == "__main__":
    {"init": initialize_reproduction, "intake": intake, "diagnostic": diagnostic}[sys.argv[1]]()
