"""Run the sealed synthetic site-withheld pilot, then prepare P34 only on a pass."""

from itertools import combinations, pairwise
from random import Random
import secrets
import subprocess
import sys
from types import SimpleNamespace

from rs2102_run import (
    CPU, OUT, PROGRAM, ROOT, WORK, awake, begin, check, control, digest, draw, mark,
    native, pin, read, reader, recover_replay_receipt, round_trip, runtime, seed, stage_end, verify, write,
)
from rs2102_prefix import (BOOK_IDS, BOOK_URL, PILOT_READS, development, filter_sheet,
                           freeze, normalized_inverse, opening, straight_forces)
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N, SPACE, w4_control

NAMES = tuple(reader.TAGS)


def books(end):
    directory = WORK / "books"
    directory.mkdir(exist_ok=True)
    inputs = {}
    for name, book_id in BOOK_IDS.items():
        check(end)
        path = directory / f"pg{book_id}.txt"
        url = BOOK_URL.format(id=book_id)
        if not path.exists():
            tmp = path.with_suffix(".part")
            subprocess.run(["curl", "--fail", "--location", "--silent", "--show-error",
                            "--retry", "2", "--max-time", "30", "--output", str(tmp), url],
                           check=True, timeout=min(100, end - awake()))
            tmp.replace(path)
        text = path.read_text(encoding="utf-8-sig")
        assert "*** START OF" in text and "*** END OF" in text and len(text) > 70_000
        inputs[name] = dict(id=book_id, file=pin(path), url=url,
                            lex_limit=12 if name.startswith("EN") else 16)
    return mark("BOOKS", status="PINNED", inputs=inputs)["inputs"]


def audited_draw(root, tag, book, end, extra=1):
    case = draw(root, tag, book, end, extra=extra)
    assert case["key"]["advance"] == 1
    assert sum(map(len, case["glyphs"])) == CELLS
    assert all(a != b for body in case["glyphs"] for a, b in pairwise(body))
    if extra:
        assert 8 <= case["sizes"][0] <= 16 and 4 <= case["sizes"][1] <= 12
    else:
        assert case["sizes"] == [16]
    return case


def packet_set(root, sources, end, gate=False):
    tags = tuple(f"{name}-1" for name in BOOK_IDS) if gate else NAMES
    fixtures = {}
    for tag in tags:
        case = audited_draw(root, tag, sources[tag[:-2]], end)
        fixtures[tag] = dict(role="plant", case=case, site=reader.supplied(case)[0])
    assert len({digest(row["case"]["plain"]) for row in fixtures.values()}) == len(tags)
    sep = audited_draw(root, "separator16", sources["EN1"], end, extra=0)
    fixtures["separator16"] = dict(role="separator16", case=sep, site=sep["key"]["sites"][SPACE])
    shuffled, meta = control(fixtures["EN1-1"]["case"], "shuffle", seed(root, "shuffle"))
    fixtures["shuffle"] = dict(role="shuffle", case=shuffled, site=reader.supplied(shuffled)[0],
                               construction=meta)
    if gate:
        wrong, meta = control(fixtures["FI1-1"]["case"], "wrong-deck", seed(root, "wrong-deck"))
        fixtures["wrong-deck"] = dict(role="wrong-deck", case=wrong, site=reader.supplied(wrong)[0],
                                      construction=meta)
        w4, space, parent, trial = w4_sheet(root, fixtures, tags, end)
        fixtures["W4"] = dict(role="W4", case=w4, site=space,
                               parent=parent, trial=trial)
    order = list(fixtures)
    Random(seed(root, "order")).shuffle(order)
    if not gate:
        # Give both full-budget control trials priority within the awake limit.
        order.sort(key=lambda tag: fixtures[tag]["role"] == "plant")
    return {f"case-{i:02}": fixtures[tag] | dict(label=tag, search_seed=seed(root, tag, "reader"))
            for i, tag in enumerate(order, 1)}


