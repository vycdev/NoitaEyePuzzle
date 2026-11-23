"""Freeze and run the width-four practice ladder and its sealed panel."""

import asyncio
from importlib.metadata import version
from pathlib import Path
import shutil
import sys
from unittest.mock import patch

from sl1685_runtime import (CAPS, ENV, FREEZE, LIMIT, OUT, ROOT, START, WORK, Workers,
                            begin, checked, checkpoint, committed, pin, setup_dirs)
from br1619_prefix import independent_positions
from fm1577_common import LENGTHS, awake, read, replay, utc, write
import lf1672_panel as selector
from lf1672_run import metrics
from ore1638_checks import legal_witness
import rg1676_panel as generator
import rg1676_run as framing
from rg1678_freeze import eligibility
import s770_1650_panel as shape
from se1669_run import cuts
from sf1683_run import score_proposal, validate_frozen
import sr1652_panel as pool

LANE3 = ROOT.parent / "NoitaEyePuzzle-lane3"
LANE2 = ROOT.parent / "NoitaEyePuzzle-lane2"
PREVIOUS = ROOT / "results/rung800b_1678_20261123"
SMOOTHER = ROOT / "results/smoothfinish31_1683_20261123"
ORDER = ("en0", "fi0", "en1", "fi1")
ROLES = ("null0", "null1", "null0-repeat", "null1-repeat")
RUNGS = (740, 700, 660, 620)
RADIUS = 6
CANDIDATES = {
    "en": (962, 1165, 353, 2892, 123, 4276, 6053, 514, 135, 1981, 204, 110,
           2814, 2087, 3008, 14751, 444, 215),
    "fi": (56733, 26141, 76226, 74952, 76119, 26503, 14292, 42054, 61594, 55956,
           50388, 53549, 13319, 14614, 13627, 14113, 14116, 14308),
}


def freeze():
    stop = begin("Stage 0 freeze", CAPS["setup"], read(START)["start_awake"])
    prefix_file, pool_file = SMOOTHER / "FREEZE.json", PREVIOUS / "FREEZE.json"
    prefix, stock = read(prefix_file), read(pool_file)
    validate_frozen(prefix)
    for spec in (*stock["code"], *stock["models"]):
        checked(spec)
    native = []
    for spec in stock["native"]:
        source = checked(spec, LANE3 / spec["path"])
        path = WORK / "tmp" / source.name
        shutil.copyfile(source, path)
        native.append(pin(checked(spec, path)))
    assert prefix["radius"] == RADIUS
    assert round(stock["threshold"], 6) == 1.574744 and stock["budgets"]["pool"] == CAPS["pool"]
    versions = {name: version(name) for name in prefix["versions"]}
    assert versions == prefix["versions"], (versions, prefix["versions"])
    proposal = {k: v for k, v in prefix["proposal"].items() if k not in ("archive", "cap_includes_rounding")}
    sat = {k: prefix["sat"][k] for k in ("formula", "radius", "conflict_slice", "stock_sat_seed")}
    checks = read(PREVIOUS / "PROBE780.json")["results"]["en0"]
    opened = read(ROOT / "results/rung800_1676_20261123/DEV_INPUTS.json")["inputs"]["en0"]
    rank = read(SMOOTHER / "EN_PROPOSAL_ROWS.json")["proposal"]
    rank_crop = prefix["targets"]["en"]["plant"]["crop"]
    rank_crop = pin(checked(rank_crop, LANE2 / rank_crop["path"]))
    assert awake() < stop
    frozen = dict(status="FROZEN", utc=utc(), caps=CAPS, rungs=RUNGS,
                  predecessor_prefix=pin(prefix_file), predecessor_pool=pin(pool_file),
                  predecessor_calibration=pin(PREVIOUS / "CALIBRATION.json"),
                  proposal=proposal, sat=sat | dict(radius_rows=RADIUS), versions=versions,
                  stock=stock["stock"], absolute=stock["absolute"], threshold=stock["threshold"],
                  eligible_controls="Use all 1678 guards and matched references with inherited 1-bit lift minimum.",
                  models=stock["models"], native=native,
                  law=stock["law"] | dict(supplied_cuts={n: cuts(n) for n in RUNGS},
                                          supplied_letters=RUNGS, hidden_letters={n: sum(LENGTHS)-n for n in RUNGS}),
                  crop_rule="Largest remainder by body length, ties by body order.",
                  acceptance="Independently replay all nine crops, apply frozen pool and selector, independently re-encrypt all nine bodies.",
                  opened_gate="Four fresh 2+2 plants per rung. At least three exact readings required. Stop at first failure.",
                  sealed_gate="At least three of four exact reads and all four full shuffles and sixteen matched nulls resolved silently.",
                  controls="At the lowest passing rung, run the frozen random proposal on EN0 and its paired full shuffle. Both must abstain. Full shuffles preserve crops, per-body suffix counts and no adjacent repeated glyph. Sealed nulls reuse the verified identical parent crop and keep other constraints fixed.",
                  control_random_seed=168529, opened_plant_seeds={n: [1685000+n*10+i for i in range(4)] for n in RUNGS},
                  opened_shuffle_seed=1685290,
                  source_candidates=CANDIDATES, sources_policy="First two eligible public books per language for opened rungs, next two for sealed. Disjoint work IDs, titles and content hashes, checked against prior sealed reservations and 1676–1685 metadata. Fresh windows and keys at each rung. No screening by solver result.",
                  order=ORDER, null_roles=ROLES, sealed_shuffle_seeds={p:1685250+i for i,p in enumerate(ORDER)},
                  sealed_null_seeds={p:{r:1685400+4*i+j for j,r in enumerate(ROLES)} for i,p in enumerate(ORDER)},
                  references="Parent uses its primary null pair. Each null uses its partner. Full and opened shuffles and opened plants use no-reference fallback.",
                  prefix_unsat="Completed radius-six refutation abstains for this pipeline. A cap, error or unrun control is unresolved.",
                  rank_inputs=dict(crop=rank_crop,
                                   proposal=rank, opened_key=prefix["english_opened_key"]),
                  known_inputs=dict(packet=checks["packet"], answer=opened["opened_answer"]),
                  resource_limits=dict(max_children=2, numerical_threads=1,
                                       child_rss_bytes=LIMIT, min_free_disk_bytes=LIMIT),
                  runner=[pin(ROOT / "scripts" / f"sl1685_{part}.py")
                          for part in ("run", "runtime", "worker", "panel")])
    write(FREEZE, frozen)
    checkpoint("Stage 0 freeze", "FROZEN", freeze=pin(FREEZE), pool_code_pins=len(stock["code"]))
    return stop


