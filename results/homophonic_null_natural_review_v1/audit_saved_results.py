"""Read-only checks on saved synthetic output records; never reads corpus text."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/homophonic_null_natural_v1/attempt_06"
EXPECTED_SOURCE = {
    "english": "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017",
    "finnish": "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631",
}
INSERT_AFTER = {7, 15, 23, 31, 39, 47, 55, 63, 71, 79, 87, 95}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(language: str, completion: dict) -> dict:
    path = OUT / f"{language}_result.json"
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    completed = next(row for row in completion["plants"] if row["language"] == language)
    assert digest == completed["result_sha256"]
    result = json.loads(raw.decode("utf-8"))
    assert result["status"] == completed["status"] == "PASS_SYNTHETIC_CAPABILITY"
    assert result["public_source_sha256"] == completed["source_sha256"] == EXPECTED_SOURCE[language]
    assert result["seed"] in (2026100601, 2026100602)
    assert result["actual_input_access"] is False and result["natural_source_screen"] is False

    bodies = result["ciphertexts"]
    windows = result["source_windows"]
    key = {int(label): char for label, char in result["planted_key"].items()}
    assert len(bodies) == len(windows) == len(result["source_offsets"]) == 8
    assert [len(window) for window in windows] == result["plaintext_lengths"]
    assert result["plaintext_lengths"] == [103, 103, 102, 102, 102, 102, 102, 102]
    assert result["body_lengths"] == [len(body) for body in bodies]
    assert sum(map(len, bodies)) == 914 and sum(map(len, windows)) == 818
    assert set(key) == set(range(82))
    flattened = [label for body in bodies for label in body]
    assert set(flattened) == set(range(83))
    assert flattened.count(82) == 96
    assert all(body.count(82) == 12 for body in bodies)

    # Independently regenerate ciphertext from only the saved plaintext and full key.
    pools: dict[str, list[int]] = {}
    for label, char in key.items():
        pools.setdefault(char, []).append(label)
    for labels in pools.values():
        labels.sort()
    counters = {char: 0 for char in pools}
    encoded = []
    for window in windows:
        body = []
        for index, char in enumerate(window):
            pool = pools[char]
            body.append(pool[counters[char] % len(pool)])
            counters[char] += 1
            if index in INSERT_AFTER:
                body.append(82)
        encoded.append(body)
    assert encoded == bodies

    witnesses = result["all_complete_witnesses"]
    assert len(witnesses) == result["complete_witness_count"] == 1
    assert result["candidate_null_labels"] == [82]
    assert result["null_uniquely_identified"] is True
    witness = witnesses[0]
    assert witness["null_label"] == 82
    assert witness["source_offsets"] == result["source_offsets"]
    assert {int(label): char for label, char in witness["key"].items()} == key
    assert result["planted_witness_found"] is True
    assert completed["offsets"] == result["source_offsets"]
    assert completed["observed_labels"] == 83
    assert completed["total_events"] == 914
    assert completed["null_occurrences"] == 96
    assert completed["witnesses"] == 1 and completed["null_uniquely_identified"] is True
    return {
        "language": language,
        "result_sha256": digest,
        "status": result["status"],
        "source_sha256": result["public_source_sha256"],
        "source_offsets": result["source_offsets"],
        "body_lengths": result["body_lengths"],
        "plaintext_lengths": result["plaintext_lengths"],
        "event_count": len(flattened),
        "observed_labels": len(set(flattened)),
        "null_count": flattened.count(82),
        "full_key_labels": len(key),
        "all_witnesses": len(witnesses),
        "planted_witness_exact": True,
        "literal_reencode_exact": True,
        "runtime_seconds": result["elapsed_seconds"],
    }


def main():
    completion_raw = (OUT / "COMPLETION.json").read_bytes()
    completion = json.loads(completion_raw.decode("utf-8"))
    assert completion["status"] == "PASS_SYNTHETIC_CAPABILITY_BOTH_PLANTS"
    assert completion["driver_sha256"] == "2f945e682e8fae9cdf05bce2dab595fa57421476853157f5a98001ece956b9c6"
    assert completion["pre_corpus_controls"] == "PASS"
    assert completion["actual_input_access"] is False and completion["private_input_access"] is False
    plants = [check(language, completion) for language in ("english", "finnish")]
    print(json.dumps({
        "status": "PASS_SYNTHETIC_RESULT_AUDIT",
        "completion_sha256": hashlib.sha256(completion_raw).hexdigest(),
        "plants": plants,
        "scope": "Saved synthetic result records only; no full corpus text, actual/private input or solver execution.",
    }, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