def straight_pair(inverse, glyphs, a, b):
    must = {a, b}
    must.update(p for _, _, p in straight_forces(inverse, glyphs, a, b, max(LENGTHS)))
    if len(must) > SPACE + 1 or any((p + 1) % N in must for p in must):
        return False
    for offset in range(2, N - 1):
        if len(must) == SPACE + 1:
            break
        p = (a + offset) % N
        if not {p, (p - 1) % N, (p + 1) % N} & must:
            must.add(p)
    return len(must) == SPACE + 1


def w4_sheet(root, fixtures, tags, end):
    for tag in tags:
        for trial in range(4):
            check(end)
            try:
                case = w4_control(fixtures[tag]["case"], seed(root, "W4", tag, trial), lambda: check(end))
            except RuntimeError as error:
                if str(error) != "W4 exact-count control generator ran out of its fixed completion attempts":
                    raise
                continue
            inverse = normalized_inverse(case)
            viable = set()
            for a, b in combinations(range(N), 2):
                if straight_pair(inverse, case["glyphs"], a, b):
                    viable.update((a, b))
            if viable:
                parent = fixtures[tag]["site"]
                space = parent if parent in viable else Random(seed(root, "W4", "site")).choice(sorted(viable))
                return case, space, tag, trial
    raise RuntimeError("All 16 preregistered W4 completion seeds exhausted")


def wire(case, search_seed, space, arm, end, sieve=None):
    if arm == "A":
        admission = [-1]
        filter_cpu = 0
    else:
        admitted = sieve["admitted"]
        admission = [len(admitted), *admitted]
        filter_cpu = sieve["cpu_s"]
    return reader.pack(case, 7, search_seed, CPU, end, [filter_cpu], [space], admission)


def seal_inputs(root, rows, stage, arm, end):
    directory = WORK / stage / "inputs"
    evaluator = WORK / "evaluator" / stage
    directory.mkdir(parents=True)
    evaluator.mkdir(parents=True, mode=0o700)
    root_path = evaluator / "root.json"
    write(root_path, root)
    root_path.chmod(0o600)
    manifests = {}
    for tag, row in rows.items():
        check(end)
        answer = evaluator / f"{tag}.json"
        write(answer, row)
        answer.chmod(0o600)
        # Retain the unmodified public input even for Arm B. The wrapper can
        # derive admissions later using only these public fields.
        packet = directory / f"{tag}.in"
        packet.write_text(wire(row["case"], row["search_seed"], row["site"], "A",
                               0 if stage == "P34" else end))
        manifests[tag] = dict(answer_sha256=pin(answer)["sha256"], public_wire=pin(packet))
    return mark(f"{stage}_INPUT_SEAL", status="SEALED", arm=arm, order=list(rows),
                root_sha256=pin(root_path)["sha256"], packets=manifests,
                packet_header="Mode 7 with all-site sentinel. Arm B derives admission from the public wire.",
                protocol=pin(OUT / "PROTOCOL.json"))


def raced_output(path, space):
    clean = []
    races = []
    for line in path.read_text().splitlines():
        if not line.startswith("race "):
            clean.append(line)
            continue
        _, index, size, *items = line.split()
        scores = dict(zip(map(int, items[::2]), map(int, items[1::2]), strict=True))
        assert (int(index), int(size)) == (len(races), len(scores))
        if races:
            assert scores.keys() <= races[-1].keys()
        races.append(scores)
    limits = [82, 82, 32, 16, 8, 4, 4]
    assert len(races) == 7 and all(len(row) <= max_size for row, max_size in
                                   zip(races, limits, strict=True))
    assert space not in races[0]
    sites, ranks, partners, active = opening(path, space)
    assert list(races[0]) == sorted(races[0], key=ranks.__getitem__)
    assert set(races[0]) <= set(sites) and active == len(partners & set(races[0]))
    text = "\n".join(clean) + "\n"
    parts = reader.pair_output(text.partition("two-mover\n")[2])
    return SimpleNamespace(read_text=lambda: text), parts, races, ranks, sites, partners


