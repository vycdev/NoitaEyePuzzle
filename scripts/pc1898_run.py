"""Run and checkpoint the archived Finnish path-cut benchmark."""

from math import prod
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from pc1898_cut import BINARY, CARD_SPLITS, CUT_CPU, OUT, ROW_SPLITS, TAIL, WORK, cpu, cut, inputs, key_fits, load_launch
from rf1892_run import ORDER, READER_REVISION, archive, decision, locked, packet, path as historical
from se1731_panel import confirm_pushed

AWAKE, TOTAL, READER, RESERVE = 10800, 7000, 1500, 180
STAGE1_CASES = {"S4": "pilot6", "S2": "S2_k6", "S1": "S1_k6", "shuffle": "shuffle_k6"}
COMMAND = "python -B scripts/pc1898_run.py"
CXX = ["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "scripts/pc1898_paths.cpp",
       "-o", str(BINARY.relative_to(ROOT))]
NEAREST = [
    "1294, 1300, 1333, 1340 and 1435 deferred or pruned row entries during search. "
    "1812 lazily transported W4 suffix reads.",
    "1849 used bounded return paths to refute reader sites. "
    "1882 constructed observed move rows during proposal-free exact search.",
    "5abe84da8 already adds arc-level path clauses. This step filters the complete released-row "
    "domains before the reader by propagating card paths with the retained whole-row lists "
    "and joining sound branch domains."
]


def receipt(label):
    return OUT / f"{label}.json"


def now():
    return awake() - read(receipt("start"))["start_awake"]


def begin(label):
    if now() >= AWAKE - RESERVE:
        raise TimeoutError("Awake closeout reserve reached")
    checkpoint(label + "_start", status="RUNNING", free_bytes=free_disk())
    return read(receipt("start"))["start_awake"] + AWAKE - RESERVE


def checkpoint(label, **details):
    elapsed = now()
    result = dict(utc=utc(), awake_seconds=round(elapsed, 3),
                  remaining_awake_seconds=round(AWAKE - elapsed, 3), **details)
    write(receipt(label), result)
    print(label, result.get("status"), result["awake_seconds"], flush=True)
    return result


def load(spec):
    return read(ROOT / verify(spec)["path"])


def intake():
    begin("stage0")
    started = cpu()
    locked()
    packets = {tag: pin(packet(tag)) for tag in ORDER}
    assert packets == read(archive("seal"))["packets"]
    launches = {}
    for label in ("pilot4", "pilot6", "S1_k6", "S2_k6", "shuffle_k6", "oracle_S2"):
        source = historical("launch_" + label)
        launch = read(source)
        for name in ("domain", "manifest", "first"):
            verify(launch[name])
        launches[label] = pin(source)
    from rc1879_moves import key_grade

    trial = read(historical("trial_pilot6"))
    witness = trial["witness"]
    key = load(witness)["key"]
    grade = key_grade(read(packet("S4")), None, key)["replay"]
    assert grade == dict(letters=1027, messages=9, decoded=True, forward=True, reverse=True)
    assert grade["letters"] == trial["grade"]["correct_letters"]
    return checkpoint("stage0", status="PASS", free_bytes=free_disk(), packets=packets, launches=launches,
                      s4_witness=witness, s4_replayed=grade, novelty=NEAREST, vault_locked=True,
                      historical_reader_cpu_seconds=trial["reader_cpu_seconds"],
                      cpu_seconds=round(cpu()-started, 6))


def audited_s4(pkt, witnesses, released):
    from rc1879_moves import key_grade

    def check(tables, counts, retained, paths, trace):
        assert trace["status"] == "COMPLETE"
        report = {}
        for label, key in witnesses.items():
            valid = key_grade(pkt, None, key)
            assert valid["status"] == "key found" and valid["replay"]["messages"] == 9
            admitted = all(tuple(key["T"][x]) in rows for x, rows in retained.items())
            if admitted:
                key_fits(pkt, tables, key, paths)
            report[label] = dict(admitted_by_retained_lists=admitted, replay=valid["replay"],
                                 released_rows_kept=released if admitted else [])
        assert report["pilot6"]["admitted_by_retained_lists"]
        return report

    return check