def load_frozen():
    frozen = read(FREEZE)
    for spec in (*frozen["runner"], *frozen["native"], *frozen["models"],
                 frozen["predecessor_prefix"], frozen["predecessor_pool"], frozen["predecessor_calibration"]):
        checked(spec)
    return frozen


async def rank_stage(workers, frozen, setup_deadline):
    stop = min(setup_deadline, begin("Stage 0 rank", CAPS["rank"]))
    result, row, _ = await workers.run("rank31", "rank", stop,
                                       *(checked(spec) for spec in frozen["rank_inputs"].values()))
    status = "PASS" if result["status"] == "EXIT" and row.get("status") == "PASS" else result["status"]
    write(OUT / "RANK31.json", checkpoint("Stage 0 rank", status, worker=result, measurement=row))


def crop(packet, rung):
    with patch.object(framing, "CUTS", cuts(rung)):
        return framing.crop(packet)


def draw(text, seed, rung, stop):
    with patch.object(framing, "CUTS", cuts(rung)):
        packet, truth, windows = generator.seeded_plant(text, seed, stop)
    assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
    return packet, truth, windows


def exact_check(packet, picked, truth):
    if picked is None:
        return dict(exact=False, correct=None, full_replays=0)
    replays = legal_witness(packet, picked)
    assert replays == replay(packet, picked, "W4") == 9
    correct = sum(a == b for pa, pb in zip(picked["plaintext"], truth["plaintext"], strict=True)
                  for a, b in zip(pa, pb, strict=True))
    return dict(exact=correct == sum(LENGTHS), correct=correct, full_replays=replays)