def evaluate(fixture, path):
    case, role, space = (fixture[k] for k in ("case", "role", "site"))
    output, parts, rounds, ranks, sites, compatible = raced_output(path, space)
    stats, _, _, best, witness = parts
    if best:
        a = best["sites"].index(space)
        assert best["sizes"][a] <= 16 and best["sizes"][1 - a] <= 12
    outcome = dict(ranked_second_sites=len(sites), compatible_sites=len(compatible),
                   admissions=len(rounds[0]), physical_witness=stats["physical_witness"],
                   native_cpu_s=stats["native_cpu_s"])
    if witness:
        assert witness["sites"][0] == space and witness["sites"][1] in rounds[-1]
        assert stats["physical_witness"]
    if role != "plant":
        result = reader.result(case, output, "control") if witness else dict(
            legal_keys=0, coverage=best["coverage"] if best else 0)
        return outcome | result | dict(keyless=not stats["physical_witness"] and not result["legal_keys"])
    result = reader.result(case, output, "plant")
    for legacy in ("k", "true_extra_site_rank", "true_extra_in_top_k", "true_pair_in_portfolio", "miss"):
        result.pop(legacy, None)
    actual = reader.supplied(case)[1]
    rank_path = [list(row).index(actual) + 1 if actual in row else None for row in rounds]
    if result["legal_keys"]:
        assert result["correct_chars"] == CELLS - len(result["equivalent_differences"])
        assert result["replayed_bodies"] == 9
        assert result["read"] == (result["correct_chars"] >= MIN_CORRECT)
    return outcome | result | dict(true_site=actual, true_site_opening_rank=ranks[actual] or None,
                                   true_site_admitted=actual in rounds[0], true_site_ranks=rank_path,
                                   true_site_scores=[row.get(actual) for row in rounds])


def run_cases(fixtures, arm, end, stage, manifest):
    rows = {}
    for token, fixture in fixtures.items():
        if awake() >= end:
            break
        answer, search_seed, space = (fixture[k] for k in ("case", "search_seed", "site"))
        case = dict(key={k: answer["key"][k] for k in ("physical", "advance")},
                    glyphs=answer["glyphs"])
        if manifest:
            public = wire(case, search_seed, space, "A", end)
            assert manifest["packets"][token]["public_wire"]["sha256"] == digest_wire(public)
        try:
            sieve = filter_sheet(token, case, space, stage + "/prefix", end) if arm == "B" else None
            packet = wire(case, search_seed, space, arm, end, sieve)
            job = native(token, PROGRAM, packet, stage + "/race", end)
        except TimeoutError:
            break
        row = dict(run=job.receipt, filter=sieve,
                   cpu_s=round(job.receipt["cpu_s"] + (sieve["cpu_s"] if sieve else 0), 6),
                   complete=False)
        if job.receipt["exit"] == 0:
            _, parts, _, _, _, _ = raced_output(job.output, space)
            row["complete"] = (parts[0]["physical_witness"] or
                               parts[0]["native_cpu_s"] >= CPU - 18 - .15 or
                               (fixture["role"] == "plant" and awake() < end))
        rows[token] = row
        mark(stage + "_PROGRESS", status="RUNNING", rows=rows)
        if not row["complete"] and awake() >= end:
            break
    full = len(rows) == len(fixtures) and all(row["complete"] for row in rows.values())
    mark(stage + "_OUTPUT_SEAL", status="SEALED" if full else "PARTIAL", rows=rows,
         missing=sorted(fixtures.keys() - rows.keys()))
    for token, fixture in fixtures.items():
        row = rows.setdefault(token, dict(complete=False, cpu_s=0))
        row.update(label=fixture["label"], role=fixture["role"], book=fixture["case"].get("book"))
        if row["complete"]:
            output_path = ROOT / verify(row["run"]["output"])["path"]
            row.update(evaluate(fixture, output_path))
        elif fixture["role"] == "plant":
            row["true_site"] = reader.supplied(fixture["case"])[1]
    return rows, full


def digest_wire(wire_text):
    from hashlib import sha256
    return sha256(wire_text.encode()).hexdigest()


