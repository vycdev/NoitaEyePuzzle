import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "scratch" / "luna_first_eight_input_v1.json"
OUT = Path(__file__).resolve().parent / "ACTUAL_RESULT.json"
STARTED = Path(__file__).resolve().parent / "STARTED.json"


def fail(message):
    raise SystemExit(message)


started = json.loads(STARTED.read_text(encoding="utf-8"))
expected_sha = started.get("expected_input_sha256")
if not isinstance(expected_sha, str) or len(expected_sha) != 64:
    fail("STARTED lacks a valid expected input SHA256; refusing input access")

# This is the sole authorized input read. Verify bytes before parsing.
raw = INPUT.read_bytes()
actual_sha = hashlib.sha256(raw).hexdigest()
if actual_sha != expected_sha:
    fail("input SHA256 differs from the literal-brief pin; stopping without retry")
obj = json.loads(raw)
if not isinstance(obj, dict) or not isinstance(obj.get("body_rows"), list):
    fail("schema mismatch: expected body_rows list")

expected_names = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4"]
expected_lengths = [98, 102, 117, 101, 136, 123, 118, 119]
rows = obj["body_rows"]
if len(rows) != len(expected_names):
    fail("schema mismatch: unexpected number of body_rows")
bodies = {}
for row, name, length in zip(rows, expected_names, expected_lengths):
    if not isinstance(row, list) or len(row) != 2 or row[0] != name:
        fail("schema mismatch: unexpected body row/name/order")
    values = row[1]
    if not isinstance(values, list) or len(values) != length:
        fail("schema mismatch: unexpected body length")
    if any(type(v) is not int or not 0 <= v <= 82 for v in values):
        fail("schema mismatch: symbols must be integers 0..82")
    bodies[name] = values

result = {
    "protocol": "lzw_pair_actual_peer_v1",
    "input_sha256": actual_sha,
    "input_path": "scratch/luna_first_eight_input_v1.json",
    "body_names": expected_names,
    "directions": {}
}
for direction in ("forward", "reverse"):
    direction_result = {}
    for name in expected_names:
        values = bodies[name] if direction == "forward" else list(reversed(bodies[name]))
        positions = {}
        for i in range(len(values) - 1):
            pair = (values[i], values[i + 1])
            positions.setdefault(pair, []).append(i)
        repeated = [
            {"pair": [a, b], "start_positions": starts}
            for (a, b), starts in sorted(positions.items()) if len(starts) > 1
        ]
        direction_result[name] = repeated
    result["directions"][direction] = direction_result

# Exclusive save; result is durable before any peer result is opened.
with OUT.open("x", encoding="utf-8", newline="\n") as f:
    json.dump(result, f, indent=2, sort_keys=True)
    f.write("\n")
print(json.dumps({
    "input_sha256": actual_sha,
    "forward_repeated_pair_witnesses": sum(len(v) for v in result["directions"]["forward"].values()),
    "reverse_repeated_pair_witnesses": sum(len(v) for v in result["directions"]["reverse"].values()),
    "result_path": "results/lzw_pair_actual_peer_v2/ACTUAL_RESULT.json"
}, sort_keys=True))

