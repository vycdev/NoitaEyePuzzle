"""Resolve enough exact null certificates to bound the complete cohort's tail."""

import json
from pathlib import Path
import time

from frontier import protocol
from matched_null import audit, generate
from packed import Lanes, search
from screen import OUT, body_masks, load_eyes, record, sha, utc


def eligible(row):
    cells = row["cells"]
    return (
        cells.get("16", {}).get("routes") == ["unknown", "absent"]
        and all(cells.get(str(period), {}).get("routes") == ["absent", "absent"]
                for period in range(9, 16))
    )


def main():
    start, clock = utc(), time.perf_counter()
    earlier = json.loads((OUT / "matched_null.json").read_text())
    packet, inputs = load_eyes()
    assert earlier["inputs_sha256"] == inputs and earlier["counts"] == {"unknown": 199}
    candidates = [row for row in earlier["cells"] if eligible(row)]
    successful = 0
    rows = []
    for candidate in candidates:
        number = candidate["number"]
        null, attempts = generate(packet, number)
        assert null is not None
        audit(packet, null)
        assert candidate["generation_attempts"] == attempts
        digest = sha(b"".join(map(bytes, null)))
        assert digest == candidate["packet_sha256"]
        result = search(null, body_masks(null, 16), Lanes(16), 32, time.process_time() + 4, False)
        assert result["status"] in ("absent", "unknown")
        rows.append({"number": number, "packet_sha256": digest, "route": result})
        successful += result["status"] == "absent"
        if successful == 10:
            break
    data = {"inputs_sha256": inputs, "candidate_count": len(candidates), "checks": rows,
            "certified": successful, "certified_inclusive_tail_numerators": [1 + successful, 200],
            "tail_denominator": 200, "protocol_sha256": protocol("L"),
            "script_sha256": sha(Path(__file__).read_bytes())}
    record(OUT / "matched_replay.json", data, start, clock)


if __name__ == "__main__":
    main()
