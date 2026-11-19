"""Apply C1 first, then test up to three answer-free C1-ranked certificates."""
from dataclasses import dataclass
from math import isclose
from pathlib import Path
import mmap

from pf1474_common import (
    ASSETS, DISTANCE, FRONT_CAP, GIB, OUT, ROOT, clean, digest, job, load, pin, verify_key, write,
)
from pf1474_stage1 import check_far, proof_job, proof_result
from cl1466_engine import LayoutCase, load_case
from cs1464_engine import prefix_packet
from lb1394_common import LENGTHS, parse_packet
from ld1460_grade import complete_lines, fg_entries
from lf1458_grade import select
from lr1434_score import Model
from rv1454_grade import GUARDS, gram_score


@dataclass
class Pool:
    packet: object
    case: LayoutCase
    entries: list
    source: dict

    def subset(self, entries):
        return Pool(self.packet, self.case, entries, self.source)


def paths(language):
    assert language in {"en", "fi"}
    return str(ASSETS / f"lm_{language}.bin"), str(ASSETS / f"S_{language}.bin")


def language(case):
    return Path(case.lm).stem.removeprefix("lm_")


def native_case(packet_path, readers):
    packet = parse_packet(packet_path)
    crib = [[None if x < 0 else x for x in row] for row in packet["crib"]]
    return LayoutCase(29, 27, {}, {0: list(range(29))},
                      [list(row) for row in packet["ciphertext"]], crib,
                      *paths(packet["language"]), list(readers))


def save_case(case, path):
    write(path, dict(n=case.n, a=case.a, sites=case.readers, crib=case.crib,
                     ciphertext=case.ciphertext, lm=case.lm, source_model=case.source_model,
                     names=list(case.names.items()), moves=list(case.moves.items())))


def clause_pool(packet, raw_path, cap, *, legacy=False):
    case = load_case(packet)
    case.lm, case.source_model = paths(language(case))
    raw = load(raw_path)
    records = [row for row in raw["certificates"] if row["seconds"] <= cap] if legacy else [
        row for row in raw["certificates"]
        if row["seconds"] + raw["solver_startup_seconds"] <= cap and row["peak_rss_bytes"] < 4*GIB]
    model = Model(case)
    entries = []
    for rank, row in enumerate(records, 1):
        key = row["witness"]
        flat = verify_key(case, key)
        assert digest(flat) == row["text_sha256"]
        entries.append(dict(rank=rank, text_sha256=row["text_sha256"], flat=flat, witness=key,
                            old4=model.score(key["plaintext"], 4), S=model.score(key["plaintext"])))
    assert len({row["flat"] for row in entries}) == len(entries)
    return Pool(packet, case, entries, dict(packet=pin(packet), data=pin(raw_path),
                                           eligible=len(entries), available=len(entries)))


def frontier_pool(packet, case, native, watchdog, *, retained_only=False, cap=FRONT_CAP):
    def path(suffix):
        return native.with_suffix(".json." + suffix + ".jsonl")

    if retained_only:
        records = {row["rank"]: row["witness"] for row in complete_lines(path("texts"), watchdog)}
        metadata = [row for row in complete_lines(path("certificates"), watchdog) if row["seconds"] <= cap]
        ranked = sorted(metadata, key=lambda row: (-row["S"], row["rank"]))
        assert all(row["rank"] in records for row in ranked[:20])
        stream = ((row, records[row["rank"]]) for row in metadata if row["rank"] in records)
        source_paths = ("certificates", "texts")
    else:
        stream = fg_entries(native, watchdog)
        source_paths = ("certificates", "alltexts")
    entries = []
    seen = set()
    for row, key in stream:
        if row["seconds"] > cap:
            continue
        flat = bytes(x for body in key["plaintext"] for x in body)
        assert len(flat) == sum(LENGTHS) and digest(flat) == row["text_sha256"]
        assert flat not in seen and row["S"] == key["S_unknown_mean"]
        seen.add(flat)
        # Read the full key only when needed. The compact pointer below is
        # replaced by a verified witness for each selection or counterexample.
        entries.append(dict(row, flat=flat))
    return Pool(packet, case, entries,
                dict(packet=pin(packet), native=pin(native) if native.exists() else None,
                     files=[pin(path(s)) for s in source_paths if path(s).exists()],
                     eligible=len(metadata) if retained_only else len(entries),
                     available=len(entries), archive_retained_only=retained_only,
                     witness_path=path("texts" if retained_only else "alltexts"),
                     watchdog=watchdog, retained_only=retained_only))


def ranked(pool):
    return sorted(pool.entries, key=lambda row: (-row["S"], row["rank"]))


