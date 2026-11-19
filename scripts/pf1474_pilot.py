"""Test C1-P on opened abstentions and on pools with all near-truth texts removed."""
from dataclasses import dataclass
from pathlib import Path

from pf1474_common import (
    CL, DISTANCE, FE, LANE2, OUT, ROOT, WORK, archive_pin, checkpoint,
    committed, load, pin, setup, supervise, verify_key, verify_pin, write,
)
from pf1474_select import clause_pool, frontier_pool, native_case, save_case, select_proved
from pf1474_archives import REPOS, struct_archive

ST = ROOT / "results/styletrans29_1465_20261119"
LD = ROOT / "results/layoutdec_1460_20261119"
STYLE_EN = ROOT / "results/styleen29_1468_20261119"
PILOT = WORK / "pilot"


@dataclass
class Opened:
    name: str
    pool: object
    truth: bytes
    root: Path | None = None

    def grade(self, decision):
        candidate = decision["C1_P_pick"]
        if candidate is None:
            return decision
        key = load(ROOT / verify_pin(candidate["witness"])["path"])
        flat = verify_key(self.pool.case, key)
        correct = sum(x == y for x, y in zip(flat, self.truth, strict=True))
        if decision["status"] == "PROVED":
            assert correct >= 1027 - DISTANCE, "Distance proof contradicted opened plant"
        return dict(decision, correct=correct, reencrypted_messages=9,
                    residuals=[i for i, (x, y) in enumerate(zip(flat, self.truth, strict=True)) if x != y])


def from_native(name, packet, native, readers, answer, *, retained_only=False):
    case = native_case(packet, readers)
    clause = PILOT / f"{name}.packet.json"
    save_case(case, clause)
    pool = frontier_pool(clause, case, native, None, retained_only=retained_only)
    return Opened(name, pool, verify_key(case, answer))


def front_fi0():
    tag = "fi0"
    seal = load(FE / "PANEL_OUTPUTS.json")["cases"][tag]
    assert seal["C1"] == "abstain"
    inputs = next(row for row in load(FE / "PANEL_INPUTS.json")["rows"] if row["case"] == tag)
    packet = archive_pin(inputs["packet"], *REPOS)
    site = archive_pin(inputs["readers"], *REPOS)
    for item in seal["streams"]:
        if Path(item["path"]).name in ("native.json", "native.json.alltexts.jsonl", "native.json.certificates.jsonl"):
            source = archive_pin(item, *REPOS)
            if source.name == "native.json":
                native = source
    path = WORK.parent / "fe1469/panel/evaluator/fi0.json"
    assert pin(path)["sha256"] == inputs["answer_sha256"]
    return from_native("1469_fi0", packet, native, list(map(int, site.read_text().split())), load(path))


def struct(tag):
    packet, native, root, answer, cap = struct_archive(tag)
    pool = clause_pool(packet, native, cap)
    return Opened("1470_" + tag, pool, verify_key(pool.case, answer), root)


def verse():
    files = load(ST / "SEALED_INPUTS.json")["cases"]["fi1"]
    seal = load(ST / "PANEL_SEAL.json")["cases"]["fi1"]
    packet = archive_pin(files["input"], *REPOS)
    for item in seal["outputs"]:
        if Path(item["path"]).name in ("panel_fi1.json", "panel_fi1.json.texts.jsonl",
                                       "panel_fi1.json.certificates.jsonl"):
            source = archive_pin(item, *REPOS)
            if source.name == "panel_fi1.json":
                native = source
    from lb1394_common import READERS
    answer = load(archive_pin(files["answer"], *REPOS))
    return from_native("1465_fi1", packet, native, READERS, answer, retained_only=True)


def cross(tag):
    result = load(CL / "CROSSCHECK.json")["cases"][f"cross_{tag}"]
    assert result["C1"] is None
    native = archive_pin(result["output"], *REPOS)
    paths = result["child"]["command"]
    packet = next(ROOT / f for f in paths if str(f).endswith(f"cross_{tag}.json"))
    if not packet.is_file():
        packet = LANE2 / packet.relative_to(ROOT)
    root = next(Path(p) for p in paths if str(p).endswith("/root.json"))
    answer = ROOT / f"generated/ld1460/answers/{tag}.json"
    pool = clause_pool(packet, native, result["child"]["budget_seconds"])
    return Opened("1466_" + tag, pool, verify_key(pool.case, load(answer)), root)


