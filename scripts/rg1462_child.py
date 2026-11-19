"""Pinned panel replay, and isolated entry points for synthetic repair children."""
import sys

from cf1453_data import opened_case, publish_check, verified
from cf1453_evaluate import passed
from cn1420_stages import load_numpy
from er1459_inputs import CF, DEVELOPMENT, OPENED, PF, leader
from er1459_panel import CONTROLS, LABELS
from pf1451_pool import archived_fresh, decide, framed, physical_truth, same_framing
from rg1462_common import OLD_WORK, PRIOR, WORK, output
from sc1409_replay_io import grade, parse, pin, read, write
from to1442_search import ranks
from lr1434_score import Model


def verify_dependencies():
    from importlib.metadata import version

    freeze = PRIOR / "FREEZE.json"
    publish_check(freeze, "4e65cbfcc")
    for name in ("STAGE3", "GRADE", "BULK_MANIFEST"):
        publish_check(PRIOR / f"{name}.json", "d305b5c98")
    protocol = read(freeze)
    assert protocol["runtime"] == dict(python=sys.version.split()[0],
                                      ortools=version("ortools"), numpy=version("numpy"))
    specs = [
        *protocol["implementation"], *protocol["prior_freezes"], *protocol["language_assets"],
        protocol["root"], protocol["stage0"], protocol["checks"], pin(freeze),
        *(pin(PRIOR / f"{name}.json") for name in ("STAGE3", "GRADE")),
    ]
    for source in (CF, PF):
        prior = read(source / "FREEZE.json")
        specs.extend(prior["implementation"])
        specs.append(pin(source / "FREEZE.json"))
    specs.extend(read(PRIOR / "STAGE0.json")["code"].values())
    scoring = read(protocol["prior_freezes"][1]["path"])["scoring"]
    specs.extend([scoring["r2"], scoring["guard"]])
    # Inherited scorer, integer objective, and independent physical replay.
    specs.extend(pin(f"scripts/{name}.py") for name in (
        "to1442_model", "to1442_search", "te1444_model", "te1444_pins", "lr1434_score",
        "pf1451_pool", "cn1420_stages", "lb1394_common", "sc1409_replay_io", "nm1399_run",
    ))
    for spec in specs:
        verified(spec)
    for label, inputs in protocol["inputs"].items():
        for field in ("packet", "union", "leader"):
            if inputs[field]:
                verified(inputs[field])
    write(output("dependencies"), list({item["path"]: item for item in specs}.values()))


def archive_opened():
    archive = archived_fresh()
    records = read(CF / "STAGE0.json")["packets"]
    pins = []
    for tag, sources in records.items():
        for field in ("archive_pin", "answer_archive_pin"):
            if field in sources:
                verified(sources[field])
                pins.append(sources[field])
        assert opened_case(tag) == framed(archive[tag].packet, archive[tag].language)
    write(output("opened_archive"), pins)


def archive_dev():
    from er1459_dev import practice_pools
    from sl1450_audit import LANE1, PRACTICE

    tags = {label.split("_", 1)[1] for label in DEVELOPMENT}
    records = {}
    for name, pool, receipt in practice_pools(tags):
        case = parse(OLD_WORK / "inputs" / f"dev_{pool.tag}.txt")
        assert same_framing(case, framed(pool.packet, pool.language))
        for spec in receipt["files"]:
            if spec["path"].endswith((".json.texts.jsonl", ".json.certificates.jsonl")):
                verified(spec, LANE1)
        records[name] = dict(certificates=len(pool.metadata),
                             items=[r for r in receipt["files"] if r["path"].endswith(
                                 (".json.texts.jsonl", ".json.certificates.jsonl"))])
    assert {name.split("_", 1)[1] for name in records} == tags
    write(output("dev_archive"), records | {"protocol": pin(PRACTICE / "PROTOCOL.json")})


def panel_case(label, new_paths=(), *, old=False):
    inputs = read(PRIOR / "FREEZE.json")["inputs"][label]
    case = parse(verified(inputs["packet"]))
    pools = list(read(verified(inputs["union"])).items())
    if old:
        selected = leader(case, pools)
        assert selected == (read(verified(inputs["leader"])) if inputs["leader"] else None)
        assert (ranks(Model(case), selected["witness"])[0]+1 if selected else None) == inputs["blind_message"]
        runs = read(PRIOR / "STAGE3.json")["runs"][label]
        new_paths = [verified(a["output"]) for a in runs["attempts"]]
    answer = OLD_WORK / "answers" / f"{label}.json"
    truth = None
    if label in (*OPENED, *DEVELOPMENT):
        spec = next(r for r in read(PRIOR / "BULK_MANIFEST.json")["artifacts"] if r["path"] == str(answer))
        truth = read(verified(spec))
        physical_truth(case, truth)
    repairs = []
    repair_accuracy = []
    for path in new_paths:
        run = read(path)
        for row in run["candidates"]:
            repairs.append(row)
            if truth is not None:
                text = row["witness"]["plaintext"]
                repair_accuracy.append(sum(left == right for body, target in
                    zip(text, truth["plaintext"], strict=True)
                    for left, right in zip(body, target, strict=True)))
    result = decide(case, truth, pools + ([("endpoint repair", repairs)] if repairs else []))
    summary = dict(c1=result["c1"], pass_98=passed(result) if truth else False,
                   best_correct=result["best_correct"], checks=result["checks"],
                   qualified=result["equivalent_at_98"], repair_records=len(repairs),
                   best_repair_correct=max(repair_accuracy, default=None),
                   top_digests=result["top_digests"], message_checks=sum(
                       row["exact_message_checks"] for row in result["records_by_source"].values()))
    if old:
        prior = read(PRIOR / "GRADE.json")["cases"][label]
        for field in ("c1", "pass_98", "best_correct", "checks", "top_digests"):
            assert summary[field] == prior[field], (label, field)
        assert summary["message_checks"] == prior["total_messages_rechecked"]
        if label == "dev_EN_a":
            known = grade(case, truth, truth["plaintext"])
            assert known["correct"] == 1027 and known["reencrypted"] == 9
            summary["known_key_round_trip"] = known
    write(output(f"{'replay' if old else 'panel_grade'}_{label}"), summary)


if __name__ == "__main__":
    load_numpy()
    mode, *args, deadline = sys.argv[1:]
    if mode == "pins":
        verify_dependencies()
    elif mode == "opened":
        archive_opened()
    elif mode == "dev":
        archive_dev()
    elif mode == "replay":
        panel_case(args[0], old=True)
    elif mode == "prepare":
        from rg1462_bench import prepare
        prepare()
    elif mode == "solve":
        from rg1462_search import entry
        entry(*args, float(deadline))
    elif mode == "diagnose":
        from rg1462_bench import compare_panel
        compare_panel()

    elif mode == "toys":
        from rg1462_checks import exact_toys
        exact_toys(args[0], float(deadline))
    elif mode == "off":
        from rg1462_bench import spec_path
        from rg1462_checks import verify_off
        from rg1462_search import BASELINE, solve
        dest = output(f"off_{args[0]}")
        solve(read(spec_path(args[0])), BASELINE, dest, float(deadline))
        verify_off(args[0], dest)

    elif mode == "panel_grade":
        panel_case(args[0], args[1:])
    else:
        raise ValueError(mode)
