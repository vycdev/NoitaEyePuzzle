"""Reproduce the three required practice decisions with frozen predecessor code."""

import asyncio
from hashlib import sha256

from fb1701_selector import resolve
from fm1577_common import read, write
from rf1706_archive import INDEX, PREVIOUS
from rf1706_runtime import OUT, Workers, begin, checked, checkpoint
from sl1685_run import exact_check


async def run():
    stop = begin("Stage 0 four archived replay checks", 2400)
    cases = read(INDEX)["cases"]
    rule = read(PREVIOUS/"FREEZE.json")
    workers = Workers()
    en = cases["700/en0"]
    job, result, _ = await workers.run("preflight-known", "known", stop,
        checked(en["packet"]), checked(en["answer"]), cap=60)
    assert job["status"] == "EXIT" and result["round_trips"] == 9
    results = {"known": result}
    for name in ("700/en0", "700/en0-null0-repeat", "660/fi0"):
        case = cases[name]
        mode = "blocker" if name.endswith("repeat") else "legacy"
        job, raw, _ = await workers.run("preflight-"+name.replace("/", "-"), mode, stop,
            checked(case["request"]), checked(case["pool"]), cap=900)
        assert job["status"] == "EXIT", (job, raw)
        if mode == "blocker":
            assert raw["status"] == "NO_PAIR" and raw["floor_proof"]["status"] == "FLOOR_SILENT"
            results[name] = dict(silent=True, floor_proof=raw["floor_proof"])
        else:
            expected = read(checked(case["previous"]))
            assert raw["top"] == expected["top"] and raw["absolute"] == expected["absolute"]
            refs = {role: read(checked(item["previous"] if read(checked(item["previous"]))["status"] == "COMPLETE"
                                       else item["stock"]))
                    for ref, item in cases.items() for rung, role in [ref.split("/")]
                    if rung == name.split("/")[0] and item["silent"]}
            pick, reason, missing = resolve(name.split("/")[1], raw, refs, {}, rule)
            assert not missing and pick == read(checked(case["selection"]))
            grade = exact_check(read(checked(case["packet"])), pick, read(checked(case["answer"])))
            assert grade["exact"]
            results[name] = grade | dict(reason=reason, identical_ranks_keys=True,
                key_sha256=sha256(bytes(pick["q"])+b"".join(map(bytes,pick["T"]))).hexdigest())
    write(OUT/"REPLAY.json", checkpoint("Stage 0 four archived replay checks", "PASS", cases=results))


if __name__ == "__main__":
    asyncio.run(run())