def run_pilot(end, inputs, arm):
    root = "step2102/pilot/" + secrets.token_hex(16)
    fixtures = packet_set(root, inputs, end)
    manifest = seal_inputs(root, fixtures, "PILOT", arm, end)
    rows, complete = run_cases(fixtures, arm, end, "PILOT", manifest)
    plants = [row for row in rows.values() if row["role"] == "plant"]
    controls = [row for row in rows.values() if row["role"] != "plant"]
    reads = sum(row.get("read", False) for row in plants)
    clean = all(row.get("keyless", False) for row in controls)
    passed = complete and clean and reads >= PILOT_READS
    result = mark("STAGE2", status="PASS" if passed else ("FAIL" if complete else "INCOMPLETE"),
                  arm=arm, reads=reads, exact=sum(row.get("exact", False) for row in plants),
                  clean_controls=sum(row.get("keyless", False) for row in controls),
                  controls=2, complete=complete, rows=rows,
                  cpu_s=round(sum(row["cpu_s"] for row in rows.values()), 6),
                  evaluator_root=root if complete else None)
    return fixtures, result


def gate_inputs(inputs, arm):
    end = begin(3)
    prereg = read(OUT / "PROTOCOL.json")
    mark("SOLVER_FREEZE", status="FROZEN", solver="rs2102-v1", arm=arm, gate="P34", cpu_s=CPU,
         builds=prereg["arms_build"], sources=prereg["sources"], schedule=prereg["schedule"],
         admission=prereg["arm_" + arm], source_books=inputs, pass_required=3, required_chars=1007,
         controls=["W4", "separator16", "shuffle", "wrong-deck"], actual_input_permission=False,
         stage2=pin(OUT / "STAGE2.json"))
    root = "step2102/P34/" + secrets.token_hex(16)
    fixtures = packet_set(root, inputs, end, gate=True)
    # A retained inert header carries no active deadline. Evaluators set a new
    # awake deadline when eventually running this frozen gate.
    manifest = seal_inputs(root, fixtures, "P34", arm, end)
    mark("STAGE3", status="SEALED", gate="P34", packets=len(fixtures), run_count=0,
         seal=pin(OUT / "P34_INPUT_SEAL.json"), solver_freeze=pin(OUT / "SOLVER_FREEZE.json"))


def main(action):
    if action == "preregister":
        end = stage_end(0)
        if not (OUT / "STAGE0_REPLAY.json").exists():
            recover_replay_receipt()
        freeze(end)
        round_trip(end)
        return
    assert action == "run" and read(OUT / "STAGE0.json")["status"] in ("PASS", "ARCHIVED_RACE_MISS")
    end = begin(1)
    inputs = books(end)
    development(end)
    arm = read(OUT / "STAGE1.json")["arm"]
    end = begin(2)
    fixtures, pilot = run_pilot(end, inputs, arm)
    if pilot["status"] == "PASS":
        gate_inputs(inputs, arm)
    else:
        mark("STAGE3", status="NOT_AUTHORIZED", gate="P34", stage2=pilot["status"])
    misses = {token: fixtures[token] for token, row in pilot["rows"].items()
              if row["role"] == "plant" and row.get("complete") and not row.get("read")}
    optional_end = min(end, read(OUT / "START.json")["start_awake_s"] + 14400 - 120)
    if misses and optional_end - awake() >= len(misses) * 1050:
        mark("OTHER_ARM_START", status="REPORT_ONLY", deadline_awake_s=optional_end)
        other = "B" if arm == "A" else "A"
        readings, all_done = run_cases(misses, other, optional_end, "OTHER_ARM", None)
        mark("OTHER_ARM", status="REPORT_ONLY", arm=other, complete=all_done, rows=readings,
             cpu_s=round(sum(row["cpu_s"] for row in readings.values()), 6))
    else:
        mark("OTHER_ARM", status="NOT_RUN", reason="No misses or insufficient stage-two awake time.")


if __name__ == "__main__":
    runtime.interruptible()
    main(sys.argv[1])
