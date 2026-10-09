"""Literal full-deck replay of the saved aligned profile; no producer import.

Written after extraction to retain the independent review's replay method.
This verifies existing evidence; it is not fresh validation or key recovery.
"""

import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/aligned_hold_plaintext_v1"


def main():
    protocol_raw = (OUT / "PROTOCOL.json").read_bytes()
    protocol = json.loads(protocol_raw)
    result = json.loads((OUT / "RESULT.json").read_bytes())
    assert result["protocol_sha256"] == hashlib.sha256(protocol_raw).hexdigest()
    for name, expected in protocol["frozen_files"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    raw = (ROOT / protocol["input"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == protocol["input_sha256"]
    names, words = zip(*json.loads(raw)["body_rows"])
    assert list(names) == result["names"] == protocol["names"]
    assert list(map(len, words)) == result["lengths"] == protocol["visible_lengths"]
    expected = []
    for start, stop, present, partition in result["column_runs_start_stop_present_indices_partition"]:
        assert start == len(expected) and stop > start
        expected.extend([[present, partition] for _ in range(stop - start)])
    verified = 0
    for hold in range(83):
        if hold == words[0][0]:
            continue
        positions = []
        for word in words:
            deck, row = list(range(83)), []
            for label in word:
                position = deck.index(label)
                assert position != hold
                row.append(position)
                deck[position], deck[hold] = deck[hold], deck[position]
            positions.append(row)
        columns = []
        for t in range(max(map(len, positions))):
            present = [m for m, row in enumerate(positions) if t < len(row)]
            seen, partition = [], []
            for m in present:
                x = positions[m][t]
                if x not in seen:
                    seen.append(x)
                partition.append(seen.index(x))
            columns.append([present, partition])
        assert columns == expected, hold
        verified += 1
    assert len(expected) == result["columns"]
    digest = hashlib.sha256(json.dumps(expected, separators=(",", ":")).encode()).hexdigest()
    assert digest == result["column_partition_sha256"]
    for pair in result["pairs"]:
        a, b = [names.index(n) for n in pair["messages"]]
        length = min(len(words[a]), len(words[b]))
        eq = [t for t, (present, partition) in enumerate(expected[:length])
              if partition[present.index(a)] == partition[present.index(b)]]
        assert pair["aligned_length"] == length and pair["selector_equal_count"] == len(eq)
        assert pair["selector_equal_cipher_unequal_body_indices"] == [
            t for t in eq if words[a][t] != words[b][t]]
        assert pair["selector_unequal_cipher_equal_body_indices"] == [
            t for t in range(length) if t not in eq and words[a][t] == words[b][t]]
    assert [p["messages"] for p in result["pairs"]] == [list(p) for p in itertools.combinations(names, 2)]
    print(json.dumps({"status": "LITERAL_FRAME_REPLAY_PASS", "holds": verified,
                      "columns": len(expected), "pairs": len(result["pairs"]),
                      "column_partition_sha256": digest}))


if __name__ == "__main__":
    main()
