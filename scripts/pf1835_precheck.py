"""Trace the panel generators and pin the Eye CSV from committed metadata."""

import re

from pf1835_runtime import ROOT, begin, git, pin, read, write
from pf1835_decks import FRAME_PATH, SOURCE_PATH, books, setup, stage0_decks

LEDGER = ("notes/IDEAS.md", "notes/EYE_FACTS.md", "data/research-map.json")
SEARCH = re.compile(r"panelfit|joint audit.{0,60}(panel|practice)|"
                    r"(panel|practice.deck).{0,60}all.{0,20}(order-sensitive|eye statistics)",
                    re.I)
FRAME_100 = "results/headerin_1827_20261126/PROTOCOL.json"
FRAME_102 = "results/framesum2_1833_20261126/PROTOCOL.json"
FRAME_1831 = "results/framesum_1831_20261126/STAGE0.json"
GENERATOR_PINS = {
    "scripts/el1774_model.py": "5002df50e91ee0f3aeb05e0bdb98ab706fc24eb1",
    "scripts/nj1775_model.py": "e0a7eebed538bd1c13012c13cb25808d6621ed48",
    "scripts/lr1776_data.py": "a45edaeaf06a9fb67c2ade55abe40814d891c6c8",
    "scripts/lw1780_data.py": "258a046f93c00a1bc50c5d0ee0e030c64810aede",
    "scripts/wr1784_checks.py": "5abe84da8baecad047673c88c349cb37cb382535",
    "scripts/fs1817_panels.py": "bb4960bd569a1b97f1f692ad9047ddb14c51385e",
    "scripts/fs1822_fresh.py": "fed9153ddce3b6a5d30a081720a017f36c72fff6",
    "scripts/sw1791_panel.py": None,
}
TRACE = {
    "1817": "fs1817_panels.packet_draw via lr1776_data.draw (L1249, non-adjacent)",
    "1822": "fs1822_fresh.draw via lr1776_data.draw (same model, 720-letter mask)",
    "1791": "sw1791_panel.regenerate_840 via wr1784_checks.draw and lw1780_data.draw (W4, non-adjacent)",
    "1774": "el1774_model Practice, banks and paired_moves (raw arm reproduced)",
    "1775": "nj1775_model practice_draw and uniform ordered non-adjacent bank",
}


def eye_pin():
    spec = read(FRAME_102)["input"]
    assert spec == read(FRAME_100)["input"]
    path = spec["path"]
    entry, name = git("ls-files", "--stage", "--", path).split("\t")
    mode, blob, stage = entry.split()
    assert (mode, stage, name) == ("100644", "0", path)
    assert blob == git("rev-parse", f"HEAD:{path}")
    archived = read(FRAME_1831)
    assert archived["sha256"] == spec["sha256"] and archived["last"][2] == 34
    return spec | dict(git_blob=blob, raw_eye_reads=0, last=archived["last"],
                       body_sha256=archived["body_sha256"])


def main():
    check = begin(0)
    baseline = git("rev-parse", "HEAD")
    hits = {}
    for path in LEDGER:
        hits[path] = [line[:400] for line in (ROOT / path).read_text().splitlines()
                      if SEARCH.search(line)]
    if any(hits.values()):
        # Review candidate hits before treating a wording match as an exact repeat.
        write("LEDGER_CANDIDATES", status="REVIEW_REQUIRED", candidates=hits)
        raise RuntimeError("Review candidate ledger rows before fresh draws")
    generators = []
    for path, previous in GENERATOR_PINS.items():
        previous = previous or git("log", "-1", "--format=%H", "--", path)
        blob = git("rev-parse", f"{previous}:{path}")
        assert blob == git("rev-parse", f"{baseline}:{path}") == git("hash-object", path)
        generators.append(pin(path) | dict(revision=previous, git_blob=blob))
    models = setup(check, restore=True)
    controls = stage0_decks(models, check)
    check()
    write("STAGE0", status="PASS", baseline=baseline, ledger_candidates=hits,
          ledger_disposition="No earlier exact joint panel audit in the three ledgers. "
                             "Facts 79/80, 84, 90 and 103 are narrower pilots.",
          eye_csv=eye_pin(), generators=generators, trace=TRACE,
          reader_revisions={rev: git("rev-parse", rev) for rev in ("c97c7f58c", "5abe84da8")},
          inputs=[pin(p) for p in (FRAME_PATH, SOURCE_PATH, FRAME_100, FRAME_102, FRAME_1831,
                  "results/freesite7_1817_20261126/REPRODUCE.md",
                  "results/freesite8_1822_20261126/REPRODUCE.md",
                  "results/eyelike_1774_20261125/PROTOCOL.json",
                  "results/noadj_1775_20261125/REPRODUCE.md")],
          books=books(), fresh_controls=controls, nine_message_round_trips=len(controls),
          sealed_packets_opened=0, other_clone_files_opened=0)


if __name__ == "__main__":
    main()
