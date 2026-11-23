"""Recrop step 1703's graded panel and reproduce its two 780-letter misses."""

from nj1606_common import replay
from nj1606_prepare import cuts_for
from ss1686_moves import adapter

from je1707_packets import assets, build_pair
from je1707_runtime import (
    LABELS, OLD, OUT, ROOT, RUNS, TMP, answer_path, awake, boundary, checkpoint,
    child, copy, inputs, pin, read, setup, success, verify,
)
from je1707_stock import both_arms, open_grade


def at(spec):
    return ROOT / verify(spec)["path"]


def prepare(end):
    inherited = assets()
    history = read(OLD / "STAGE0.json")["panels"]["780"]
    prior = read(OLD / "OPENED780.json")["cases"]
    sealed = read(OLD / "SEALED_INPUTS.json")
    assert read(OLD / "STAGE3.json")["status"] == "PASS"
    hiding = read(ROOT / "results/sealed840_1669_20261123/PROTOCOL.json")["law"]
    assert list(cuts_for(840)) == hiding["supplied_cuts"]
    dev, opened = {}, {}
    for label in LABELS:
        original = f"37-opened-{label}-780"
        tag = f"37-dev-{label}-780"
        for suffix in ("", "-shuffle"):
            spec = history["inputs"][original + suffix]
            packet, root = inputs(tag + suffix)
            dev[tag + suffix] = dict(language=label[:2], packet=copy(at(spec["packet"]), packet, spec["packet"]),
                                     root=copy(at(spec["root"]), root, spec["root"]))
        assert adapter(read(inputs(tag)[0])) == adapter(read(inputs(tag + "-shuffle")[0]))
        answer = answer_path(tag)
        spec = history["answers"][original]
        dev[tag]["answer"] = copy(at(spec), answer, spec)
        run = RUNS / tag
        run.mkdir(exist_ok=True)
        spec = prior[original]["proposal"]["proposal"]
        dev[tag]["proposal"] = copy(at(spec), run / "proposal.json", spec)
        dev[tag]["historical_decision"] = prior[original]["attempts"]["P8F"]["status"]
        sealed_tag = f"37-sealed-{label}-810"
        spec = sealed["answer_commitments"][sealed_tag]
        truth = read(at(spec))
        data = read(at(sealed["inputs"][sealed_tag]["packet"]))
        replay(data, truth, "L1249")
        new_tag = f"37-opened-{label}-780"
        seed = sealed["controls"][sealed_tag]["draw"]["seeds"]["shuffle"]
        assert seed == sealed["inputs"][sealed_tag + "-shuffle"]["shuffle"]["seed"]
        assert all(x <= y for x, y in zip(cuts_for(780), cuts_for(810), strict=True))
        new, check = build_pair(dict(data, crib=truth["plaintext"]), truth, new_tag,
                                cuts_for(780), label[:2], seed, end, matched=True)
        opened.update(new)
        opened[new_tag].update(answer=copy(at(spec), answer_path(new_tag), spec), recrop=check)
    return dev, opened, inherited


def stage0():
    end = boundary("STAGE0")
    dev, opened, inherited = prepare(end)
    checks = {}
    for tag, spec in (dev | opened).items():
        if tag.endswith("-shuffle"):
            continue
        result = TMP / f"{tag}.known.json"
        timing = child("pf1703_worker.py", ("known", result, at(spec["packet"]), at(spec["root"]),
                                           at(spec["answer"])), f"known-{tag}", min(180, end - awake()))
        success(timing)
        check = read(result)
        assert all(check[k] for k in ("planted_prefix_sat", "changed_prefix_unsat",
                                      "single_supplied_cell_change_rejected"))
        checks[tag] = check | dict(timing=timing)
    checkpoint("STAGE0_PREPARED", status="PASS", dev=dev, opened=opened, inherited=inherited, known=checks)
    records = {}
    for label, expected in (("en0", None), ("fi1", 990)):
        tag = f"37-dev-{label}-780"
        spec = dev[tag]
        result = both_arms(at(spec["packet"]), at(spec["root"]), at(spec["proposal"]),
                           RUNS / tag, label[:2], end)
        record = result["P8F"]
        reading = open_grade(record, at(spec["packet"]), read(at(spec["answer"])))
        records[tag] = dict(stock=result["P8"]["status"], fallback=record, grade=reading)
        checkpoint("STAGE0_PROGRESS", status="RUNNING", reproductions=records)
        if expected is None:
            assert record["status"] == "RESTRICTED_EXHAUSTED"
        else:
            assert reading and reading["correct"] == expected, reading
    checkpoint("STAGE0", status="PASS", prepared=pin(OUT / "STAGE0_PREPARED.json"), reproductions=records)


if __name__ == "__main__":
    setup()
    try:
        stage0()
    except Exception as exc:
        checkpoint("STAGE0_FAILURE", status="STOPPED", error=repr(exc))
        raise
