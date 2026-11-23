"""Independently audit the single-clause Finnish shuffle exclusions."""

import json
from math import comb, prod

from ft1578_runtime import pin, read, verify
from sn1674_preflight import MANIFEST, ROOT, WORK, checkpoint, configure
from sp1665_checks import literal_read


def run():
    configure()
    manifest = read(MANIFEST)
    records = {}
    for name in ("fi0", "fi1"):
        tag = name + "-960-shuffle"
        path = WORK / "solver" / f"{tag}.clauses.jsonl"
        snap = read(WORK / "solver" / f"{tag}.snapshot.json")
        if not snap or snap["status"] != "PREFIX_EXHAUSTED" or snap["profile"]["clauses"] != 1:
            continue
        meta = manifest["inputs"][tag]
        data = read(ROOT / verify(meta["packet"])["path"])
        truth = read(ROOT / verify(manifest["answers"][name])["path"])
        proof, = (json.loads(line) for line in path.read_text().splitlines())
        q, rows, readers = truth["q"], truth["T"], data["sites"]
        cuts = [line.index(None) for line in data["crib"]]
        crop = [line[:cut] for line, cut in zip(data["ciphertext"], cuts, strict=True)]
        known = [line[:cut] for line, cut in zip(data["crib"], cuts, strict=True)]
        assert literal_read(crop, q, rows, readers, known) is not None
        assert literal_read(data["ciphertext"], q, rows, readers, data["crib"]) is None
        n = data["n"]
        assert all((rows[x][new] + 1) % n == old for x, old, new in proof["move_cells"])
        free = {}
        for label, count in snap["profile"]["still_untouched_rows"].items():
            x = int(label)
            assert all(x not in prefix[:-1] for prefix in known)
            assert all(cell[0] != x for cell in proof["move_cells"])
            pred_free = int((readers[x] - 1) % n not in readers)
            stationary = pred_free * (1 + 2*comb(n-1, 3) + 3*comb(n-1, 4))
            moved = (n-len(readers)-pred_free) * ((n-2) + comb(n-2, 2))
            assert count == stationary + moved
            free[x] = count
        assert proof["keys_removed_lower_bound"] == prod(free.values())
        records[tag] = dict(clause_log=pin(path), untouched_rows=free,
                            removed_lower_bound=prod(free.values()), true_key_satisfies_prefix=True,
                            true_key_agrees_with_clause_support=True, true_key_fails_full_replay=True)
    checkpoint("SHUFFLE_AUDIT", status="PASS" if records else "SKIPPED", audits=records,
               row_formula="If the reader predecessor is a nonreader, count the identity and moves "
                           "missing it. For every permissible moved destination there are n-2 directed "
                           "triangles and choose(n-2,2) double swaps.")


if __name__ == "__main__":
    run()
