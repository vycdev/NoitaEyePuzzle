"""Check every small-deck oracle key and its membership trail."""

import json

from cs1984_cubes import pattern_key
from cs1984_toys import oracle, signature, toy
from ft1578_runtime import ROOT, read, verify
from mc1986_census import BLOCK, Census, mask
from mc1986_run import WORK
from sb1982_run import make_packet
from su1981_run import independently_replay, move_support


def validate(end):
    rows = []
    for index in range(16):
        seed = 19860000 + index
        n = 6 if index < 12 else 8
        width = 2 + index % (3 if n == 6 else 2)
        k = 2 + index % 5
        size = (3, 4, 8, 3)[index % 4]
        assert size <= BLOCK
        cipher, answer = toy(seed, n, width)
        packet, _ = make_packet(cipher, answer["plaintext"], n, n // 2, width, k, "pattern")
        expected = oracle(packet, end)
        assert signature(pattern_key(answer, k, n // 2 - 1)) in expected
        supports = {mask(move_support(key[1])) for key in expected}
        census = Census(packet, WORK / "toys" / str(seed), end, block_size=size, key_limit=0)
        result = census.run()
        assert result["status"] == "COMPLETE", result
        for block in result["blocks"]:
            frontier = read(ROOT / verify(block["frontier"])["path"])
            for support in supports:
                compatible = sum(not (inside & ~support or support & ~possible)
                                 for inside, possible in frontier)
                assert compatible == 1, (seed, block["block"], support, compatible)
        assert {inside for inside, possible in census.frontier if inside == possible} >= supports
        seen = set()
        for terminal in result["terminal_reads"]:
            assert terminal["solver"] in ("EXHAUSTED_WITH_KEYS", "KEYLESS"), (seed, terminal)
            conditioned = read(ROOT / terminal["files"]["input"]["path"])
            with (ROOT / verify(terminal["files"]["keys"])["path"]).open() as stream:
                for line in stream:
                    key = json.loads(line)
                    independently_replay(conditioned, key)
                    key_id = signature(key)
                    assert key_id not in seen, (seed, key_id)
                    seen.add(key_id)
        assert seen == expected, (seed, len(expected), len(seen), expected - seen, seen - expected)
        rows.append(dict(seed=seed, n=n, width=width, k=k, block_size=size,
                         oracle_keys=len(seen), oracle_supports=len(supports),
                         frontier_checks=len(supports) * len(result["blocks"]),
                         counts=[row["survivors"] for row in result["blocks"]]))
    return rows