def layoutdec():
    """Recover the available 1460 complete pools on published abstentions."""
    layouts = {row["id"]: row["readers"] for row in
               load(ROOT / "results/layoutfam_1458_20261119/FAMILY.json")["29"]}
    declared = load(LD / "PROTOCOL.json")["cases"]
    found = []
    for stage in ("STAGE2", "STAGE3"):
        grade = load(LD / f"{stage}.json")
        for label, branches in grade["cases"].items():
            if label.startswith("null"):
                continue
            for mode, row in branches.items():
                if not isinstance(row, dict) or row.get("C1") != "abstain" or not row.get("distinct"):
                    continue
                info = declared[label]
                readers = layouts[info["layout"] or declared["panel_en0"]["layout"]]
                packet = archive_pin(info["input"], *REPOS)
                answer = load(archive_pin(info["answer"], *REPOS))
                sealed = {Path(item["path"]).name: archive_pin(item, *REPOS) for item in row["seals"]
                          if Path(item["path"]).name in ("native.json", "native.json.certificates.jsonl",
                                                         "native.json.alltexts.jsonl")}
                case = native_case(packet, readers)
                name = f"1460_{label}_{mode}"
                clause = PILOT / f"{name}.packet.json"
                save_case(case, clause)
                if mode == "fg":
                    pool = frontier_pool(clause, case, sealed["native.json"], row["solver"]["watchdog"],
                                         cap=row["solver"]["cap_seconds"])
                else:
                    pool = clause_pool(clause, sealed["native.json"], row["solver"]["cap_seconds"], legacy=True)
                assert len(pool.entries) == row["distinct"]
                found.append(Opened(name, pool, verify_key(case, answer)))
    return found


def trial(opened):
    case_dir = PILOT / opened.name
    full = yield from select_proved(opened.pool, case_dir / "full", opened.root, require_abstention=True)
    full = opened.grade(full)
    eligible = [row for row in opened.pool.entries
                if sum(x != y for x, y in zip(opened.truth, row["flat"], strict=True)) > DISTANCE]
    filtered = yield from select_proved(opened.pool.subset(eligible), case_dir / "truth_removed", opened.root)
    assert filtered["status"] != "PROVED", "Truth-removed pool returned a proof"
    filtered = opened.grade(filtered)
    result = dict(name=opened.name, full=full, truth_removed=filtered,
                  removed=len(opened.pool.entries) - len(eligible))
    checkpoint("PILOT_" + opened.name.upper(), status=full["status"], case=result)
    return result


def run():
    assert committed(OUT / "FREEZE.json", "HEAD")
    checkpoint("STAGE2_START", status="RUNNING")
    PILOT.mkdir(parents=True, exist_ok=True)
    cases = [front_fi0(), struct("en0"), struct("fi1"), verse(),
             cross("fi0_family_gate"), cross("panel_en1"), *layoutdec()]
    # The 1468 pilot was empty and its opened fresh en0 panel had a C1 return.
    style = load(STYLE_EN / "STAGE3.json")
    assert style["rows"]["en0"]["C1"]["correct"] == 1025
    assert not load(STYLE_EN / "PILOT.json")["any_certificate"]
    def lane(view_list):
        rows = []
        for view in view_list:
            rows.append((yield from trial(view)))
        return rows

    completed = supervise(lane(cases[::2]), lane(cases[1::2]))
    by_name = {row["name"]: row for lane_rows in completed for row in lane_rows}
    output = [by_name[view.name] for view in cases]
    counts = {tag: sum(row["full"]["status"] == tag for row in output)
              for tag in ("PROVED", "AMBIGUOUS", "UNKNOWN")}
    assert sum(counts.values()) == len(cases)
    checkpoint("STAGE2", status="GO" if counts["PROVED"] else "EARLY_CLOSE",
               counts=counts, cases=output, truth_removed_proofs=0,
               excluded_1468_en0="Opened panel returned 1,025/1,027; its 600 s pilot had no pool.",
               additional_scope="Includes both compact 1466 LAYOUTDEC reruns and all seven 1460 nonempty abstaining engine views. The 1460 panel_fi0 union is identical to its singleton clause view.")


if __name__ == "__main__":
    setup()
    run()