def attach(pool, wanted):
    pending = {row["rank"]: row for row in wanted if "witness" not in row}
    if pending:
        # FRONTENTRY writes witnesses in encounter order and uses an implicit
        # ordinal in alltexts. Older retained-only files carry explicit ranks.
        for rank, row in enumerate(complete_lines(pool.source["witness_path"],
                                                 pool.source["watchdog"]), 1):
            target = pending.pop(row["rank"] if pool.source["retained_only"] else rank, None)
            if target is None:
                continue
            key = row["witness"]
            flat = verify_key(pool.case, key)
            assert flat == target["flat"] and digest(flat) == target["text_sha256"]
            target["witness"] = key
            if not pending:
                break
        assert not pending


def choose_c1(pool, ordered):
    top = ordered[:20]
    attach(pool, top)
    if not top:
        return None, "abstain"
    packet = dict(crib=[[-1 if x is None else x for x in row] for row in pool.case.crib])
    lang = language(pool.case)
    with (ASSETS / f"lm_{lang}.bin").open("rb") as stream:
        with mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as table:
            for row in top:
                mean, worst = gram_score(row["witness"]["plaintext"], packet, table, 4)
                assert isclose(mean, row["old4"], abs_tol=1e-10, rel_tol=0)
                row["worst"] = worst
    threshold = load(GUARDS)["cutoffs"]["worst_message"][lang]
    return select(top, threshold)


def summarize_pick(row, method, directory):
    if row is None:
        return None
    path = directory / (method + ".json")
    write(path, row["witness"])
    return dict(rank=row["rank"], text_sha256=row["text_sha256"], exact_messages=9, witness=pin(path))


def root_job(pool, directory):
    directory.mkdir(parents=True, exist_ok=True)
    prefix, sites, output = (directory / name for name in ("input.txt", "readers.txt", "root.json"))
    prefix_packet(pool.case, prefix, 90)
    sites.write_text(" ".join(map(str, pool.case.readers)) + "\n")
    spec = load(OUT / "PINS.json")["root_export"]
    binary = ROOT / spec["path"]
    return job(directory / "worker", 90, [binary, prefix, output, "root", sites]), output


def select_proved(pool, directory, published_root=None, *, require_abstention=False):
    """Generator yields only owned watchdog jobs. It accepts no answer input."""
    directory.mkdir(parents=True, exist_ok=True)
    ordered = ranked(pool)
    primary, rule = choose_c1(pool, ordered)
    if require_abstention:
        assert primary is None, f"Archived C1 decision changed in {directory}: {rule}"
    proof, attempts = None, []
    if primary is None:
        selected_root = published_root
        for candidate in ordered[:3]:
            attach(pool, [candidate])
            ref = candidate["flat"]
            far = next((other for other in pool.entries
                        if sum(x != y for x, y in zip(ref, other["flat"], strict=True)) > DISTANCE), None)
            entry = dict(rank=candidate["rank"], candidate_sha256=candidate["text_sha256"])
            if far is not None:
                attach(pool, [far])
                delta = check_far(pool.case, candidate["witness"]["plaintext"], far["witness"], DISTANCE)
                attempts.append(dict(entry, status="SAT_POOL", distance=delta, seconds=0,
                                     far_sha256=far["text_sha256"]))
                continue
            if selected_root is None:
                root_task, selected_root = root_job(pool, directory / "root")
                if (root_task.directory / "child.json").is_file():
                    root_report = load(root_task.directory / "child.json")
                else:
                    root_report = yield root_task
                if root_report["watchdog"]:
                    attempts.append(dict(entry, status="TIMEOUT", distance=None, seconds=root_report["awake_seconds"],
                                         reason="root watchdog", child=pin(root_task.directory / "child.json")))
                    break
                clean(root_report)
            assert load(selected_root)["status"] == "ROOT_COMPLETE", "Verified pool key conflicts with root"
            query = directory / f"candidate_{candidate['rank']}.json"
            write(query, candidate["witness"]["plaintext"])
            solve, output = proof_job(pool.packet, selected_root, query, directory / f"proof_{candidate['rank']}")
            if (solve.directory / "child.json").is_file():
                report = load(solve.directory / "child.json")
            else:
                report = yield solve
            result = proof_result(report, output, pool.case, candidate["witness"]["plaintext"])
            attempts.append(dict(entry, **result))
            if result["status"] == "UNSAT":
                proof = candidate
                break
    status = ("C1_RETURN" if primary else "PROVED" if proof else "EMPTY" if not attempts else
              "UNKNOWN" if any(row["status"] == "TIMEOUT" for row in attempts) else "AMBIGUOUS")
    selected = primary or proof
    source = {field: value for field, value in pool.source.items() if field != "witness_path"}
    result = dict(status=status, C1=rule, count=len(pool.entries), source=source,
                  C1_pick=summarize_pick(primary, "C1", directory),
                  C1_P_pick=summarize_pick(selected, "C1-P", directory), attempts=attempts)
    write(directory / "decision.json", result)
    return result
