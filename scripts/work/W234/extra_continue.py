"""Follow-up J: finish the literal three-active replay after its root-prefix cap."""

import json
from pathlib import Path
import time

from run import NOTE, OUT, ROOT, read, sha, utc
from extra_exact import LiteralExactExtra, literal_exact
from rotor import pair_menu, supports
from transpose import minimum_tree
from plants import ALPHABET, LENGTHS, PERIOD
from literal import physical_bodies


def main():
    out = OUT / "extra_continue.json"
    assert not out.exists()
    began, wall, started = time.process_time(), time.monotonic(), utc()
    deadline = began + 210
    protocol = NOTE.read_text().split("### Follow-up J", 1)[1].split("\n\n### ", 1)[0].strip()
    prior = read("extra_exact")
    assert prior["code_sha256"] == sha(Path(__file__).with_name("extra_exact.py").read_bytes())
    proof = prior["literal"]
    tree = proof["tree"]
    assert prior["primary"]["tree"]["status"] == "exhausted"
    assert tree["status"] == "capped" and not tree["survivors"]
    assert tree["variable_at_depth"][1] == {"5": 1}
    last = dict(tree["last_partial"])
    assert last[0] == 0 and last[5] == 60
    packet = physical_bodies()
    assert tuple(map(len, packet)) == LENGTHS
    engine = LiteralExactExtra(packet, PERIOD, ALPHABET, deadline)
    pair_rows = pair_menu(engine, deadline)
    receipt = {"pairs": [{
        "bodies": row["bodies"],
        "counts": row["counts"],
        "passed": hex(sum(1 << q for q in row["passed"])),
    } for row in pair_rows]}
    assert receipt["pairs"] == proof["pairs"]
    restricted = next(row for row in pair_rows if row["bodies"] == [0, 5])
    visited = [q for q in restricted["passed"] if q < 60]
    assert len(visited) + 1 == tree["counts_by_depth"][1]["passes"]
    restricted["passed"] = [q for q in restricted["passed"] if q >= 60]
    remaining = list(restricted["passed"])
    continuation = minimum_tree(engine, pair_rows, deadline)
    for origins in continuation["survivors"]:
        assert origins[5] >= 60
        assert literal_exact(supports(packet, PERIOD, origins), PERIOD, ALPHABET, deadline)[0] == "passes"
    result = {
        "protocol_sha256": sha(protocol.encode()), "code_sha256": sha(Path(__file__).read_bytes()),
        "earlier_pair_menu_verified": len(pair_rows) * PERIOD,
        "earlier_completed_W3_offsets": visited,
        "continued_W3_offsets": list(range(60, PERIOD)),
        "remaining_pair_admitted_W3_offsets": remaining,
        "tree": continuation,
        "start_utc": started, "end_utc": utc(),
        "cpu_seconds": time.process_time() - began,
        "elapsed_seconds": time.monotonic() - wall,
    }
    blob = json.dumps(result, sort_keys=True, indent=2) + "\n"
    assert len(blob.encode()) < 2**20
    out.write_text(blob)
    print(out.relative_to(ROOT), continuation["status"], round(result["cpu_seconds"], 3), flush=True)


if __name__ == "__main__":
    main()
