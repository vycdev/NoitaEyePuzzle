"""Verify the historical inputs and run the grader's scoped toy command."""

import ctypes
from pathlib import Path
import sys

from cf1583_worker import prefix_packet
from fm1577_common import read, replay, write
from gp1581_grade import toy
from lg1603_runtime import CELLS, OLD, ROOT, assert_pin, paths
from gp1581_runtime import pin


def run(output, stop, action):
    assert action == "toy"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    write(output, dict(status="PASS", **toy(stop)))


def replays():
    original = read(OLD / "STAGE0.json")
    cribs = read(OLD / "CRIBS.json")["sha256"]
    seal = read(OLD / "SEAL.json")["outputs"]
    assert_pin(ROOT / "scripts/gp1581_grade.py", original["grader"])
    cases = {}
    for cell in CELLS:
        _, _, path, prefix = paths(cell)
        packet = read(path)
        base = ROOT / f"generated/sg1599/{cell}.json"
        assert_pin(base, original["packet_copies"][cell])
        public = read(base)
        assert all(packet[key] == public[key] for key in ("n", "a", "sites", "ciphertext"))
        assert set(packet) == {"n", "a", "sites", "ciphertext", "crib", "names", "moves", "lm", "source_model"}
        assert packet["names"] == packet["moves"] == []
        crib = ROOT / f"generated/sg1601/cribs/{cell}.json"
        assert pin(crib)["sha256"] == cribs[cell] and read(crib)["crib"] == packet["crib"]
        a = read(OLD / f"A_{cell}.json")
        assert_pin(prefix, a["output"])
        prefix_key = read(prefix)["certificate"]
        replay_prefix = replay(prefix_packet(packet), prefix_key, "W4") if prefix_key else 0
        assert (replay_prefix == 9 and a["status"] == "SAT") or (not replay_prefix and a["status"] == "UNSAT")
        full = 0
        if seal[cell]:
            selection = ROOT / seal[cell]["path"]
            assert_pin(selection, seal[cell])
            full = replay(packet, read(selection)["certificate"], "W4")
            assert full == 9
        cases[cell] = dict(prefix_messages=replay_prefix, selected_messages=full, phase_a=a["status"],
                           input=pin(path), prefix=pin(prefix), crib=pin(crib))
    return cases


if __name__ == "__main__":
    output, stop, action = sys.argv[1:]
    run(Path(output), float(stop), action)
