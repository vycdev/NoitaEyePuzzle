"""Give untouched cascade cases their rank-one root check before the hard limit."""
from ft1578_runtime import ROOT, awake, pin, read
import ho1783_run as h
from nj1606_common import mask

from js1789_audit import fill
from js1789_cascade import root_attempt
from js1789_replay import OUT, setup, stage
from js1789_run import packet_for, result, unseal


def main():
    setup()
    previous = read(OUT / "STAGE2.json")
    if previous["status"] != "AWAKE_LIMIT":
        return
    rule = read(OUT / "CASCADE_RULE.json")
    labels = [tag for tag in rule["order"] if previous["cases"][tag]["status"] == "AWAKE_LIMIT_NOT_STARTED"]
    if not labels:
        return
    stage("STAGE2_CLOSEOUT_ROOTS", reserve=260)
    holdout = read(OUT / "HOLDOUT_SEALS.json")
    development = read(OUT / "DEVELOPMENT.json")["cases"]
    cases = {}
    for tag in labels:
        if awake() >= h.ACTIVE - 8:
            break
        if tag in holdout["lists"]:
            packet = unseal(tag, holdout["draws"][tag])["packet"]
            bank_list = holdout["lists"][tag]
        else:
            packet = packet_for(tag)
            bank_list = development[tag]["bank_list"]
        banks = result(bank_list)
        if not banks["banks"]:
            continue
        layout = fill(banks["banks"][0][0], banks["used"], packet["a"])
        pair, timing = root_attempt(f"closeout-{tag}-r00001", mask(packet | {"sites": layout}, h.CUTS))
        status = timing["status"]
        if status == "FINISHED":
            root = read(pair[1])
            assert root["root_complete"]
            status = "ROOT_SURVIVED" if root["root_consistent"] else "PREFIX_CONTRADICTION"
        cases[tag] = dict(status=status, banks_tried=1, cpu_seconds=timing["cpu_seconds"],
                          timed=timing, root=pin(pair[1]) if pair[1].exists() else None)
        h.checkpoint("STAGE2_CLOSEOUT_PROBES", status="ROOT_SCREENS", cases=cases,
                     ordered=labels, previous=pin(OUT / "STAGE2.json"),
                     code=pin(ROOT / "scripts/js1789_closeout_roots.py"),
                     scope="Rank-one root checks only. Remaining awake time was reserved for receipts and Git.")
        print(tag, status, timing["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
