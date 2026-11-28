"""Verify the unmodified reader and re-encrypt a previously graded practice read."""
from jc1962_cases import replay
from jl1966_cases import at_zero
from lc2045_runtime import LANE1, LANE2, PN, SB, WORK
from lc2045_runtime import check, checkpoint, init, pin, read, rebuild, verify, write


def run():
    init()
    check()
    checkpoint("STAGE0_START", "RUNNING")
    build = rebuild()
    # Step 2020's sealed fresh panel already disclosed this synthetic witness.
    row = read(LANE2 / PN / "A.json")["rows"]["FI1"]
    selected = [verify(row[k], LANE2 / row[k]["path"]) for k in ("input", "witnesses")]
    source_packet, source_keys = [read(LANE2 / k["path"]) for k in selected]
    assert len(source_packet["pattern"]) == 9 and all(len(row) == 30 for row in source_packet["pattern"])
    assert sum(map(len, source_packet["ciphertext"])) == 1027
    assert len(source_keys) == 1 and replay(at_zero(source_packet), source_keys[0]) == 9
    store = WORK / "archive"
    store.mkdir(exist_ok=True)
    write(store / "k30-packet.json", source_packet)
    write(store / "k30-witness.json", source_keys[0])
    earlier = read(LANE1 / SB / "FREEZE.json")
    packets = verify(earlier["packets"], LANE1 / earlier["packets"]["path"])
    checkpoint("STAGE0", "PASS", build=build, practice_packet_bundle=packets,
               archived_k30=selected, exact_body_replays=9, cells=1027,
               ledger=dict(exact_repeat=False, reviewed=["notes/IDEAS.md", "notes/CUBESPLIT_20261128.md",
                         "notes/SYMBREAK_20261128.md", "notes/PANEL30_20261128.md", "data/research-map.json"],
                           earlier_split="step 1984 used the native jc1966-v2 predecessor at K24",
                           earlier_js2005="steps 2005 and 2020 used unsplit caps of 1800 CPU seconds"))


if __name__ == "__main__":
    run()
