"""Build Finnish Noita practice plants with the frozen 1493 sampler."""
from pathlib import Path
import sys

import k391_1525_fresh as archived
import kn25_1493_fresh as sampler
from lb1394_common import READERS
from sc1409_replay_io import read, write

WORK = Path("generated/fd1530")
OUT = Path("results/findesc29_1530_20261120")
BASE = Path("results/known391_1525_20261120")


def reserve(labels, receipt, work, source_seed):
    archived.WORK = WORK
    archived.FRESH_WORK = work
    archived.SOURCES = receipt
    archived.SOURCE_SEED = source_seed
    sampler.PLANTS = tuple(labels.values())
    (work / "sources").mkdir(parents=True, exist_ok=True)
    try:
        return {tag: book for (tag, _), book in zip(labels.items(), archived.reserve().values(), strict=True)}
    finally:
        sampler.PLANTS = ("fresh_en0", "fresh_en1", "fresh_fi0", "fresh_fi1")


def build(books, seeds, prefixes, null, parent, vault):
    """Set only the packet labels, prefixes and seed location for the sampler."""
    protocol = read(sampler.SAMPLER)
    plan = dict(cases=books, framing=dict(protocol["framing"], known_prefixes=prefixes,
                known_characters=sum(prefixes)), readers=list(READERS), null_parent=parent,
                seeds_sha256=sampler.digest(seeds))
    vault.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    write(vault, seeds)
    vault.chmod(0o600)
    return from_vault(plan, prefixes, null, vault), plan


def from_vault(plan, prefixes, null, vault):
    saved = sampler.SECRETS, sampler.reframe, sampler.NULL
    sampler.SECRETS, sampler.NULL = vault, null
    sampler.reframe = lambda text: [
        row[:n] + [None] * (len(row) - n) for row, n in zip(text, prefixes, strict=True)
    ]
    try:
        return sampler.generate(plan)
    finally:
        sampler.SECRETS, sampler.reframe, sampler.NULL = saved


if __name__ == "__main__":
    assert sys.argv[1:] == ["reserve-dev"]
    from fd1530_run import setup, stage
    setup()
    stage("STAGE0", source_reservation=True)
    reserve({"P3": "fresh_fi2", "P4": "fresh_fi3"}, OUT / "SOURCE_RESERVATION.json", WORK, 15300029)