class Solver:
    def __init__(self, workers, frozen, rung, stop):
        self.workers, self.frozen, self.rung, self.stop = workers, frozen, rung, stop

    async def prefix(self, name, target, planted=None, method="smooth", supplied=None):
        request = WORK / "tmp" / f"{name}-crop.json"
        cropped = crop(target, self.rung)
        write(request, cropped)
        seed = WORK / "outputs" / f"{name}-proposal.json"
        if supplied is None:
            extra = [self.frozen["control_random_seed"]] if method == "random" else []
            run, proposal, _ = await self.workers.run(name+"-proposal", method, self.stop, request,
                                                      *extra, output=seed)
            if run["status"] != "EXIT" or proposal.get("status") != "LEGAL":
                return dict(status="PROPOSAL_"+run["status"], proposal_run=run, crop=pin(request)), None
        else:
            proposal = dict(status="LEGAL", key={k: supplied[k] for k in ("q", "T")}, method="supplied")
            write(seed, proposal)
            run = None
        row = dict(crop=pin(request), proposal=pin(seed), proposal_run=run,
                   proposal_matches=sum(proposal["matches"]) if "matches" in proposal else self.rung,
                   proposal_row_errors=score_proposal(cropped, proposal["key"], planted) if planted else None)
        run, result, output = await self.workers.run(name+"-finish", "finish", self.stop,
                                                      request, seed, RADIUS)
        status = result.get("status") if run["status"] == "EXIT" else run["status"]
        row.update(status=status, finish_run=run, finish_output=pin(output) if output.exists() else None,
                   finish_seconds=result.get("elapsed_seconds") if status in ("SAT", "RADIUS_UNSAT")
                   else run["awake_seconds"])
        if status != "SAT":
            return row, None
        certificate = result["certificate"]
        verify = independent_positions(cropped, certificate)
        assert verify == dict(messages=9, letters=self.rung, readable_boundaries=0)
        assert replay(cropped, certificate, "W4") == 9
        path = WORK / "keys" / f"{name}-crop-key.json"
        write(path, certificate)
        row.update(crop_key=pin(path), independent_replay=verify,
                   finish_row_errors=score_proposal(cropped, certificate, planted) if planted else None)
        return row, {k: certificate[k] for k in ("q", "T")}

    async def pool(self, name, target, key, fixed, weak, language):
        request = WORK / "tmp" / f"{name}-pool-input.json"
        write(request, dict(packet=target, key=key, fixed=fixed, weak=weak, language=language))
        run, raw, output = await self.workers.run(name+"-pool", "pool", self.stop, request)
        raw["status"] = raw["status"] if run["status"] == "EXIT" and "status" in raw else run["status"]
        pointer = pin(output) if output.exists() else None
        raw.update(request=pin(request), run=run)
        return dict(status="COMPLETE" if raw["status"] == "COMPLETE" else "POOL_"+raw["status"],
                    raw=pointer, pool=pool.summary(raw), metrics=metrics(raw)), raw

    async def case(self, name, target, language, planted=None, method="smooth", supplied=None):
        row, key = await self.prefix(name, target, planted, method, supplied)
        if key is None:
            return dict(status=row["status"], prefix=row), None, None
        with patch.object(shape, "CUTS", cuts(self.rung)):
            fixed, weak, means = pool.constraints(target, key, language)
        record, raw = await self.pool(name, target, key, fixed, weak, language)
        return record | dict(prefix=row, weak_body=weak+1, suffix_scores=means), raw, (key, fixed, weak)

    def decide(self, name, target, row, raw, refs):
        if row["status"] != "COMPLETE":
            return None
        row["references"] = refs
        row["guard_check"] = eligibility(raw, refs, self.frozen)
        selected, reason = selector.decide(raw, refs, self.frozen)
        row["decision"] = dict(reason=reason, selection=None)
        if selected is not None:
            assert legal_witness(target, selected) == replay(target, selected, "W4") == 9
            path = WORK / "keys" / f"{name}-selection.json"
            write(path, selected)
            row["decision"].update(selection=pin(path), reading_sha256=pool.reading_hash(selected))
        return selected


async def correctness(workers, frozen):
    stop = begin("Stage 1 correctness", 1200)
    packet, truth = (read(checked(spec, LANE3 / spec["path"])) for spec in frozen["known_inputs"].values())
    assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
    solver = Solver(workers, frozen, 780, stop)
    with patch.object(shape, "CUTS", cuts(780)):
        assert independent_positions(crop(packet, 780), truth | dict(plaintext=crop(packet, 780)["crib"]))["letters"] == 780
    (tiny_run, tiny, _), (known, raw, _) = await asyncio.gather(
        workers.run("tiny", "tiny", stop),
        solver.case("known780", packet, "en", truth, supplied=truth))
    picked = solver.decide("known780", packet, known, raw, [])
    grade = exact_check(packet, picked, truth)
    passed = tiny_run["status"] == "EXIT" and tiny.get("status") == "PASS" and grade["exact"]
    write(OUT / "CORRECTNESS.json", checkpoint("Stage 1 correctness", "PASS" if passed else "STOP",
                                                tiny=tiny, tiny_run=tiny_run, known=known, grade=grade))
    if not passed:
        raise RuntimeError("Correctness chain mismatch")


def main():
    import os
    from sl1685_panel import opened, sealed_draw, sealed_solve, sealed_grade

    os.environ.update(ENV)
    setup_dirs()
    workers = Workers()
    action = sys.argv[1]
    if action == "precheck":
        deadline = freeze()
        frozen = load_frozen()
        asyncio.run(rank_stage(workers, frozen, deadline))
        asyncio.run(correctness(workers, frozen))
    elif action == "opened":
        asyncio.run(opened(workers, load_frozen()))
    elif action == "draw":
        asyncio.run(sealed_draw(workers, load_frozen()))
    elif action == "solve":
        asyncio.run(sealed_solve(workers, load_frozen()))
    elif action == "grade":
        sealed_grade(load_frozen())
    else:
        raise ValueError(action)


if __name__ == "__main__":
    # Imported by the panel as a library, including during execution as a script.
    sys.modules["sl1685_run"] = sys.modules[__name__]
    main()