def stage1():
    from pc1898_toys import checks

    started = cpu()
    deadline = begin("stage1")
    locked()
    assert read(receipt("stage0"))["status"] == "PASS"
    toy = checkpoint("toys", status="PASS", **checks(deadline))
    results = {}
    for tag, label in STAGE1_CASES.items():
        assert awake() < deadline
        free_disk()
        print("Starting cut", tag, utc(), flush=True)
        sources, manifest = load_launch(tag, label)
        pkt, root, stored = inputs(sources)
        released = manifest["released"]
        audit = None
        if tag == "S4":
            known = load(decision("S4")["witness"])
            pilot = load(read(historical("trial_pilot6"))["witness"])["key"]
            audit = audited_s4(pkt, {"pilot6": pilot, "1885": known}, released)
        result = cut(tag, pkt, root, stored, released, cutoff=deadline, audit=audit)
        earlier = read(historical("trial_" + label))["trace"]["narrowed_candidate_counts"]
        reduction = prod(result["before"].values()) / max(1, prod(result["after"].values()))
        historical_ratio = prod(earlier.values()) / max(1, prod(result["after"].values()))
        results[tag] = checkpoint(f"cut_{tag}", **result, inputs=sources,
                                  list_held_product_reduction=reduction,
                                  winner_held_product_ratio=historical_ratio,
                                  historical_winner_held_counts=earlier)
    s2 = results["S2"]
    broad = [int(x) for x, n in s2["historical_winner_held_counts"].items() if n >= 1_000_000]
    assert len(broad) == 2
    numeric = s2["status"] != "SCOPED_UNSAT" and (
        all(s2["after"][x] < 100_000 for x in broad)
        or s2["list_held_product_reduction"] >= 100)
    locked()
    return checkpoint("stage1", status="NUMERIC_PASS" if numeric else "STOP_WEAK",
                      toys=pin(receipt("toys")), toy_cases=len(toy["cases"]),
                      cuts={tag: pin(receipt(f"cut_{tag}")) for tag in results},
                      broad_rows=broad, cpu_seconds=round(cpu()-started, 6))


def freeze():
    begin("freeze")
    started = cpu()
    locked()
    code = ["scripts/pc1898_paths.cpp", "scripts/pc1898_cut.py", "scripts/pc1898_run.py",
            "scripts/pc1898_toys.py", "scripts/mv1401_moves.h", "scripts/mv1401_matching.h",
            "scripts/rf1892_reader.py", "scripts/rf1892_rank.py", "scripts/rf1892_run.py"]
    return checkpoint("protocol", status="FROZEN_BEFORE_S1_OR_S2_VAULT_GRADES",
                      stage1=pin(receipt("stage1")), stage0=pin(receipt("stage0")),
                      code=[pin(ROOT / source) for source in code], native=pin(BINARY),
                      prior_ranking=pin(historical("rankings")), prior_protocol=pin(historical("protocol")),
                      cap_awake=AWAKE, total_cpu=TOTAL, workers=1,
                      cuts=dict(cpu_per_case=CUT_CPU, hidden_tail=TAIL, card_splits=CARD_SPLITS,
                                row_splits=ROW_SPLITS, regeneration=[CXX, COMMAND + " replay"]),
                      gate="Both historic S2 broad rows below 100,000, or at least 100-fold product "
                           "reduction against the unrestricted list-held release. The winner-held "
                           "counts are a separate comparison under fixed guessed retained rows. "
                           "After the push, every replay-wrong S2 winner row must keep a replay-equivalent "
                           "move. Audit joint membership of the planted key separately.",
                      reader=dict(revision=READER_REVISION, k=6, cpu_per_case=READER,
                                  verdict="At least 98% of 1,027 letters and exact legal replay of all nine "
                                          "messages, with every difference certified ciphertext-equivalent. "
                                          "The shuffle receives the full configured allowance and returns no key. "
                                          "S3 is diagnostic, including the post-hoc release of every zero-use row."),
                      cpu_seconds=round(cpu()-started, 6))


def verified_freeze():
    from rf1892_run import path

    protocol = read(receipt("protocol"))
    revision = confirm_pushed(receipt("protocol"))
    for spec in protocol["code"] + [protocol[k] for k in ("stage0", "stage1", "native")]:
        verify(spec)
    for spec in read(receipt("stage1"))["cuts"].values():
        verify(spec)
    assert protocol["prior_ranking"] == pin(path("rankings"))
    locked()
    return revision


def reproduce():
    started = cpu()
    locked()
    deadline = awake() + 4 * CUT_CPU + 60
    checked = {}
    for tag in STAGE1_CASES:
        free_disk()
        expected = read(receipt(f"cut_{tag}"))
        pkt, root, stored = inputs(expected["inputs"])
        replay = cut(f"replay_{tag}", pkt, root, stored, expected["released"], cutoff=deadline)
        for field in ("frame", "tables", "reader_domains"):
            assert replay["bulk"][field]["sha256"] == expected["bulk"][field]["sha256"], (tag, field)
            (ROOT / replay["bulk"][field]["path"]).unlink()
        for field in ("before", "after"):
            assert expected[field] == {str(x): n for x, n in replay[field].items()}, (tag, field)
        for field in ("status", "operations", "tested", "dead", "useful"):
            assert expected[field] == replay[field], (tag, field)
        checked[tag] = replay["cpu_seconds"]
    locked()
    return dict(status="BYTE_IDENTICAL", case_cpu_seconds=checked,
                cpu_seconds=round(cpu()-started, 6))


def main():
    action, = sys.argv[1:]
    environment(WORK / "tmp")
    actions = {"intake": intake, "stage1": stage1, "freeze": freeze, "verify": verified_freeze,
               "replay": reproduce}
    result = actions[action]()
    if action in {"verify", "replay"}:
        print(result)


if __name__ == "__main__":
    main()
