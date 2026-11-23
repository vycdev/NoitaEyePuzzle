"""Replay one archived exact plant with the original native scorer."""

import asyncio
from hashlib import sha256

from fb1701_archive import INDEX
from fb1701_runtime import OUT, WORK, Workers, begin, checked, checkpoint, pin
from fm1577_common import read, write
from tk1693_selector import decide


async def stage_zero():
    stop = begin("Stage 0 original scorer and physical replay", 1200)
    example = read(INDEX)["cases"]["700/en0"]
    request, pool, packet_path, answer_path = (checked(example[key])
                                              for key in ("request", "pool", "packet", "answer"))
    workers = Workers()
    known_job, known, _ = await workers.run("stage0-known", "known", stop, packet_path, answer_path, cap=60)
    assert known_job["status"] == "EXIT" and known["round_trips"] == 9
    replay_job, actual, _ = await workers.run("stage0-archived-en0", "legacy", stop, request, pool, cap=900)
    assert replay_job["status"] == "EXIT" and actual["status"] == "COMPLETE", replay_job
    archived = read(checked(example["previous"]))
    assert actual["top"] == archived["top"] and actual["absolute"] == archived["absolute"]
    frozen = read(OUT.parent/"topkpair660_1693_20261123/FREEZE.json")
    pick, branch = decide(actual, example["references"], frozen)
    assert pick == read(checked(example["selection"]))
    assert pick["plaintext"] == read(answer_path)["plaintext"]
    write(OUT/"REPLAY.json", checkpoint("Stage 0 original scorer and physical replay", "PASS",
          known=known, native=pin(WORK/"tmp"/"top.dylib"), selected_branch=branch,
          correct_letters=1027, top_identical=True, absolute_identical=True,
          scores=[row["score"] for row in actual["top"]],
          key_sha256=sha256(bytes(pick["q"]) + b"".join(map(bytes, pick["T"]))).hexdigest()))


if __name__ == "__main__":
    asyncio.run(stage_zero())
