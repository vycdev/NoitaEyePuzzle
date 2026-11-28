"""Check saved Separator witnesses, regenerate the cohort or time one replay."""
from argparse import ArgumentParser
from datetime import datetime, timezone
import json

from ft1578_runtime import ROOT, awake, environment, interruptible, read, verify, write
from jc1962_cases import replay
from jl1966_cases import at_zero
from sj1999_cases import generate
from sj1999_run import DEV, OUT, WORK, copied_packet, rebuild, run_jobs


def check():
    verified = 0
    for stage, key in (("STAGE0", "cases"), ("STAGE2", "cases"), ("STAGE3", "trials")):
        for row in read(OUT / f"{stage}.json")[key].values():
            case = read(ROOT / verify(row["input"])["path"])
            if row["witness_count"]:
                witness = read(ROOT / verify(row["witnesses"])["path"])[0]
                assert replay(at_zero(case), witness) == row["reencrypted_messages"] == 9
                verified += 1
    print(json.dumps(dict(status="PASS", witnesses=verified, messages=9 * verified)))


def regenerate(plan, directory):
    paths, evaluator, draws, packets = generate(plan, directory)
    saved = read(OUT / "FRESH_DRAWS.json")
    assert packets == read(OUT / "FRESH_PACKETS.json")
    for tag, path in paths.items():
        verify(saved["inputs"][tag], path)
    for tag, row in draws.items():
        verify(saved["draws"][tag]["answer"], evaluator / f"{tag}-answer.json")
        assert row["source_offsets"] == saved["draws"][tag]["source_offsets"]
    print(json.dumps(dict(status="PASS", packets=len(packets), answers=len(draws))))


def timed(plan, directory, tag, seed):
    try:
        verify(plan["build"]["launcher"])
        verify(plan["build"]["guard"])
    except FileNotFoundError:
        rebuild()
    if tag == DEV:
        packet = read(OUT / "DEV_PACKET.json")
        verify(plan["dev"]["packet"], OUT / "DEV_PACKET.json")
    else:
        packet = read(OUT / "FRESH_PACKETS.json")[tag]
    path = copied_packet(directory, packet)
    cap = plan["budget"]["other_seed_cpu" if seed else "seed0_cpu"]
    receipt = run_jobs({tag: (path, seed, cap)}, awake() + 2 * cap + 90)
    write(directory / "receipt.json", receipt)
    print(json.dumps(receipt, indent=2))


def main():
    parser = ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("check")
    actions.add_parser("regenerate")
    trial = actions.add_parser("timed")
    trial.add_argument("tag")
    trial.add_argument("seed", type=int, choices=range(4))
    args = parser.parse_args()
    environment(WORK)
    interruptible()
    if args.action == "check":
        check()
        return
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
    location = WORK / "reproduction" / stamp
    plan = read(OUT / "FREEZE.json")
    if args.action == "regenerate":
        regenerate(plan, location)
    else:
        timed(plan, location, args.tag, args.seed)


if __name__ == "__main__":
    main()
